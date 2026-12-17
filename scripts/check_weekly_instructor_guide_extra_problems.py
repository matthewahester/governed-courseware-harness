#!/usr/bin/env python3
"""check:weekly_instructor_guide_extra_problems — the structured extra-practice reserve.

CANDIDATE checker of the Weekly Instructor Guide kernel (product-reconciliation mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003). Validates the guide's instructor-only
extra-problem reserve (contract:weekly_instructor_guide_extra_problems): a closed per-problem
grammar (stable identity, deterministic order, title, kind, instructional posture, meeting
applicability or flexible status, use case, student-facing prompt, expected reasoning or answer
cue, common wrong turn, optional follow-up, and the exact guide-authored origin literal), the
profile's per-meeting minimum coverage, uniqueness and contiguous ordering (the renderer-derived
chooser reads exactly these cards, so they are the single source of routing truth), mechanical
re-evaluation of declared arithmetic evidence, and the assessment-separation boundary: answer cues
are permitted precisely BECAUSE the prompts are guide-authored and ungraded, and any problem or cue
referencing or derived from an assessment, bank, key, rubric, secure scenario or variant, or
student work refuses. Structural completeness, arithmetic-consistency evidence, origin
declarations, and boundary compliance are what this check verifies — NEVER pedagogical viability.
Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _boundary_terms as bt  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402
import _weekly_teaching_guide_format as tfmt  # noqa: E402  (the second format's reserve grammar)

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_extra_problems"
SCHEMA = "weekly_instructor_guide_extra_problems"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

PROBLEM_REQUIRED = ("problem_id", "order_index", "title", "kind", "posture", "applicability",
                    "use_case", "prompt", "answer_cue", "wrong_turn", "origin")
PROBLEM_OPTIONAL = ("follow_up", "arithmetic_evidence")
PROBLEM_FIELDS = PROBLEM_REQUIRED + PROBLEM_OPTIONAL
KINDS = ("numerical", "verbal", "mixed")
APPLICABILITY_STATUSES = ("meeting", "flexible")
ORIGIN_LITERAL = "Authored for this guide. Not an assessment item, and not derived from one."
PROBLEM_ID_RX = re.compile(r"^[a-z][0-9]{1,2}$")
MAX_TEXT = 1400
MAX_SHORT = 160


def _text_problems(value, where, allowed_person_tokens=()):
    """Every reason one reserve string may not be carried: logistics/privacy, assessment
    separation, clean output, private paths — the shared screens, never a parallel copy."""
    problems = []
    text = str(value or "")
    problems += screens.logistics_problems([(where, text)],
                                           allowed_person_tokens=allowed_person_tokens)
    problems += screens.assessment_separation_problems([(where, text)])
    problems += screens.clean_output_problems([(where, text)])
    for leak in bt.path_leaks(text):
        problems.append("%s carries a private path shape (%s)" % (where, leak))
    low = " ".join(text.lower().split())
    for phrase in bt.HIGH_CONFIDENCE_LEAKS:
        if phrase in low:
            problems.append("%s carries %r — a preparation note never reads as key material"
                            % (where, phrase))
            break
    return problems


def validate_block(problems_block, profile, meeting_scope_ids, allowed_person_tokens=()):
    """Validate the extra_problems list against the PINNED CONTENT PROFILE's reserve grammar and
    the plan's schedule-derived meeting scopes. Returns a list of problems (strings)."""
    errs = []

    def err(msg):
        errs.append(msg)

    reserve = (profile or {}).get("extra_problem_reserve") or {}
    min_per_meeting = reserve.get("min_per_meeting")
    if not isinstance(min_per_meeting, int) or isinstance(min_per_meeting, bool) or min_per_meeting < 1:
        return ["the pinned profile declares no usable extra_problem_reserve.min_per_meeting — "
                "the reserve floor is the profile's, never assumed"]
    declared_fields = tuple(reserve.get("problem_fields") or ())
    if declared_fields != PROBLEM_FIELDS:
        err("the pinned profile's problem_fields %r do not equal the closed problem grammar %s"
            % (list(declared_fields), list(PROBLEM_FIELDS)))
    origin_literal = str(reserve.get("origin_literal") or "")
    if " ".join(origin_literal.split()) != ORIGIN_LITERAL:
        err("the pinned profile's origin_literal is not the exact guide-authored origin literal")

    if not isinstance(problems_block, list):
        return errs + ["extra_problems must be a list"]
    if not problems_block:
        return errs + ["extra_problems is empty — the reserve is plan-declared and the profile "
                       "floor is %d per scheduled meeting" % min_per_meeting]

    scope_ids = [str(s) for s in (meeting_scope_ids or [])]
    seen_ids = []
    per_meeting = {sid: 0 for sid in scope_ids}
    flexible = 0
    for i, p in enumerate(problems_block):
        tag = "extra_problems[%d]" % i
        if not isinstance(p, dict):
            err("%s is not a mapping" % tag)
            continue
        for k in p:
            if str(k) not in PROBLEM_FIELDS:
                err("%s carries unknown field %r; the problem grammar is closed" % (tag, k))
        for f in PROBLEM_REQUIRED:
            if f not in p:
                err("%s missing required field %s — a problem card is complete or it is not a "
                    "problem card" % (tag, f))
        pid = str(p.get("problem_id") or "")
        if pid:
            tag = "extra_problems[%s]" % pid
        if not PROBLEM_ID_RX.match(pid):
            err("%s problem_id %r is not a stable letter-digit identity (like m1 or x2)" % (tag, pid))
        elif pid in seen_ids:
            err("%s repeats problem_id %r — problem identity is stable and unique" % (tag, pid))
        seen_ids.append(pid)
        oi = p.get("order_index")
        if oi != i + 1:
            err("%s.order_index must be %d (found %r) — the reserve order is deterministic and "
                "contiguous from 1" % (tag, i + 1, oi))
        if not str(p.get("title") or "").strip():
            err("%s.title is unfilled" % tag)
        elif len(str(p.get("title"))) > MAX_SHORT:
            err("%s.title is longer than %d characters" % (tag, MAX_SHORT))
        if p.get("kind") not in KINDS:
            err("%s.kind %r is outside %s" % (tag, p.get("kind"), list(KINDS)))
        if not str(p.get("posture") or "").strip():
            err("%s.posture is unfilled — every problem states its difficulty or instructional "
                "posture" % tag)
        elif len(str(p.get("posture"))) > MAX_SHORT:
            err("%s.posture is longer than %d characters" % (tag, MAX_SHORT))

        app = p.get("applicability")
        if not isinstance(app, dict) or sorted(app) != ["scope_ids", "status"]:
            err("%s.applicability must be exactly {status, scope_ids}" % tag)
        else:
            status = app.get("status")
            sids = app.get("scope_ids")
            if status not in APPLICABILITY_STATUSES:
                err("%s.applicability.status %r is outside %s" % (tag, status,
                                                                  list(APPLICABILITY_STATUSES)))
            if not isinstance(sids, list) or any(not isinstance(s, str) for s in sids):
                err("%s.applicability.scope_ids must be a list of meeting scope ids" % tag)
                sids = []
            unknown = [s for s in sids if scope_ids and s not in scope_ids]
            if unknown:
                err("%s.applicability names scope %r, which the plan's schedule-derived meetings "
                    "do not declare" % (tag, unknown[0]))
            if status == "meeting":
                if len(sids) != 1:
                    err("%s is meeting-applicable but names %d scopes — a meeting problem belongs "
                        "to exactly one meeting" % (tag, len(sids)))
                elif sids[0] in per_meeting:
                    per_meeting[sids[0]] += 1
            elif status == "flexible":
                if len(set(sids)) != len(sids):
                    err("%s.applicability repeats a scope" % tag)
                flexible += 1

        for f in ("use_case", "prompt", "answer_cue", "wrong_turn"):
            v = str(p.get(f) or "")
            if f in p and not v.strip():
                err("%s.%s is unfilled" % (tag, f))
            if len(v) > MAX_TEXT:
                err("%s.%s is longer than %d characters" % (tag, f, MAX_TEXT))
        if "follow_up" in p:
            v = p.get("follow_up")
            if not isinstance(v, str) or not v.strip():
                err("%s.follow_up must be a non-empty string where present" % tag)
            elif len(v) > MAX_TEXT:
                err("%s.follow_up is longer than %d characters" % (tag, MAX_TEXT))

        origin = " ".join(str(p.get("origin") or "").split())
        if "origin" in p and origin != ORIGIN_LITERAL:
            err("%s.origin is not the exact origin literal — every reserve problem asserts it was "
                "authored for the guide and is not an assessment item" % tag)

        if "arithmetic_evidence" in p:
            errs.extend(screens.arithmetic_evidence_problems(p.get("arithmetic_evidence"), tag))

        for f in ("title", "posture", "use_case", "prompt", "answer_cue", "wrong_turn", "follow_up"):
            if f in p and isinstance(p.get(f), str):
                errs.extend(_text_problems(p.get(f), "%s.%s" % (tag, f),
                                           allowed_person_tokens=allowed_person_tokens))

    for sid in scope_ids:
        if per_meeting.get(sid, 0) < min_per_meeting:
            err("meeting %r carries %d meeting-applicable problem(s); the pinned profile's reserve "
                "floor is %d per scheduled meeting — coverage is verified, never assumed"
                % (sid, per_meeting.get(sid, 0), min_per_meeting))
    return errs


def validate_block_teaching(problems_block, profile, objective_scope_ids, allowed_person_tokens=(),
                            worked_examples=(), shared_texts=(), public_texts=None):
    """THE TEACHING FORMAT'S RESERVE (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 001),
    against the pinned teaching-format profile. Each problem carries a title, a setting, a task type
    and a level from the profile's closed vocabularies, the learning objective or objectives it
    practices (objective scope ids of this guide) or the literal "any", the problem as students see
    it with an optional small table, a full solution with every number shown, the common wrong turn,
    arithmetic evidence wherever there are numbers (every entry recomputed, every declared result
    stated by the text), and the exact origin literal. Every objective has at least the profile's
    per-objective floor of problems that name it, and the week at least the profile's weekly floor.
    Its words name no day of the week, meeting pattern, or clock time. Then the week's MECHANICAL
    VARIETY RULES, each a structural check and not a judgment of the problems: every setting differs
    from every other problem's and every worked example's; at least the declared number of task types
    with none over the declared share; and no problem shares the declared number of distinctive
    numbers with a worked example, the shared example, or (where the caller supplies it) the bound
    page. Since corrective 002 a problem may name a real data source ({citation, note}, one line each,
    no web address, the same text screens), and its prompt may use no listed pointer phrase (the
    board-problem screen, whose list corrective 003 widened and narrowed). Since corrective 003 a
    malformed table or data source is refused by name, never raised. `validate_block` above — the first
    format's reserve — is unchanged and never reaches here."""
    errs = []

    def err(msg):
        errs.append(msg)

    reserve = (profile or {}).get("extra_problem_reserve") or {}
    cfg = tfmt.variety_config(profile)
    per_objective, total_floor = cfg["min_per_objective"], cfg["min_total"]
    if not isinstance(per_objective, int) or isinstance(per_objective, bool) or per_objective < 1 or \
            not isinstance(total_floor, int) or isinstance(total_floor, bool) or total_floor < 1:
        return ["the pinned profile declares no usable extra_problem_reserve.min_per_objective and "
                "min_total — the reserve floors are the profile's, never assumed"]
    fields = tfmt.problem_fields_for(profile)
    if tuple(reserve.get("problem_fields") or ()) != fields:
        err("the pinned profile's problem_fields do not equal the teaching format's closed problem "
            "grammar %s" % list(fields))
    if " ".join(str(reserve.get("origin_literal") or "").split()) != ORIGIN_LITERAL:
        err("the pinned profile's origin_literal is not the exact guide-authored origin literal")
    if not isinstance(problems_block, list):
        return errs + ["extra_problems must be a list"]
    if not problems_block:
        return errs + ["extra_problems is empty — the profile floors are %d per learning objective "
                       "and %d in all" % (per_objective, total_floor)]

    scope_ids = [str(s) for s in (objective_scope_ids or [])]
    seen_ids, per_scope = [], {sid: 0 for sid in scope_ids}
    for i, p in enumerate(problems_block):
        tag = "extra_problems[%d]" % i
        if not isinstance(p, dict):
            err("%s is not a mapping" % tag)
            continue
        for k in p:
            if str(k) not in fields:
                err("%s carries unknown field %r; the teaching format's problem grammar is closed"
                    % (tag, k))
        for f in tfmt.PROBLEM_REQUIRED:
            if f not in p:
                err("%s missing required field %s — an extra problem is complete or it is not one"
                    % (tag, f))
        pid = str(p.get("problem_id") or "")
        if pid:
            tag = "extra_problems[%s]" % pid
        if not PROBLEM_ID_RX.match(pid):
            err("%s problem_id %r is not a stable letter-digit identity (like x1)" % (tag, pid))
        elif pid in seen_ids:
            err("%s repeats problem_id %r" % (tag, pid))
        seen_ids.append(pid)
        if p.get("order_index") != i + 1:
            err("%s.order_index must be %d — the reserve order is deterministic and contiguous from 1"
                % (tag, i + 1))
        for f in ("title", "setting"):
            v = p.get(f)
            if not isinstance(v, str) or not v.strip():
                err("%s.%s is unfilled" % (tag, f))
            elif len(v) > tfmt.MAX_SHORT or "|" in v or "\n" in v.strip():
                err("%s.%s must be one short line with no '|' (at most %d characters)"
                    % (tag, f, tfmt.MAX_SHORT))
        if p.get("task_type") not in cfg["task_types"]:
            err("%s.task_type %r is outside %s" % (tag, p.get("task_type"), list(cfg["task_types"])))
        if p.get("level") not in cfg["levels"]:
            err("%s.level %r is outside %s" % (tag, p.get("level"), list(cfg["levels"])))
        objectives = p.get("objectives")
        if objectives == tfmt.ANY_OBJECTIVE:
            pass
        elif not isinstance(objectives, list) or not objectives or \
                any(not isinstance(s, str) for s in objectives) or \
                len(set(objectives)) != len(objectives):
            if "objectives" in p:
                err("%s.objectives must name the learning objectives it practices — a non-empty list "
                    "of distinct objective scope ids of this guide — or be the literal %r"
                    % (tag, tfmt.ANY_OBJECTIVE))
        else:
            unknown = [s for s in objectives if s not in scope_ids]
            if unknown:
                err("%s.objectives names %s, which this guide's learning objectives do not declare"
                    % (tag, unknown))
            if [s for s in objectives if s in scope_ids] != \
                    sorted([s for s in objectives if s in scope_ids], key=scope_ids.index):
                err("%s.objectives must list its objectives in the objectives' own order" % tag)
            for s in objectives:
                if s in per_scope:
                    per_scope[s] += 1
        for f in ("prompt", "walkthrough", "wrong_turn"):
            v = p.get(f)
            if f in p and (not isinstance(v, str) or not v.strip()):
                err("%s.%s is unfilled" % (tag, f))
            elif isinstance(v, str) and len(v) > tfmt.MAX_PROBLEM_TEXT:
                err("%s.%s is longer than %d characters" % (tag, f, tfmt.MAX_PROBLEM_TEXT))
        if "follow_up" in p:
            v = p.get("follow_up")
            if not isinstance(v, str) or not v.strip():
                err("%s.follow_up must be a non-empty string where present" % tag)
        if "table" in p:
            errs.extend(tfmt.table_problems(p.get("table"), tag))
            for k, cell in enumerate(tfmt.table_texts(p.get("table"))):
                if "|" in cell or "\n" in cell.strip():
                    err("%s.table cell %d carries a line break or a '|'" % (tag, k))
        # (0.2.0) lettered parts, where the profile admits them (the closed grammar above refuses the
        # field everywhere else)
        if tfmt.PROBLEM_PARTS_FIELD in p and tfmt.PROBLEM_PARTS_FIELD in fields:
            errs.extend(tfmt.problem_parts_problems(p, tag, profile))
        part_labeled = [("%s.parts[%d].%s" % (tag, i, f), str(x.get(f) or ""))
                        for i, x in enumerate(tfmt.parts_of(p)) for f in ("prompt", "walkthrough")]
        origin = " ".join(str(p.get("origin") or "").split())
        if "origin" in p and origin != ORIGIN_LITERAL:
            err("%s.origin is not the exact origin literal" % tag)
        # corrective 002: a real-data problem names its source, printed under it as "Data: ..."
        if "data_source" in p:
            ds = p.get("data_source")
            # (corrective 003: compared as a set of text keys, so a key of another type is refused by
            # name instead of raising while the keys are sorted)
            if not isinstance(ds, dict) or len(ds) != len(tfmt.DATA_SOURCE_KEYS) or \
                    any(not isinstance(k, str) or k not in tfmt.DATA_SOURCE_KEYS for k in ds):
                err("%s.data_source must be exactly {citation, note} — the source a reviewer checks the "
                    "figures against, and a short note on what the figures are" % tag)
            else:
                for k in tfmt.DATA_SOURCE_KEYS:
                    v = ds.get(k)
                    if not isinstance(v, str) or not v.strip():
                        err("%s.data_source.%s is unfilled" % (tag, k))
                    elif len(v) > tfmt.MAX_DATA_SOURCE_TEXT or "\n" in v.strip():
                        err("%s.data_source.%s must be one line of at most %d characters"
                            % (tag, k, tfmt.MAX_DATA_SOURCE_TEXT))
                    elif re.search(r"https?://|\bwww\.", v, re.I):
                        err("%s.data_source.%s carries a web address — the printed guide names a source "
                            "by its citation, and a reviewer finds it from there" % (tag, k))
                    else:
                        errs.extend(_text_problems(v, "%s.data_source.%s" % (tag, k),
                                                   allowed_person_tokens=allowed_person_tokens))
        # corrective 002: the problem carries the data it needs
        errs.extend(tfmt.pointer_problems([("%s.prompt" % tag, str(p.get("prompt") or ""))] +
                                          [(w, t) for w, t in part_labeled if w.endswith(".prompt")]))
        numbered = [str(p.get("prompt") or ""), str(p.get("walkthrough") or "")] + \
            tfmt.table_texts(p.get("table")) + [t for _w, t in part_labeled]
        evidence = p.get("arithmetic_evidence")
        if tfmt.carries_numbers(numbered) and (not isinstance(evidence, list) or not evidence):
            err("%s carries numbers and no arithmetic evidence — arithmetic evidence is required "
                "wherever there are numbers" % tag)
        if "arithmetic_evidence" in p:
            errs.extend(screens.arithmetic_evidence_problems(evidence, tag))
            errs.extend(tfmt.stated_result_problems(evidence, numbered, tag))
        for f in ("title", "setting", "prompt", "walkthrough", "wrong_turn", "follow_up"):
            if f in p and isinstance(p.get(f), str):
                errs.extend(_text_problems(p.get(f), "%s.%s" % (tag, f),
                                           allowed_person_tokens=allowed_person_tokens))
        for cell in tfmt.table_texts(p.get("table")):
            errs.extend(_text_problems(cell, "%s.table" % tag,
                                       allowed_person_tokens=allowed_person_tokens))
        for where, text in part_labeled:
            errs.extend(_text_problems(text, where, allowed_person_tokens=allowed_person_tokens))
        # a problem's own data may be measured in minutes or hours; it never names a day, a meeting
        # pattern, or a clock time
        errs.extend(tfmt.neutrality_problems(
            (), [("%s.%s" % (tag, f), str(p.get(f) or ""))
                 for f in ("title", "setting", "prompt", "walkthrough", "wrong_turn", "follow_up")
                 if f in p] +
            [("%s.table" % tag, cell) for cell in tfmt.table_texts(p.get("table"))] +
            [("%s.data_source" % tag, t) for t in tfmt.data_source_texts(p)] + part_labeled))

    for sid in scope_ids:
        if per_scope.get(sid, 0) < per_objective:
            err("PROBLEM FLOOR: learning objective %r has %d extra problem(s) that practice it; the "
                "pinned profile's floor is %d per objective (a problem marked %r counts toward the "
                "week, not toward one objective)" % (sid, per_scope.get(sid, 0), per_objective,
                                                      tfmt.ANY_OBJECTIVE))
    n = len([p for p in problems_block if isinstance(p, dict)])
    if n < total_floor:
        err("PROBLEM FLOOR: the week carries %d extra problem(s); the pinned profile's floor is %d in "
            "all" % (n, total_floor))

    # --- the MECHANICAL VARIETY RULES: structural checks, not a judgment of the problems ---------
    problems = [p for p in problems_block if isinstance(p, dict)]
    examples = [e for e in (worked_examples or []) if isinstance(e, dict)]
    errs.extend(tfmt.setting_problems(problems, examples))
    errs.extend(tfmt.task_type_problems(problems, cfg["min_task_types"], cfg["max_task_type_share"]))
    sources = [("worked example %s" % e.get("example_id"), tfmt.example_texts(e)) for e in examples]
    if shared_texts:
        sources.append(("the shared example", list(shared_texts)))
    for path, text in sorted((public_texts or {}).items()):
        sources.append(("the bound course page %s" % path, [text]))
    errs.extend(tfmt.number_reuse_problems(problems, sources, cfg["threshold"], cfg["ignores"]))
    return errs


def chooser_rows(problems_block, meeting_labels_by_scope):
    """The DERIVED chooser: one row per problem, from the cards alone, in card order. The composer
    prints exactly these rows, so the routing summary can never drift from the cards."""
    rows = []
    for p in problems_block or []:
        if not isinstance(p, dict):
            continue
        app = p.get("applicability") or {}
        sids = app.get("scope_ids") or []
        if app.get("status") == "flexible" and not sids:
            fits = "any"
        else:
            fits = " / ".join(str(meeting_labels_by_scope.get(s, s)) for s in sids)
        rows.append({
            "display_id": str(p.get("problem_id") or "").upper(),
            "title": str(p.get("title") or ""),
            "fits": fits,
            "kind": str(p.get("kind") or ""),
            "use_case": str(p.get("use_case") or ""),
        })
    return rows


def validate_path(path):
    """Validate one standalone reserve fixture: {schema_type, meeting_scopes, problems} judged
    against the canonical content profile."""
    import check_weekly_instructor_guide_profile as profile_check
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable reserve fixture: %s" % e]
    if not isinstance(d, dict):
        return ["reserve fixture is not a mapping"]
    errs = []
    if d.get("schema_type") != SCHEMA:
        errs.append("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    profile = profile_check.load_canonical()
    errs += validate_block(d.get("problems"), profile, d.get("meeting_scopes") or [])
    return errs


def self_test():
    import copy
    import check_weekly_instructor_guide_profile as profile_check
    errs = []
    profile = profile_check.load_canonical()

    clean_path = os.path.join(FIXTURES, "problems", "problems.week05.clean.yml")
    try:
        with open(clean_path, encoding="utf-8") as fh:
            clean_fixture = yaml.safe_load(fh)
    except OSError as e:
        return ["self-test cannot read the clean reserve fixture: %s" % e]
    scopes = clean_fixture.get("meeting_scopes") or []
    clean = clean_fixture.get("problems") or []
    found = validate_block(clean, profile, scopes)
    if found:
        errs.append("clean reserve fixture rejected: %s" % found[:4])
    rows = chooser_rows(clean, {s: s.capitalize() for s in scopes})
    if len(rows) != len(clean):
        errs.append("the derived chooser does not carry one row per problem card")

    bad = sorted(glob.glob(os.path.join(FIXTURES, "problems", "problems.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad reserve fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad reserve fixture %s was NOT rejected" % b)
            continue
        with open(p, encoding="utf-8") as fh:
            dd = yaml.safe_load(fh) or {}
        want = str(dd.get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s refused for the wrong reason: wanted %r, got %r"
                        % (b, want, found[:3]))

    def _prob(m, pid):
        return next(p for p in m if p.get("problem_id") == pid)

    mutations = {
        "duplicate identity": lambda m: m[1].update({"problem_id": m[0]["problem_id"]}),
        "order gap": lambda m: m[-1].update({"order_index": 99}),
        "missing prompt": lambda m: m[0].pop("prompt"),
        "missing wrong turn": lambda m: m[0].pop("wrong_turn"),
        "missing answer cue": lambda m: m[0].pop("answer_cue"),
        "missing posture": lambda m: m[0].pop("posture"),
        "unknown field": lambda m: m[0].update({"points": 5}),
        "origin drifted": lambda m: m[0].update(
            {"origin": "Adapted from last term's quiz bank."}),
        "assessment-derived cue": lambda m: m[0].update(
            {"answer_cue": "Reuse the cue from the quiz bank item."}),
        "key reference": lambda m: m[0].update(
            {"use_case": "when the answer key feels thin"}),
        "secure-material reference": lambda m: m[0].update(
            {"prompt": "Rework the secure variant from the exam."}),
        "student-work reference": lambda m: m[0].update(
            {"prompt": "Grade three student submissions together."}),
        "scoring fact": lambda m: m[0].update({"follow_up": "This one is worth 5 in class."}),
        "unknown meeting scope": lambda m: _prob(m, "m1")["applicability"].update(
            {"scope_ids": ["saturday-lab"]}),
        "meeting problem with two scopes": lambda m: _prob(m, "m1")["applicability"].update(
            {"scope_ids": ["monday", "wednesday"]}),
        "coverage below floor": lambda m: m.remove(_prob(m, "m2")),
        "arithmetic that does not check": lambda m: m[0].update(
            {"arithmetic_evidence": [{"expression": "2+2", "equals": 5}]}),
        "arithmetic outside the grammar": lambda m: m[0].update(
            {"arithmetic_evidence": [{"expression": "__import__('os')", "equals": 1}]}),
        "clock time logistics": lambda m: m[0].update(
            {"use_case": "run it at 9:30 sharp"}),
        "internal language": lambda m: m[0].update(
            {"prompt": "The validator will accept any tidy answer."}),
        "internal agent phrase": lambda m: m[0].update(
            {"prompt": "The AI agent drafted this one for the board."}),
        "raw date in prompt": lambda m: m[0].update(
            {"prompt": "Count the crossings recorded on 2099-09-21 and 2099-09-22."}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_block(m, profile, scopes):
            errs.append("mutation not caught: %s" % name)

    # the same words in their ordinary sense are subject matter, not internal language
    taught = copy.deepcopy(clean)
    taught[0]["prompt"] = "Which is the oxidizing agent, and how much heat is generated by friction?"
    found = validate_block(taught, profile, scopes)
    if found:
        errs.append("subject-matter wording was refused: %s" % found[:3])

    lowered = copy.deepcopy(profile)
    lowered["extra_problem_reserve"] = dict(lowered["extra_problem_reserve"], min_per_meeting=3)
    if not validate_block(copy.deepcopy(clean), lowered, scopes):
        errs.append("profile floor is not material: raising min_per_meeting must change the verdict")
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a standalone extra-problems reserve YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_extra_problems self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
