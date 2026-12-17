#!/usr/bin/env python3
"""check:instructor_guide_output — REGISTER ATTRIBUTION ENFORCED AGAINST A PRODUCED GUIDE.

THIS CHECK DISCHARGES THE OBLIGATION THE MODELING TRANCHE DEFERRED. docs/instructor-guide-model.md §12 lists,
for the implementation tranche: "enforce attribution against a produced guide, not only against the profile
record: that every atomic claim carries exactly one register, that a `mixed` role actually marks its child
claims, and that no `guide_suggestion` claim renders in a way that reads as `derived`, `selected`, or
`common`." check:instructor_guide_profile can enforce only the DECLARATION — it never sees a produced guide.
This checker sees one, and it sees BOTH halves: the assembled record AND the rendered document.

WHY BOTH HALVES. The record is where attribution is decidable; the rendered document is what a colleague
actually reads. A guide could satisfy the record and still render a `mixed` role as one undifferentiated
paragraph, or print a drafted claim wearing a course fact's mark — and that rendering would have defeated the
entire model while every structural assertion stayed green. So the rendered text is checked too, against the
marks the record says each claim carries.

The central failure mode this exists to prevent is stated once: something with NO AUTHORITY BEHIND IT read as
a REQUIREMENT. Attribution is therefore TOTAL (every atomic claim has a register) and EXCLUSIVE (no atomic
claim has two), and `mixed` is a CONTAINER a role declares, never a register a claim may wear.

It REUSES the deny lexicon from the shared boundary core. Evidence, not certification: it certifies no
pedagogy, no correctness, no pacing, and no release readiness, and it raises NOTHING for a line count or a
rendered page count. Exit 0 = clean. Writes nothing.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import PRIVATE_FIELDS, path_leaks  # noqa: E402  the ONE deny lexicon

SCHEMA_TYPE = "instructor_meeting_guide"
FIXDIR = os.path.join(ROOT, "examples", "instructor_guide_output_fixtures")

REGISTERS = ("derived", "selected", "guide_suggestion", "common", "section_variable")
CONTAINER = "mixed"
STATUSES = ("satisfied", "unsatisfied_unselected", "not_applicable", "omitted_advisory")
GRANULARITIES = ("one_meeting", "one_week")
# HOW a checked record is rendered. A presentation mode is NOT an exemption from a check: the RECORD half
# below runs identically in both, and the mode selects which RENDERED assertion is the honest one. At
# `compact_label` every claim must print WITH its mark and the legend prints exactly once; at `none` no mark,
# no display label and no legend may print, every `body` claim must appear, no `record_only` claim may, and
# every drafted mathematical claim must carry its POINT-OF-USE cue where it is read.
BODY_MARK_MODES = ("compact_label", "none")
CLAIM_PRESENTATIONS = ("body", "record_only")
# The ONE field designed to carry a private-workspace path on a private-surface document (OPERATING_RULES §7).
PATH_BEARING_KEYS = ("manifest_path", "source_ref", "page_ref", "control_selection_ref", "profile_ref")


def _claims(role):
    return role.get("claims") or []


def _body_claims(role):
    """The claims a role PRINTS. `record_only` claims are checked here exactly like body claims and are
    simply not rendered — relocated, never deleted."""
    return [c for c in _claims(role) if c.get("presentation") != "record_only"]


def _scope_rank(d):
    """The scope axis a scoped record is ordered along: `guide` first, then each meeting scope in the order
    the record's own meeting_scopes lists. An unknown scope sorts last and is reported separately."""
    ranks = {"guide": 0}
    for i, s in enumerate(d.get("meeting_scopes") or []):
        if isinstance(s, dict) and s.get("scope_id"):
            ranks[s["scope_id"]] = i + 1
    return ranks


def _presentation(d):
    p = d.get("presentation") or {}
    return {"register_legend": p.get("register_legend") or "shown",
            "body_marks": p.get("body_marks") or "compact_label",
            "audience": p.get("audience"),
            "drafted_point_of_use_cue": p.get("drafted_point_of_use_cue")}


def validate(path, markdown_path=None):
    """Validate one produced guide record, and its rendered Markdown when supplied.

    Returns a list of error strings (empty = clean).
    """
    errs = []
    base = os.path.basename(path)

    def err(msg):
        errs.append("%s: %s" % (base, msg))

    try:
        with open(path, encoding="utf-8") as f:
            d = yaml.safe_load(f)
    except OSError as e:
        return ["%s: unreadable (%s)" % (base, e)]
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (base, str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: not a mapping" % base]

    if d.get("schema_type") != SCHEMA_TYPE:
        err("schema_type must be %r (got %r)" % (SCHEMA_TYPE, d.get("schema_type")))
    for key in ("guide_id", "profile_ref", "profile_version", "control_selection_ref", "meeting",
                "register_legend", "roles", "provenance_and_limits"):
        if not d.get(key):
            err("missing required field %r" % key)

    # ---- granularity + presentation mode ------------------------------------------------------
    gran = d.get("granularity")
    if gran is not None and gran not in GRANULARITIES:
        err("granularity %r is outside %s" % (gran, list(GRANULARITIES)))
    pres = _presentation(d)
    if pres["body_marks"] not in BODY_MARK_MODES:
        err("presentation.body_marks %r is outside %s" % (pres["body_marks"], list(BODY_MARK_MODES)))
    if pres["register_legend"] == "hidden" and pres["body_marks"] != "none":
        err("presentation hides the legend but still prints body marks (%r) — a mark whose legend is not "
            "printed is exactly the unexplained noise the legend exists to prevent" % pres["body_marks"])
    if pres["body_marks"] == "none" and not str(pres.get("drafted_point_of_use_cue") or "").strip():
        err("presentation.body_marks is `none` but no drafted_point_of_use_cue is declared — with no register "
            "mark on the page, the cue is the ONLY thing that tells a reader an example was machine-drafted, "
            "and the compensating obligation was always that the warning reaches the point of use")
    if gran == "one_week":
        scopes = d.get("meeting_scopes")
        if not isinstance(scopes, list) or not scopes:
            err("a one_week record carries no meeting_scopes — a packet that does not say which meetings it "
                "covers cannot report a missing one")
        if (d.get("meeting") or {}).get("weekday"):
            err("a one_week record carries a `weekday` — a week packet's identity is the week, and a weekday "
                "on it is a one-meeting record's field arriving where nothing reads it")
    if pres["audience"] == "course_version_instructor" and (d.get("meeting") or {}).get("section"):
        err("the record carries a `section` while its audience is course_version_instructor — a section-"
            "neutral packet belongs to no section")

    # ---- the legend: all five registers, by DISPLAY label -------------------------------------
    legend = d.get("register_legend") or []
    ids = [r.get("register_id") for r in legend if isinstance(r, dict)]
    if CONTAINER in ids:
        err("the register legend lists %r — `mixed` is a CONTAINER, not a register, and printing it as one "
            "invites a reader to treat an unattributed blur as a sixth kind of claim" % CONTAINER)
    for r in REGISTERS:
        if r not in ids:
            err("the register legend omits %r — a mark that is not explained is noise to a colleague who did "
                "not write the guide" % r)
    for r in legend:
        if not isinstance(r, dict):
            continue
        if not r.get("display_label") or not r.get("compact_label"):
            err("legend entry %r lacks a display_label/compact_label" % r.get("register_id"))
        if r.get("register_id") == "common" and "commitment" not in str(r.get("display_label", "")).lower():
            err("the `common` register must display as a COURSE COMMITMENT — the bare word \"common\" reads as "
                "a shared teaching default when it actually means the sealed syllabus committed to this and "
                "neither instructor may quietly re-decide it")
        if r.get("register_id") == "guide_suggestion":
            low = "%s %s" % (str(r.get("display_label", "")).lower(), str(r.get("compact_label", "")).lower())
            if "draft" not in low and "unreviewed" not in low:
                err("the `guide_suggestion` register must display as DRAFT/UNREVIEWED at the point of use, not "
                    "only in a legend")
    compact = {r.get("register_id"): r.get("compact_label") for r in legend if isinstance(r, dict)}

    # ---- roles + ATTRIBUTION ------------------------------------------------------------------
    roles = d.get("roles") or []
    if not roles:
        err("the guide carries no roles")
    ranks = _scope_rank(d)
    seen_ids, orders, has_proposed, has_math_proposed = set(), [], False, False
    for role in roles:
        rid = role.get("role_id")
        scope = role.get("scope", "guide")
        where = "role %r" % rid if scope == "guide" else "role %r (%s)" % (rid, scope)
        if not rid:
            err("a role carries no role_id")
            continue
        # ROLE IDENTITY IS THE PAIR (scope, role_id). A week packet instantiates each per-meeting role once
        # per meeting, so role_id alone is no longer unique — but the same role twice in ONE scope is still a
        # duplicate, and that is what this catches.
        if (scope, rid) in seen_ids:
            err("duplicate role %r in scope %r" % (rid, scope))
        seen_ids.add((scope, rid))
        if scope not in ranks:
            err("%s names scope %r, which the record's own meeting_scopes does not declare — a page for a "
                "meeting the packet does not claim to cover is a meeting nobody scheduled" % (where, scope))
        # SCOPE KIND vs SCOPE INSTANCE (contract:instructor_meeting_guide). `scope` above is the INSTANCE this
        # role was emitted for; `scope_kind` is the KIND the profile declared. They are separate axes, and the
        # produced record is checked here so the invariant does not depend on the assembler that wrote it.
        kind = role.get("scope_kind")
        if kind not in ("guide", "meeting"):
            err("%s carries scope_kind %r (permitted: 'guide' | 'meeting') — without it the scope axis is "
                "ambiguous and a per-meeting role cannot be told from a guide-wide one" % (where, kind))
        elif kind == "guide" and scope != "guide":
            err("%s is a guide-kind role but names meeting scope instance %r" % (where, scope))
        elif kind == "meeting" and scope == "guide":
            err("%s is a meeting-kind role but was emitted at guide scope — a per-meeting role must name the "
                "meeting it belongs to" % where)
        orders.append((ranks.get(scope, 99), role.get("order_index", 0), rid))
        if role.get("status") not in STATUSES:
            err("%s has an invalid status %r (permitted: %s)" % (where, role.get("status"), list(STATUSES)))
        if role.get("status") != "satisfied" and not str(role.get("status_reason") or "").strip():
            err("%s is %r but carries no status_reason — an unexplained absence is indistinguishable from an "
                "omission, and the reader cannot tell whether the slot was theirs to fill"
                % (where, role.get("status")))

        reg = role.get("register")
        if reg == CONTAINER:
            contributing = role.get("contributing_registers") or []
            if len(contributing) < 2:
                err("%s declares `mixed` but names fewer than two contributing registers — `mixed` is a "
                    "container declaration and an unnamed blur is exactly what it must never become" % where)
            for c in contributing:
                if c not in REGISTERS:
                    err("%s names an unknown contributing register %r" % (where, c))
            if role.get("child_claim_attribution") != "required":
                err("%s declares `mixed` without child_claim_attribution: required — a mixed role that renders "
                    "as one undifferentiated paragraph has defeated the whole model" % where)
        elif reg is not None and reg not in REGISTERS:
            err("%s carries an unknown register %r" % (where, reg))

        # --- section-variable slots: NAMED and EMPTY -------------------------------------------
        if role.get("slots") is not None:
            if reg != "section_variable":
                err("%s carries slots but is not the section_variable register" % where)
            if not role["slots"]:
                err("%s carries an EMPTY slot list — omitting the slots silently is the worse of the two "
                    "failures, because a recipient who never sees a slot never learns the field was theirs "
                    "to fill" % where)
            for s in role["slots"]:
                if not s.get("slot_id"):
                    err("%s has a slot with no slot_id" % where)
                if str(s.get("value") or "").strip():
                    err("%s slot %r is FILLED (%r) — a section-variable value carried from the producing "
                        "instructor's section is specific, plausible, and wrong for the recipient, which is "
                        "the worst combination a reference document can have"
                        % (where, s.get("slot_id"), s.get("value")))

        # --- ATOMIC CLAIMS: total and exclusive ------------------------------------------------
        for claim in _claims(role):
            cid = claim.get("claim_id") or "<unnamed>"
            cw = "%s claim %r" % (where, cid)
            creg = claim.get("register")
            if not creg:
                err("%s carries NO register — attribution is TOTAL; an unattributed claim is something with no "
                    "authority behind it that a colleague may read as a requirement" % cw)
                continue
            if isinstance(creg, (list, tuple, set)):
                err("%s carries MORE THAN ONE register (%r) — attribution is EXCLUSIVE" % (cw, list(creg)))
                continue
            if creg == CONTAINER:
                err("%s carries the register %r — `mixed` is a role-level CONTAINER and never a register an "
                    "atomic claim may wear" % (cw, CONTAINER))
                continue
            if creg not in REGISTERS:
                err("%s carries an unknown register %r" % (cw, creg))
                continue
            if reg == CONTAINER and creg not in (role.get("contributing_registers") or []):
                err("%s is %r, which the mixed role does not name as a contributing register" % (cw, creg))
            if reg not in (CONTAINER, None) and creg != reg:
                err("%s is %r but its role declares the single register %r — a role that is not `mixed` may "
                    "not carry a claim of another register" % (cw, creg, reg))
            if not str(claim.get("text") or "").strip():
                err("%s carries no text" % cw)
            if creg in ("derived", "common") and not str(claim.get("source_ref") or "").strip():
                err("%s is %r but names no source_ref — a derived element names the artifact it was read from, "
                    "and a common expectation is carried BY REFERENCE from the sealed syllabus" % (cw, creg))
            if creg == "selected" and not str(claim.get("control_ref") or "").strip():
                err("%s is `selected` but names no control_ref — a selected claim exists only where a recorded "
                    "human selection covers a named control" % cw)
            cpres = claim.get("presentation")
            if cpres is not None and cpres not in CLAIM_PRESENTATIONS:
                err("%s carries presentation %r, outside %s" % (cw, cpres, list(CLAIM_PRESENTATIONS)))
            if creg == "guide_suggestion":
                has_proposed = True
                if claim.get("unverified"):
                    has_math_proposed = True
                    # THE POINT-OF-USE OBLIGATION, RESTATED FOR A PAGE WITH NO MARKS. With register marks
                    # printed, `unverified` renders beside the mark. With none printed, an ordinary-language
                    # cue is the only thing a reader meets, and a drafted mathematical claim without one is
                    # indistinguishable from a course fact.
                    if (pres["body_marks"] == "none" and cpres != "record_only"
                            and not str(claim.get("point_of_use_cue") or "").strip()):
                        err("%s is drafted, asserts something mathematical, and renders on a page that prints "
                            "no register marks — but carries no point_of_use_cue, so nothing on the page tells "
                            "a reader it was machine-drafted" % cw)
                if role.get("applicability") == "required" and reg != CONTAINER:
                    err("%s is drafted but sits in a REQUIRED role whose own register is not `mixed` — a role "
                        "whose register is `guide_suggestion` may never be required, and drafted filler never "
                        "counts as coverage" % cw)

        # --- an unselected control leaves the role UNSATISFIED, never filled -------------------
        if role.get("status") == "unsatisfied_unselected" and _claims(role):
            err("%s is reported UNSATISFIED because its control is unselected, yet it carries claims — the "
                "slot is shown empty with its open question; filling it would be the harness inventing a "
                "teaching decision" % where)

    if orders != sorted(orders):
        err("roles are not in (scope order, profile order_index) order — a guide's order is the profile's "
            "order within the record's own scope axis, and a reordered guide is a differently shaped document")

    # ---- drafted content obliges three compensating statements --------------------------------
    prov = " ".join(str(x) for x in (d.get("provenance_and_limits") or [])).lower()
    if has_proposed:
        if "unreviewed" not in prov or "draft" not in prov:
            err("the guide carries machine-drafted content but its provenance_and_limits does not state that "
                "it CONTAINS MACHINE-DRAFTED, UNREVIEWED CONTENT — the handover decision must be made knowing "
                "that")
        if "no review event" not in prov:
            err("the guide carries machine-drafted content but does not state that NO REVIEW EVENT WILL OCCUR "
                "INSIDE THE HARNESS — if nobody checks a drafted sketch, nobody has checked it")
    if has_math_proposed:
        drafted = [c for r in roles for c in _claims(r)
                   if c.get("register") == "guide_suggestion" and c.get("unverified")]
        for c in drafted:
            if not c.get("unverified"):
                err("a drafted mathematical claim carries no per-claim `unverified` mark")
    for r in roles:
        for c in _claims(r):
            if c.get("register") != "guide_suggestion" and c.get("stands_beside_question"):
                err("claim %r stands beside an open question but is not drafted — only a `guide_suggestion` "
                    "claim may sit beside a question it does not answer" % c.get("claim_id"))

    # ---- open questions stay OPEN -------------------------------------------------------------
    for q in (d.get("open_questions") or []):
        if q.get("status") not in (None, "open"):
            err("open question %r is not open (%r) — a drafted claim beside a question never closes, answers, "
                "or suppresses it" % (q.get("question_id"), q.get("status")))

    # ---- the boundary, from the SHARED core ---------------------------------------------------
    # THE ONE NARROW EXEMPTION, DERIVED RATHER THAN ASSERTED. Naming a graded artifact BY PATH on a
    # PRIVATE-surface document is the sanctioned bind-do-not-absorb form (OPERATING_RULES §7), so a claim's
    # text may carry a manifest path — but ONLY a path the guide's own projection declares it read. The
    # whitelist therefore comes from `assessment_manifest_refs`, not from a per-claim flag the assembler could
    # set anywhere: a flag would exempt whatever it was attached to, whereas this exempts exactly the paths
    # the projection is on record as having opened. Every other private path in the document is a leak.
    declared_refs = {str(p) for p in (d.get("assessment_manifest_refs") or [])}

    def _exempt(text):
        return any(ref and ref in text for ref in declared_refs)

    def walk(node, path_):
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k).lower() in PRIVATE_FIELDS:
                    err("carries a PRIVATE field name at %s%s" % (path_, k))
                walk(v, path_ + str(k) + ".")
        elif isinstance(node, list):
            for v in node:
                walk(v, path_)
        elif isinstance(node, str):
            leaf = path_.rstrip(".").rsplit(".", 1)[-1]
            if leaf in PATH_BEARING_KEYS or _exempt(node):
                return
            if path_leaks(node):
                err("carries a private path at %s -> %r; only a by-path reference field, or a manifest path "
                    "the projection declares in assessment_manifest_refs, may carry one"
                    % (path_.rstrip("."), node[:60]))
    walk(d, "")

    # ---- the RENDERED document ----------------------------------------------------------------
    if markdown_path and os.path.exists(markdown_path):
        if pres["body_marks"] == "none":
            errs += _validate_render_unmarked(base, d, markdown_path)
        else:
            errs += _validate_render(base, d, markdown_path, compact)
    return errs


def _read_render(base, markdown_path):
    try:
        with open(markdown_path, encoding="utf-8") as f:
            return f.read(), None
    except OSError as e:
        return None, "%s (rendered): unreadable (%s)" % (base, e)


def _validate_render_unmarked(base, d, markdown_path):
    """The rendered half at `body_marks: none` — the COMPLEMENTARY assertion, not a weaker one.

    With marks printed, the honest question is "does every claim wear its mark?". With none printed it is
    four different questions, and all four are enforced: no register mark, display label, or legend reaches
    the page; every `body` claim does; no `record_only` claim does; and every drafted mathematical claim
    carries its point-of-use cue WHERE IT IS READ rather than somewhere in the document.
    """
    out = []

    def err(msg):
        out.append("%s (rendered): %s" % (base, msg))

    text, bad = _read_render(base, markdown_path)
    if bad:
        return [bad]
    lines = text.splitlines()
    low = text.lower()

    for reg in (d.get("register_legend") or []):
        label = str(reg.get("display_label") or "")
        mark = str(reg.get("compact_label") or "")
        if label and label.lower() in low:
            err("the rendered packet prints the register display label %r — attribution is retained in the "
                "record at this presentation and is deliberately not printed" % label)
        if mark and ("[%s]" % mark) in text:
            err("the rendered packet prints the register mark %r — this presentation prints no marks" % mark)

    seen_body, seen_record_only = 0, []
    for role in (d.get("roles") or []):
        for claim in _claims(role):
            txt = " ".join(str(claim.get("text") or "").split())
            if not txt:
                continue
            probe = txt[:48]
            hosts = [i for i, ln in enumerate(lines) if probe and probe in ln]
            if claim.get("presentation") == "record_only":
                if hosts:
                    seen_record_only.append(claim.get("claim_id"))
                continue
            if not hosts:
                err("claim %r is marked for the body but does not appear in the rendered packet — a claim "
                    "kept out of the record's record_only set and out of the document is a claim that was "
                    "silently dropped" % claim.get("claim_id"))
                continue
            seen_body += 1
            if claim.get("register") == "guide_suggestion" and claim.get("unverified"):
                cue = " ".join(str(claim.get("point_of_use_cue") or "").split())
                window = "\n".join(lines[hosts[0]:hosts[0] + 5])
                if not cue or cue not in window:
                    err("drafted mathematical claim %r renders without its point-of-use cue beside it — a cue "
                        "printed elsewhere in the document is a legend by another name"
                        % claim.get("claim_id"))
    if seen_record_only:
        err("record_only claim(s) %s appear in the rendered packet — a detail relocated to the record is "
            "relocated, and printing it anyway defeats the reason it was relocated" % sorted(seen_record_only))
    if not seen_body:
        err("the rendered packet carries none of the record's body claims")
    for dis in (d.get("disclosures") or []):
        if dis.get("presentation") == "record_only":
            probe = " ".join(str(dis.get("source_position") or "").split())[:48]
            if probe and probe in text:
                err("disclosure %r is marked record_only but appears in the rendered packet"
                    % dis.get("disclosure_id"))
    return out


def _validate_render(base, d, markdown_path, compact):
    """The rendered half at `body_marks: compact_label` — what a colleague reads must carry the marks the
    record says it does."""
    out = []

    def err(msg):
        out.append("%s (rendered): %s" % (base, msg))

    text, bad = _read_render(base, markdown_path)
    if bad:
        return [bad]
    lines = text.splitlines()

    # The legend prints ONCE, with DISPLAY labels. Counted as LEGEND ENTRY LINES — a line carrying both the
    # compact mark in brackets and the display label — rather than as bare substring occurrences. A display
    # label can legitimately recur inside another register's gloss (the `common` gloss explains why the label
    # reads "course commitment"), and counting substrings would report that prose as a duplicated legend.
    for reg in (d.get("register_legend") or []):
        label = str(reg.get("display_label") or "")
        mark = str(reg.get("compact_label") or "")
        if not label:
            continue
        hits = sum(1 for ln in lines if label in ln and ("[%s]" % mark) in ln)
        if hits == 0:
            err("the legend does not print an entry for %r (its display label against its compact mark)" % label)
        elif hits > 1:
            err("the legend entry for %r appears %d times — the legend prints exactly ONCE, and a legend "
                "repeated on every block is noise of a different kind" % (label, hits))

    # every atomic claim renders WITH its own mark
    for role in (d.get("roles") or []):
        for claim in (role.get("claims") or []):
            txt = " ".join(str(claim.get("text") or "").split())
            if not txt:
                continue
            probe = txt[:48]
            hosts = [ln for ln in lines if probe and probe in ln]
            if not hosts:
                err("claim %r does not appear in the rendered guide" % claim.get("claim_id"))
                continue
            mark = compact.get(claim.get("register"))
            if mark and not any("[%s" % mark in ln for ln in hosts):
                err("claim %r renders WITHOUT its own register mark (%r) — a mixed role that renders as one "
                    "undifferentiated paragraph has defeated the model, and a drafted claim without its mark "
                    "reads as a course fact" % (claim.get("claim_id"), mark))
            if claim.get("register") == "guide_suggestion":
                for other in ("derived", "selected", "common"):
                    om = compact.get(other)
                    if om and any("[%s]" % om in ln for ln in hosts):
                        err("drafted claim %r renders wearing the %r mark — a drafted claim may never appear "
                            "as any other register" % (claim.get("claim_id"), other))
                if claim.get("unverified") and not any("unverified" in ln.lower() for ln in hosts):
                    err("drafted claim %r asserts something mathematical but renders no per-claim `unverified` "
                        "mark — the mark is on the CLAIM, not in the legend" % claim.get("claim_id"))

    # section-variable slots render, and render EMPTY
    for role in (d.get("roles") or []):
        for s in (role.get("slots") or []):
            label = str(s.get("label") or s.get("slot_id") or "")
            if label and label not in text:
                err("section-variable slot %r is not shown in the rendered guide — omitting the slot silently "
                    "is the more dangerous failure" % s.get("slot_id"))
    return out


# ============================ self-test =========================================================
def self_test():
    errs = []
    clean = sorted(glob.glob(os.path.join(FIXDIR, "*.clean.yml")))
    if not clean:
        errs.append("self-test found no clean produced-guide fixture")
    for p in clean:
        md = p.replace(".clean.yml", ".clean.md")
        found = validate(p, markdown_path=md if os.path.exists(md) else None)
        if found:
            errs.append("clean produced-guide fixture %s was rejected: %s" % (os.path.basename(p), found))

    bad = sorted(glob.glob(os.path.join(FIXDIR, "*.bad.yml")))
    if not bad:
        errs.append("self-test found no produced-guide bad fixtures")
    for p in bad:
        b = os.path.basename(p)
        md = p.replace(".bad.yml", ".bad.md")
        found = validate(p, markdown_path=md if os.path.exists(md) else None)
        if not found:
            errs.append("bad produced-guide fixture %s was NOT rejected" % b)
            continue
        try:
            dd = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except yaml.YAMLError:
            dd = {}
        want = str(dd.get("expect_error_contains") or "").strip()
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not say WHICH "
                        "defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected %r; got %r"
                        % (b, want, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--guide")
    ap.add_argument("--markdown")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.guide:
        errs += validate(a.guide, markdown_path=a.markdown)
    else:
        errs += self_test()
    print("check:instructor_guide_output")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
