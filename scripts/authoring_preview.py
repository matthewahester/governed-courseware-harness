#!/usr/bin/env python3
"""authoring_preview — AW-1: ONE authorization-bound, preview-only weekly Authoring operation.

WHAT GAP THIS CLOSES. RP-1 produced a resolved plan that could never be run, because nothing could grant the
`draft` authorization it recorded as missing. `authoring_draft_grant` supplies the missing human act. This
module is the first — and, in AW-1, the only — consumer of that pair: it takes ONE resolved plan and ONE
matching human grant and prepares ONE weekly candidate in an isolated staging root, outside the accepted
course, and then hands the candidate to the EXISTING artifact observer to be judged.

WHAT IT IS NOT. It is not a course generator, a batch, a portfolio workflow, or a repair tool. It has no
apply, promote, publish, deploy, release, or LMS path, and no hidden flag that turns one on: the accepted
course is opened read-only, hashed before and after, and asserted byte-identical. It does not render, does
not execute page code, does not open a Polish change batch, and does not read private assessment material.

THE ONE RULE EVERYTHING ELSE SERVES: WHAT THE WRITER SAYS IT DID IS NOT EVIDENCE THAT IT DID IT.
The candidate's verdict comes from `check_page_observed_anatomy` and `check_page_observed_visual_evidence`
run INDEPENDENTLY over the staged bytes — the same checks that judge a produced course page, unmodified,
with no privileged path for something this module wrote. A candidate that fails a required obligation stays
a staged candidate with failed evidence and is never reported ready for review.

THE HARNESS DOES NOT WRITE PEDAGOGY. Every substantive beat comes from the human's supplement or the
observed artifact. There is no canned prose, no template filler, and no default that could satisfy an
anatomy role on an author's behalf — the bounded runtime already learned that lesson
(`_authoring_runtime._week_records`), and this module holds the same line: a placeholder that closes an
obligation is worse than an open obligation, because it looks closed.

COURSE-INFORMED, MEASURABLY. The candidate is a REVISION of the observed target, laid out under the plan's
resolved anatomy, using the label dialect the course itself uses — read from the target and its sibling
weeks rather than from the profile's defaults. Every such decision is recorded with the observation that
produced it, and the receipt carries the same supplement composed against an EMPTY starting state so a
reader can see, concretely, what the course context contributed.

FIVE THINGS THAT ARE NOT EACH OTHER:

    a RECOMMENDATION is not a SELECTION      (RP-1)
    a SELECTION      is not an AUTHORIZATION (the grant)
    an AUTHORIZATION is not an EXECUTION     (this module runs only under a matching grant)
    an EXECUTION     is not an ACCEPTANCE    (the observer decides, not the writer)
    an ACCEPTANCE    is not an APPLICATION   (AW-1 has no path into the course, by construction)

Evidence, not certification. Exit 0 = the operation completed and reported honestly, NOT that the candidate
is correct, adequate, accessible, licensed, or fit to publish.
"""
import argparse
import datetime
import hashlib
import io
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _artifact_observation as ao  # noqa: E402
import _authoring_runtime as art  # noqa: E402  (the shared page-assembly seam + the target/private guards)
import _check_accounting as acct  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)
import _observed_expectations as oe  # noqa: E402
import authoring_draft_grant as agrant  # noqa: E402
import authoring_run_plan as rp  # noqa: E402
import check_page_observed_anatomy as anat_check  # noqa: E402
import check_page_observed_visual_evidence as vis_check  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUEST_SCHEMA = "weekly_authoring_preview_request"
RECEIPT_SCHEMA = "weekly_authoring_preview_receipt"

# =====================================================================================================
# THE CANDIDATE LIFECYCLE — process position ONLY
#
# CORRECTED IN AW-1A. The first version carried `staged_ready_for_human_review` and
# `staged_with_failed_evidence`, which read as lifecycle values and were nothing of the kind: they folded
# the observer's verdict into the answer to "where is this candidate in the process". Two candidates that
# were both written, one clean and one deficient, occupied different lifecycle positions purely because of
# what a check said about them — and a reader who wanted the process position got a readiness claim, while
# a reader who wanted readiness got it from a field that could be set without any evidence changing.
#
# The lifecycle is now three non-ordinal positions that describe only what happened to bytes, and readiness
# lives entirely in the canonical `gate_status` words. A clean candidate and a deficient candidate are both
# `staged`; they differ in their gates, which is where the difference belongs.
# =====================================================================================================
NOT_STAGED = "not_staged"                  # no candidate exists at the authorized path
STAGED = "staged"                          # a candidate was written and the write completed
PARTIALLY_STAGED = "partially_staged"      # the authorized write began and did not complete

LIFECYCLE_VALUES = (NOT_STAGED, STAGED, PARTIALLY_STAGED)
# The one gate value that means "a human may now read this". Derived from evidence; never stored as a
# separate boolean anybody could set.
READY = "ready_for_human_review"

# The two checks the ordinary weekly path owes (RP-1 derives the same pair into `plan["required"]["checks"]`).
ANATOMY_CHECK = "check:page_observed_anatomy"
VISUAL_CHECK = "check:page_observed_visual_evidence"

ACTIONS = ("add", "revise")

# Text that LOOKS like a discharged obligation and is not. A supplement carrying any of these is refused
# outright rather than written and then flagged: the whole point of the observed-evidence layer is that a
# section's PRESENCE is measured, so a present-but-empty section is the one failure mode the observer
# structurally cannot catch.
PLACEHOLDER_RX = re.compile(
    r"(?:\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b|\bN/?A\b\s*$|lorem\s+ipsum|"
    r"\bplaceholder\b|\bstub\b|\bto\s+be\s+(?:written|added|filled|completed|supplied|determined)\b|"
    r"\bcoming\s+soon\b|\bfill\s+(?:this\s+)?in\b|\bwrite\s+(?:something|text)\s+here\b|"
    r"\bexample\s+text\b|\bsample\s+text\b|\binsert\s+(?:text|content|here)\b|"
    r"<\s*insert|\[\s*\.\.\.\s*\]|^\s*\.\.\.\s*$|"
    r"\bgenerated\s+by\s+(?:an?\s+)?(?:model|agent|assistant|automation|harness|runtime|script)\b)",
    re.I | re.M,
)
# A section must carry enough words to be a beat rather than a gesture. Structural, not pedagogical: nothing
# here judges whether the words are good, which stays human-reserved.
MIN_SECTION_WORDS = 12

# Local asset kinds a candidate may carry across from the course so its declared visuals stay observable in
# the staging root. Inert formats only; nothing executable, nothing remote, nothing outside the course.
ASSET_SUFFIXES = (".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp")
MAX_ASSET_BYTES = 4 * 1024 * 1024
MAX_SIBLINGS_OBSERVED = 40

LIMITATIONS = (
    "A staged candidate is a proposal about a page. It certifies no mathematical or statistical "
    "correctness, no pedagogical adequacy, no interpretation quality, no accessibility conformance, no "
    "source rights, and no release readiness.",
    "No accepted-course write, apply, promotion, publication, deployment, release, or LMS write occurs, "
    "and none is reachable from this operation.",
    "No render is performed and no page code is executed.",
    "No private assessment material is opened, and none may be.",
    "Independent observation reports what the artifact carries. Presence is not quality.",
)


class PreviewError(Exception):
    """The preview could not be prepared. Never a silent fallback and never a partial success."""


class PreviewRefused(PreviewError):
    """The operation refused BEFORE any authorized write. The grant remains unused."""


# =====================================================================================================
# small shared helpers
# =====================================================================================================
def _now(when=None):
    return when or datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _words(text):
    return len([w for w in re.split(r"\W+", str(text or "")) if w])


def _read_text(path):
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def _sha(text):
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def _file_sha(path):
    with io.open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _tree_digest(root):
    """Hash every file under a tree, so 'we did not write' is MEASURED rather than intended."""
    out = {}
    for dp, _dirs, fs in os.walk(root):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            try:
                out[os.path.relpath(p, root).replace(os.sep, "/")] = _file_sha(p)
            except OSError:
                pass
    return out


def _split_front_matter_text(text):
    """(front_matter_text_including_fences, body_text, body_line_offset). Bytes preserved, never re-dumped.

    Re-serialising the front matter through a YAML round-trip would silently reorder keys and reflow
    scalars on a page nobody asked to reformat, and every one of those diffs would be attributed to the
    human's requested change.
    """
    lines = (text or "").splitlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                return "\n".join(lines[:i + 1]), "\n".join(lines[i + 1:]), i + 1
    return "", text or "", 0


# =====================================================================================================
# the request
# =====================================================================================================
def _require(record, field, label="request"):
    value = record.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        raise PreviewRefused("the %s declares no %s" % (label, field))
    return value


def validate_request(request, plan):
    """Refuse a request that is not a preview request, or that is not this plan's preview request."""
    if request.get("schema_type") != REQUEST_SCHEMA:
        raise PreviewRefused("not a %s record" % REQUEST_SCHEMA)
    for field in ("run_id", "requested_by", "responds_to_plan_intent", "authoring_supplement"):
        _require(request, field)
    who = str(request.get("requested_by") or "")
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if (any(marker in who.lower() for marker in art.AUTOMATION_MARKERS)
            and _name_screen.matches(who, art.AUTOMATION_MARKERS)) or not who.strip():
        raise PreviewRefused("requested_by %r is not a named human" % who)
    # DECLARED, never defaulted. An earlier form read `request.get("code_execution") or "disabled"`, which
    # silently turned an ABSENT or EMPTY posture into a safe-looking one — and "the request did not say" and
    # "the request said no" are different facts. The safe default was the bug: it made the one field that
    # records whether code may run answerable by omission.
    posture = request.get("code_execution")
    if posture != "disabled":
        raise PreviewRefused(
            "code_execution is %r. AW-1 requires the code-execution posture to be DECLARED, and the only "
            "value it has a path for is `disabled`. An absent or empty posture is refused rather than "
            "defaulted; enabling execution needs a separately governed sandboxed executor, which this "
            "tranche does not build and may not improvise." % (posture,))

    plan_intent = str((plan.get("request") or {}).get("intent") or "").strip()
    stated = str(request.get("responds_to_plan_intent") or "").strip()
    if not plan_intent:
        raise PreviewRefused("the plan carries no intent, so there is no requested change to respond to")
    if stated != plan_intent:
        raise PreviewRefused(
            "responds_to_plan_intent does not reproduce the plan's own intent. This request was written "
            "against a different ask than the plan records, and a candidate prepared from it would answer a "
            "question nobody asked here.\n  plan    : %s\n  request : %s" % (plan_intent, stated))

    supplement = request.get("authoring_supplement") or {}
    if not isinstance(supplement, dict):
        raise PreviewRefused("authoring_supplement must be a mapping")
    sections = supplement.get("sections") or []
    if not isinstance(sections, list) or not sections:
        raise PreviewRefused(
            "the supplement supplies no sections. The harness will not invent the week's content: an "
            "authoring operation with nothing authored is a template, and a template cannot respond to a "
            "requested change.")
    seen = set()
    for index, entry in enumerate(sections, start=1):
        if not isinstance(entry, dict):
            raise PreviewRefused("supplement section %d is not a mapping" % index)
        rid = str(entry.get("role_id") or "").strip()
        if not rid:
            raise PreviewRefused("supplement section %d names no role_id" % index)
        if rid in seen:
            raise PreviewRefused("supplement names role %r twice — one role, one disposition" % rid)
        seen.add(rid)
        if entry.get("action") not in ACTIONS:
            raise PreviewRefused("supplement section %r has action %r, which is not one of %s"
                                 % (rid, entry.get("action"), list(ACTIONS)))
        text = str(entry.get("text") or "")
        if not text.strip():
            raise PreviewRefused("supplement section %r supplies no text" % rid)
        hit = PLACEHOLDER_RX.search(text)
        if hit:
            raise PreviewRefused(
                "supplement section %r carries placeholder text %r. A placeholder occupies the role and "
                "therefore SATISFIES the structural obligation while teaching nothing — the one failure the "
                "observed-evidence layer cannot see, because presence is what it measures."
                % (rid, hit.group(0)[:40]))
        if _words(text) < MIN_SECTION_WORDS:
            raise PreviewRefused(
                "supplement section %r carries %d word(s); a beat needs at least %d. This is a structural "
                "floor, not a pedagogical judgement." % (rid, _words(text), MIN_SECTION_WORDS))
        # The public/private boundary applies to every byte a public candidate will carry.
        art._scan_forbidden_private_keys({"text": text}, "authoring_supplement.%s" % rid)
        unsafe = art.generated_qmd_unsafe_match(text)
        if unsafe:
            raise PreviewRefused("supplement section %r carries an unsafe render directive %r"
                                 % (rid, unsafe.group(0)[:40]))
    front = supplement.get("front_matter_additions") or {}
    if front and not isinstance(front, dict):
        raise PreviewRefused("authoring_supplement.front_matter_additions must be a mapping")
    art._scan_forbidden_private_keys(front, "authoring_supplement.front_matter_additions")
    return True


# =====================================================================================================
# BOUNDED COURSE CONTEXT — exactly what is read, recorded as it is read
# =====================================================================================================
def _sibling_pages(course_root, target):
    """Public sibling artifacts in the target's own directory. Bounded, sorted, and privacy-refused.

    The observer refuses a private-marked path outright, so a sibling that is private cannot be read even by
    accident; this list additionally never leaves the target's directory, so 'bounded' is a property of the
    enumeration and not only of the reader.
    """
    rel_dir = os.path.dirname(str(target).replace("\\", "/"))
    full_dir = os.path.join(course_root, *[p for p in rel_dir.split("/") if p])
    out = []
    if not os.path.isdir(full_dir):
        return out
    for name in sorted(os.listdir(full_dir)):
        if not name.lower().endswith(".qmd"):
            continue
        rel = "%s/%s" % (rel_dir, name) if rel_dir else name
        if rel == str(target).replace("\\", "/"):
            continue
        if pa.is_private_path(rel):
            continue
        out.append(rel)
        if len(out) >= MAX_SIBLINGS_OBSERVED:
            break
    return out


def read_course_context(course_root, target, anatomy):
    """Observe the target and its public siblings. Read-only, enumerated, and hashed.

    This is the ENTIRETY of the course this operation may see. It is a list of paths and their digests, so
    the receipt can state what was read rather than describing what was intended to be read.
    """
    files = []
    target_obs = ao.observe_instructional_file(course_root, target)
    files.append({"path": str(target).replace("\\", "/"), "role": "target",
                  "source_digest": (target_obs.get("provenance") or {}).get("source_digest"),
                  "bytes_sha256": _file_sha(os.path.join(course_root, *str(target).split("/")))})
    dialect = {}
    siblings = []
    for rel in _sibling_pages(course_root, target):
        try:
            obs = ao.observe_instructional_file(course_root, rel, probe_assets=False)
            proj = ao.project_roles(obs, anatomy)
        except Exception:                                                            # noqa: BLE001
            continue
        siblings.append(rel)
        files.append({"path": rel, "role": "sibling_week",
                      "source_digest": (obs.get("provenance") or {}).get("source_digest"),
                      "bytes_sha256": _file_sha(os.path.join(course_root, *rel.split("/")))})
        for rid, row in (proj.get("roles") or {}).items():
            for section in (row.get("sections") or []):
                label = section.get("observed_label")
                if label:
                    dialect.setdefault(rid, {}).setdefault(label, 0)
                    dialect[rid][label] += 1
    target_proj = ao.project_roles(target_obs, anatomy)
    for rid, row in (target_proj.get("roles") or {}).items():
        for section in (row.get("sections") or []):
            label = section.get("observed_label")
            if label:
                dialect.setdefault(rid, {}).setdefault(label, 0)
                dialect[rid][label] += 2          # the target's own dialect outweighs a sibling's
    return {
        "course_root": os.path.abspath(course_root).replace("\\", "/"),
        "files_read": files,
        "sibling_pages_observed": siblings,
        "observed_label_dialect": {rid: dict(sorted(v.items(), key=lambda kv: (-kv[1], kv[0])))
                                   for rid, v in sorted(dialect.items())},
        "target_observation": target_obs,
        "target_projection": target_proj,
        "read_posture": (
            "read-only. Every path is inside the course root, in the target's own directory, public, and "
            "opened through the shared observer, which refuses a private-marked path outright."),
        "not_read": [
            "any private-marked path (the observer refuses one)",
            "assessment items, keys, rubrics, point values, due dates, submission contracts",
            "any path outside the course root",
            "any directory other than the target's own",
        ],
    }


# =====================================================================================================
# COMPOSITION — the candidate, assembled through the shared page seam
# =====================================================================================================
def _anatomy_roles(anatomy):
    rows = {}
    for role in (anatomy.get("structural_roles") or []):
        if isinstance(role, dict) and role.get("role_id"):
            rows[str(role["role_id"])] = role
    return rows


def _label_for(rid, role, dialect):
    """The heading label to write for a role, preferring the COURSE's own vocabulary.

    A profile's `preferred_label` is a display default; the course may legitimately use one of the role's
    other accepted labels throughout, and writing the default into a page whose siblings all say something
    else produces a candidate that reads as foreign to its own course. The choice and its evidence are
    returned together, because "we used the course's word" is only useful if it says which word and why.
    """
    accepted = [str(x) for x in (role.get("accepted_labels") or [])]
    preferred = str(role.get("preferred_label") or rid)
    if preferred and preferred not in accepted:
        accepted.append(preferred)
    observed = dialect.get(rid) or {}
    for label, count in observed.items():
        if label in accepted:
            return label, {"source": "observed_course_dialect", "label": label, "occurrences": count,
                           "profile_default": preferred,
                           "differs_from_profile_default": label != preferred}
    if observed:
        # The course uses a heading for this role that the profile does not list. Writing it would extend
        # the family's vocabulary from one page's evidence, which is a profile decision and not this
        # operation's to make; the profile default is used and the divergence is REPORTED.
        top = next(iter(observed))
        return preferred, {"source": "profile_default_over_unlisted_course_label", "label": preferred,
                           "profile_default": preferred, "unlisted_course_label": top,
                           "note": ("the course uses a heading this profile does not list. Adopting it here "
                                    "would extend the family vocabulary on the evidence of one page, which "
                                    "is a profile decision reserved to a human.")}
    return preferred, {"source": "profile_default", "label": preferred, "profile_default": preferred,
                       "note": "neither the target nor any sibling week carries this role, so the family "
                               "default is used"}


def _insertion_index(rid, role, roles, projection, body_line_count, offset):
    """Where an ABSENT role's new section goes, derived from the observed page rather than appended.

    Returns a 0-based index into the BODY lines. Ordering comes from the profile's `order_index` measured
    against the roles the artifact actually binds — so a new beat lands where this course already puts that
    beat, not at the bottom of the file.
    """
    want = role.get("order_index")
    bound = []
    for other_id, row in (projection.get("roles") or {}).items():
        if not row.get("bound"):
            continue
        other = roles.get(other_id) or {}
        if other.get("order_index") is None:
            continue
        for section in (row.get("sections") or []):
            bound.append((other["order_index"], section["line_start"], section["line_end"], other_id))
    bound.sort()
    if want is None or not bound:
        return body_line_count, {"anchor": "end_of_body",
                                 "why": "no ordered anchor was observable on this artifact"}
    before = [b for b in bound if b[0] < want]
    if before:
        anchor = before[-1]
        return max(0, anchor[2] - offset), {"anchor": "after_role", "anchor_role_id": anchor[3],
                                            "observed_line_end": anchor[2],
                                            "why": "this course places that beat immediately before this one"}
    after = [b for b in bound if b[0] > want]
    if after:
        anchor = after[0]
        return max(0, anchor[1] - 1 - offset), {"anchor": "before_role", "anchor_role_id": anchor[3],
                                                "observed_line_start": anchor[1],
                                                "why": "this course places that beat immediately after this one"}
    return body_line_count, {"anchor": "end_of_body", "why": "no ordered neighbour was observed"}


def _ensure_blank_at(lines, index):
    """Keep exactly one blank line at a seam an edit created. Never reformats a line the source owns."""
    if 0 <= index < len(lines) and str(lines[index]).strip():
        lines.insert(index, "")


def compose_candidate(context, plan, supplement, anatomy):
    """Build the candidate text from the observed target, the human supplement, and the course's dialect.

    Returns (text, composition_record). Raises rather than degrading: a supplement naming a role the profile
    does not declare, or revising a role the artifact does not carry, is a refusal — silently converting a
    `revise` into an `add` would let a request that misread the page still produce a plausible-looking page.
    """
    course_root = context["course_root"]
    target = str((plan.get("request") or {}).get("target_page"))
    source_text = _read_text(os.path.join(course_root, *target.split("/")))
    front_text, body_text, offset = _split_front_matter_text(source_text)
    body_lines = body_text.splitlines()
    roles = _anatomy_roles(anatomy)
    projection = context["target_projection"]
    dialect = context["observed_label_dialect"]

    edits, decisions = [], []
    for entry in supplement.get("sections") or []:
        rid = str(entry["role_id"])
        role = roles.get(rid)
        if role is None:
            raise PreviewRefused(
                "the supplement names role %r, which the resolved anatomy profile %s does not declare. A "
                "role invented at request time would be written onto the page and measured against nothing."
                % (rid, anatomy.get("id")))
        row = (projection.get("roles") or {}).get(rid) or {}
        text = str(entry["text"]).rstrip()
        if entry["action"] == "revise":
            if not row.get("bound") or not row.get("sections"):
                raise PreviewRefused(
                    "the supplement asks to REVISE role %r, which the target artifact does not carry. A "
                    "revision of an absent section is an addition, and the two are different requests: say "
                    "which one is meant." % rid)
            section = row["sections"][0]
            label = section["observed_label"]
            start = section["line_start"] - offset          # 1-based body line of the heading
            end = section["line_end"] - offset              # 1-based body line of the section's last line
            edits.append({"kind": "revise", "role_id": rid, "label": label,
                          "body_start_index": start, "body_end_index": end,
                          "replacement": ["", text]})
            decisions.append({"decision": "heading_preserved", "role_id": rid, "label": label,
                              "source": "target_artifact_observed_label",
                              "why": ("the page's own heading is kept verbatim: a revision was asked for, "
                                      "not a rename")})
        else:
            if row.get("bound"):
                raise PreviewRefused(
                    "the supplement asks to ADD role %r, which the target artifact already carries at %r. "
                    "Adding a second instance of a single-cardinality role would produce a page the profile "
                    "cannot describe." % (rid, (row["sections"][0] or {}).get("observed_label")))
            label, evidence = _label_for(rid, role, dialect)
            index, anchor = _insertion_index(rid, role, roles, projection, len(body_lines), offset)
            level = int(role.get("expected_level") or 2)
            edits.append({"kind": "add", "role_id": rid, "label": label, "insert_at_index": index,
                          "block": art.compose_section_block(level, label, text)})
            decisions.append({"decision": "heading_dialect", "role_id": rid, **evidence})
            decisions.append({"decision": "insertion_anchor", "role_id": rid, **anchor})

    # Apply from the BOTTOM up so an earlier edit never invalidates a later index. Ordering the two kinds
    # together by position matters: a revision and an addition can land in either order on the page, and
    # applying one kind wholesale first would use indices the other kind had already moved.
    out = list(body_lines)
    ordered = sorted(edits, key=lambda e: e.get("body_start_index", e.get("insert_at_index", 0)),
                     reverse=True)
    replaced_lines = 0
    for edit in ordered:
        if edit["kind"] == "revise":
            lo, hi = edit["body_start_index"], edit["body_end_index"]   # heading sits at index lo-1
            replaced_lines += max(0, hi - lo)
            block = list(edit["replacement"])
            out[lo:hi] = block
            _ensure_blank_at(out, lo + len(block))
        else:
            at = edit["insert_at_index"]
            block = list(edit["block"])
            # `compose_section_block` carries its own leading separator; drop it where the page already
            # supplies one, so a staged candidate never differs from a hand-authored page by stray blanks.
            if at > 0 and not str(out[at - 1]).strip():
                block = block[1:]
            out[at:at] = block
            _ensure_blank_at(out, at + len(block))

    front_out, front_record = _apply_front_matter(front_text, supplement.get("front_matter_additions") or {})
    if front_record:
        decisions.append(front_record)
    text = ("%s\n%s" % (front_out, "\n".join(out))) if front_out else "\n".join(out)
    text = text.rstrip() + "\n"

    preserved = _preserved_line_count(body_lines, out)
    composition = {
        "assembled_by": "scripts/_authoring_runtime.compose_section_block (the shared page-assembly seam)",
        "starting_state": "the observed target artifact, revised in place",
        "edits": [{k: v for k, v in e.items() if k not in ("replacement", "block")} for e in edits],
        "course_context_decisions": decisions,
        "source_lines": len(body_lines),
        "candidate_lines": len(out),
        "source_body_lines_preserved": preserved,
        "source_body_lines_replaced": replaced_lines,
        "no_machine_authored_prose": (
            "Every word of every section body came from the human supplement or from the artifact already "
            "on disk. This module contains no canned section prose and no default that could occupy a "
            "role."),
    }
    return text, composition


def _apply_front_matter(front_text, additions):
    """Append front-matter keys the page does not already carry. Never rewrites an existing value."""
    if not additions:
        return front_text, None
    existing = {}
    if front_text:
        try:
            existing = yaml.safe_load("\n".join(front_text.splitlines()[1:-1])) or {}
        except yaml.YAMLError:
            existing = {}
    clash = sorted(k for k in additions if k in existing and existing[k] != additions[k])
    if clash:
        raise PreviewRefused(
            "front_matter_additions would overwrite existing key(s) %s. AW-1 adds front matter and never "
            "silently rewrites it: an overwritten title or reading list is a content change nobody asked "
            "for, arriving in the same diff as one they did." % clash)
    added = {k: v for k, v in additions.items() if k not in existing}
    if not added:
        return front_text, {"decision": "front_matter_unchanged",
                            "why": "every supplied key was already present with the same value"}
    block = yaml.safe_dump(added, sort_keys=False, allow_unicode=True, width=110).rstrip()
    if front_text:
        lines = front_text.splitlines()
        out = "\n".join(lines[:-1] + block.splitlines() + [lines[-1]])
    else:
        out = "\n".join(["---"] + block.splitlines() + ["---"])
    return out, {"decision": "front_matter_added", "keys": sorted(added),
                 "why": "supplied by the human request and absent from the observed page"}


def _preserved_line_count(before, after):
    """How many of the accepted page's own body lines the candidate carries through unchanged."""
    import difflib
    matcher = difflib.SequenceMatcher(a=before, b=after, autojunk=False)
    return sum(block.size for block in matcher.get_matching_blocks())


def _added_lines(source_text, candidate_text):
    """Exactly the lines the candidate carries that the accepted artifact did not."""
    import difflib
    before, after = source_text.splitlines(), candidate_text.splitlines()
    out = []
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(a=before, b=after,
                                                         autojunk=False).get_opcodes():
        if tag in ("insert", "replace"):
            out.extend(after[j1:j2])
    return out


def compose_generic_counterfactual(supplement, anatomy):
    """The SAME supplement composed against an empty starting state with profile-default labels.

    This is the control for the claim that the candidate is course-informed. If the real candidate and this
    one are the same text, the course contributed nothing and the operation is producing a standalone
    template regardless of what its prose says about context.
    """
    roles = _anatomy_roles(anatomy)
    sections = []
    for entry in sorted(supplement.get("sections") or [],
                        key=lambda e: (roles.get(str(e.get("role_id")), {}) or {}).get("order_index") or 0):
        role = roles.get(str(entry.get("role_id"))) or {}
        sections.append({"level": int(role.get("expected_level") or 2),
                         "name": str(role.get("preferred_label") or entry.get("role_id")),
                         "text": str(entry.get("text")).rstrip()})
    return art.compose_page_body(0, "", sections).lstrip("\n").rstrip() + "\n"


# =====================================================================================================
# the staged write
# =====================================================================================================
def _assert_in_staging(grant, path, label):
    if not agrant.within_staging_root(grant, path):
        raise PreviewError(
            "REFUSED: %s resolves outside the authorized staging root. The grant authorized one place; a "
            "write anywhere else is unauthorized regardless of how it was reached (traversal, absolute "
            "path, symlink, or junction). path=%s" % (label, path))


def _referenced_assets(text):
    """Course-relative local asset references the candidate carries. No remote, no traversal escape."""
    out = []
    for match in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", text or ""):
        ref = match.group(1).strip()
        if re.match(r"^[A-Za-z][A-Za-z0-9+.\-]*:", ref) or ref.startswith("/"):
            continue
        if os.path.splitext(ref)[1].lower() in ASSET_SUFFIXES:
            out.append(ref)
    return sorted(set(out))


def _copy_assets(grant, course_root, target, candidate_rel, text, staging):
    """Carry referenced local assets across so the candidate's declared visuals stay OBSERVABLE.

    A declared visual whose asset is missing is a real finding, and it would be a FALSE one here: the asset
    exists in the course and the staging root simply has not got it. Copying is bounded by extension, size,
    containment in the course, and containment in the staging root, and every copy is hashed on both sides.
    """
    copied, refused = [], []
    src_dir = os.path.dirname(os.path.join(course_root, *str(target).split("/")))
    dst_dir = os.path.dirname(os.path.join(staging, *str(candidate_rel).split("/")))
    course_real = os.path.realpath(course_root)
    for ref in _referenced_assets(text):
        src = os.path.realpath(os.path.join(src_dir, *ref.split("/")))
        try:
            contained = os.path.commonpath([src, course_real]) == course_real
        except ValueError:
            contained = False
        if not contained:
            refused.append({"ref": ref, "why": "resolves outside the course root"})
            continue
        if not os.path.isfile(src):
            refused.append({"ref": ref, "why": "no such local asset in the course"})
            continue
        if os.path.getsize(src) > MAX_ASSET_BYTES:
            refused.append({"ref": ref, "why": "exceeds the bounded asset size"})
            continue
        dst = os.path.join(dst_dir, *ref.split("/"))
        _assert_in_staging(grant, os.path.dirname(dst) or dst, "asset directory %s" % ref)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        _assert_in_staging(grant, dst, "asset %s" % ref)
        shutil.copyfile(src, dst)
        copied.append({"ref": ref, "source_sha256": _file_sha(src), "staged_sha256": _file_sha(dst),
                       "staged_path": os.path.relpath(dst, staging).replace(os.sep, "/")})
    return copied, refused


def _write_candidate(grant, staging, candidate_rel, text):
    """The ONE authorized write, boundary-verified immediately before it happens."""
    full = os.path.join(staging, *str(candidate_rel).split("/"))
    _assert_in_staging(grant, os.path.dirname(full) or full, "candidate directory")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    _assert_in_staging(grant, full, "candidate")
    art.write_text(text, __import__("pathlib").Path(full))
    return full


# =====================================================================================================
# independent observation
# =====================================================================================================
def observe_candidate(staging, candidate_rel, composition_profile, declared=None):
    """Judge the staged candidate with the SAME checks that judge a produced course page.

    Nothing about the candidate's origin reaches these checks: they are handed a root and a relative path
    and they read bytes. That is the whole design — a writer's account of its own output is not evidence.
    """
    anat = anat_check.run_path(staging, candidate_rel, composition_profile, declared=declared)
    vis = vis_check.run_path(staging, candidate_rel, composition_profile, declared=declared)
    entries = [
        {"check": ANATOMY_CHECK, "status": anat["receipt_entry"]["status"], "errors": anat["errors"],
         "warnings": anat["warnings"], "properties": anat["properties"],
         "status_reason": anat["receipt_entry"].get("status_reason"),
         "expectation_provenance": anat.get("expectation_provenance")},
        {"check": VISUAL_CHECK, "status": vis["receipt_entry"]["status"], "errors": vis["errors"],
         "warnings": vis["warnings"], "properties": vis["properties"],
         "status_reason": vis["receipt_entry"].get("status_reason"),
         "expectation_provenance": vis.get("expectation_provenance")},
    ]
    properties = list(anat["properties"]) + list(vis["properties"])
    accounting = []
    for entry in entries:
        accounting.extend(acct.property_findings(entry["check"], entry))
    return {
        "observed_by": ("scripts/check_page_observed_anatomy.py and "
                        "scripts/check_page_observed_visual_evidence.py, run over the STAGED BYTES"),
        "independence": (
            "These are the checks the ordinary weekly path owes, unmodified, with no privileged path for an "
            "artifact this operation wrote. The writer's declarations are not an input to them."),
        "checks": entries,
        "properties": properties,
        "aggregate": acct.worst([acct.normalise(e["status"]) for e in entries]),
        "property_summary": acct.summary([{"status": acct.normalise(p["status"])} for p in properties]),
        "accounting_findings": accounting,
        "observation": anat.get("observation"),
        "projection": anat.get("projection"),
    }


def candidate_lifecycle(candidate_written, write_completed):
    """WHERE the candidate is, and nothing about whether it is any good.

    Two booleans about bytes, and no third input. Deliberately not a function of the observer: a deficient
    candidate and a clean one are both `staged`, and asking this function what a check said would put the
    readiness claim back inside the process position.
    """
    if not candidate_written:
        return NOT_STAGED, "no candidate exists at the authorized path"
    if not write_completed:
        return PARTIALLY_STAGED, "the authorized write began and did not complete"
    return STAGED, "one candidate was written under the authorized staging root"


def evidence_gates(observed, lifecycle, declared_checks=None):
    """The evidence and human-review gates, in canonical `gate_status` words, DERIVED from the observer.

    The human-review gate is a function of the evidence gate and nothing else, so a receipt cannot say a
    candidate is ready while its evidence is blocked — the two cannot be set independently because only one
    of them is computed at all.

        no candidate            -> evidence not_started        · review not_started
        required evidence absent-> evidence evidence_missing   · review evidence_missing
        required evidence fails -> evidence blocked            · review blocked
        advisory only           -> evidence warning            · review ready_for_human_review
        everything passes       -> evidence passed_automated   · review ready_for_human_review

    `ready_for_human_review` is a gate word from docs/vocabulary.md meaning exactly what it says: there is
    something here worth a person's time. It is not a verdict, and no code assigns `passed_by_human`.
    """
    if lifecycle != STAGED:
        return ("not_started", "not_started",
                "no completed candidate exists, so no observed evidence was gathered")
    properties = (observed or {}).get("properties") or []
    if not properties:
        return ("evidence_missing", "evidence_missing",
                "a candidate was staged and no observed-evidence record exists for it; an absent record and "
                "a passing one are indistinguishable to a reader, so this is not a pass")
    # A DECLARED check with no discharge record is `evidence_missing` by reconciliation, never by assertion.
    recorded = {c.get("check") for c in ((observed or {}).get("checks") or [])}
    missing = sorted({str(c).split("@")[0] for c in (declared_checks or [])} - recorded)
    if missing:
        return ("evidence_missing", "evidence_missing",
                "the plan declares check(s) %s that this run recorded no discharge for" % missing)
    if (observed or {}).get("accounting_findings"):
        return ("evidence_missing", "evidence_missing",
                "the observation records did not reconcile: %s"
                % (observed["accounting_findings"][:2]))
    statuses = {acct.normalise(p.get("status")) for p in properties}
    if "evidence_missing" in statuses:
        return ("evidence_missing", "evidence_missing",
                "at least one observed property has no evidence record")
    if "blocked" in statuses:
        return ("blocked", "blocked",
                "at least one REQUIRED observed-evidence obligation is unmet, so there is a defect to fix "
                "rather than a judgement to make")
    if "warning" in statuses or "not_started" in statuses:
        return ("warning", READY,
                "every required obligation is met and at least one advisory expectation is not. Advisory "
                "findings are exactly what a human decides about, so they do not block review — converting "
                "a pedagogical judgement into an automated rejection is the failure this avoids")
    return ("passed_automated", READY,
            "every observed obligation this profile evaluates is met. That is material for a human to read, "
            "not an acceptance")


def claim_ceiling():
    """Exactly what AW-1 does and does not demonstrate. Stated once, and reused everywhere it is claimed.

    Written down because both directions are easy to get wrong. Understating it would hide a real write path
    behind modest prose; overstating it would let "a governed harness produced a weekly page" be read as
    "the harness can write a course", which is not close to true and would be the most consequential
    over-claim this repository could make about itself.
    """
    return {
        "grant_authorship": (
            "POLICY-ATTRIBUTED, not authenticated. `authorized_by` is checked against the repository's "
            "known automation and fabrication markers — a harness, a model, a runtime, a resolver, a state "
            "file, a report, or the operation itself is refused wherever the shared word rule finds its "
            "marker in the name: as a word, a derived form, or a run-together of machine words (a marker "
            "joined to an ordinary word, such as 'authoringharness', is a stated limit). That is a policy "
            "gate. It is NOT cryptographic identity authentication: nothing here verifies that the person "
            "named is the person who wrote the file, and anyone who can write the grant file can write any "
            "name in it."),
        "what_this_operation_is": (
            "Authorization-bound STAGED REVISION ASSEMBLY. Under one human grant, the harness reads a "
            "bounded slice of an existing course, applies a human's requested change to one existing page "
            "using the human's own text, lays it out under the resolved anatomy in the course's own "
            "vocabulary, stages it outside the course, and then hands the bytes to an independent observer."),
        "prose_authorship": (
            "HUMAN SUPPLIED under this operation. Every substantive pedagogical beat comes from the "
            "supplement a person wrote or from the artifact already on disk. The harness contains no canned "
            "section prose and no default that could occupy an anatomy role, and it refuses placeholder or "
            "sub-threshold text rather than writing it."),
        "what_the_harness_contributes": (
            "structure, course context, staging, and independent evaluation — deciding WHERE a beat goes "
            "from the page's own observed order, WHICH heading this course uses for it, that the accepted "
            "course is untouched, and what the observer finds."),
        "what_this_operation_is_not": (
            "It does NOT demonstrate autonomous pedagogical authorship, application of a candidate to a "
            "course, or pedagogical suitability. A clean observation means the artifact carries what the "
            "resolved composition expects to be able to SEE; whether the mathematics is right, whether the "
            "week teaches well, and whether any of it should be applied remain human-reserved and untested "
            "by anything here."),
    }


def is_ready(receipt):
    """Whether a human may now read this candidate — READ FROM THE GATES, never stored beside them.

    There is deliberately no `ready_for_human_review` field on the receipt. A stored boolean is a second
    place the answer lives, and a second place is a place it can disagree.
    """
    return ((receipt.get("gates") or {}).get("human_review")) == READY


# =====================================================================================================
# the operation
# =====================================================================================================
def execute(request, root=None, when=None, plan=None, grant=None, ledger_root=None):
    """Prepare ONE staged weekly candidate under ONE human `draft` grant. Returns a receipt.

    The grant's single permitted use is RESERVED immediately before the first authorized write and settled
    immediately after, so the answer to "was the grant spent?" is never inferred from whether the run looks
    finished.
    """
    base = root or ROOT
    # The single-use ledger lives under a STATE root, which is the harness root in production and a
    # throwaway directory under test. Keeping it a separate argument stops a validator from either
    # accumulating exercise records in the repository or silently sharing one ledger between cases.
    ledger = ledger_root or base
    stamp = _now(when)
    if plan is None:
        plan = rp.load(str(_require(request, "plan_ref")))
    if grant is None:
        grant = agrant.load(str(_require(request, "grant_ref")))

    validate_request(request, plan)

    # ---- authorization, before anything is composed and long before anything is written -----------
    verdict = agrant.runnable_verdict(plan, grant, root=base, consume=rp.consume, ledger_root=ledger)
    if not verdict["runnable"]:
        raise PreviewRefused("the plan is not runnable under this grant:\n  - %s"
                             % "\n  - ".join(str(r) for r in verdict["reasons"]))

    course_root = os.path.abspath(str((plan.get("request") or {}).get("course_root")))
    target = str((plan.get("request") or {}).get("target_page"))
    composition_profile = str((plan.get("selection") or {}).get("selected_composition"))
    resolved = oe.resolve_settings(composition_profile, root=base)
    _apath, anatomy = oe.anatomy_profile_path(resolved, root=base)
    staging = agrant.staging_root(grant)
    supplement = request["authoring_supplement"]

    course_before = _tree_digest(course_root)

    # ---- bounded read + composition (still no write, and the grant is still unused) ---------------
    context = read_course_context(course_root, target, anatomy)
    text, composition = compose_candidate(context, plan, supplement, anatomy)
    source_text = _read_text(os.path.join(course_root, *target.split("/")))
    if _sha(text) == _sha(source_text):
        raise PreviewRefused(
            "the composed candidate is byte-identical to its source. A preview that changes nothing is not "
            "a response to a requested change, and reporting it as a prepared candidate would be a false "
            "positive on the one property this operation exists to demonstrate.")
    generic = compose_generic_counterfactual(supplement, anatomy)
    # Scan what this operation ADDED, not what the accepted course already carries.
    #
    # Scoping matters here and getting it wrong in either direction is a real fault. Scanning the whole
    # candidate would refuse every real weekly page, because the produced corpus legitimately carries HTML
    # comments, figure divs, and Markdown images that the generated-text guard treats as unsafe INPUT — and
    # refusing them would make this operation second-guess the accepted course, which is not its business
    # and not its authority. Scanning nothing would let the composition introduce a directive that the
    # per-section supplement scan happened to miss. So the guard runs over exactly the lines that are new.
    added = _added_lines(source_text, text)
    unsafe = art.generated_qmd_unsafe_match("\n".join(added))
    if unsafe:
        raise PreviewRefused("a line this operation ADDED carries an unsafe render directive %r"
                             % unsafe.group(0)[:60])

    candidate_rel = str(request.get("candidate_path") or target).replace("\\", "/")
    if ".." in candidate_rel.split("/") or os.path.isabs(candidate_rel):
        raise PreviewRefused("candidate_path %r is not a safe course-relative path" % candidate_rel)

    # ---- THE AUTHORIZED WRITE ---------------------------------------------------------------------
    #
    # THREE ORDERED STEPS, AND THE MIDDLE ONE IS THE POINT (corrected in AW-1A).
    #
    #   reserve        the single use is claimed. Nothing is written. A failure here or before releases it.
    #   write_boundary the boundary event. From here the grant is SPENT, permanently.
    #   settle         the terminal event, which may only agree with the boundary.
    #
    # AW-1 decided use from the staging root's final digest. That reads correctly on the happy path and is
    # wrong exactly where it matters: a run that wrote a candidate and then cleaned up after itself left the
    # staging root byte-identical, the digest said nothing happened, and the grant went back to unused — one
    # approval, two runs. Use is crossing the boundary, not the state the filesystem happens to end in.
    run_id = str(request["run_id"])
    digest = agrant.plan_digest(plan)
    agrant.reserve(grant, run_id, digest, staging, root=ledger, when=stamp)
    write_completed, candidate_written, write_error = False, False, None
    writes, copied, refused_assets = [], [], []
    crossed = False
    try:
        try:
            os.makedirs(staging, exist_ok=True)
        except Exception as e:                                                       # noqa: BLE001
            # Still on the near side: nothing of ours has been written, so the grant is released.
            agrant.settle(grant, run_id, agrant.E_RELEASED, root=ledger, when=_now(when),
                          detail="the staging root could not be prepared: %s" % e)
            raise PreviewError("the authorized staging root could not be prepared: %s" % e)

        agrant.write_boundary(grant, run_id, root=ledger, when=_now(when),
                              detail="about to write %s under %s" % (candidate_rel, staging))
        crossed = True
        full = _write_candidate(grant, staging, candidate_rel, text)
        writes.append({"path": candidate_rel, "kind": "weekly_candidate",
                       "bytes_sha256": _file_sha(full),
                       "bytes": os.path.getsize(full)})
        copied, refused_assets = _copy_assets(grant, course_root, target, candidate_rel, text, staging)
        for row in copied:
            writes.append({"path": row["staged_path"], "kind": "carried_local_asset",
                           "bytes_sha256": row["staged_sha256"],
                           "carried_from": "%s (source sha %s)" % (row["ref"], row["source_sha256"][:12])})
        write_completed = True
    except PreviewError:
        raise
    except Exception as e:                                                           # noqa: BLE001
        write_error = "%s: %s" % (type(e).__name__, e)
    finally:
        if crossed:
            agrant.settle(grant, run_id, agrant.E_SUCCEEDED if write_completed else agrant.E_FAILED,
                          root=ledger, when=_now(when),
                          detail=(write_error or "the candidate and its carried assets were written"))
    exercise = agrant.exercise_state(grant, ledger)["state"]
    # WHETHER A CANDIDATE EXISTS IS MEASURED, not inferred from whether a call returned. A write that threw
    # after putting a fragment on disk leaves a real artifact, and a receipt that called that `not_staged`
    # would be describing the exception rather than the filesystem.
    candidate_written = os.path.isfile(os.path.join(staging, *str(candidate_rel).split("/")))

    course_after = _tree_digest(course_root)
    course_drift = sorted(k for k in set(course_before) | set(course_after)
                          if course_before.get(k) != course_after.get(k))

    # ---- independent observation ------------------------------------------------------------------
    lifecycle, lifecycle_why = candidate_lifecycle(candidate_written, write_completed)
    observed = None
    if lifecycle == STAGED:
        observed = observe_candidate(staging, candidate_rel, composition_profile,
                                     declared=request.get("declared_plan"))
    evidence_gate, review_gate, gate_why = evidence_gates(
        observed, lifecycle, declared_checks=(plan.get("required") or {}).get("checks"))

    receipt = build_receipt(
        request=request, plan=plan, grant=grant, verdict=verdict, context=context,
        composition=composition, observed=observed, lifecycle=lifecycle, lifecycle_why=lifecycle_why,
        evidence_gate=evidence_gate, review_gate=review_gate, gate_why=gate_why,
        staging=staging, writes=writes, candidate_rel=candidate_rel, text=text, generic=generic,
        source_text=source_text, course_drift=course_drift, course_files=len(course_before),
        refused_assets=refused_assets, write_error=write_error, stamp=stamp, anatomy=anatomy,
        exercise=exercise, root=ledger)
    if course_drift:
        raise PreviewError(
            "THE ACCEPTED COURSE CHANGED during a preview-only operation: %s. This is a stop-and-flag "
            "event, not something to report as a warning beside a successful preview." % course_drift[:5])
    return receipt


# =====================================================================================================
# the receipt
# =====================================================================================================
def build_receipt(**kw):
    """The durable record, with every claim kept apart from every other claim."""
    plan, grant, observed = kw["plan"], kw["grant"], kw["observed"]
    sel = plan.get("selection") or {}
    req = plan.get("request") or {}
    context = kw["context"]
    return {
        "schema_type": RECEIPT_SCHEMA,
        "run_id": kw["request"]["run_id"],
        "prepared_on": kw["stamp"],
        "requested_by": kw["request"].get("requested_by"),
        "mode": "preview_only",
        "candidate_lifecycle": kw["lifecycle"],
        "candidate_lifecycle_reason": kw["lifecycle_why"],
        "lifecycle_carries_no_readiness": (
            "`candidate_lifecycle` is one of %s and says only what happened to bytes. A clean candidate and "
            "a deficient one are BOTH `staged`; they differ in `gates.observed_evidence` and "
            "`gates.human_review`, which is where the difference belongs. There is deliberately no stored "
            "readiness boolean: a second place for the answer is a place it can disagree, so read "
            "`gates.human_review == 'ready_for_human_review'` (scripts/authoring_preview.is_ready)."
            % list(LIFECYCLE_VALUES)),

        # --- 1. plan identity and selected composition ---------------------------------------------
        "plan": {
            "plan_ref": kw["request"].get("plan_ref"),
            "plan_digest": agrant.plan_digest(plan),
            "plan_state": plan.get("plan_state"),
            "intent": req.get("intent"),
            "course_root": req.get("course_root"),
            "target_page": req.get("target_page"),
            "target_digest_bound_by_plan": (plan.get("course_evidence") or {}).get("source_digest"),
            "selected_composition": sel.get("selected_composition"),
            "page_construction": sel.get("page_construction"),
            "emphasis": sel.get("emphasis"),
            "production_stage": sel.get("production_stage"),
            "selected_by": sel.get("selected_by"),
            "anatomy_profile": (plan.get("resolved_composition") or {}).get("anatomy_profile"),
            "consumed_through": "scripts/authoring_run_plan.consume (RP-1's own fail-closed seam)",
        },

        # --- 2. grant identity and validation ------------------------------------------------------
        "grant": {
            "grant_id": grant.get("grant_id"),
            "grant_file": grant.get("_source_path"),
            "grant_file_sha256": grant.get("_source_digest"),
            "authorized_by": grant.get("authorized_by"),
            "decision_source": grant.get("decision_source"),
            "issued_on": grant.get("issued_on"),
            "authorization": grant.get("authorization"),
            "purpose": grant.get("purpose"),
            "lane": grant.get("lane"),
            "target_surface": grant.get("target_surface"),
            "authorized_staging_root": kw["staging"].replace("\\", "/"),
            "single_use": grant.get("single_use"),
            "validation": {
                "runnable": kw["verdict"]["runnable"],
                "shape_problems": kw["verdict"]["grant_shape_problems"],
                "match_problems": kw["verdict"]["grant_match_problems"],
                "plan_consumable": kw["verdict"]["plan_consumable"],
            },
            "self_issued": False,
            "self_issue_impossible_because": (
                "the grant was READ from a file that existed before this run; this module and the planner "
                "expose no function that writes one, which scripts/validate_v3_authoring_preview.py asserts "
                "by source inspection."),
        },
        "grant_exercise": {
            "outcome": kw["exercise"],
            "ledger": agrant.ledger_path(grant, kw.get("root")).replace("\\", "/"),
            "event_history": (agrant.exercise_state(grant, kw.get("root")).get("events") or []),
            "history_verified": not agrant.exercise_state(grant, kw.get("root")).get("integrity"),
            "single_use_spent": kw["exercise"] in (agrant.EXERCISED_SUCCESSFULLY, agrant.EXERCISED_FAILED),
            "outcome_vocabulary": list((agrant.NOT_EXERCISED, agrant.EXERCISED_SUCCESSFULLY,
                                        agrant.EXERCISED_FAILED)),
            "outcome_is_not_a_gate_status": (
                "These are operation OUTCOMES — what became of one human approval. They are not gate_status "
                "values and not a lifecycle, and they add no ordinal ladder."),
            "human_record_untouched": (
                "the grant file itself was not modified. What was AUTHORIZED and what HAPPENED are different "
                "facts and are kept in different files."),
            "monotonic_at_the_write_boundary": (
                "Use is crossing the `write_started` boundary, NOT the state the filesystem ends in. A "
                "refusal or failure before the boundary releases the grant unused; once the boundary is "
                "crossed the grant is spent permanently, and no exception, cleanup, or byte-for-byte "
                "rollback returns it. A settlement that contradicts the boundary is refused when written and "
                "detected when read."),
        },

        # --- 2b. the EFFECTIVE run-level authorization gate -----------------------------------------
        "effective_run_authorization": (kw["verdict"].get("effective_run_authorization")
                                        or agrant.effective_run_authorization(grant, kw["verdict"])),

        # --- 3. exact course context read ----------------------------------------------------------
        "course_context_read": {
            "course_root": context["course_root"],
            "files_read": context["files_read"],
            "sibling_pages_observed": context["sibling_pages_observed"],
            "observed_label_dialect": context["observed_label_dialect"],
            "read_posture": context["read_posture"],
            "not_read": context["not_read"],
        },

        # --- 4. exact staging writes ---------------------------------------------------------------
        "staging_writes": {
            "authorized_staging_root": kw["staging"].replace("\\", "/"),
            "candidate_path": kw["candidate_rel"],
            "files_written": kw["writes"],
            "assets_refused": kw["refused_assets"],
            "write_error": kw["write_error"],
            "every_write_boundary_checked": (
                "each path was re-verified inside the authorized staging root immediately before the write, "
                "after symlink/junction resolution"),
        },

        # --- 5. source-to-candidate difference -----------------------------------------------------
        "difference": _difference(kw["source_text"], kw["text"], kw["generic"], kw["composition"]),

        # --- 6. observer results -------------------------------------------------------------------
        "independent_observation": observed or {
            "not_performed": "no candidate was completed, so there was nothing to observe"},

        # --- 7. checks and gates -------------------------------------------------------------------
        "checks": (observed or {}).get("checks") or [],
        "gates": _gates(kw["verdict"], kw["lifecycle"], kw["evidence_gate"], kw["review_gate"],
                        kw["gate_why"], kw["course_drift"]),
        "gate_reasons": {"observed_evidence": kw["gate_why"], "human_review": kw["gate_why"],
                         "candidate_written": kw["lifecycle_why"],
                         "effective_run_authorization":
                             (kw["verdict"].get("effective_run_authorization") or {}).get("basis")},

        # --- 8. unresolved warnings ----------------------------------------------------------------
        "unresolved_warnings": _warnings(observed, kw["refused_assets"], kw["write_error"]),

        # --- 9. human-reserved decisions -----------------------------------------------------------
        "human_reserved_decisions": [
            "whether the candidate's mathematics and statistics are correct",
            "whether the candidate teaches the week adequately",
            "whether its interpretation is good",
            "whether its rendered form is accessible",
            "whether its sources are licensed for this use",
            "whether the candidate should be applied to the accepted course at all",
            "any promotion, publication, deployment, release, or LMS action",
        ],

        # --- 10. no accepted-course write ----------------------------------------------------------
        "accepted_course_unchanged": {
            "course_files_hashed": kw["course_files"],
            "byte_identical": not kw["course_drift"],
            "differences": kw["course_drift"][:5],
            "claim": ("'we intended not to write' and 'we did not write' are different claims; only the "
                      "second is evidence, and this is the second"),
        },

        # --- 11. what this receipt does not say ----------------------------------------------------
        # DELIBERATELY NO `ready_for_human_review` FIELD. Readiness is `gates.human_review`, and storing it
        # twice is storing a disagreement. `scripts/authoring_preview.is_ready(receipt)` derives it.
        "readiness_is_a_gate_not_a_field": (
            "Read `gates.human_review`. A candidate is ready for a person to look at when that gate is "
            "`ready_for_human_review`, which is computed from the observed evidence and from nothing else."),
        "claim_ceiling": claim_ceiling(),
        "not_approved": (
            "This candidate is NOT approved, accepted, promoted, publishable, deployable, or release-ready. "
            "A staged candidate whose observed obligations are met is material for a human to read."),
        "no_application_path": {
            "may_write_the_accepted_course": False,
            "may_overwrite_the_target_page": False,
            "may_open_a_polish_repair": False,
            "may_promote_the_candidate": False,
            "may_change_a_release_gate": False,
            "may_deploy_or_publish": False,
            "may_write_lms": False,
            "may_render": False,
            "may_execute_page_code": False,
            "may_read_private_assessment_content": False,
            "code_execution_posture": str(kw["request"].get("code_execution") or "disabled"),
        },
        "limitations": list(LIMITATIONS),
    }


def _difference(source_text, text, generic, composition):
    import difflib
    diff = list(difflib.unified_diff(source_text.splitlines(), text.splitlines(),
                                     fromfile="accepted_course_target", tofile="staged_candidate",
                                     lineterm="", n=0))
    added = sum(1 for line in diff if line.startswith("+") and not line.startswith("+++"))
    removed = sum(1 for line in diff if line.startswith("-") and not line.startswith("---"))
    return {
        "source_sha256": _sha(source_text),
        "candidate_sha256": _sha(text),
        "materially_different": _sha(source_text) != _sha(text),
        "lines_added": added,
        "lines_removed": removed,
        "source_body_lines_preserved": composition.get("source_body_lines_preserved"),
        "edits": composition.get("edits"),
        "assembled_by": composition.get("assembled_by"),
        "no_machine_authored_prose": composition.get("no_machine_authored_prose"),
        "course_context_influence": {
            "decisions": composition.get("course_context_decisions"),
            "generic_counterfactual_sha256": _sha(generic),
            "differs_from_generic_counterfactual": _sha(generic) != _sha(text),
            "counterfactual_meaning": (
                "the SAME human supplement composed against an empty starting state with the profile's "
                "default labels. If the candidate equalled it, the course contributed nothing and this "
                "would be a standalone template no matter what the prose claimed."),
            "generic_counterfactual_lines": len(generic.splitlines()),
            "candidate_lines": len(text.splitlines()),
        },
    }


def _gates(verdict, lifecycle, evidence_gate, review_gate, gate_why, course_drift):
    """Readiness in the CANONICAL gate_status words. No new ladder, and no field that duplicates one.

    `observed_evidence` and `human_review` come from `evidence_gates()`, which computes the second FROM the
    first — so a receipt cannot report a blocked candidate as ready for review, because the two values are
    not independently settable.
    """
    effective = verdict.get("effective_run_authorization") or {}
    return {
        "plan_consumable": "passed_automated" if verdict["plan_consumable"] else "blocked",
        "effective_run_authorization": effective.get("status", "not_started"),
        "staging_boundary": "passed_automated" if verdict.get("staging_root") else "blocked",
        "accepted_course_unchanged": "blocked" if course_drift else "passed_automated",
        "candidate_written": {NOT_STAGED: "not_started", PARTIALLY_STAGED: "blocked",
                              STAGED: "passed_automated"}[lifecycle],
        "observed_evidence": evidence_gate,
        "human_review": review_gate,
        "application": "not_applicable",
        # Every other key in this mapping is a gate NAME mapped to a canonical gate_status, and nothing
        # else. The reasons live in a sibling block (`gate_reasons`) so a reader — or a checker — can treat
        # this mapping uniformly instead of special-casing which values are statuses.
        "gate_note": (
            "`effective_run_authorization` is `passed_by_human` only when a named human's grant validated "
            "against this exact plan, target and composition; nothing here can close it automatically, and "
            "it is NOT written back into the Run Plan, whose own `downstream_authorization` gate stays "
            "`not_started` because the planner granted nothing. `observed_evidence` is derived from the "
            "OBSERVER's per-property dispositions, which stay individually visible beneath it. "
            "`human_review` is derived from `observed_evidence` and never asserted beside it: "
            "`ready_for_human_review` means there is something worth a person's time, and no code here "
            "assigns `passed_by_human` to it. `application` is `not_applicable` because AW-1 HAS no "
            "application path — not because one was skipped."),
    }


def _warnings(observed, refused_assets, write_error):
    out = []
    if write_error:
        out.append("the authorized write did not complete: %s" % write_error)
    for row in refused_assets or []:
        out.append("a referenced local asset was not carried into staging (%s): %s"
                   % (row.get("why"), row.get("ref")))
    for prop in (observed or {}).get("properties") or []:
        if acct.normalise(prop.get("status")) in ("warning", "not_started", "blocked", "evidence_missing"):
            out.append("%s: %s — %s" % (prop.get("property"), prop.get("status"),
                                        " ".join(str(prop.get("status_reason") or "").split())[:200]))
    for finding in (observed or {}).get("accounting_findings") or []:
        out.append("observation accounting: %s" % finding)
    return out


# =====================================================================================================
# the run report (the canonical six sections, separated without blurring)
# =====================================================================================================
def run_report(receipt):
    L = []
    L.append("# Weekly Authoring preview — staged candidate")
    L.append("")
    L.append("## Run identity")
    L.append("")
    L.append("- run: `%s` prepared %s by %s" % (receipt["run_id"], receipt["prepared_on"],
                                                receipt.get("requested_by")))
    L.append("- purpose `%s` · lane `%s` · surface `%s` · authorization `%s`"
             % (receipt["grant"]["purpose"], receipt["grant"]["lane"],
                receipt["grant"]["target_surface"], receipt["grant"]["authorization"]))
    L.append("- plan `%s…` · composition `%s`" % (receipt["plan"]["plan_digest"][:12],
                                                  receipt["plan"]["selected_composition"]))
    L.append("- grant `%s` issued by %s on %s (%s)"
             % (receipt["grant"]["grant_id"], receipt["grant"]["authorized_by"],
                receipt["grant"]["issued_on"], receipt["grant"]["decision_source"]))
    L.append("- candidate lifecycle: **%s** — %s" % (receipt["candidate_lifecycle"],
                                                     receipt["candidate_lifecycle_reason"]))
    L.append("- effective run authorization: **%s** (grant `%s`, issued by %s)"
             % (receipt["effective_run_authorization"]["status"],
                receipt["effective_run_authorization"]["grant_id"],
                receipt["effective_run_authorization"]["authorized_by"]))
    L.append("")
    L.append("## Changed files")
    L.append("")
    L.append("Staging root (the only place this run was authorized to write): `%s`"
             % receipt["staging_writes"]["authorized_staging_root"])
    L.append("")
    for row in receipt["staging_writes"]["files_written"]:
        L.append("- `%s` (%s) sha256 `%s…`" % (row["path"], row["kind"], row["bytes_sha256"][:12]))
    if not receipt["staging_writes"]["files_written"]:
        L.append("- (none)")
    L.append("")
    L.append("Accepted course `%s`: **byte-identical** = %s (%d file(s) hashed before and after)."
             % (receipt["plan"]["course_root"], receipt["accepted_course_unchanged"]["byte_identical"],
                receipt["accepted_course_unchanged"]["course_files_hashed"]))
    L.append("")
    L.append("## Unresolved issues")
    L.append("")
    unresolved = [p for p in (receipt["independent_observation"] or {}).get("properties") or []
                  if acct.normalise(p.get("status")) in ("blocked", "evidence_missing")]
    if unresolved:
        for prop in unresolved:
            L.append("- **%s** is `%s`: %s" % (prop.get("property"), prop.get("status"),
                                               " ".join(str(prop.get("status_reason") or "").split())))
    else:
        L.append("- None. No required observed-evidence obligation is unmet.")
    L.append("")
    L.append("## Warnings")
    L.append("")
    for warning in receipt["unresolved_warnings"] or ["None."]:
        L.append("- %s" % " ".join(str(warning).split()))
    L.append("")
    L.append("## Gates")
    L.append("")
    for name, status in sorted((receipt.get("gates") or {}).items()):
        if name == "gate_note":
            continue
        L.append("- `%s`: **%s**" % (name, status))
    L.append("")
    L.append("%s" % " ".join(str((receipt.get("gates") or {}).get("gate_note")).split()))
    L.append("")
    L.append("## Human-reserved decisions")
    L.append("")
    for decision in receipt["human_reserved_decisions"]:
        L.append("- %s" % decision)
    L.append("")
    L.append("%s" % receipt["not_approved"])
    return "\n".join(L)


# =====================================================================================================
# the human-facing surface
# =====================================================================================================
def render(receipt):
    L = []
    L.append("WEEKLY AUTHORING PREVIEW  (one grant · one candidate · outside the course)")
    L.append("  plan      : %s  -> %s" % (receipt["plan"]["target_page"], receipt["plan"]["intent"]))
    L.append("  selection : %s%s  (%s)" % (receipt["plan"]["page_construction"],
                                           ("  + " + ", ".join(receipt["plan"]["emphasis"]))
                                           if receipt["plan"]["emphasis"] else "",
                                           receipt["plan"]["selected_by"]))
    L.append("  grant     : %s issued by %s on %s" % (receipt["grant"]["grant_id"],
                                                      receipt["grant"]["authorized_by"],
                                                      receipt["grant"]["issued_on"]))
    L.append("  staged in : %s" % receipt["staging_writes"]["authorized_staging_root"])
    L.append("")
    L.append("COURSE CONTEXT READ (read-only)")
    for row in receipt["course_context_read"]["files_read"][:6]:
        L.append("  %-9s %s  %s…" % (row["role"], row["path"], str(row["source_digest"])[:12]))
    extra = len(receipt["course_context_read"]["files_read"]) - 6
    if extra > 0:
        L.append("  ... and %d more sibling week(s)" % extra)
    L.append("")
    L.append("WHAT WAS STAGED")
    for row in receipt["staging_writes"]["files_written"]:
        L.append("  %s  (%s)" % (row["path"], row["kind"]))
    diff = receipt["difference"]
    L.append("  +%d/-%d lines against the accepted page; %d source line(s) preserved"
             % (diff["lines_added"], diff["lines_removed"], diff["source_body_lines_preserved"] or 0))
    L.append("  course-informed: %s (differs from the same supplement composed generically)"
             % diff["course_context_influence"]["differs_from_generic_counterfactual"])
    L.append("")
    L.append("INDEPENDENT FINDINGS (the observer's, not the writer's)")
    for prop in (receipt["independent_observation"] or {}).get("properties") or []:
        status = acct.normalise(prop["status"])
        # `not_applicable` is an honest disposition, not a finding, and marking it like one would train a
        # reader to skim past the marker that matters.
        mark = "ok " if status in acct.PASSING else ("-- " if status == "not_applicable" else "!! ")
        L.append("  %s%-28s %s" % (mark, prop["property"], prop["status"]))
    L.append("")
    L.append("LIFECYCLE: %s  (process position only — it carries no verdict)"
             % receipt["candidate_lifecycle"])
    L.append("  %s" % " ".join(str(receipt["candidate_lifecycle_reason"]).split()))
    L.append("GATES")
    L.append("  observed evidence     : %s" % receipt["gates"]["observed_evidence"])
    L.append("  human review          : %s%s"
             % (receipt["gates"]["human_review"],
                "   <- a person may now read this" if is_ready(receipt) else ""))
    L.append("  run authorization     : %s (%s)" % (receipt["gates"]["effective_run_authorization"],
                                                    receipt["effective_run_authorization"]["grant_id"]))
    L.append("  %s" % " ".join(str(receipt["gate_reasons"]["observed_evidence"]).split())[:150])
    L.append("  grant exercise        : %s (single-use spent: %s)"
             % (receipt["grant_exercise"]["outcome"], receipt["grant_exercise"]["single_use_spent"]))
    L.append("  accepted course       : byte-identical = %s (%d file(s) hashed)"
             % (receipt["accepted_course_unchanged"]["byte_identical"],
                receipt["accepted_course_unchanged"]["course_files_hashed"]))
    L.append("")
    L.append("  SELECTION != AUTHORIZATION.  AUTHORIZATION != EXECUTION.")
    L.append("  EXECUTION != ACCEPTANCE.     ACCEPTANCE != APPLICATION.")
    L.append("")
    L.append("THE OPERATION STOPS HERE FOR HUMAN REVIEW. There is no path from this candidate into the")
    L.append("course, and no promotion, publication, deployment, release, or LMS capability is reachable.")
    return "\n".join(L)


def save(receipt, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(receipt, fh, sort_keys=False, allow_unicode=True, width=110, default_flow_style=False)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--request", required=True, help="a weekly_authoring_preview_request YAML file")
    ap.add_argument("--emit-receipt", default=None, help="write the receipt here (never inside the course)")
    ap.add_argument("--emit-report", default=None, help="write the run report here")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    with io.open(a.request, encoding="utf-8") as fh:
        request = yaml.safe_load(fh) or {}
    # The output paths are checked BEFORE the run, not after. Checking afterwards would refuse the write of
    # a receipt for a run that had already happened and already spent its grant — a refusal that arrives
    # too late to refuse anything, and that leaves the operator with a completed run and no record of it.
    try:
        plan = rp.load(str(_require(request, "plan_ref")))
        course = os.path.realpath(os.path.abspath(str((plan.get("request") or {}).get("course_root") or "")))
        for target in (a.emit_receipt, a.emit_report):
            if target and os.path.realpath(os.path.abspath(target)).startswith(course + os.sep):
                print("REFUSED: an output path lies inside the accepted course", file=sys.stderr)
                return 2
        receipt = execute(request, plan=plan)
    except (PreviewError, agrant.GrantError, rp.RunPlanError, art.AuthoringRuntimeError) as e:
        print("PREVIEW REFUSED: %s" % e, file=sys.stderr)
        print("The grant remains UNUSED unless a settled exercise record says otherwise.", file=sys.stderr)
        return 2
    if a.emit_receipt:
        save(receipt, a.emit_receipt)
    if a.emit_report:
        os.makedirs(os.path.dirname(os.path.abspath(a.emit_report)) or ".", exist_ok=True)
        with io.open(a.emit_report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(run_report(receipt) + "\n")
    if not a.quiet:
        print(render(receipt))
    # Exit 0 means the operation COMPLETED and reported honestly — never that the candidate is adequate.
    # A run whose authorized write did not complete exits non-zero, because a partial artifact reported
    # through a zero exit is the one shape an operator would read as success.
    if receipt["candidate_lifecycle"] != STAGED:
        print("The authorized write did not complete; see the receipt's staging_writes.write_error.",
              file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
