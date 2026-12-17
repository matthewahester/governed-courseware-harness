"""The approval summary, in plain language with one question: the source lines, the current setup, the
offering's open topics and provenance, the approval id and template, and the immutable writer of a
digest-scoped plan artifact.

Moved verbatim from scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name defined
here back, so callers keep reaching it there.
"""
from __future__ import annotations

import io
import re
import yaml

import _authoring_runtime as art
import check_course_draft_approval_structure as appr_check
import _course_draft_labs as labs

from _gch.course_draft.common import _refuse
from _gch.course_draft.student_wording import _plan_wording


APPROVAL_SCHEMA = appr_check.SCHEMA

APPROVAL_QUESTION = appr_check.APPROVAL_QUESTION

# Plain-language labels for artifact families: the approval summary never shows a raw family id when a
# label exists (a plan family entry may also carry its own `label`, which wins).
FAMILY_LABELS = {"weekly_notes": "weekly unit notes", "instructional_labs": "labs"}


# =====================================================================================================
# THE APPROVAL SUMMARY — plain language, one question, no machine vocabulary
# =====================================================================================================
# Plain-language labels for the recognized baseline modifiers; the raw id follows in parentheses so the
# plan record and the summary stay cross-readable without the label hiding the recorded fact.
MODIFIER_LABELS = {
    "stats_visual_intensive": "statistics / visually intensive material",
    "hybrid_studio_supported": "two-hour hybrid / studio-supported delivery",
}

_DELIVERY_LABELS = {
    "standard_three_credit": "a standard three-credit lecture course",
    "two_hour_hybrid": "a two-hour hybrid course",
    "studio_supported": "a studio-supported course",
    "other": "a non-standard delivery form",
}


def _family_label(entry):
    label = str((entry or {}).get("label") or "").strip()
    if label:
        return label
    fid = str((entry or {}).get("family_id") or "")
    return FAMILY_LABELS.get(fid, fid)


def _source_line(source):
    """One plain-language summary line for one structured open source — honest about what is and is
    not verified; an unverified fact is shown as a qualification, never restated as open."""
    title = str(source.get("title") or "an open source")
    author = str(source.get("author_or_org") or "").strip()
    role = str(source.get("role") or "").strip().replace("_", " ")
    access = str(source.get("access_status") or "")
    license_block = source.get("license") or {}
    label = str(license_block.get("label") or "licence unstated")
    status = str(license_block.get("status") or "unstated")
    head = "%s%s — %s" % (title, (" (%s)" % author) if author else "", role or "supporting source")
    if access == "open_verified" and status == "verified":
        tail = "openly available, %s (checked %s)" % (label, license_block.get("verified_on"))
    elif access == "local_only":
        tail = "provided locally with the course; %s (%s)" % (label, status)
    else:
        tail = "availability and licence not yet checked (%s, %s)" % (label, status)
    return "- %s. %s." % (head, tail)


def _summary_source_phrases(source):
    """(access, licence) for one source, stated separately, for a plan whose presentation carries student wording:
    what was checked says so, what was only stated says that, and a licence is called checked only when verified."""
    access = str(source.get("access_status") or "")
    licence = source.get("license") or {}
    label = " ".join(str(licence.get("label") or "").split())
    status = str(licence.get("status") or "")
    access_text = {"open_verified": "access checked as openly available",
                   "local_only": "provided locally with the course"}.get(access, "access not yet checked")
    if status == "verified":
        licence_text = "licence %s, checked %s" % (label or "unstated", licence.get("verified_on"))
    elif status == "declared" and label:
        licence_text = "licence stated as %s, not yet confirmed" % label
    else:
        licence_text = ("licence %s, not yet confirmed" % label) if label else "licence not yet confirmed"
    return access_text, licence_text


def _wording_setup_lines(resolved):
    """The 'Site appearance' lines that say which student presentation the plan selects, so the approval is given
    knowingly. Empty for a plan whose presentation declares no student wording."""
    wording = _plan_wording(resolved)
    if wording.get("presentation") == "offering":
        return ["- Presentation: the current offering. Students see the term, its dates in words, and the delivery "
                "mode in words, but no meeting days, times, or number or length of meetings, because one site can "
                "serve several sections; in their place the site says: \"%s\" Each source line says separately "
                "whether its access and its licence were checked." % wording.get("section_meetings")]
    if wording.get("presentation") == "reference":
        return ["- Presentation: a course reference, not a current offering. Students see no term, dates, meeting "
                "times, delivery mode, or calendar year anywhere on the site, which says so in these words: \"%s\""
                % wording.get("statement"),
                "- The term and dates below stay in this plan and its private records; the reference site shows none "
                "of them, and each source line says separately whether its access and its licence were checked."]
    return []


CURRENT_SETUP_HEADING = "## Current setup — change anything below before I build"

_KERNEL_PARENTHETICAL_RX = re.compile(r"\s*\((?:[^()]*\bkernel\b[^()]*)\)", re.I)


def _human_label(text, fallback=""):
    """A profile's HUMAN-FACING name for the intake: the record's title with any internal version
    parenthetical dropped. The intake is a conversation with the course owner, not a record dump, so
    kernel versions, profile ids, and digests never reach it."""
    value = " ".join(str(text or "").split())
    if not value:
        return fallback
    return _KERNEL_PARENTHETICAL_RX.sub("", value).strip() or fallback


_OFFERING_OPEN_TOPICS = ("Still open, not blocking this plan", "Not produced by this draft")


def _offering_rows(resolved):
    return [r for r in ((resolved.get("offering_binding") or {}).get("provenance") or []) if isinstance(r, dict)]


def _offering_open_lines(resolved, each_row=False):
    """For a plan bound to a saved syllabus reading: what the syllabus asks for that this draft does not produce, and
    the open questions that do not block it, plainly. Bullets, so a question's own wording is never a second ask.
    Requirements whose lines read the same take one line with their count; `each_row` gives the form used before
    2026-12-15, one line for each, by which prepare_plan recognizes a summary written then."""
    rows = [r for r in _offering_rows(resolved) if r.get("topic") in _OFFERING_OPEN_TOPICS]
    if not rows:
        return ["- Other syllabus material: the saved reading records nothing this draft leaves out and no open "
                "question; it is only as complete as that reading."]
    lines, out = [_offering_row_line(r) for r in rows], []
    if each_row:
        return lines
    for line in lines:
        count = lines.count(line)
        if count > 1 and ": a syllabus requirement" in line:
            line = line.replace(": a syllabus requirement", ": %d syllabus requirements" % count, 1)
            if line in out:
                continue
        out.append(line)
    return out


def _offering_row_line(row):
    text = str(row.get("text") or "").rstrip()
    return "- %s: %s" % (row.get("topic"), text if text.endswith(("?", "!", ".")) else text + ".")


def _offering_provenance_lines(resolved):
    """For a plan bound to a saved syllabus reading: where each consequential value came from, in plain words."""
    lines = ["", "## Where each setting came from", "",
             "- Apart from what this run supplied (the plan id, the target folder, and each lab's own details), "
             "everything in this plan comes from one saved reading of the syllabus: facts it states (quoted briefly), "
             "my readings of it, the starting configuration you chose for this course, and your decisions."]
    lines += [_offering_row_line(r) for r in _offering_rows(resolved) if r.get("topic") not in _OFFERING_OPEN_TOPICS]
    lines.append("- Changing any of this means a new revision of that reading and a fresh approval of the plan.")
    return lines


def _current_setup_lines(resolved, each_open_row=False):
    """The plain-language intake: what is actually resolved, in the five groups a human changes.

    Concrete values only — no profile id, control id, modifier id, digest, receipt term, kernel
    version, or governance vocabulary. Everything here is derived from the resolved plan, so what the
    human reads is exactly what the run will use.
    """
    course = resolved.get("course") or {}
    facts = resolved.get("syllabus_facts") or {}
    calendar = facts.get("calendar") or {}
    site = resolved.get("site_presentation") or {}
    identity = resolved.get("presentation_identity") or {}
    scope = (resolved.get("production_scope") or {}).get("default") or {}
    exceptions = (resolved.get("production_scope") or {}).get("per_unit_exceptions") or {}
    baseline = resolved.get("instructional_baseline") or {}
    posture = resolved.get("source_posture") or {}
    units = resolved.get("units") or []

    lines = [CURRENT_SETUP_HEADING, "", "### 1. Site appearance", ""]
    appearance = site.get("style_label") or _human_label(site.get("display_title"), "the standard course-site appearance")
    lines.append("- Appearance: **%s**." % appearance)
    if site.get("appearance_description"):
        lines.append("- What that looks like: %s" % site["appearance_description"])
    if site.get("palette_summary"):
        lines.append("- Colour: %s." % site["palette_summary"])
    if site.get("typography_summary"):
        lines.append("- Type: %s." % site["typography_summary"])
    if identity.get("logo_alt"):
        lines.append("- Course mark: the course icon sits in the top bar, described to a screen reader "
                     "as \"%s\"." % identity["logo_alt"])
    else:
        lines.append("- Course mark: none selected, so the top bar shows the course name as text.")
    if identity.get("hero_alt"):
        lines.append("- Front page: the wide course banner, then the course name as real selectable "
                     "text with a one-line description under it. The banner is described to a screen "
                     "reader as \"%s\"" % identity["hero_alt"])
    else:
        lines.append("- Front page: a text banner carrying the course name and a one-line description; "
                     "no course artwork is selected.")
    lines.append("- Reading aids: lesson pages carry a contents list on the right; the front page "
                 "uses a wide banner without that rail. Headings are linkable, scrolling is smooth, "
                 "and outside links open in a new window.")
    if identity.get("attribution"):
        lines.append("- Footer: three parts — the year and %s beside the course name, a link to the "
                     "course family home, and a note that this is a draft site."
                     % identity["attribution"])
    else:
        lines.append("- Footer: the year and course name, and a note that this is a draft site.")
    reference = identity.get("style_reference_url") or ""
    reference_label = identity.get("style_label") or ""
    if reference and reference_label:
        lines.append("- Modelled on: [%s](%s)." % (reference_label, reference))
    elif reference_label:
        lines.append("- Modelled on: %s." % reference_label)
    lines += _wording_setup_lines(resolved)

    lines += ["", "### 2. Course organization", ""]
    lines.append("- %d units, %s, running %s to %s." % (len(units), facts.get("term"),
                                                        calendar.get("start_date"),
                                                        calendar.get("end_date")))
    lines.append("- Meeting pattern: %s." % facts.get("meeting_pattern"))
    top = list(site.get("navbar_sections") or [])
    left = list(site.get("sidebar_sections") or [])
    included = list(site.get("sections_included") or [])
    if top and left:
        # The two menus, stated separately, so the human reads where each name will appear.
        overview = str(site.get("sidebar_overview_label") or "").strip()
        lines.append("- Top of every page: %s." % ", ".join(top))
        left_text = " and ".join(left) if len(left) == 2 else ", ".join(left)
        lines.append("- Down the left: %s." % left_text)
        if overview and labs.plan_has_labs(resolved):
            lines += labs.navigation_lines(resolved, overview)
        elif overview:
            lines.append("- Under Notes: %s, then all %d units in order."
                         % (overview, len(units)))
            lines.append("- Under Resources: %s only, for now — one page listing the readings and "
                         "tools. More pages appear there only if this course later has them."
                         % overview)
    elif included:
        lines.append("- Pages the site will carry: %s (the unit notes list every one of the %d units)."
                     % (", ".join(included), len(units)))
    omitted = list(site.get("sections_omitted") or [])
    if omitted:
        lines.append("- Deliberately absent: %s."
                     % "; ".join("no %s section, because %s" % (o.get("label"), o.get("reason"))
                                 for o in omitted))
    elif "sections_omitted" in site:
        lines.append("- Deliberately absent: nothing optional is being left out.")
    if top and left and "offering_binding" not in resolved:
        # Stated positively so the human is not left wondering where the usual course-site sections
        # went: this kernel produces none of them, so none is advertised.
        lines.append("- No activities, assignments, or projects sections: this plan carries no such "
                     "material, and nothing empty is created.")
    if "offering_binding" in resolved:
        # A plan bound to a saved syllabus reading says what the syllabus asks for that this draft does not produce,
        # and what is still open, instead of claiming the plan carries no such material (design section 1).
        lines += _offering_open_lines(resolved, each_row=each_open_row)

    lines += ["", "### 3. Teaching depth", ""]
    prose = scope.get("prose_words") or ["?", "?"]
    visuals = scope.get("meaning_bearing_visuals") or ["?", "?"]
    depth = []
    depth.append("- About %s to %s words of teaching prose in each ordinary unit."
                 % (prose[0], prose[1]))
    depth.append("- At least %s complete worked example per unit, normally %s including one that "
                 "transfers the same reasoning to a new setting."
                 % (scope.get("worked_examples_floor"), scope.get("worked_examples_target")))
    depth.append("- %s to %s meaningful figures or other representations per unit."
                 % (visuals[0], visuals[1]))
    for modifier in baseline.get("modifiers") or []:
        label = MODIFIER_LABELS.get(str(modifier.get("modifier_id") or ""), "a course-specific adjustment")
        depth.append("- Adjusted for %s: %s"
                     % (label, " ".join(str(modifier.get("reason") or "").split()).rstrip(".") + "."))
    for uid, adjusted in sorted(exceptions.items()):
        unit_title = next((str(u.get("title")) for u in units if str(u.get("unit_id")) == uid), uid)
        depth.append("- %s runs on its own targets: about %s to %s words and %s to %s figures."
                     % (unit_title, (adjusted.get("prose_words") or ["?", "?"])[0],
                        (adjusted.get("prose_words") or ["?", "?"])[1],
                        (adjusted.get("meaning_bearing_visuals") or ["?", "?"])[0],
                        (adjusted.get("meaning_bearing_visuals") or ["?", "?"])[1]))
    lines += labs.depth_lines(resolved, depth) if labs.plan_has_labs(resolved) else depth
    lines.append("- These are targets for how much gets written, not judgments about whether the "
                 "teaching is any good; reading the draft stays with you.")

    lines += ["", "### 4. Sources and access", ""]
    worded_sources = bool(_plan_wording(resolved))
    for source in posture.get("open_sources") or []:
        title = str(source.get("title") or "an open source")
        role = str(source.get("role") or "supporting source").replace("_", " ")
        access = str(source.get("access_status") or "")
        licence = source.get("license") or {}
        if worded_sources:
            lines.append("- %s — %s; %s; %s." % ((title, role) + _summary_source_phrases(source)))
            continue
        if access == "open_verified" and str(licence.get("status") or "") == "verified":
            state = "checked as openly available, %s" % licence.get("label")
        elif access == "local_only":
            state = "provided locally with the course"
        else:
            state = "not yet checked for availability or licence terms"
        lines.append("- %s — %s; %s." % (title, role, state))
    if not (posture.get("open_sources") or []):
        lines.append("- No supporting open sources are recorded.")
    lines.append("- Cost to students: none. Everything a student needs is on the course site.")
    lines.append("- The LMS stays authoritative for section logistics and graded details; nothing here "
                 "changes that.")

    lines += ["", "### 5. Output behavior", ""]
    lines.append("- Built into this folder on this machine: %s" % resolved.get("target_root"))
    lines.append("- A local preview of the site is built in the same step, with code execution "
                 "switched off.")
    lines.append("- Nothing is published, uploaded, deployed, or written to the LMS.")
    lines += ["", "Everything above is a setting, not a decision already taken: say what you would "
                  "like changed and I will redo this list before anything is created.", ""]
    return lines


def _approval_id_for(resolved, digest):
    stem = str(resolved.get("plan_id") or "plan").replace("cdp-", "", 1).casefold()
    stem = re.sub(r"[^a-z0-9.-]+", "-", stem).strip("-.") or "plan"
    return "cda-%s-%s" % (stem[:60], digest[:8])


def _approval_template_record(resolved, digest, summary_sha):
    return {
        "schema_type": APPROVAL_SCHEMA,
        "approval_id": _approval_id_for(resolved, digest),
        "approved_by": "",
        "recorded_by": "",
        "decision_source": "direct_human_approval",
        "approved_on": "",
        "approval_question": APPROVAL_QUESTION,
        "response": "",
        "course": (resolved.get("course") or {}).get("title"),
        "plan_ref": None,
        "plan_digest": digest,
        "summary_ref": None,
        "summary_sha256": summary_sha,
        "target_root": resolved.get("target_root"),
        "scope": appr_check.SCOPE,
        "covers": list(appr_check.COVERS),
        "grants_no_authority": {k: False for k in appr_check.NO_AUTHORITY_KEYS},
        "template_note": "human-authority fields are deliberately unfilled; until a human decision "
                         "fills approved_by / recorded_by / approved_on / response, this file is "
                         "refused as an approval",
    }


def _write_scoped(text_or_record, path, what, *, as_yaml):
    """Write one digest-scoped plan artifact IMMUTABLY: an existing identical file is recognized, an
    existing different file refuses (a changed plan gets a new digest scope, never an overwrite).
    The artifacts also bind the plan FILE's name (plan_ref), so a renamed-but-identical plan file
    refuses here with different template bytes — the refusal message says so rather than implying a
    content change."""
    if art._is_link_like(path):
        _refuse("%s path %s is a symlink or junction — a plan artifact is written to a regular file "
                "in the session-owned input root, never through a link" % (what, path.name))
    if as_yaml:
        buffer = io.StringIO()
        yaml.safe_dump(text_or_record, buffer, sort_keys=False, allow_unicode=True)
        payload = buffer.getvalue()
    else:
        payload = str(text_or_record).rstrip() + "\n"
    if path.exists():
        with io.open(str(path), encoding="utf-8") as fh:
            existing = fh.read()
        if existing == payload:
            return False
        _refuse("%s already exists at %s with different content — plan artifacts are immutable and "
                "digest-scoped, and they also bind the plan file's own name; a changed plan (or the "
                "same plan under a renamed file) takes new artifacts, and nothing here overwrites "
                "what a human may already have read" % (what, path.name))
    path.parent.mkdir(parents=True, exist_ok=True)
    with io.open(str(path), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    return True
