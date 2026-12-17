#!/usr/bin/env python3
"""check:authoring_profile_ratification — governance of a SIGNED Authoring profile ratification package.

WHY THIS EXISTS, AND WHY IT EXISTS EXACTLY NOW. When the ratification package was staged it carried its own
`governance_residual` block saying: `decisions/` is an obliged surface, but the checker that owns it
(check:instructor_guide_control_selection) filters by `schema_type` and correctly ignores this record, so no
validator covers it — and that a checker "becomes OWED at the moment a decision here is signed, because a
signature is what would ground a required role, and a signature that nothing validates is exactly the
'somebody remembered to type it' failure the canonical suite exists to remove."

The owner then answered all six decisions. This is the discharge of that obligation, written BEFORE the
signature it governs rather than after it.

WHAT IT ENFORCES.

  * RECORD SHAPE. schema_type, package_id, a generation date, an evidence basis, and a `grants_no_authority`
    block declaring every key exactly false.
  * DECIDER IS A NAMED HUMAN. A signed package names a person. Not a model, not a process, not "assistant" —
    the same rule check:instructor_guide_control_selection applies, for the same reason: an approval nobody
    can be asked about is not an approval.
  * ANSWERS REFERENCE DECLARED OPTIONS. A signed decision's `human_answer` must be one of that decision's own
    declared `option_id`s. An answer naming an option nobody wrote down cannot be audited later.
  * AN OWNER-AUTHORED OPTION IS ATTRIBUTED. Where an option carries `authored_by: decider`, it is permitted
    and recorded as such. This is not decoration: option D of the practice decision was written by the owner
    and was not on the assistant's menu, and a record that let that pass unmarked would misattribute the
    reasoning.
  * TWO-WAY BINDING, BOTH HALVES, FOR EVERY ACTIVATION. A signed decision that activates a profile must name
    the profile id AND its exact version; that profile must exist, be at that version, be `lifecycle: active`,
    and point `selection_decision_ref` back at this record. Neither side may claim activation alone, and a
    stale-version signature binds nothing.
  * NO SELF-APPROVAL. The package may not carry a field by which it approves itself into effect without a
    named decider and a date, and an activated profile may not carry its own approval fields (the
    course-family profile checker enforces the mirror rule on its side).

WHAT IT DOES NOT DO. It does not decide whether a ratified profile describes a good course, does not certify
pedagogy, correctness, accessibility, source rights, or release readiness, and does not make an unsigned
record operative. A clean result is evidence that a signature binds what it claims to bind — never that the
choice behind it was right.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:authoring_profile_ratification"
SCHEMA_TYPE = "authoring_profile_ratification_package"

PACKAGE_STATUSES = ("ready_for_human_review", "passed_by_human")
DECISION_STATUSES = ("ready_for_human_review", "passed_by_human", "superseded")
GRANT_KEYS = ("write_authorization", "correctness_certification", "accessibility_certification",
              "release_authority", "operating_authorization", "profile_activation")

# A decider must be a named person. These are the shapes that are NOT one; the list is deliberately explicit
# rather than a heuristic, because "is this a human name" is not a question code should be guessing at.
NON_HUMAN_DECIDERS = ("assistant", "claude", "gpt", "gemini", "copilot", "codex", "cursor", "model", "ai",
                      "automated", "harness", "system", "process", "runtime", "bot", "agent")


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _profile_index(root=None):
    """{profile_id: (relpath, record)} over control AND template profiles."""
    base = root or ROOT
    out = {}
    for sub in ("control_profiles", "template_profiles"):
        for path in sorted(glob.glob(os.path.join(base, sub, "**", "*.yml"), recursive=True)):
            rec = _load(path)
            pid = rec.get("id")
            if pid:
                out[str(pid)] = (os.path.relpath(path, base).replace(os.sep, "/"), rec)
    return out


def validate(path, root=None):
    """Return a list of error strings for one ratification package. Read-only."""
    base = root or ROOT
    label = os.path.basename(path)
    errs = []

    def err(msg):
        errs.append("%s: %s" % (label, msg))

    try:
        d = _load(path)
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (label, str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: record is not a mapping" % label]
    if d.get("schema_type") != SCHEMA_TYPE:
        return []                       # not ours; another checker owns it

    # --- shape --------------------------------------------------------------------------------------
    for field in ("package_id", "generated", "status"):
        if not str(d.get(field) or "").strip():
            err("missing %s" % field)
    if d.get("status") not in PACKAGE_STATUSES:
        err("status must be one of %s (found %r)" % (list(PACKAGE_STATUSES), d.get("status")))
    if not (d.get("evidence_basis") or []):
        err("carries no evidence_basis — a ratification with no cited evidence is a preference")

    grants = d.get("grants_no_authority")
    if not isinstance(grants, dict):
        err("missing the mandatory grants_no_authority block")
    else:
        for k in GRANT_KEYS:
            if grants.get(k) is not False:
                err("grants_no_authority.%s must be exactly false (found %r)" % (k, grants.get(k)))

    signed_package = d.get("status") == "passed_by_human"
    if signed_package:
        decider = str(d.get("decision_maker") or "").strip()
        if not decider:
            err("a SIGNED package names no decision_maker — an approval nobody can be asked about is not one")
        # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson"
        # and "Sean O Briain" (whose surname contains `ai`) pass while "the AI" and "Claude" refuse
        elif any(tok in decider.lower() for tok in NON_HUMAN_DECIDERS) \
                and _name_screen.matches(decider, NON_HUMAN_DECIDERS):
            err("decision_maker %r is not a named human. A model, a process, or a runtime may prepare a "
                "ratification; only a person may sign it." % decider)
        if not str(d.get("decision_date") or "").strip():
            err("a SIGNED package carries no decision_date")

    # --- decisions ----------------------------------------------------------------------------------
    decisions = d.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        err("decisions must be a non-empty list")
        decisions = []

    profiles = _profile_index(base)
    seen_ids = []
    for entry in decisions:
        if not isinstance(entry, dict):
            err("a decision entry is not a mapping")
            continue
        did = str(entry.get("decision_id") or "").strip()
        if not did:
            err("a decision entry has no decision_id")
            continue
        seen_ids.append(did)
        status = entry.get("status")
        if status not in DECISION_STATUSES:
            err("decision %s status must be one of %s (found %r)" % (did, list(DECISION_STATUSES), status))

        options = entry.get("options") or entry.get("decision_options") or []
        oids = [str(o.get("option_id")) for o in options if isinstance(o, dict) and o.get("option_id")]
        if not oids:
            err("decision %s declares no options — an answer with nothing to reference cannot be audited" % did)
        for o in options:
            if isinstance(o, dict) and o.get("authored_by") not in (None, "assistant", "decider"):
                err("decision %s option %s has an ungoverned authored_by %r (assistant | decider)"
                    % (did, o.get("option_id"), o.get("authored_by")))

        answer = entry.get("human_answer")
        if status == "passed_by_human":
            if not answer:
                err("decision %s is signed but records no human_answer" % did)
            elif str(answer) not in oids:
                err("decision %s answers %r, which is not one of its declared options %s"
                    % (did, answer, oids))
            if not str(entry.get("answered_on") or d.get("decision_date") or "").strip():
                err("decision %s is signed with no date on it or on the package" % did)
        elif answer:
            err("decision %s carries a human_answer while status=%r — an answer without a signature is not "
                "an answer" % (did, status))

        # --- TWO-WAY BINDING for every activation this decision claims -----------------------------
        for act in (entry.get("activates") or []):
            if not isinstance(act, dict):
                err("decision %s has a malformed activates entry" % did)
                continue
            pid = str(act.get("profile") or "").strip()
            ver = str(act.get("version") or "").strip()
            if not pid or not ver:
                err("decision %s activates a profile without naming both its id and its exact version" % did)
                continue
            if status != "passed_by_human":
                err("decision %s claims to activate %s while unsigned — activation requires a signature"
                    % (did, pid))
            if pid not in profiles:
                err("decision %s activates %r, which resolves to no canonical profile record" % (did, pid))
                continue
            rel, rec = profiles[pid]
            if str(rec.get("version")) != ver:
                err("decision %s signed against %s version %r, but that profile is at version %r — a "
                    "stale-version signature binds nothing" % (did, pid, ver, rec.get("version")))
            if status == "passed_by_human" and rec.get("lifecycle") != "active":
                err("decision %s activates %s but that profile is lifecycle %r, not active — the two halves "
                    "of the binding disagree" % (did, pid, rec.get("lifecycle")))
            back = str(rec.get("selection_decision_ref") or "").replace("\\", "/")
            want = os.path.relpath(path, base).replace(os.sep, "/")
            if status == "passed_by_human" and not back:
                err("%s is activated by decision %s but names no selection_decision_ref back at it — one "
                    "side claiming activation alone is exactly what the two-way binding refuses"
                    % (rel, did))
            elif back and not want.endswith(back) and not back.endswith(want):
                err("%s points its selection_decision_ref at %r, not at this record (%s)" % (rel, back, want))

    dupes = sorted({x for x in seen_ids if seen_ids.count(x) > 1})
    if dupes:
        err("duplicate decision_id(s): %s" % dupes)

    # A signed package must actually carry signed decisions, or the signature means nothing.
    if signed_package and not any(e.get("status") == "passed_by_human"
                                  for e in decisions if isinstance(e, dict)):
        err("the package is signed but not one decision in it is — a package-level signature is not a "
            "substitute for answering anything")
    # A SIGNED package is reconciled against what the repository actually DOES, not only against itself.
    # See operative_consistency: a well-formed signature over inoperative code is the failure mode this
    # section exists to catch, and it has already happened once (Decision 5).
    #
    # SCOPED TO THIS REPOSITORY. Operative assertions read control profiles, template profiles, the resolver
    # and the expectation layer of the tree the checker lives in. Validating a package against some OTHER
    # root — a synthetic shape fixture, a copy under inspection — is a check of the RECORD, and running
    # assertions about this repository's behaviour there would report the absence of a repository as a
    # ratification failure. The strict rule that every signed answer must have an assertion is therefore
    # enforced where it means something, and is exercised directly against ROOT by the self-test.
    if signed_package and os.path.abspath(base) == os.path.abspath(ROOT):
        errs.extend("%s: %s" % (label, e) for e in operative_consistency(d, base))

    return errs


# =====================================================================================================
# OPERATIVE CONSISTENCY — each SIGNED answer against what the repository actually does
# =====================================================================================================
# The checks above prove a signature is well formed and binds the profiles it names. That is not the same
# as the repository BEHAVING as the signature says. A decision can be signed, its record impeccable, its
# two-way binding intact, and the code still do the opposite — which is precisely how Decision 5 came to be
# recorded as ratified while three operative layers still bound the standard by discipline name.
#
# So every signed answer is reconciled here against operative state. The table is keyed by
# (decision_id, answer): a signed decision with NO entry is an ERROR, not a pass, because an answer nothing
# verifies is indistinguishable from an answer nothing applied. Changing an answer without adding its
# assertion therefore fails loudly rather than silently reverting to trust.
#
# What these assertions are NOT: they do not judge whether the six answers were right. They read the answer
# as given and ask only whether the repository does what it says.

TEMPLATE_DIR = "template_profiles"
CONTROL_DIR = "control_profiles"


def _yaml_or_none(rel, base):
    fp = os.path.join(base, *rel.split("/"))
    if not os.path.isfile(fp):
        return None
    try:
        return _load(fp)
    except yaml.YAMLError:
        return None


def _superseded_alias(rec, retired_id, decision_id):
    """Errors if `rec` does not carry a usable supersession alias for `retired_id`."""
    for a in (rec or {}).get("superseded_ids") or []:
        if isinstance(a, dict) and a.get("id") == retired_id:
            probs = []
            if a.get("selectable_for_new_work") is not False:
                probs.append("the alias for %s does not set selectable_for_new_work: false, so a retired "
                             "identity remains choosable for NEW work" % retired_id)
            if a.get("superseded_by_decision") != decision_id:
                probs.append("the alias for %s does not attribute itself to %s" % (retired_id, decision_id))
            if not str(a.get("reason") or "").strip():
                probs.append("the alias for %s carries no reason" % retired_id)
            return probs
    return ["no supersession alias for the retired identity %s — a historical pin naming it cannot be read, "
            "which is what forced three reinspection cases to skip before the alias existed" % retired_id]


def _c_weekly_spine_posture(base):
    rec = _yaml_or_none(TEMPLATE_DIR + "/course_family_page_anatomy.weekly_course_note.yml", base)
    if rec is None:
        return ["the weekly-note anatomy profile is not on disk, so a BLOCKING spine cannot be operative"]
    probs = []
    if rec.get("lifecycle") != "active":
        probs.append("the weekly-note anatomy profile is %r, not `active`. A `proposed` profile evaluates "
                     "its required roles at ADVISORY posture, so the ratified BLOCKING spine would not be "
                     "operative and every anatomy finding would be a warning by construction."
                     % rec.get("lifecycle"))
    roles = [r for r in (rec.get("structural_roles") or [])
             if str(((r.get("applicability") or {}).get("default"))) == "required"]
    if not roles:
        probs.append("the ratified spine declares no `required` role, so ratifying it to BLOCKING blocks "
                     "nothing")
    return probs


def _c_taught_lesson_family_exists(base):
    probs = []
    t = _yaml_or_none(TEMPLATE_DIR + "/course_family_page_anatomy.instructor_supported_weekly_lesson.yml", base)
    c = _yaml_or_none(CONTROL_DIR + "/authoring_weekly_course_page.instructor_supported_lesson.yml", base)
    if t is None or c is None:
        return ["the accepted family is not on disk under the name the decision's qualification requires "
                "(instructor_supported_weekly_lesson / instructor_supported_lesson)"]
    for rec, what in ((t, "anatomy"), (c, "control")):
        if rec.get("lifecycle") != "active":
            probs.append("the accepted %s profile is %r, not `active`" % (what, rec.get("lifecycle")))
    # The qualification RENAMED the family. The retired identities must not be live records.
    for retired in (TEMPLATE_DIR + "/course_family_page_anatomy.taught_weekly_lesson.yml",
                    CONTROL_DIR + "/authoring_weekly_course_page.taught_lesson.yml"):
        if _yaml_or_none(retired, base) is not None:
            probs.append("the retired identity %s is still a LIVE record; the qualification replaced that "
                         "name rather than adding a second one" % retired)
    # An alias is owed only where the retired id was actually PINNED. It was not: the rename happened inside
    # the tranche that created the family, before any run recorded a selection, so no historical pin can
    # exist to be read. This asserts that rather than assuming it — if a pin appears later, an alias is owed
    # and this fails.
    stale = _pins_naming(base, ["taught_weekly_lesson", "authoring_weekly_course_page_taught_lesson"],
                         ignore=("decisions",))
    if stale:
        probs.append("the retired taught-lesson identity IS pinned by %s, so a supersession alias is now "
                     "owed exactly as it was for the reading-guide rename" % ", ".join(sorted(stale)[:4]))
    return probs


def _c_practice_gap(base):
    c = _yaml_or_none(CONTROL_DIR + "/authoring_weekly_course_page.instructor_supported_lesson.yml", base)
    if c is None:
        return ["the instructor-supported composition is not on disk"]
    pr = ((c.get("settings") or {}).get("practice") or {})
    probs = []
    if pr.get("delivery_mode") != "companion_routed":
        probs.append("practice delivery_mode is %r; the signed answer permits COMPANION delivery, which is "
                     "carried by that selector" % pr.get("delivery_mode"))
    if pr.get("posture") != "structural":
        probs.append("practice posture is %r, not `structural`; the signed answer keeps practice REQUIRED, "
                     "and an advisory posture would make it optional" % pr.get("posture"))
    # The other half of option D, and the half most easily lost: permitting companion delivery must not
    # become a claim that the companion was observed.
    limit = " ".join(str(pr.get("honest_limit") or "").split()).lower()
    if not limit:
        probs.append("the companion-routed mode records no honest_limit, so nothing states that routing to "
                     "practice is not evidence the companion exists")
    elif not ("never" in limit and ("exists" in limit or "adequate" in limit)):
        probs.append("the honest_limit does not deny observation of the companion: %s" % limit[:180])
    return probs


def _c_derivation_rename(base):
    probs = []
    pairs = [(TEMPLATE_DIR + "/course_family_page_anatomy.reading_guide_unit_note.yml",
              "template_profile:course_family_page_anatomy_integral_transforms_public_notes"),
             (CONTROL_DIR + "/authoring_weekly_course_page.reading_guide_unit_note.yml",
              "control_profile:authoring_weekly_course_page_derivation_note")]
    for rel, retired in pairs:
        rec = _yaml_or_none(rel, base)
        if rec is None:
            probs.append("the renamed reading-guide profile %s is not on disk" % rel)
            continue
        if rec.get("lifecycle") != "active":
            probs.append("%s is %r, not `active`" % (rel, rec.get("lifecycle")))
        probs.extend(_superseded_alias(rec, retired, "derivation_family_is_misnamed"))
    # And the alias must actually REFUSE the retired identity for new selection, not merely say so.
    try:
        sys.path.insert(0, os.path.join(base, "scripts"))
        import polish_resolver as pr_mod
        # load_canonical merges the superseded ALIASES into the one catalog it returns, with a live record
        # always winning over an alias of the same id.
        cat = pr_mod.load_canonical(base)
        for _rel, retired in pairs:
            rec = (cat or {}).get(retired)
            if rec is None:
                probs.append("the resolver cannot read the retired identity %s at all, so a historical pin "
                             "naming it is unreadable — the failure the alias exists to prevent" % retired)
            elif rec.get("selectable_for_new_work") is not False:
                probs.append("the resolver would still select the retired identity %s for new work" % retired)
    except Exception as e:  # noqa: BLE001
        probs.append("the resolver could not be consulted about the retired identities (%s: %s)"
                     % (type(e).__name__, e))
    return probs


def _c_family_binding(base):
    ctrl = _yaml_or_none("controls/pedagogy/statistics_visual_argument_standard.yml", base)
    if ctrl is None:
        return ["the statistics visual-argument standard is not on disk"]
    probs = []
    sb = ctrl.get("selection_binding") or {}
    if sb.get("binds_by") != "explicit_profile_selection":
        probs.append("the standard binds by %r, not by explicit profile selection" % sb.get("binds_by"))
    if sb.get("undeclared_is_an_error") is not True:
        probs.append("an UNDECLARED selection is not an error, so a course escapes the standard by omitting "
                     "one optional field while its receipt still reads passed_automated")
    if ctrl.get("course_family_binding"):
        probs.append("the retired `course_family_binding` block is still present as a live binding key")
    # The executable is the operative layer, not the record. `_standard()` returning stems at all would let a
    # future fallback re-bind on course NAME without any record changing.
    try:
        sys.path.insert(0, os.path.join(base, "scripts"))
        import check_visual_argument_plan as cv
        if getattr(cv, "SELECTION_FIELD", None) != "visual_argument_standard_selection":
            probs.append("the checker does not read `visual_argument_standard_selection`")
        returned = cv._standard()
        flat = " ".join(str(x) for x in returned).lower()
        for stem in ("biostat", "bayes", "stochastic"):
            if stem in flat:
                probs.append("the checker's _standard() still returns the discipline stem list (%r found), "
                             "so a name-based fallback could be reintroduced without a record changing"
                             % stem)
                break
    except Exception as e:  # noqa: BLE001
        probs.append("the visual-argument checker could not be consulted (%s: %s)" % (type(e).__name__, e))
    # THE OPERATIVE BINDING, end to end. The control record and the checker both say selection binds; what
    # MAKES a run selected is the composition pinning the control, and the resolver deriving that from the
    # profile chain. Asserting only the record would leave the two halves free to disagree — a control that
    # says "I bind by selection" while no composition selects it binds nothing at all.
    try:
        sys.path.insert(0, os.path.join(base, "scripts"))
        import _observed_expectations as oe
        STD = "control:statistics_visual_argument_standard"
        INTENSIVE = "control_profile:authoring_weekly_course_page_stats_visual_intensive"
        DEFAULT = "control_profile:authoring_weekly_course_page"
        if not oe.selects_control(INTENSIVE, STD, root=base):
            probs.append("the visual-intensive composition no longer SELECTS %s, so nothing binds the "
                         "standard and 'binds by selection' binds nothing" % STD)
        if oe.selects_control(DEFAULT, STD, root=base):
            probs.append("the DEFAULT weekly composition selects %s. The standard would then reach every "
                         "weekly page that inherits the default — a house-wide binding arriving by "
                         "inheritance rather than by choice" % STD)
    except Exception as e:  # noqa: BLE001
        probs.append("the expectation resolver could not be consulted about the selection (%s: %s)"
                     % (type(e).__name__, e))
    return probs


def _c_no_house_default(base):
    try:
        sys.path.insert(0, os.path.join(base, "scripts"))
        import _observed_expectations as oe
    except Exception as e:  # noqa: BLE001
        return ["the expectation resolver could not be consulted (%s: %s)" % (type(e).__name__, e)]
    probs = []
    cap = oe.page_construction_capability("control_profile:base_invariant",
                                          oe.resolve_settings("control_profile:base_invariant", root=base),
                                          root=base)
    if cap.get("evaluable_for_ordinary_weekly_production"):
        probs.append("a composition with no page-construction profile reports itself EVALUABLE, which is a "
                     "house default arriving by another door")
    dec = cap.get("blocking_decision") or {}
    if not dec:
        probs.append("no blocking decision is raised when nothing is selected; silence IS a default")
    if not dec.get("recommended_selection"):
        probs.append("the qualification asked for a RECOMMENDATION and none is offered")
    if not str(dec.get("recommendation_is_not_a_default") or "").strip():
        probs.append("the recommendation does not state that it is not a default, which is the whole "
                     "distinction option C turns on")
    return probs


_OPERATIVE_CONSISTENCY = {
    ("weekly_spine_posture", "A_ratify_blocking"): _c_weekly_spine_posture,
    ("taught_lesson_family_exists", "A_accept_and_select"): _c_taught_lesson_family_exists,
    ("taught_lesson_independent_practice_gap",
     "D_practice_required_companion_delivery_permitted"): _c_practice_gap,
    ("derivation_family_is_misnamed", "A_rename_to_reading_guide_unit_note"): _c_derivation_rename,
    ("family_binding_by_discipline_name", "B_bind_by_selected_profile"): _c_family_binding,
    ("house_default_for_a_new_weekly_page", "C_no_default"): _c_no_house_default,
}


def _pins_naming(base, needles, ignore=()):
    """Files under the repository that PIN any of `needles`. Used to prove an alias is or is not owed."""
    hits = set()
    for sub in ("_state", "examples", "registries", "control_profiles", "template_profiles", "migration"):
        rootdir = os.path.join(base, sub)
        if not os.path.isdir(rootdir) or sub in ignore:
            continue
        for dirpath, _dirs, files in os.walk(rootdir):
            for fn in files:
                if not fn.endswith((".yml", ".yaml")):
                    continue
                fp = os.path.join(dirpath, fn)
                try:
                    with open(fp, encoding="utf-8") as fh:
                        text = fh.read()
                except OSError:
                    continue
                if any(n in text for n in needles):
                    hits.add(os.path.relpath(fp, base).replace("\\", "/"))
    return hits


def operative_consistency(d, base):
    """Reconcile every SIGNED answer in the package against operative repository state."""
    errs = []
    for dec in (d.get("decisions") or []):
        if not isinstance(dec, dict):
            continue
        did = dec.get("decision_id")
        ans = dec.get("human_answer")
        if not ans:
            continue                     # unanswered: nothing to reconcile yet
        fn = _OPERATIVE_CONSISTENCY.get((did, ans))
        if fn is None:
            errs.append("decision %r is SIGNED with answer %r, but nothing reconciles that answer against "
                        "operative repository state. An answer no assertion verifies is indistinguishable "
                        "from an answer nothing applied — which is exactly how a decision can be recorded as "
                        "ratified while the code does the opposite." % (did, ans))
            continue
        try:
            for prob in fn(base) or []:
                errs.append("decision %r (%s) is NOT operative: %s" % (did, ans, prob))
        except Exception as e:  # noqa: BLE001 — a crashing assertion is a failing assertion
            errs.append("decision %r: its operative assertion raised %s: %s" % (did, type(e).__name__, e))
    return errs


def self_test(root=None):
    """Prove the checker refuses each way a signature could bind nothing. Uses synthetic records only."""
    import shutil
    import tempfile
    probs = []
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, "control_profiles"))
        os.makedirs(os.path.join(tmp, "decisions"))
        prof = os.path.join(tmp, "control_profiles", "p.yml")

        def write_profile(version="0.1.0", lifecycle="active", back="decisions/d.yml"):
            rec = {"id": "control_profile:p", "kind": "control_profile", "version": version,
                   "lifecycle": lifecycle}
            if back is not None:
                rec["selection_decision_ref"] = back
            with open(prof, "w", encoding="utf-8") as fh:
                yaml.safe_dump(rec, fh)

        def pkg(**over):
            base = {
                "schema_type": SCHEMA_TYPE, "package_id": "t", "generated": "2026-07-30",
                "status": "passed_by_human", "decision_maker": "Matt Hester",
                "decision_date": "2026-07-30", "evidence_basis": ["x"],
                "grants_no_authority": {k: False for k in GRANT_KEYS},
                "decisions": [{
                    "decision_id": "d1", "status": "passed_by_human", "human_answer": "A",
                    "options": [{"option_id": "A"}],
                    "activates": [{"profile": "control_profile:p", "version": "0.1.0"}],
                }],
            }
            base.update(over)
            p = os.path.join(tmp, "decisions", "d.yml")
            with open(p, "w", encoding="utf-8") as fh:
                yaml.safe_dump(base, fh)
            return p

        # the clean case must pass
        write_profile()
        if validate(pkg(), root=tmp):
            probs.append("a well-formed signed package was refused: %s" % validate(pkg(), root=tmp))

        cases = [
            ("a non-human decider", {"decision_maker": "assistant"}, None),
            ("a signature with no decider", {"decision_maker": ""}, None),
            ("a grant key that is not false",
             {"grants_no_authority": dict({k: False for k in GRANT_KEYS}, profile_activation=True)}, None),
            ("an answer naming an undeclared option",
             {"decisions": [{"decision_id": "d1", "status": "passed_by_human", "human_answer": "Z",
                             "options": [{"option_id": "A"}]}]}, None),
            ("an answer with no signature",
             {"decisions": [{"decision_id": "d1", "status": "ready_for_human_review", "human_answer": "A",
                             "options": [{"option_id": "A"}]}]}, None),
            ("an activation without a version",
             {"decisions": [{"decision_id": "d1", "status": "passed_by_human", "human_answer": "A",
                             "options": [{"option_id": "A"}],
                             "activates": [{"profile": "control_profile:p"}]}]}, None),
            ("an ungoverned authored_by",
             {"decisions": [{"decision_id": "d1", "status": "passed_by_human", "human_answer": "A",
                             "options": [{"option_id": "A", "authored_by": "somebody"}]}]}, None),
        ]
        for label, over, _ in cases:
            write_profile()
            if not validate(pkg(**over), root=tmp):
                probs.append("%s was accepted" % label)

        # stale version, wrong lifecycle, and a missing back-reference each break the binding
        for label, kw in (("a stale-version signature", {"version": "0.2.0"}),
                          ("an activated profile that is not lifecycle:active", {"lifecycle": "proposed"}),
                          ("an activated profile with no back-reference", {"back": None}),
                          ("a back-reference pointing elsewhere", {"back": "decisions/other.yml"})):
            write_profile(**kw)
            if not validate(pkg(), root=tmp):
                probs.append("%s was accepted" % label)

        # a record of another schema_type is not ours and must be ignored, not failed
        other = os.path.join(tmp, "decisions", "other_schema.yml")
        with open(other, "w", encoding="utf-8") as fh:
            yaml.safe_dump({"schema_type": "instructor_guide_control_selection"}, fh)
        if validate(other, root=tmp):
            probs.append("a record owned by another checker was not ignored")

        # --- operative consistency: the table must be complete, and its assertions must actually read ---
        # A signed answer with no assertion is the hole this section exists to close, so it is tested first.
        unknown = {"decisions": [{"decision_id": "some_future_decision", "human_answer": "A_something"}]}
        if not any("nothing reconciles" in e for e in operative_consistency(unknown, ROOT)):
            probs.append("a SIGNED answer with no operative assertion was accepted. An answer nothing "
                         "verifies is indistinguishable from an answer nothing applied.")
        # An answer CHANGED to an option the table does not cover must also fail, so that revising a
        # decision cannot silently fall back to trust.
        changed = {"decisions": [{"decision_id": "family_binding_by_discipline_name",
                                  "human_answer": "A_keep_discipline_name_binding"}]}
        if not any("nothing reconciles" in e for e in operative_consistency(changed, ROOT)):
            probs.append("changing a decision's answer to an uncovered option was accepted")
        # An UNANSWERED decision is not reconciled — there is nothing yet to be inconsistent with.
        if operative_consistency({"decisions": [{"decision_id": "weekly_spine_posture"}]}, ROOT):
            probs.append("an UNANSWERED decision was reconciled against operative state")
        # THE MUTATION TEST. Each assertion is run against an EMPTY root: every one must report a problem.
        # An assertion that returns clean over a repository containing none of what it checks is not reading
        # the world at all, and would pass forever no matter what the code did.
        empty = os.path.join(tmp, "empty_root")
        os.makedirs(empty, exist_ok=True)
        for (did, ans), fn in sorted(_OPERATIVE_CONSISTENCY.items()):
            try:
                found = fn(empty) or []
            except Exception as e:  # noqa: BLE001 — raising IS reporting a problem
                found = [str(e)]
            if not found:
                probs.append("the operative assertion for %s/%s reports CLEAN against an empty repository, "
                             "so it is not reading operative state" % (did, ans))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", help="one ratification package to validate")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)

    print(CHECK_ID)
    errs = []
    if a.self_test:
        errs = self_test()
    elif a.path:
        errs = validate(a.path)
    else:
        for p in sorted(glob.glob(os.path.join(ROOT, "decisions", "**", "*.yml"), recursive=True)):
            errs.extend(validate(p))
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
