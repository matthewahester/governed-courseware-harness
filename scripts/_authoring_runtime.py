#!/usr/bin/env python3
"""Bounded v3 Authoring runtime.

This module is deliberately separate from the Polish toolkit.  It turns a
human-authorized, draft-only request into a new local course candidate and
the contract-shaped records that describe it.  It never deploys, publishes,
pushes, or writes an LMS surface.

The runtime is intentionally small: it supports the four existing Authoring
operations, uses the bounded resolver without changing it, writes only below
an explicit target root, and emits evidence rather than certification.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# Existing v3 checks are the authoritative record-level guards.  The runtime
# composes them; it does not recreate competing policy logic.
import _check_accounting as acct  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)
import check_accessibility_static_lint as accessibility_lint  # noqa: E402
import check_course_brief_structure as course_brief_check  # noqa: E402
import check_course_shell_structure as shell_check  # noqa: E402
import check_derived_model_charter_consistency as model_check  # noqa: E402
import check_public_assessment_outline_structure as outline_check  # noqa: E402
import check_public_boundary_scan as public_boundary_check  # noqa: E402
import check_public_page_structure as page_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import check_source_authority_map_structure as source_check  # noqa: E402
import check_synthetic_rich_course_manifest as rich_manifest_check  # noqa: E402
import check_template_conformance as template_conformance  # noqa: E402
import check_template_profile_application as profile_application_check  # noqa: E402
import check_executable_claims_evidence as executable_claims_check  # noqa: E402
import check_visual_argument_plan as visual_argument_check  # noqa: E402
import check_visual_decision_summary as visual_summary_check  # noqa: E402
import check_visual_plan_structure as visual_check  # noqa: E402
import check_week_visual_links as week_visual_links_check  # noqa: E402
import _artifact_observation as artifact_observation  # noqa: E402
import check_page_observed_visual_evidence as visual_evidence_check  # noqa: E402
import check_page_observed_anatomy as observed_anatomy_check  # noqa: E402
import _observed_expectations as observed_expectations  # noqa: E402
import check_week_plan_structure as week_check  # noqa: E402
from _boundary_terms import PUBLIC_RENDER_SEGMENTS  # noqa: E402
from _key_free_draft_safety import normalize_visible_text, unsafe_visible_markup_match  # noqa: E402
import polish_resolver as resolver  # noqa: E402


APPROVED_OPERATIONS = {
    "intake_diagnose": "runbook:intake:intake_diagnose",
    "author_course_shell": "runbook:authoring:author_course_shell",
    "author_public_assessment_outline": "runbook:authoring:author_public_assessment_outline",
    "author_week_slice": "runbook:authoring:author_week_slice",
}
AUTOMATION_MARKERS = {
    "agent", "automation", "automated", "bot", "engine", "model", "runtime", "script", "system",
}
PRIVATE_KEY_RX = re.compile(
    r"(answers?[\s_-]?keys?|correct[\s_-]?(?:answers?|options?|choices?|responses?)|expected[\s_-]?(?:answers?|result|responses?)|"
    r"mark(?:ing)?[\s_-]?scheme|worked[\s_-]?solutions?|rubrics?|point[\s_-]?value|due[\s_-]?date|"
    r"secure[\s_-]?(?:exam|variant)|(?:^|[\s_-])lms(?:$|[\s_-])|gradebook|submission[\s_-]?url)",
    re.I,
)
# Public Authoring may contain pedagogic prose, including worked examples, but
# it must not accept an assessment key or a labelled answer/solution as input
# to a public candidate.  Label forms avoid rejecting an ordinary instruction
# such as "answer each prompt" while closing the direct-leak path.
PRIVATE_VALUE_RX = re.compile(
    r"(?:answers?\s*(?:keys?|sheets?)|correct\s*answers?|model\s*answers?|worked\s*solutions?|"
    r"grading\s*(?:keys?|rubrics?)|\brubrics?\b|"
    r"(?:correct\s*(?:options?|choices?|responses?)|expected\s*(?:answers?|result|responses?)|mark(?:ing)?\s*scheme)\s*(?:is\b|:|=|<-|[-\u2010-\u2015]+)|"
    r"point\s*value|due\s*date|"
    r"secure\s*(?:exam|variant)|gradebook|submission\s*(?:url|contract)|"
    r"\bdue\s*(?::|=)\s*\S|\b(?:score|points?|pts)\s*(?::|=)\s*\d+|\b\d+\s*(?:points?|pts)\b|"
    r"\b(?:answers?|solutions?|keys?)\s*(?:is\b|:|=|<-|[-\u2010-\u2015]+))",
    re.I,
)
# "Solutions" is also a chemistry topic. A unit title such as "Solutions: Concentration" names one, and the
# label form above reads it as the start of an answer. The exemption is the TITLE, never the word: the caller
# names the titles (the plan's units, or a page's own H1), a title counts as a topic only when it goes on in
# words, carries no digit or equals sign, and names nothing an answer key is written for, and the same words
# anywhere else on the page are read as before (CURR-HARNESS-V1-FINAL-TIDY-001).
_TOPIC_LABEL_RX = re.compile(r"\bsolutions\s*(?::|[-\u2010-\u2015]+)\s*(?=[A-Za-z]{2})", re.I)
_ANSWER_KEY_TITLE_RX = re.compile(
    r"\b(?:answers?|assignments?|chapters?|even|exams?|exercises?|finals?|homeworks?|hw|keys?|midterms?|odd|"
    r"practice|problems?|questions?|quiz(?:zes)?|reviews?|sections?|see|selected|tests?|units?|weeks?|"
    r"worksheets?)\b", re.I)


def is_topic_title(title):
    """True when one title uses "Solutions:" for the subject, not for a set of answers."""
    text = " ".join(str(title or "").split())
    label = _TOPIC_LABEL_RX.search(text)
    if not label or re.search(r"[0-9=]", text) or _ANSWER_KEY_TITLE_RX.search(text):
        return False
    if not re.search(r"[A-Za-z]{3}", text[label.end():]):
        return False
    return not PRIVATE_VALUE_RX.search(text[:label.start()] + "Solutions " + text[label.end():])


def private_value_match(text, topic_titles=()):
    """PRIVATE_VALUE_RX over one text, after setting aside exact topic titles. A title that runs on into a
    value ("Solutions: Concentration = 0.5 M") is not set aside."""
    text = str(text or "")
    for title in sorted({str(t or "") for t in topic_titles if is_topic_title(t)}, key=len, reverse=True):
        for form in {title, normalize_visible_text(title)}:
            body = r"\s+".join(re.escape(word) for word in form.split())
            text = re.sub(r"(?<!\w)%s(?!\w)(?!\s*(?:is\b|=|<-|:?\s*\d))" % body, "topic title", text)
    return PRIVATE_VALUE_RX.search(text)


# The bounded renderer consumes only generated local text and its fixed local
# stylesheet. Quarto/Pandoc include shortcodes, hook-like directives, and any
# embedded resource can read outside that candidate or make a render/view
# depend on a remote service. This first local-render vertical therefore has no
# user-supplied asset/embed mechanism; normal hyperlink prose is still allowed.
UNSAFE_RENDER_SOURCE_RX = re.compile(
    r"(?:\{\{[<%]|^\s*(?:include(?:-(?:before|after)-body|-(?:in-header))?|filters?|lua[-_]?filter|"
    r"metadata[-_]?files?|profile|resource[-_]?path|bibliography|csl|citation-abbreviations)\s*:|"
    r"<!--[\s\S]*?-->|</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)|javascript\s*:|"
    r"!\s*\[[^\]]*\]|"
    r"\]\(\s*(?:\.\.?[\\/]|file:|[A-Za-z]:[\\/]|/)|"
    r"<\s*(?:img|audio|video|source|object|embed|link|svg|image)\b|"
    r"url\s*\()",
    re.I | re.M,
)
# The compiler may emit this one image form after the manifest checker has
# hash-checked an inert local SVG.  Request prose still passes through the
# stricter UNSAFE_RENDER_SOURCE_RX unchanged; this exception is only for the
# generated candidate checker and only for sibling assets/ SVGs.
SAFE_GENERATED_ASSET_IMAGE_RX = re.compile(
    r"!\[[^\]\r\n]{1,240}\]\(\.\./assets/[a-z0-9][a-z0-9_-]{0,95}\.svg\)", re.I,
)
SAFE_GENERATED_LOCAL_LINK_RX = re.compile(
    r"!?\[[^\]\r\n]{1,240}\]\((?:\.\./(?:assets/[a-z0-9][a-z0-9_-]{0,95}\.svg|labs/[a-z0-9][a-z0-9-]{0,63}\.qmd|"
    r"notes/[a-z0-9][a-z0-9-]{0,63}\.qmd|resources\.qmd|assessment-outline\.qmd)|[a-z0-9][a-z0-9-]{0,63}\.qmd)\)", re.I,
)
UNSAFE_AUTHORING_TARGET_SEGMENTS = frozenset(PUBLIC_RENDER_SEGMENTS) | {
    "lms", "lms_export", "lms_exports", "rendered_site", "assessment_production",
}
UNSAFE_AUTHORING_TARGET_TOKENS = {re.sub(r"[^a-z0-9]+", "", value.casefold())
                                  for value in UNSAFE_AUTHORING_TARGET_SEGMENTS} | {
    "publicsite", "siteoutput", "renderedsite", "lmsexport", "lmsexports",
}
LMS_TARGET_TOKENS = {
    "lms", "lmsstage", "lmsstaging", "lmsexport", "lmsexports",
    "canvas", "canvasexport", "canvasexports", "canvasimport", "canvasimports", "canvasstaging",
    "blackboard", "blackboardexport", "blackboardexports", "blackboardstaging",
    "moodle", "moodleexport", "moodleexports", "moodlestaging",
    "gradebook", "gradebooks", "brightspace", "brightspaceexport", "brightspaceexports", "d2l", "d2lexport", "d2lexports",
}
GENERATED_STYLESHEET = "body { max-width: 78rem; }\n"
AUTHORING_RUNTIME_LIMITATIONS = (
    "No mathematical/statistical correctness claim.",
    "No accessibility conformance claim.",
    "No source-legality claim.",
    "No release, publish, deployment, or LMS authority.",
)
LOCAL_RENDER_EVIDENCE_LIMITATIONS = (
    "No correctness claim.",
    "No accessibility conformance claim.",
    "No source-legality claim.",
    "No publication, deployment, release, or LMS action.",
)
LOCAL_RENDER_EVIDENCE_FIELDS = frozenset({
    "schema_type", "surface", "source_root", "output_root", "quarto_version",
    "quarto_executable", "quarto_executable_sha256", "command", "output_promotion",
    "code_execution", "source_digest", "output_digest", "source_files", "output_files",
    "posture", "limitations",
})

# The resolver pins generic template-profile descriptors.  The bounded
# Authoring executor is the consumer that turns the three supported public
# shapes into generated artifacts.  Keep this mapping deliberately small:
# adding a new profile kind requires an explicit compiler and evidence path,
# rather than allowing a selected profile to become documentation-only.
AUTHORING_TEMPLATE_KINDS = {
    "intake_diagnose": None,
    "author_course_shell": "site_layout",
    "author_public_assessment_outline": "assessment_layout",
    "author_week_slice": "page_anatomy",
}
PROFILE_APPLICATION_SCHEMA = "template_profile_application"

# The bounded Quarto compiler has a finite, public-safe navigation vocabulary.
# A site-layout profile may reorder or omit these sections and supplies their
# display labels, but may not invent an arbitrary output path.  The labs
# family is deliberately compiler-owned: a profile may expose its index, while
# a wholly synthetic rich-course manifest supplies only the bounded leaf
# routes beneath it.
SITE_SECTION_ROUTES = {
    "home": "index.qmd",
    "syllabus": "syllabus.qmd",
    "schedule": "schedule.qmd",
    "notes": "notes/index.qmd",
    "labs": "labs/index.qmd",
    "resources": "resources.qmd",
}
SITE_SECTION_LABELS = {
    "home": "Home",
    "syllabus": "Syllabus",
    "schedule": "Schedule",
    "notes": "Notes",
    "labs": "Labs",
    "resources": "Resources",
}
PROFILE_MATH_RENDERING = {
    "mathml_live_text": "mathml",
}


class AuthoringRuntimeError(RuntimeError):
    """A refusal that leaves no partial final course tree."""


def generated_qmd_unsafe_match(text):
    """Return unsafe generated-QMD syntax after removing one owned SVG form."""
    return UNSAFE_RENDER_SOURCE_RX.search(SAFE_GENERATED_LOCAL_LINK_RX.sub("", str(text)))


def _is_link_like(path: Path):
    """Treat Windows junctions exactly like symlinks at containment seams.

    Path.is_junction exists only on Python 3.12+. Where it is absent this falls back to the
    reparse-point bit in the lstat result rather than silently degrading to symlink-only detection —
    a containment seam that cannot see junctions is a seam that does not hold.
    """
    try:
        junction = getattr(path, "is_junction", None)
        if junction is not None:
            return path.is_symlink() or bool(junction())
        if path.is_symlink():
            return True
        attributes = getattr(os.lstat(str(path)), "st_file_attributes", None)
        reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        return bool(attributes is not None and attributes & reparse)
    except OSError:
        return True


def load_yaml(path: Path):
    try:
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as e:
        raise AuthoringRuntimeError("cannot read YAML record %s: %s" % (path, e)) from e
    if not isinstance(data, dict):
        raise AuthoringRuntimeError("request is not a YAML mapping: %s" % path)
    return data


def dump_yaml(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def write_text(text: str, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def _resolve_under(root: Path, value: str | Path, label: str, *, must_exist: bool = False) -> Path:
    """Resolve a relative path and refuse traversal, absolute paths, and symlink escape."""
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise AuthoringRuntimeError("%s must be a non-empty relative path" % label)
    raw = Path(str(value))
    if raw.is_absolute():
        raise AuthoringRuntimeError("%s must be relative to its declared root, not absolute: %s" % (label, value))
    if ".." in raw.parts:
        raise AuthoringRuntimeError("%s contains a traversal segment: %s" % (label, value))
    root = root.resolve()
    candidate = (root / raw).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as e:
        raise AuthoringRuntimeError("%s escapes its declared root: %s" % (label, value)) from e
    if must_exist and not candidate.exists():
        raise AuthoringRuntimeError("%s does not exist under its declared root: %s" % (label, value))
    return candidate


def _substantive(value, minimum_words=3):
    return len([part for part in re.split(r"\W+", str(value or "")) if part]) >= minimum_words


def _scan_forbidden_private_keys(node, where="request"):
    if isinstance(node, dict):
        for key, value in node.items():
            if PRIVATE_KEY_RX.search(normalize_visible_text(key)):
                raise AuthoringRuntimeError("public Authoring input carries forbidden private/graded field %r at %s"
                                            % (key, where))
            _scan_forbidden_private_keys(value, "%s.%s" % (where, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            _scan_forbidden_private_keys(value, "%s[%d]" % (where, index))
    elif isinstance(node, str):
        # Scan both the authored spelling and its visible-text normalization.
        # The raw pass retains an explicit Unicode-dash label (``Solutions —
        # 42``); normalization closes markup, invisible-character, and
        # compound-separator bypasses.
        match = PRIVATE_VALUE_RX.search(node) or PRIVATE_VALUE_RX.search(normalize_visible_text(node))
        if match:
            raise AuthoringRuntimeError("public Authoring input carries forbidden private/graded content %r at %s"
                                        % (match.group(0), where))
        markup = unsafe_visible_markup_match(node)
        if markup:
            raise AuthoringRuntimeError("public Authoring input carries unsupported raw HTML or presentation/link TeX markup %r at %s"
                                        % (markup.group(0), where))
        directive = UNSAFE_RENDER_SOURCE_RX.search(node)
        if directive:
            raise AuthoringRuntimeError("public Authoring input carries an unsafe render directive %r at %s"
                                        % (directive.group(0), where))


def _unsafe_authoring_target(path: Path):
    return any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_AUTHORING_TARGET_TOKENS
               or token in LMS_TARGET_TOKENS for part in path.parts)


def _public_project_markers_in_lineage(path: Path):
    """Return public-course markers at or above a declared write root.

    A child with a neutral name is not safe merely because its own path does
    not say ``public`` or ``_site``.  If it sits inside a Quarto/public course
    tree, writing a generated candidate there would still mix operational
    surfaces.  Walk canonical ancestors rather than trusting the terminal
    name; the separate local renderer is the only component allowed to write
    a candidate's own ``_site``.
    """
    found, current, initial = [], path.resolve(), path.resolve()
    while True:
        # A Quarto/manifest marker makes this directory a course root at any
        # level of the lineage. Render-output children matter only on the
        # declared root itself; an unrelated sibling `_site` under a common
        # temporary parent must not taint every sibling target.
        markers = ("_quarto.yml", "public_surface_manifest.yml")
        if current == initial:
            markers += ("_site", "_book", "_freeze")
        for marker in markers:
            if (current / marker).exists():
                found.append("%s/%s" % (current, marker))
        if current.name in {"_site", "_book", "_freeze"}:
            found.append(str(current))
        if current.parent == current:
            break
        current = current.parent
    return found


def _paths_overlap(first: Path, second: Path):
    try:
        first.relative_to(second)
        return True
    except ValueError:
        try:
            second.relative_to(first)
            return True
        except ValueError:
            return False


def _replace_directory_with_retry(source: Path, destination: Path):
    """Atomically rename a completed staged directory, tolerating Windows locks.

    Quarto can leave a just-written directory briefly held by an antivirus or
    filesystem indexer on Windows. Retrying the same atomic rename never
    exposes a partial final ``_site``; an exhausted retry remains a refusal.
    """
    last_error = None
    for _attempt in range(8):
        try:
            os.replace(source, destination)
            return
        except PermissionError as exc:
            last_error = exc
            time.sleep(0.25)
    raise AuthoringRuntimeError(
        "could not atomically promote staged local output after retrying Windows file locks: %s" % last_error
    )


def _named_human(value, label):
    text = str(value or "").strip()
    if not text:
        raise AuthoringRuntimeError("missing %s; the runtime may not invent human authority" % label)
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if any(marker in text.lower() for marker in AUTOMATION_MARKERS) and _name_screen.matches(text, AUTOMATION_MARKERS):
        raise AuthoringRuntimeError("%s %r is not a named human; authority may not be invented by automation" % (label, text))
    return text


def validate_authority(request, operations):
    """Accept diagnose only for intake-only calls; any authoring write needs draft."""
    authority = request.get("authority")
    if not isinstance(authority, dict):
        raise AuthoringRuntimeError("authority must be a mapping with explicit named-human authorization")
    expected = "diagnose" if set(operations) == {"intake_diagnose"} else "draft"
    if authority.get("authorization") != expected:
        raise AuthoringRuntimeError("this operation set requires explicit %s authorization; it cannot promote or release" % expected)
    _named_human(authority.get("granted_by"), "authority.granted_by")
    if str(authority.get("source") or "").strip() not in {"direct_human_request", "explicit_decision_file"}:
        raise AuthoringRuntimeError("authority.source must be direct_human_request or explicit_decision_file")
    if not _substantive(authority.get("scope")):
        raise AuthoringRuntimeError("%s authority has no substantive scope" % expected)
    return expected


def _charter_confirmation(request):
    """Return explicit confirmation evidence or the honest provisional state."""
    confirmation = request.get("charter_confirmation")
    if confirmation in (None, "", {}):
        return "provisional", None
    if not isinstance(confirmation, dict):
        raise AuthoringRuntimeError("charter_confirmation must be a named human confirmation record")
    if confirmation.get("value") != "human_confirmed":
        raise AuthoringRuntimeError("charter_confirmation.value must be explicit human_confirmed or be omitted for a provisional charter")
    if not str(confirmation.get("confirmation_ref") or "").strip():
        raise AuthoringRuntimeError("human_confirmed charter has no confirmation_ref")
    confirmed_by = _named_human(confirmation.get("confirmed_by"), "charter_confirmation.confirmed_by")
    if str(confirmation.get("source") or "") not in {"direct_human_request", "explicit_decision_file"}:
        raise AuthoringRuntimeError("charter_confirmation.source must be direct_human_request or explicit_decision_file")
    if not _substantive(confirmation.get("scope")):
        raise AuthoringRuntimeError("human_confirmed charter has no substantive scope")
    return "human_confirmed", {
        "confirmation_ref": str(confirmation["confirmation_ref"]), "confirmed_by": confirmed_by,
        "source": str(confirmation["source"]), "scope": str(confirmation["scope"]),
    }


def validate_request(request, *, input_root=None):
    if request.get("schema_type") != "authoring_execution_request":
        raise AuthoringRuntimeError("schema_type must be authoring_execution_request")
    if not str(request.get("request_id") or "").strip():
        raise AuthoringRuntimeError("request_id is required")
    operations = request.get("operations") or []
    if not isinstance(operations, list) or not operations:
        raise AuthoringRuntimeError("operations must be a non-empty list of approved Authoring operations")
    if any(not isinstance(op, str) for op in operations):
        raise AuthoringRuntimeError("operations must contain only approved Authoring operation names")
    unknown = [op for op in operations if op not in APPROVED_OPERATIONS]
    if unknown:
        raise AuthoringRuntimeError("operation(s) are not approved for the bounded Authoring runtime: %s"
                                    % ", ".join(map(str, unknown)))
    if len(set(operations)) != len(operations):
        raise AuthoringRuntimeError("operations may not contain duplicates")
    validate_authority(request, operations)
    if "author_week_slice" in operations and "author_course_shell" not in operations:
        raise AuthoringRuntimeError("author_week_slice requires author_course_shell in the same new-course run")
    if "author_course_shell" in operations and "intake_diagnose" not in operations:
        raise AuthoringRuntimeError("author_course_shell requires intake_diagnose in the same new-course run so its prerequisite records are actually generated")
    course = request.get("course")
    if not isinstance(course, dict):
        raise AuthoringRuntimeError("course must be a mapping")
    # `course_family` is REQUIRED, not optional — but since 2026-07-30 it is no longer a DISCRIMINATOR.
    # It once decided whether control:statistics_visual_argument_standard bound, and the owner ratified
    # `family_binding_by_discipline_name` = option B against exactly that: a course was held to the
    # statistics visual-argument standard because of its NAME. Applicability is now decided by explicit
    # profile SELECTION (`_visual_standard_selected`), and nothing reads this field to bind a control.
    # It stays required because a course record that cannot say what kind of course it is is incomplete,
    # and because it may SUPPORT a human's profile recommendation. It makes no pedagogy judgment and adds
    # no gate.
    for field in ("course_id", "title", "site_role", "outcomes", "course_family"):
        if course.get(field) in (None, "", [], {}):
            raise AuthoringRuntimeError("course is missing required field: %s" % field)
    if not isinstance(course.get("site_role"), str) or course.get("site_role") not in {
        "public_shell", "diagnostic_chunk", "public_notes", "public_course_companion", "complete_course_material",
    }:
        raise AuthoringRuntimeError("course.site_role is not a governed public shell role: %r" % course.get("site_role"))
    if not isinstance(course.get("outcomes"), list):
        raise AuthoringRuntimeError("course.outcomes must be a list")
    for index, outcome in enumerate(course["outcomes"], start=1):
        if isinstance(outcome, str) and outcome.strip():
            continue
        if isinstance(outcome, dict) and any(isinstance(outcome.get(field), str) and outcome[field].strip()
                                             for field in ("id", "label", "outcome")) \
                and all(field not in outcome or isinstance(outcome[field], str)
                        for field in ("id", "label", "outcome", "assessment_category")):
            continue
        raise AuthoringRuntimeError("course.outcomes[%d] must be substantive text or a mapping with string id/label/outcome" % index)
    if "author_week_slice" in operations:
        weeks = request.get("weeks") or []
        if not isinstance(weeks, list) or not weeks:
            raise AuthoringRuntimeError("author_week_slice was requested but no weeks were supplied")
        week_ids, slugs = set(), set()
        for index, week in enumerate(weeks, start=1):
            if not isinstance(week, dict):
                raise AuthoringRuntimeError("week %d is not a mapping" % index)
            week_id = str(week.get("week_id") or "").strip()
            if not week_id:
                raise AuthoringRuntimeError("week %d is missing required field: week_id" % index)
            slug = _safe_slug(week.get("slug") or week_id)
            if week_id in week_ids:
                raise AuthoringRuntimeError("author_week_slice has duplicate week_id %r" % week_id)
            if slug in slugs:
                raise AuthoringRuntimeError("author_week_slice has colliding normalized week slug %r" % slug)
            visual = week.get("visual")
            if visual is not None and not isinstance(visual, dict):
                raise AuthoringRuntimeError("week %d visual must be a mapping when supplied" % index)
            if isinstance(visual, dict):
                decision = visual.get("decision")
                if decision is not None and not isinstance(decision, str):
                    raise AuthoringRuntimeError("week %d visual.decision must be text when supplied" % index)
                plan = visual.get("plan")
                if plan is not None and not isinstance(plan, dict):
                    raise AuthoringRuntimeError("week %d visual.plan must be a mapping when supplied" % index)
            week_ids.add(week_id)
            slugs.add(slug)
    if "intake_diagnose" in operations:
        intake_brief = request.get("intake_brief")
        if not isinstance(intake_brief, dict):
            raise AuthoringRuntimeError("intake_diagnose requires an explicit intake_brief course_brief record; the runtime may not invent syllabus evidence")
        if intake_brief.get("schema_type") != "course_brief":
            raise AuthoringRuntimeError("intake_brief.schema_type must be course_brief")
        for field in ("syllabus_status", "intended_run_purpose", "requested_authorization"):
            if not isinstance(intake_brief.get(field), str):
                raise AuthoringRuntimeError("intake_brief.%s must be text" % field)
        for field in ("course_id", "course", "title"):
            if field in intake_brief and not isinstance(intake_brief[field], str):
                raise AuthoringRuntimeError("intake_brief.%s must be text when supplied" % field)
        if intake_brief.get("requested_authorization") != request["authority"]["authorization"]:
            raise AuthoringRuntimeError("intake_brief.requested_authorization must match the explicit request authority")
        try:
            brief_errors = course_brief_check.validate_brief(intake_brief)
        except Exception as exc:  # noqa: BLE001
            raise AuthoringRuntimeError("intake_brief has malformed field shape: %s" % exc) from exc
        if brief_errors:
            raise AuthoringRuntimeError("intake_brief is not a valid course_brief: %s" % "; ".join(brief_errors))
    charter_status, _confirmation = _charter_confirmation(request)
    if {"author_course_shell", "author_week_slice"} & set(operations) and charter_status != "human_confirmed":
        raise AuthoringRuntimeError("authoring a shell or week requires explicit human-confirmed charter evidence; the runtime will not invent confirmation")
    _scan_forbidden_private_keys(request.get("course") or {}, "course")
    _scan_forbidden_private_keys(request.get("intake_brief") or {}, "intake_brief")
    _scan_forbidden_private_keys(request.get("weeks") or [], "weeks")
    if "rich_course_manifest" in request:
        manifest = request.get("rich_course_manifest")
        required_operations = {"intake_diagnose", "author_course_shell", "author_public_assessment_outline", "author_week_slice"}
        if not required_operations.issubset(set(operations)):
            raise AuthoringRuntimeError("a synthetic rich-course manifest requires the bounded intake, shell, outline, and week operations together")
        manifest_errors = rich_manifest_check.validate_manifest(manifest, input_root=input_root)
        if manifest_errors:
            raise AuthoringRuntimeError("synthetic rich-course manifest is invalid: %s" % "; ".join(manifest_errors))
        _validate_rich_request_links(request)


def _resolve_operations(request):
    selections = request.get("resolver_requests") or {}
    if not isinstance(selections, dict):
        raise AuthoringRuntimeError("resolver_requests must map each requested operation to its v3 selection request")
    plans = {}
    for op in request["operations"]:
        selection = selections.get(op)
        if not isinstance(selection, dict):
            raise AuthoringRuntimeError("missing resolver selection request for %s" % op)
        if selection.get("requested_runbook") != APPROVED_OPERATIONS[op]:
            raise AuthoringRuntimeError("resolver selection for %s names %r, not %s"
                                        % (op, selection.get("requested_runbook"), APPROVED_OPERATIONS[op]))
        try:
            resolved = resolver.resolve(selection, root=str(ROOT))
        except Exception as e:  # ResolverError stays intentionally unwrapped in evidence but closes the run.
            raise AuthoringRuntimeError("v3 resolver refused %s: %s" % (op, e)) from e
        plans[op] = resolved
    return plans


def _profile_file_sha256(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _profile_public_text(value, label, *, permit_boundary_language=False):
    """Validate display text materialized from a canonical public profile.

    Profile records are resolver-pinned rather than request-provided prose, but
    they still become public configuration/source.  Reject active markup and
    render directives here.  A site footer may name generic LMS boundary terms
    such as "due dates" without carrying an actual date; that narrow exception
    is rechecked against the pinned canonical profile by the assembled runtime
    checker before Quarto can run.
    """
    text = str(value or "").strip()
    if not text:
        raise AuthoringRuntimeError("%s must be non-empty public text" % label)
    if not permit_boundary_language:
        private = PRIVATE_VALUE_RX.search(normalize_visible_text(text))
        if private:
            raise AuthoringRuntimeError("%s carries forbidden private/graded text %r" % (label, private.group(0)))
    markup = unsafe_visible_markup_match(text)
    if markup:
        raise AuthoringRuntimeError("%s carries unsupported raw HTML or presentation/link TeX markup %r" %
                                    (label, markup.group(0)))
    directive = UNSAFE_RENDER_SOURCE_RX.search(text)
    if directive:
        raise AuthoringRuntimeError("%s carries unsafe render directive %r" % (label, directive.group(0)))
    return text


def _profile_atom(value, label):
    """Return a bounded Quarto configuration atom from a canonical profile."""
    text = str(value or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", text):
        raise AuthoringRuntimeError("%s must be a bounded configuration atom" % label)
    return text


def _site_section_key(value, label):
    text = _profile_public_text(value, label)
    key = re.sub(r"[^a-z0-9]+", "", text.casefold())
    if key not in SITE_SECTION_ROUTES:
        raise AuthoringRuntimeError(
            "%s names unsupported site section %r; this bounded compiler supports %s" %
            (label, text, ", ".join(SITE_SECTION_LABELS.values()))
        )
    return key, text


def _required_mapping(value, label):
    if not isinstance(value, dict):
        raise AuthoringRuntimeError("%s must be a mapping" % label)
    return value


def _validate_site_layout_profile(record, label):
    chrome = _required_mapping(record.get("site_chrome"), "%s.site_chrome" % label)
    required = {"navbar", "sidebar", "theme", "footer_note", "math_rendering"}
    if set(chrome) != required:
        raise AuthoringRuntimeError("%s.site_chrome must contain exactly %s" % (label, sorted(required)))
    navbar = _required_mapping(chrome.get("navbar"), "%s.site_chrome.navbar" % label)
    if set(navbar) != {"background", "pinned", "sections"}:
        raise AuthoringRuntimeError("%s.site_chrome.navbar has unsupported or missing fields" % label)
    background = _profile_atom(navbar.get("background"), "%s.site_chrome.navbar.background" % label)
    if not isinstance(navbar.get("pinned"), bool):
        raise AuthoringRuntimeError("%s.site_chrome.navbar.pinned must be boolean" % label)
    navbar_sections = navbar.get("sections")
    if not isinstance(navbar_sections, list) or not navbar_sections:
        raise AuthoringRuntimeError("%s.site_chrome.navbar.sections must be a non-empty list" % label)
    navbar_entries = [_site_section_key(value, "%s.site_chrome.navbar.sections[%d]" % (label, index))
                      for index, value in enumerate(navbar_sections)]
    if len({key for key, _text in navbar_entries}) != len(navbar_entries):
        raise AuthoringRuntimeError("%s.site_chrome.navbar.sections has duplicate section roles" % label)
    sidebar = _required_mapping(chrome.get("sidebar"), "%s.site_chrome.sidebar" % label)
    if set(sidebar) != {"style", "sections"}:
        raise AuthoringRuntimeError("%s.site_chrome.sidebar has unsupported or missing fields" % label)
    sidebar_style = _profile_atom(sidebar.get("style"), "%s.site_chrome.sidebar.style" % label)
    sidebar_sections = sidebar.get("sections")
    if not isinstance(sidebar_sections, list) or not sidebar_sections:
        raise AuthoringRuntimeError("%s.site_chrome.sidebar.sections must be a non-empty list" % label)
    sidebar_entries = [_site_section_key(value, "%s.site_chrome.sidebar.sections[%d]" % (label, index))
                       for index, value in enumerate(sidebar_sections)]
    if len({key for key, _text in sidebar_entries}) != len(sidebar_entries):
        raise AuthoringRuntimeError("%s.site_chrome.sidebar.sections has duplicate section roles" % label)
    theme = _profile_atom(chrome.get("theme"), "%s.site_chrome.theme" % label)
    footer_note = _profile_public_text(chrome.get("footer_note"), "%s.site_chrome.footer_note" % label,
                                       permit_boundary_language=True)
    math_rendering = chrome.get("math_rendering")
    if math_rendering not in PROFILE_MATH_RENDERING:
        raise AuthoringRuntimeError("%s.site_chrome.math_rendering is unsupported by the bounded Authoring renderer" % label)
    return {
        "navbar_background": background,
        "navbar_pinned": navbar["pinned"],
        "navbar_sections": navbar_entries,
        "sidebar_style": sidebar_style,
        "sidebar_sections": sidebar_entries,
        "theme": theme,
        "footer_note": footer_note,
        "math_rendering": math_rendering,
        "quarto_math_method": PROFILE_MATH_RENDERING[math_rendering],
    }


def _validate_assessment_layout_profile(record, label):
    cadence = _profile_public_text(record.get("cadence"), "%s.cadence" % label)
    components = record.get("assessment_components")
    if not isinstance(components, list) or not components:
        raise AuthoringRuntimeError("%s.assessment_components must be a non-empty list" % label)
    normalized = []
    for index, component in enumerate(components):
        item_label = "%s.assessment_components[%d]" % (label, index)
        item = _required_mapping(component, item_label)
        if set(item) != {"kind", "cadence", "stakes", "weight_bucket"}:
            raise AuthoringRuntimeError("%s has unsupported or missing fields" % item_label)
        normalized.append({
            "kind": _profile_atom(item.get("kind"), item_label + ".kind"),
            "cadence": _profile_atom(item.get("cadence"), item_label + ".cadence"),
            "stakes": _profile_atom(item.get("stakes"), item_label + ".stakes"),
            "weight_bucket": _profile_atom(item.get("weight_bucket"), item_label + ".weight_bucket"),
        })
    if len({item["kind"] for item in normalized}) != len(normalized):
        raise AuthoringRuntimeError("%s.assessment_components has duplicate component kinds" % label)
    return {"cadence": cadence, "assessment_components": normalized}


def _validate_page_anatomy_profile(record, label):
    title_level = record.get("title_level")
    # The existing static accessibility evidence requires one Markdown H1 and
    # this first compiler deliberately emits all required anatomy as H2s.
    # A profile requesting another heading model needs its own bounded compiler
    # and static-lint path rather than silently degrading to the old shape.
    if title_level != 1:
        raise AuthoringRuntimeError("%s.title_level must be 1 for the bounded Authoring page compiler" % label)
    sections = record.get("required_sections")
    if not isinstance(sections, list) or not sections:
        raise AuthoringRuntimeError("%s.required_sections must be a non-empty list" % label)
    normalized = []
    for index, section in enumerate(sections):
        item_label = "%s.required_sections[%d]" % (label, index)
        item = _required_mapping(section, item_label)
        if set(item) != {"name", "level"}:
            raise AuthoringRuntimeError("%s has unsupported or missing fields" % item_label)
        name = _profile_public_text(item.get("name"), item_label + ".name")
        if item.get("level") != 2:
            raise AuthoringRuntimeError("%s.level must be 2 for the bounded Authoring page compiler" % item_label)
        normalized.append({"name": name, "level": 2})
    keys = [re.sub(r"[^a-z0-9]+", "", item["name"].casefold()) for item in normalized]
    if len(set(keys)) != len(keys):
        raise AuthoringRuntimeError("%s.required_sections has duplicate heading names" % label)
    return {"title_level": 1, "required_sections": normalized}


def _load_pinned_template_profile(operation, pin, expected_kind):
    """Load the exact resolver-pinned canonical template, never a literal path."""
    if not isinstance(pin, dict):
        raise AuthoringRuntimeError("resolved plan for %s has a malformed template descriptor" % operation)
    label = "resolved template for %s" % operation
    if pin.get("template_kind") != expected_kind or pin.get("surface") != "public":
        raise AuthoringRuntimeError("%s is not the required public %s profile" % (label, expected_kind))
    ref = pin.get("ref")
    path_text = pin.get("canonical_path")
    if not isinstance(ref, str) or not ref.startswith("template_profile:"):
        raise AuthoringRuntimeError("%s has an invalid template-profile ref" % label)
    path = _resolve_under(ROOT, path_text, "%s canonical_path" % label, must_exist=True)
    try:
        path.relative_to((ROOT / "template_profiles").resolve())
    except ValueError as exc:
        raise AuthoringRuntimeError("%s canonical_path is outside template_profiles" % label) from exc
    record = load_yaml(path)
    if record.get("id") != ref or record.get("kind") != "template_profile":
        raise AuthoringRuntimeError("%s canonical record no longer matches its pin" % label)
    if record.get("version") != pin.get("resolved_version"):
        raise AuthoringRuntimeError("%s canonical record no longer matches its pinned version" % label)
    if record.get("template_kind") != expected_kind or record.get("surface") != "public":
        raise AuthoringRuntimeError("%s canonical record no longer matches its pinned kind/surface" % label)
    if record.get("lifecycle") in {"retired", "deprecated"}:
        raise AuthoringRuntimeError("%s selects a retired/deprecated canonical profile" % label)
    if record.get("overrides_controls") is not False or not {"boundary", "release", "correctness", "source", "security"}.issubset(
            set(record.get("does_not_override") or [])):
        raise AuthoringRuntimeError("%s is authority-unsafe" % label)
    if expected_kind == "site_layout":
        compiled = _validate_site_layout_profile(record, label)
    elif expected_kind == "assessment_layout":
        compiled = _validate_assessment_layout_profile(record, label)
    elif expected_kind == "page_anatomy":
        compiled = _validate_page_anatomy_profile(record, label)
    else:  # pragma: no cover - AUTHORING_TEMPLATE_KINDS is the closed dispatch table.
        raise AuthoringRuntimeError("%s uses an unsupported Authoring template kind" % label)
    return {
        "pin": {key: pin.get(key) for key in ("ref", "resolved_version", "canonical_path", "template_kind", "surface")},
        "path": path,
        "record": record,
        "compiled": compiled,
        "profile_sha256": _profile_file_sha256(path),
    }


def _resolve_authoring_template_bindings(resolved_operations):
    """Bind each Authoring operation to its one supported pinned template kind.

    Resolver evidence is necessary but not sufficient: a selected template is
    refused unless this executor has an explicit materialization path for it.
    """
    bindings = {}
    for operation, resolved in resolved_operations.items():
        expected_kind = AUTHORING_TEMPLATE_KINDS[operation]
        plan = resolved.get("resolved_run_plan") if isinstance(resolved, dict) else None
        profiles = plan.get("template_profiles") if isinstance(plan, dict) else None
        if not isinstance(profiles, list):
            raise AuthoringRuntimeError("resolved plan for %s has no template_profiles list" % operation)
        if expected_kind is None:
            if profiles:
                raise AuthoringRuntimeError("%s has selected template profiles but no bounded Authoring consumer" % operation)
            bindings[operation] = []
            continue
        if len(profiles) != 1:
            raise AuthoringRuntimeError("%s requires exactly one selected %s profile" % (operation, expected_kind))
        bindings[operation] = [_load_pinned_template_profile(operation, profiles[0], expected_kind)]
    return bindings


def _bound_template(bindings, operation, expected_kind):
    selected = bindings.get(operation) or []
    if len(selected) != 1 or selected[0]["pin"].get("template_kind") != expected_kind:
        raise AuthoringRuntimeError("%s has no bound %s template profile" % (operation, expected_kind))
    return selected[0]


def _application_field(profile_field, value, output_paths):
    return {
        "profile_field": profile_field,
        "value": value,
        "output_paths": list(output_paths),
    }


def _profile_application_entry(operation, binding, course_root: Path):
    """Describe the concrete source/state fields compiled from one pinned profile."""
    kind = binding["pin"]["template_kind"]
    compiled = binding["compiled"]
    if kind == "site_layout":
        page_record_paths = ["_state/authoring/page_records/%s" % path.name
                             for path in sorted((course_root / "_state" / "authoring" / "page_records").glob("*.yml"))]
        fields = [
            _application_field("site_chrome.navbar.background", compiled["navbar_background"], ["_quarto.yml"]),
            _application_field("site_chrome.navbar.pinned", compiled["navbar_pinned"], ["_quarto.yml"]),
            _application_field("site_chrome.navbar.sections", [label for _key, label in compiled["navbar_sections"]],
                               ["_quarto.yml", "_state/authoring/course_navigation.yml"]),
            _application_field("site_chrome.sidebar.style", compiled["sidebar_style"], ["_quarto.yml"]),
            _application_field("site_chrome.sidebar.sections", [label for _key, label in compiled["sidebar_sections"]],
                               ["_quarto.yml", "_state/authoring/course_navigation.yml"]),
            _application_field("site_chrome.theme", compiled["theme"], ["_quarto.yml"]),
            _application_field("site_chrome.footer_note", compiled["footer_note"], ["_quarto.yml"]),
            _application_field("site_chrome.math_rendering", compiled["math_rendering"],
                               ["_quarto.yml"] + page_record_paths),
        ]
    elif kind == "assessment_layout":
        fields = [
            _application_field("title", _profile_public_text(binding["record"].get("title"), "assessment layout title"),
                               ["assessment-outline.qmd"]),
            _application_field("cadence", compiled["cadence"],
                               ["assessment-outline.qmd", "_authoring/assessment_outline.yml"]),
            _application_field("assessment_components", compiled["assessment_components"],
                               ["assessment-outline.qmd", "_authoring/assessment_outline.yml"]),
        ]
    elif kind == "page_anatomy":
        page_records = sorted((course_root / "_state" / "authoring" / "page_records").glob("*.yml"))
        page_paths = ["notes/%s.qmd" % path.stem for path in page_records]
        page_record_paths = ["_state/authoring/page_records/%s" % path.name for path in page_records]
        fields = [
            _application_field("title_level", compiled["title_level"], page_paths),
            _application_field("required_sections", compiled["required_sections"],
                               page_paths + page_record_paths),
        ]
    else:  # pragma: no cover - closed dispatch above.
        raise AuthoringRuntimeError("cannot describe unsupported template kind %s" % kind)
    output_paths = sorted({path for field in fields for path in field["output_paths"]})
    return {
        "ref": binding["pin"]["ref"],
        "resolved_version": binding["pin"]["resolved_version"],
        "canonical_path": binding["pin"]["canonical_path"],
        "template_kind": kind,
        "surface": binding["pin"]["surface"],
        "profile_sha256": binding["profile_sha256"],
        "consumed_fields": fields,
        "output_paths": output_paths,
    }


def _profile_application_record(operation, plan, bindings, course_root: Path):
    if not isinstance(plan, dict):
        raise AuthoringRuntimeError("resolved plan for %s is malformed" % operation)
    entries = [_profile_application_entry(operation, binding, course_root)
               for binding in (bindings.get(operation) or [])]
    return {
        "schema_type": PROFILE_APPLICATION_SCHEMA,
        "operation": operation,
        "runbook_ref": (plan.get("runbook") or {}).get("ref"),
        "resolved_plan_ref": "_state/resolution/%s/resolved_run_plan.yml" % operation,
        "template_profiles": entries,
    }


def _profile_application_output_errors(course_root: Path, operation, binding):
    """Return output/evidence mismatches for one materialized selected profile."""
    errors = []
    kind = binding["pin"]["template_kind"]
    compiled = binding["compiled"]
    if kind == "site_layout":
        config = load_yaml(course_root / "_quarto.yml")
        website = config.get("website") if isinstance(config, dict) else None
        navbar = website.get("navbar") if isinstance(website, dict) else None
        sidebar = website.get("sidebar") if isinstance(website, dict) else None
        html = ((config.get("format") or {}).get("html") if isinstance(config, dict) else None)
        if not isinstance(navbar, dict) or navbar.get("background") != compiled["navbar_background"] \
                or navbar.get("pinned") is not compiled["navbar_pinned"]:
            errors.append("site_layout navbar chrome does not match the pinned profile")
        if not isinstance(sidebar, dict) or sidebar.get("style") != compiled["sidebar_style"]:
            errors.append("site_layout sidebar style does not match the pinned profile")
        if not isinstance(website, dict) or website.get("page-footer") != compiled["footer_note"]:
            errors.append("site_layout footer does not match the pinned profile")
        if not isinstance(html, dict) or html.get("theme") != compiled["theme"] \
                or html.get("html-math-method") != compiled["quarto_math_method"]:
            errors.append("site_layout format chrome does not match the pinned profile")
        expected_nav_labels = [label for _key, label in compiled["navbar_sections"]]
        actual_nav_labels = [item.get("text") for item in (navbar.get("left") if isinstance(navbar, dict) else [])
                             if isinstance(item, dict)]
        if actual_nav_labels[:len(expected_nav_labels)] != expected_nav_labels:
            errors.append("site_layout navbar sections do not match the pinned profile order/labels")
        expected_sidebar_labels = [label for _key, label in compiled["sidebar_sections"]]
        actual_sidebar_labels = [item.get("text") for item in (sidebar.get("contents") if isinstance(sidebar, dict) else [])
                                 if isinstance(item, dict)]
        index = 0
        for label in expected_sidebar_labels:
            try:
                index = actual_sidebar_labels.index(label, index) + 1
            except ValueError:
                errors.append("site_layout sidebar section %r is not materialized" % label)
                break
    elif kind == "assessment_layout":
        outline_path = course_root / "_authoring" / "assessment_outline.yml"
        outline = load_yaml(outline_path) if outline_path.is_file() else None
        shape = outline.get("assessment_layout_shape") if isinstance(outline, dict) else None
        if shape != {"cadence": compiled["cadence"], "assessment_components": compiled["assessment_components"]}:
            errors.append("assessment_layout shape record does not match the pinned profile")
        page_path = course_root / "assessment-outline.qmd"
        text = page_path.read_text(encoding="utf-8") if page_path.is_file() else ""
        title = _profile_public_text(binding["record"].get("title"), "assessment layout title")
        if title not in text or compiled["cadence"] not in text:
            errors.append("assessment_layout title/cadence are not materialized in the public outline")
        for component in compiled["assessment_components"]:
            heading = "## %s" % component["kind"].replace("_", " ").title()
            if heading not in text or component["cadence"] not in text or component["stakes"] not in text \
                    or component["weight_bucket"] not in text:
                errors.append("assessment_layout component %s is not materialized in the public outline" % component["kind"])
    elif kind == "page_anatomy":
        page_root = course_root / "_state" / "authoring" / "page_records"
        page_paths = sorted(page_root.glob("*.yml")) if page_root.is_dir() else []
        if not page_paths:
            errors.append("page_anatomy has no generated page records to materialize")
        for record_path in page_paths:
            page = load_yaml(record_path)
            if page.get("sections") != compiled["required_sections"]:
                errors.append("page_anatomy page record %s does not match the pinned profile" % record_path.name)
                continue
            qmd = course_root / "notes" / (record_path.stem + ".qmd")
            if not qmd.is_file():
                errors.append("page_anatomy output is missing %s" % qmd.relative_to(course_root).as_posix())
                continue
            result = template_conformance.run(str(qmd), str(binding["path"]))
            if not result.get("conformant"):
                errors.append("page_anatomy output %s does not conform to the pinned profile" % qmd.name)
    return errors


def validate_profile_application_record(course_root, operation, plan, application):
    """Read-only cross-check for persisted plan/profile/application/output evidence."""
    try:
        shared_errors = profile_application_check.validate(application)
        if shared_errors:
            return ["shared envelope: %s" % error for error in shared_errors]
        bindings = _resolve_authoring_template_bindings({operation: {"resolved_run_plan": plan}})
        expected = _profile_application_record(operation, plan, bindings, Path(course_root))
        if application != expected:
            return ["operation %s profile-application record does not exactly match its pinned plan/profile" % operation]
        errors = []
        for binding in bindings.get(operation) or []:
            errors.extend(_profile_application_output_errors(Path(course_root), operation, binding))
        return errors
    except (AuthoringRuntimeError, OSError, yaml.YAMLError) as exc:
        return ["operation %s profile-application evidence is invalid: %s" % (operation, exc)]


def _operation_report_markdown(operation, resolved, evidence_paths, capability=None):
    """Return the shared six-section report for one bounded operation.

    The report names mechanical evidence and open decisions without turning a
    structural pass into a content, accessibility, rights, or release claim.

    `capability` is the run's page-construction capability record. When the resolved composition supplies no
    evaluable page-construction expectation, its blocking decision is written into BOTH the unresolved-issues
    and the human-reserved sections — the two places a reader looks — rather than living only inside a state
    file. A run that produced a page nothing was measured against must say so on the face of its report.
    """
    plan = resolved["resolved_run_plan"]
    runbook = plan["runbook"]["ref"]
    authorization = plan.get("authorization")
    execution_posture = ("bounded autonomous diagnostic executor; it writes structured private intake records only"
                         if authorization == "diagnose"
                         else "bounded autonomous draft executor; no publication, deployment, LMS, or release action")
    artifact_note = ("Structured diagnostic records for this requested operation are recorded in the runtime receipt."
                     if authorization == "diagnose"
                     else "Generated draft artifacts for this requested operation are recorded in the runtime receipt.")
    changed = [evidence_paths["selected_control_set"], evidence_paths["resolved_run_plan"],
               evidence_paths["profile_application"]]
    blocking = (capability or {}).get("blocking_decision")
    unresolved_extra, reserved_extra = [], []
    if blocking:
        unresolved_extra = [
            "- **BLOCKER — %s.** %s" % (blocking["decision_id"], blocking["why_it_blocks"]),
        ] + ["  - missing: %s" % m for m in blocking.get("what_is_missing") or []]
        reserved_extra = [
            "- **%s** (human-reserved): %s" % (blocking["decision_id"], blocking["decision"]),
            "  - No default was installed. %s" % blocking["why_no_default_is_installed"],
            "  - Compositions that DO supply a page-construction profile: %s"
            % (", ".join("`%s`" % c for c in blocking.get("candidate_selections") or []) or "none on disk"),
        ]
    return "\n".join([
        "# Run identity",
        "",
        "- Operation: `%s`" % operation,
        "- Resolved runbook: `%s`" % runbook,
        "- Execution: %s." % execution_posture,
        "",
        "# Changed files",
        "",
        "- `%s`" % changed[0],
        "- `%s`" % changed[1],
        "- `%s`" % changed[2],
        "- %s" % artifact_note,
        "",
        "# Unresolved issues",
        "",
        "- Content correctness, rendered accessibility conformance, source rights, and release remain unresolved human decisions.",
        *unresolved_extra,
        "",
        "# Warnings",
        "",
        "- Advisory visual sufficiency/reconciliation findings, if any, remain advisory and are not release gates.",
        "",
        "# Gates",
        "",
        "- Resolver selection completed and the generated structural records were checked before commit.",
        "- This report does not establish promotion, execution, verification, or release authority.",
        "",
        "# Human-reserved decisions",
        "",
        "- Confirm scope and course content; review correctness, accessibility, source rights, and any future release.",
        *reserved_extra,
    ])


def _write_operation_evidence(course_root: Path, resolved_operations, template_bindings, capability=None):
    """Persist resolver products, applied-profile evidence, and run reports."""
    operation_evidence, checks = {}, []
    for operation, resolved in resolved_operations.items():
        resolution_rel = Path("_state") / "resolution" / operation
        control_rel = resolution_rel / "selected_control_set.yml"
        plan_rel = resolution_rel / "resolved_run_plan.yml"
        profile_rel = Path("_state") / "authoring" / "profile_applications" / (operation + ".yml")
        report_rel = Path("_state") / "run_reports" / (operation + ".md")
        dump_yaml(resolved["selected_control_set"], course_root / control_rel)
        dump_yaml(resolved["resolved_run_plan"], course_root / plan_rel)
        application = _profile_application_record(operation, resolved["resolved_run_plan"], template_bindings, course_root)
        application_errors = validate_profile_application_record(
            course_root, operation, resolved["resolved_run_plan"], application
        )
        if application_errors:
            raise AuthoringRuntimeError("selected profile was not materially applied for %s: %s" %
                                        (operation, "; ".join(application_errors)))
        dump_yaml(application, course_root / profile_rel)
        paths = {
            "selected_control_set": control_rel.as_posix(),
            "resolved_run_plan": plan_rel.as_posix(),
            "profile_application": profile_rel.as_posix(),
            "run_report": report_rel.as_posix(),
        }
        # The blocking page-construction decision (if any) belongs on the report of the operation that
        # actually produces the weekly artifact, not on every operation in the run.
        write_text(_operation_report_markdown(
            operation, resolved, paths,
            capability=capability if operation == "author_week_slice" else None),
            course_root / report_rel)
        errors = report_check.validate(course_root / report_rel)
        checks.append({"check": "check:run_resolution", "operation": operation,
                       "errors": [], "status": "passed_automated"})
        # ONLY where the resolved runbook actually declares it. It used to be appended unconditionally, so
        # intake_diagnose — which declares no template profile at all — carried a passing record for a check
        # it never had. A receipt padded with undeclared passes reads as more thorough than the run was.
        declared_here = {str((c.get("ref") if isinstance(c, dict) else c) or "").split("@", 1)[0]
                         for c in ((resolved.get("resolved_run_plan") or {}).get("checks") or [])}
        if "check:template_profile_application" in declared_here:
            checks.append({"check": "check:template_profile_application", "operation": operation,
                           "errors": [], "status": "passed_automated"})
        checks.append({"check": "check:run_report_structure", "operation": operation,
                       "errors": list(errors or []), "status": "passed_automated" if not errors else "blocked",
                       "status_reason": None if not errors else "the run report checker returned findings"})
        if errors:
            raise AuthoringRuntimeError("check:run_report_structure rejected %s report: %s" %
                                        (operation, "; ".join(errors)))
        operation_evidence[operation] = paths
    return operation_evidence, checks


def _heading_record_for_page(title, sections, visual):
    # A visual *plan* is not a figure. The bounded runtime emits a plan note,
    # not a rendered/static visual artifact, so static lint must not fabricate
    # figure evidence from it.
    figures = []
    headings = [{"level": 1, "text": title}]
    for section in sections or []:
        if isinstance(section, dict) and isinstance(section.get("name"), str) and isinstance(section.get("level"), int):
            headings.append({"level": section["level"], "text": section["name"]})
    return {
        "schema_type": "public_page",
        "headings": headings,
        "math_rendering": "live_text",
        "figures": figures,
        "accessible_alternative": "adjacent explanatory text",
    }


def _course_records(request, charter_status, confirmation):
    course = request["course"]
    outcomes = []
    alignments = []
    for idx, item in enumerate(course.get("outcomes") or [], start=1):
        if isinstance(item, dict):
            oid = str(item.get("id") or "OUT_%02d" % idx)
            label = str(item.get("label") or item.get("outcome") or "Outcome %d" % idx)
            category = str(item.get("assessment_category") or "unggraded_practice")
        else:
            oid, label, category = "OUT_%02d" % idx, str(item), "unggraded_practice"
        outcomes.append({"id": oid, "outcome": label})
        alignments.append({"outcome_id": oid, "assessment_families": [category]})
    # Intake evidence is supplied by the requesting human. Copy it faithfully
    # rather than declaring that a syllabus exists from a title/outcome list.
    brief = dict(request["intake_brief"])
    brief.setdefault("course", course["title"])
    unresolved = course.get("unresolved_decisions")
    if not isinstance(unresolved, list):
        unresolved = []
    if charter_status != "human_confirmed":
        unresolved = unresolved + [{
            "severity": "blocker", "status": "open",
            "decision": "Human charter confirmation is required before shell or week authoring.",
        }]
    charter = {
        "schema_type": "course_charter",
        "course": course["title"],
        "course_intent": str(course.get("intent") or "Course intent was not supplied; a human must confirm it."),
        "audience": str(course.get("audience") or "Audience and prerequisites were not supplied."),
        "constraints": str(course.get("constraints") or "Delivery, tooling, and calendar constraints remain open."),
        "assessment_architecture_status": (
            "public assessment shape drafted; private assessment production remains separately gated"
            if "author_public_assessment_outline" in request["operations"]
            else "public assessment shape has not been drafted in this bounded run"
        ),
        "production_strategy_summary": "See _state/intake/production_strategy.yml; this runtime grants no release authority.",
        "unresolved_decisions": unresolved,
        "narrative_wins_rule": "The human course charter governs; derived records are recompiled rather than changing it.",
        "human_confirmed_authority_status": charter_status,
        "scope": "Draft public course candidate only; no publication, deployment, LMS write, or release.",
    }
    if confirmation:
        charter["human_confirmation"] = confirmation
    model = {
        "schema_type": "derived_course_model",
        "course": course["title"],
        "subordinate_to_charter": True,
        "outcomes": outcomes,
        "outcome_assessment_alignment": alignments,
        "grading_categories_and_weights": {"weights_complete": False, "categories": []},
        "boundary_explicit": {"public": "draft public course candidate", "private": "planning state", "lms": "not written"},
        "explicit_unknowns": [
            "Correctness, accessibility conformance, source rights, and release remain human-reserved.",
            "No assessment keying, verification, delivery, or LMS workflow is implemented by this Authoring runtime.",
        ],
        "contradiction_resolution": "none",
        "human_confirmed_authority_status": charter_status,
        "production_authorized": False,
        "production_gate": {"status": "ready_for_human_review" if charter_status == "human_confirmed" else "blocked"},
        "open_decisions": unresolved,
    }
    strategy = {
        "schema_type": "production_strategy",
        "course": course["title"],
        "confidence": "medium",
        "open_questions": [
            "Mathematical/statistical correctness, accessibility conformance, source legality, and release remain human-reserved."
        ],
        "production_strategy_paragraph": "Generate a draft-only local Quarto candidate from the supplied course inputs; no public release action is performed.",
        "first_safe_slice": "Validate the explicit intake brief and generate only the requested bounded draft artifacts.",
        "risks": ["source-rights review required", "rendered accessibility review required", "content correctness review required"],
        "optional_route_tags": [],
    }
    rich_manifest = _rich_course_manifest(request)
    source_map = (rich_manifest.get("source_authority_map") if rich_manifest else None) or \
        {"schema_type": "source_authority_map", "course": course["title"], "sources": []}
    return brief, charter, model, strategy, source_map


def _rich_course_manifest(request):
    """Return the optional wholly-synthetic rich-course descriptor.

    Shape, source, asset, and link validation is delegated to the dedicated
    manifest checker.  This compiler only consumes its bounded route fields.
    Keeping this optional preserves the smaller generic Authoring request.
    """
    manifest = request.get("rich_course_manifest")
    return manifest if isinstance(manifest, dict) else None


def _rich_asset_by_id(request, asset_id):
    if not asset_id:
        return None
    manifest = _rich_course_manifest(request)
    if not manifest:
        return None
    for asset in manifest.get("assets") or []:
        if isinstance(asset, dict) and asset.get("asset_id") == asset_id:
            return asset
    return None


def _validate_rich_request_links(request):
    """Bind supplied week inputs to the validated manifest graph before write."""
    manifest = _rich_course_manifest(request)
    if not manifest:
        return
    source_ids = {item.get("source_id") for item in (manifest.get("source_authority_map") or {}).get("sources") or []
                  if isinstance(item, dict)}
    asset_ids = {item.get("asset_id") for item in manifest.get("assets") or [] if isinstance(item, dict)}
    lab_ids = {item.get("lab_id") for item in manifest.get("labs") or [] if isinstance(item, dict)}
    resource_ids = {item.get("resource_id") for item in manifest.get("resources") or [] if isinstance(item, dict)}
    visual_by_id = {item.get("visual_id"): item for item in manifest.get("visual_plans") or [] if isinstance(item, dict)}
    route_paths = {item.get("path") for item in manifest.get("routes") or [] if isinstance(item, dict)}
    for index, week in enumerate(request.get("weeks") or [], start=1):
        label = "weeks[%d]" % index
        if not isinstance(week, dict):
            continue
        linked_sources = week.get("source_ids")
        if not isinstance(linked_sources, list) or not linked_sources or any(item not in source_ids for item in linked_sources):
            raise AuthoringRuntimeError("%s.source_ids must name declared rich-course public sources" % label)
        for field, known in (("lab_ids", lab_ids), ("resource_ids", resource_ids)):
            values = week.get(field) or []
            if not isinstance(values, list) or any(item not in known for item in values):
                raise AuthoringRuntimeError("%s.%s names a route/resource absent from the rich-course manifest" % (label, field))
        note_path = "notes/%s.qmd" % _safe_slug(week.get("slug") or week.get("week_id") or "week")
        if note_path not in route_paths:
            raise AuthoringRuntimeError("%s has no matching declared rich-course note route %s" % (label, note_path))
        visual = week.get("visual") or {}
        plan = visual.get("plan") if isinstance(visual, dict) else None
        if isinstance(plan, dict) and plan.get("asset_id") is not None:
            visual_id, asset_id = plan.get("visual_id"), plan.get("asset_id")
            manifest_visual = visual_by_id.get(visual_id)
            if asset_id not in asset_ids or not manifest_visual or manifest_visual.get("asset_id") != asset_id:
                raise AuthoringRuntimeError("%s visual plan does not match a declared rich-course visual/asset binding" % label)
            if not set(manifest_visual.get("source_ids") or []).issubset(set(linked_sources)):
                raise AuthoringRuntimeError("%s visual plan source linkage is not carried by the week" % label)


def _rich_lab_routes(request):
    manifest = _rich_course_manifest(request)
    if not manifest:
        return []
    rows = []
    for lab in manifest.get("labs") or []:
        if not isinstance(lab, dict):
            continue
        slug = _safe_slug(lab.get("slug") or lab.get("lab_id") or "lab")
        rows.append({"lab_id": str(lab.get("lab_id") or slug), "slug": slug,
                     "href": "labs/%s.qmd" % slug, "title": str(lab.get("title") or slug)})
    return sorted(rows, key=lambda row: row["href"])


def _rich_lab_links_for_week(request, week):
    requested = set(week.get("lab_ids") or []) if isinstance(week, dict) else set()
    if not requested:
        return []
    return [row for row in _rich_lab_routes(request) if row["lab_id"] in requested]


def _rich_resources_for_week(request, week):
    manifest = _rich_course_manifest(request)
    requested = set(week.get("resource_ids") or []) if isinstance(week, dict) else set()
    if not manifest or not requested:
        return []
    rows = []
    for resource in manifest.get("resources") or []:
        if isinstance(resource, dict) and resource.get("resource_id") in requested:
            rows.append({"resource_id": resource["resource_id"],
                         "title": str(resource.get("title") or resource["resource_id"]),
                         "source_ids": list(resource.get("source_ids") or [])})
    return rows


def _rich_asset_markdown(asset, *, prefix="../"):
    """Return the one compiler-owned image form allowed for manifest SVGs."""
    target = str(asset.get("target_path") or "")
    alt = str(asset.get("alt_text") or "")
    if not target.startswith("assets/") or not alt.strip():
        raise AuthoringRuntimeError("rich-course asset has no safe generated image target/alt text")
    return "![%s](%s%s)" % (alt, prefix, target)


def _rich_lab_text(lab, manifest):
    """Compile one inert local lab route from a validated synthetic manifest."""
    asset_by_id = {item.get("asset_id"): item for item in manifest.get("assets") or [] if isinstance(item, dict)}
    lines = ["# %s" % _profile_public_text(lab.get("title"), "rich lab title"), "",
             "This is a wholly synthetic local draft lab route. Code execution is disabled; it is not an LMS, submission, or graded-work surface.",
             "", "## Overview", "", _profile_public_text(lab.get("overview"), "rich lab overview"),
             "", "## Activities", ""]
    lines.extend("- %s" % _profile_public_text(item, "rich lab activity") for item in lab.get("activities") or [])
    asset_ids = lab.get("asset_ids") or []
    if asset_ids:
        lines += ["", "## Static visual assets", ""]
        for asset_id in asset_ids:
            asset = asset_by_id.get(asset_id)
            if not asset:
                raise AuthoringRuntimeError("rich lab references an unknown manifest asset %r" % asset_id)
            lines += [_rich_asset_markdown(asset), ""]
    lines += ["## Source linkage", ""]
    lines.extend("- Synthetic source: %s" % source_id for source_id in lab.get("source_ids") or [])
    lines += ["", "## Execution posture", "", "Code execution is disabled in both this source route and the bounded local Quarto renderer."]
    return "\n".join(lines)


def _copy_rich_manifest_assets(manifest, input_root: Path, course_root: Path):
    """Copy only manifest-listed, hash-checked local SVGs into the candidate."""
    copied = []
    for asset in manifest.get("assets") or []:
        source = _resolve_under(input_root, asset["source_path"], "rich-course asset source", must_exist=True)
        target = _resolve_under(course_root, asset["target_path"], "rich-course asset target")
        try:
            target.relative_to((course_root / "assets").resolve())
        except ValueError as exc:
            raise AuthoringRuntimeError("rich-course asset target is outside the bounded assets directory") from exc
        if hashlib.sha256(source.read_bytes()).hexdigest() != asset["sha256"]:
            raise AuthoringRuntimeError("rich-course asset hash changed after manifest validation: %s" % asset["asset_id"])
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied.append({"asset_id": asset["asset_id"], "source_id": asset["source_id"],
                       "target_path": asset["target_path"], "sha256": asset["sha256"]})
    return copied


def _rich_source_linkage_record(manifest, copied_assets):
    """Persist source-to-route/asset linkage without exposing a private root."""
    return {
        "schema_type": "synthetic_rich_course_source_linkage",
        "fixture_class": manifest["fixture_class"],
        "source_authority_map_ref": "_state/intake/source_authority_map.yml",
        "routes": [{key: item.get(key) for key in ("route_id", "kind", "path", "source_ids", "asset_ids", "links")}
                   for item in manifest.get("routes") or []],
        "resources": [{key: item.get(key) for key in ("resource_id", "source_ids")}
                      for item in manifest.get("resources") or []],
        "labs": [{key: item.get(key) for key in ("lab_id", "slug", "source_ids", "asset_ids", "execution")}
                 for item in manifest.get("labs") or []],
        "assets": copied_assets,
    }


def _shell_records(request, course_root: Path, site_layout):
    """Compile the pinned site-layout profile into bounded Quarto chrome.

    The profile supplies route order/labels and chrome values.  The compiler
    owns the closed route vocabulary and render boundary; it does not infer or
    reinterpret the advisory course-site-family control.
    """
    del course_root  # The pure record compiler does not inspect/write the root.
    course = request["course"]
    chrome = site_layout["compiled"]
    weeks = (request.get("weeks") or []) if "author_week_slice" in request["operations"] else []
    week_links = ["notes/%s.qmd" % _safe_slug(w.get("slug") or w.get("week_id") or "week") for w in weeks]
    has_outline = "author_public_assessment_outline" in request["operations"]
    navbar_roles = [key for key, _label in chrome["navbar_sections"]]
    sidebar_roles = [key for key, _label in chrome["sidebar_sections"]]
    selected_roles = set(navbar_roles) | set(sidebar_roles)
    has_schedule = "schedule" in selected_roles
    has_labs = "labs" in selected_roles
    has_resources = "resources" in selected_roles
    lab_links = _rich_lab_routes(request)
    if lab_links and not has_labs:
        raise AuthoringRuntimeError("the selected site_layout omits the Labs route required by the rich-course manifest")

    route_items = {
        key: {"href": SITE_SECTION_ROUTES[key], "text": label}
        for key, label in chrome["navbar_sections"]
    }
    navbar_left = [route_items[key] for key in navbar_roles]
    # The public assessment outline is a separately selected Authoring
    # artifact.  It is discoverable whenever generated, but it is not a
    # site-layout profile role and therefore cannot be used to mutate profile
    # authority or the profile's declared chrome order.
    if has_outline:
        navbar_left.append({"href": "assessment-outline.qmd", "text": "Assessment outline"})
    sidebar_contents = []
    for key, label in chrome["sidebar_sections"]:
        if key == "notes":
            sidebar_contents.append({"href": "notes/index.qmd", "text": label})
            sidebar_contents.extend({"href": path, "text": path.rsplit("/", 1)[-1].replace(".qmd", "")}
                                    for path in week_links)
        elif key == "labs":
            sidebar_contents.append({"href": "labs/index.qmd", "text": label})
            sidebar_contents.extend({"href": item["href"], "text": item["title"]} for item in lab_links)
        else:
            sidebar_contents.append({"href": SITE_SECTION_ROUTES[key], "text": label})
    nav_links = [item["href"] for item in navbar_left] + [item["href"] for item in sidebar_contents]
    nav_links = list(dict.fromkeys(nav_links))
    public_pages = ["index.qmd", "syllabus.qmd"]
    if has_schedule:
        public_pages.append("schedule.qmd")
    if has_labs:
        public_pages.append("labs/index.qmd")
    if has_resources:
        public_pages.append("resources.qmd")
    if has_outline:
        public_pages.append("assessment-outline.qmd")
    rich_manifest = _rich_course_manifest(request)
    rich_lab_glob = ["labs/*.qmd"] if lab_links else []
    rich_asset_glob = ["assets/*.svg"] if rich_manifest else []
    render_entries = public_pages + ["notes/*.qmd"] + rich_lab_glob + ["!_state/", "!_authoring/"]
    manifest_allow_list = ["_quarto.yml", "styles.css"] + public_pages + ["notes/*.qmd"] + rich_lab_glob + rich_asset_glob
    config = {
        "project": {"type": "website", "output-dir": "_site", "render": render_entries,
                    "resources": ["assets/"] if rich_manifest else []},
        "website": {
            "title": course["title"],
            "navbar": {
                "left": navbar_left,
                "background": chrome["navbar_background"],
                "pinned": chrome["navbar_pinned"],
            },
            "sidebar": {"style": chrome["sidebar_style"], "contents": sidebar_contents},
            "page-footer": chrome["footer_note"],
        },
        "format": {"html": {
            "toc": True,
            "html-math-method": chrome["quarto_math_method"],
            "css": "styles.css",
            "theme": chrome["theme"],
        }},
        # Freeze/cache reuse can make a --no-execute render consume prior
        # computation output. This bounded text-only renderer instead keeps
        # cache/freeze disabled and renders from an isolated staging copy.
        "execute": {"freeze": False, "warning": False, "message": False},
    }
    shell = {
        "schema_type": "course_site_shell",
        "course": course["title"],
        "quarto_project_config": {"project_type": "website", "navbar": {"sections": [item["text"] for item in navbar_left]},
                                   "sidebar": {"style": chrome["sidebar_style"], "sections": [item["text"] for item in sidebar_contents]}},
        "house_style_stylesheet": "styles.css",
        "landing_page": "index.qmd",
        "section_directories": ["notes"] + (["labs"] if has_labs else []),
        "content_spine_pages": ["notes/index.qmd"],
        "navigation_structure": "present",
        "render_allow_list": public_pages + ["notes"] + (["labs"] if has_labs else []),
        "site_role_declared": course["site_role"],
    }
    navigation = {
        "schema_type": "course_navigation",
        "navbar": {"items": navbar_left},
        "sidebar": {"style": chrome["sidebar_style"], "contents": sidebar_contents},
        "per_page_toc": True,
        "section_organization": ["notes"] + (["labs"] if has_labs else []),
        "public_safe_labels": True,
        "nav_targets": nav_links,
    }
    outcome_labels = [str(item.get("label") or item.get("outcome") or "Outcome") if isinstance(item, dict)
                      else str(item) for item in (course.get("outcomes") or [])]
    syllabus = {
        "schema_type": "public_syllabus_stub",
        "course": course["title"],
        "course_identity_summary": "%s is a local public draft candidate; term, section, and final audience remain human-confirmed." % course["title"],
        "outcomes_overview": outcome_labels or ["Outcomes remain to be confirmed by a human author."],
        "public_policy_summary": "Public policy summaries remain descriptive; section-specific operational details stay with the human owner and LMS.",
        "assessment_overview_descriptive": "Assessment shape is descriptive only; the public outline and LMS govern any future graded specifics.",
        "lms_authoritative_note": "The LMS is authoritative for section-specific logistics and graded details.",
        "sealed_status": "summary_only",
        "release_authorized": False,
    }
    public_manifest = {
        "course": course["title"], "surface": "public_candidate", "status": "draft",
        "render_allow_list": manifest_allow_list,
        "excluded_private_or_source_paths": ["_state/", "_authoring/"],
        "boundary_note": "This allow-list is a local draft candidate only and grants no promotion, release, deployment, or LMS authority.",
    }
    return config, shell, navigation, syllabus, public_manifest


def _outline_record(request, assessment_layout):
    course = request["course"]
    layout = assessment_layout["compiled"]
    rows, purpose_rows = [], []
    for idx, item in enumerate(course.get("outcomes") or [], start=1):
        if isinstance(item, dict):
            oid = str(item.get("id") or "OUT_%02d" % idx)
            category = str(item.get("assessment_category") or "ungraded_practice")
            label = str(item.get("label") or item.get("outcome") or "Outcome %d" % idx)
        else:
            oid, category, label = "OUT_%02d" % idx, "ungraded_practice", str(item)
        rows.append({"outcome_id": oid, "category": category, "cadence": "draft_to_be_confirmed"})
        purpose_rows.append({
            "outcome_id": oid, "category": category,
            "purpose": "Practice the public outcome shape; no graded item or score is stated.",
            "skill_target": label,
        })
    return {
        "schema_type": "assessment_plan_public_outline", "course": course["title"], "owner": "authoring",
        "status": "draft_public_shape_only", "outcome_category_cadence_alignment": rows,
        "purpose_and_skill_target_per_category": purpose_rows,
        "assessment_layout_shape": {
            "cadence": layout["cadence"],
            "assessment_components": layout["assessment_components"],
        },
        "public_prep_path": "Use public worked examples and ungraded practice; the LMS is authoritative for graded specifics.",
        "public_private_boundary_note": "This describes public shape only. The LMS is authoritative for graded work, submissions, and logistics. Assessment Production is separate.",
    }


def _safe_slug(value):
    slug = re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-")
    return slug or "untitled"


def _week_records(request, index, page_anatomy, site_layout):
    week = request["weeks"][index]
    if not isinstance(week, dict):
        raise AuthoringRuntimeError("week %d is not a mapping" % (index + 1))
    # `misconceptions` joins the required planning beats. check:week_plan_structure enforces
    # `common_misconceptions_or_failure_modes` as a STRUCTURAL completeness obligation, and the runtime
    # used to satisfy that obligation on the author's behalf with canned boilerplate — so the check
    # verified that the form was filled while the harness filled the form. Requiring the author to supply
    # the beat is structural, not pedagogical: nothing here judges whether the misconceptions are good,
    # which stays reviewer-judged under control:multiple_representations_visual_reasoning (advisory).
    for field in ("week_id", "title", "overview", "worked_example", "practice", "misconceptions"):
        if week.get(field) in (None, "", [], {}):
            raise AuthoringRuntimeError("week %d is missing required field: %s" % (index + 1, field))
    slug = _safe_slug(week.get("slug") or week["week_id"])
    visual = week.get("visual") or {}
    if not isinstance(visual, dict):
        raise AuthoringRuntimeError("week %s visual must be a mapping" % week["week_id"])
    decision = visual.get("decision", "not_needed")
    if not isinstance(decision, str):
        raise AuthoringRuntimeError("week %s visual.decision must be text" % week["week_id"])
    if decision not in {"required", "recommended", "optional", "not_needed"}:
        raise AuthoringRuntimeError("week %s has an invalid visual decision %r" % (week["week_id"], decision))
    visual_plan_ref = "_authoring/visual_plans/%s.yml" % slug if decision != "not_needed" else None
    # THE HARNESS DOES NOT FILL THE AUTHOR'S PLANNING BEATS. Every field below now comes from the request
    # or fails the run; none is defaulted to canned prose. `visual_reasoning_plan.rationale` is required
    # for EVERY decision, not only `not_needed`: a rationale invented for a `recommended` visual is the
    # same impersonation, just on a branch check:week_plan_structure does not currently inspect.
    if not str(visual.get("rationale") or "").strip():
        raise AuthoringRuntimeError(
            "week %s must supply visual.rationale — the reasoned visual_need_decision is a planning beat "
            "the author records, and the runtime will not write one on their behalf" % week["week_id"])
    if not week.get("source_pointers"):
        raise AuthoringRuntimeError(
            "week %s must supply source_pointers (titles only) — the runtime will not substitute a "
            "placeholder for the week's source basis" % week["week_id"])
    week_plan = {
        "schema_type": "week_plan", "week_id": week["week_id"],
        "examples_or_cases_to_use": [week["worked_example"]],
        "common_misconceptions_or_failure_modes": week["misconceptions"],
        "source_pointers": week["source_pointers"],
        "low_stakes_practice": week["practice"],
        "visual_reasoning_plan": {"visual_need_decision": decision,
                                  "rationale": visual["rationale"],
                                  "visual_plan_ref": visual_plan_ref},
        "assessment_outline_target": "assessment-outline.qmd", "public_private_boundary_note": "Ungraded public practice only; graded details remain outside this page.",
        "known_limitations": "Draft source only; no correctness, accessibility conformance, source-rights, or release claim.",
    }
    visual_plan = None
    if decision != "not_needed":
        plan = visual.get("plan") or {}
        if not isinstance(plan, dict):
            raise AuthoringRuntimeError("week %s visual.plan must be a mapping" % week["week_id"])
        visual_plan = {
            "schema_type": "visual_plan", "visual_id": plan.get("visual_id", "%s-visual" % slug),
            "visual_role": plan.get("visual_role", "conceptual_relation"),
            "meaning_bearing": bool(plan.get("meaning_bearing", True)),
            "teaching_purpose": plan.get("teaching_purpose", "Support interpretation of the supplied worked example."),
            "provenance_posture": plan.get("provenance_posture", "synthetic"),
            "artifact_relationship": plan.get("artifact_relationship", {"linked_example_ids": [week["week_id"]], "representation_translation": "Adjacent explanatory text", "page_placement": "after worked example"}),
            "accessibility_strategy": plan.get("accessibility_strategy", {"essential_message": "The explanatory relationship is stated in text.", "short_alt": "Synthetic conceptual diagram.", "nonvisual_equivalent": "Adjacent explanatory text", "human_review_note": "Rendered review remains human-reserved."}),
            "generation_engine": plan.get("generation_engine", "markdown_table"),
            "caption": plan.get("caption", "Synthetic instructional visual planned for a draft page."),
        }
        asset_id = plan.get("asset_id")
        if asset_id is not None:
            asset = _rich_asset_by_id(request, asset_id)
            if not asset:
                raise AuthoringRuntimeError("week %s visual.plan.asset_id is not declared by the rich-course manifest" % week["week_id"])
            visual_plan["asset_id"] = asset_id
            visual_plan["asset_target_path"] = asset.get("target_path")
            visual_plan["asset_alt_text"] = asset.get("alt_text")
    source_ids = list(week.get("source_ids") or [])
    page = {
        "schema_type": "public_course_page", "page_id": slug,
        "sections": list(page_anatomy["compiled"]["required_sections"]), "worked_or_example_case": week["worked_example"],
        "source_pointer": (week.get("source_pointers") or ["Human-supplied authoring input"])[0],
        "source_ids": source_ids,
        "lab_routes": _rich_lab_links_for_week(request, week),
        "resource_links": _rich_resources_for_week(request, week),
        "provenance": {"source_basis": (source_ids[0] if source_ids else "human-supplied authoring input"),
                        "license_note": "Source-rights review remains human-reserved.",
                        "adaptation_level": "draft", "provenance_owner": "human author", "public_private": "public"},
        "math_rendering": site_layout["compiled"]["math_rendering"], "code_rendering": "live_text",
        "visuals": ([] if not visual_plan else [{"visual_id": visual_plan["visual_id"], "meaning_bearing": visual_plan["meaning_bearing"],
                                                    "nonvisual_alternative": (visual_plan["accessibility_strategy"] or {}).get("nonvisual_equivalent"),
                                                    "evidence": ("manifest-listed local static SVG; rendered review remains human-reserved"
                                                                 if visual_plan.get("asset_id") else
                                                                 "planned; rendered review remains human-reserved")}]),
        "public_private_boundary_note": "Public ungraded material only; the LMS is authoritative for graded specifics.",
        "next_week_bridge": week.get("next_week_bridge", "The next draft week is selected by a human author."),
    }
    return slug, week, week_plan, visual_plan, page


def _profile_section_text(week, page, visual_plan, section, index):
    """Assign supplied public week inputs to a selected anatomy role.

    The current canonical profile uses familiar labels, while the positional
    fallback keeps the compiler data-driven for a synthetic compatible profile
    whose labels differ.  It never imports additional course content.
    """
    name = str(section.get("name") or "")
    key = re.sub(r"[^a-z0-9]+", "", name.casefold())
    if "overview" in key or "orientation" in key or "why" in key:
        return str(week["overview"])
    if "learning" in key or "objective" in key or "focus" in key:
        focus = week.get("learning_focus") or week.get("learning_objectives") or []
        if isinstance(focus, str):
            focus = [focus]
        if isinstance(focus, list) and focus:
            return "\n".join("- %s" % str(item) for item in focus)
        return "The learning focus remains within the supplied synthetic week scope."
    if "worked" in key or "example" in key or "method" in key:
        return str(week["worked_example"])
    if "practice" in key or "try" in key or "exercise" in key:
        return str(week["practice"])
    if "visual" in key and visual_plan:
        lines = []
        asset_path = visual_plan.get("asset_target_path")
        asset_alt = visual_plan.get("asset_alt_text")
        if isinstance(asset_path, str) and asset_path.startswith("assets/") and isinstance(asset_alt, str) and asset_alt.strip():
            lines += ["![%s](../%s)" % (asset_alt, asset_path), ""]
        lines += [str(visual_plan["caption"]), "",
                  "Nonvisual equivalent: %s" % (
                      (visual_plan["accessibility_strategy"] or {}).get("nonvisual_equivalent") or
                      "Adjacent explanatory text.")]
        return "\n".join(lines)
    if "lab" in key or "notebook" in key:
        routes = page.get("lab_routes") or []
        if routes:
            return "\n".join("- [%s](../%s)" % (item["title"], item["href"]) for item in routes)
        return "No local lab route is included for this draft page."
    if "resource" in key or "source" in key:
        rows = page.get("resource_links") or []
        lines = ["- [Course resources](../resources.qmd)"]
        lines.extend("- %s (synthetic source linkage: %s)" %
                     (item["title"], ", ".join(item.get("source_ids") or [])) for item in rows)
        pointers = week.get("source_pointers") or []
        lines.extend("- Source pointer: %s" % str(pointer) for pointer in pointers)
        return "\n".join(lines)
    if "assessment" in key or "boundary" in key:
        return page["public_private_boundary_note"]
    if "ahead" in key or "next" in key or "wrap" in key:
        return page["next_week_bridge"]
    positional = (str(week["overview"]), str(week["worked_example"]), str(week["practice"]))
    return positional[index] if index < len(positional) else (
        "This draft section remains within the supplied week scope: %s" % str(week["overview"])
    )


# =====================================================================================================
# THE SHARED PAGE-ASSEMBLY SEAM
#
# Extracted 2026-08-01 for AW-1 (the authorization-bound staged preview), which needs to lay out a weekly
# page under a resolved anatomy and must not fork a second Markdown writer to do it. Only the ASSEMBLY is
# shared — where a heading goes and how a section block is spelled. WHAT goes in a section stays with each
# caller, because the two callers answer that question from different places: this runtime assigns supplied
# week inputs to profile roles (`_profile_section_text`), and AW-1 revises an observed existing artifact
# using human-supplied text. Sharing the assembly and not the content is what keeps one page grammar
# without pretending the two operations are the same operation.
#
# `_page_text` below is byte-identical to its pre-extraction output; the seam is a refactor, not a change.
# =====================================================================================================
def compose_section_block(level, name, text):
    """One anatomy section, as the line list a page body is built from: heading at its declared level,
    a blank line, then the body. Returned with its LEADING separator so blocks concatenate directly."""
    return ["", "%s %s" % ("#" * int(level), name), "", str(text)]


def compose_page_body(title_level, title, sections):
    """A page body from a title line and an ordered list of {level, name, text} section mappings.

    THE single Markdown page assembly in v3. A second one would be the place where two operations quietly
    disagreed about what a v3 weekly page looks like — and neither would be wrong, which is worse.
    """
    lines = ["%s %s" % ("#" * int(title_level), title)] if title_level else []
    for section in sections:
        lines += compose_section_block(section["level"], section["name"], section["text"])
    return "\n".join(lines)


def _page_text(week, page, visual_plan, page_anatomy):
    required_sections = page_anatomy["compiled"]["required_sections"]
    sections = [{"level": section["level"], "name": section["name"],
                 "text": _profile_section_text(week, page, visual_plan, section, index)}
                for index, section in enumerate(required_sections)]
    section_keys = {re.sub(r"[^a-z0-9]+", "", section["name"].casefold()) for section in required_sections}
    if visual_plan and not any("visual" in key for key in section_keys):
        visual_section = {"name": "Visual plan note", "level": 2}
        sections.append({"level": 2, "name": "Visual plan note",
                         "text": _profile_section_text(week, page, visual_plan, visual_section, 0)})
    if not any("assessment" in key or "boundary" in key for key in section_keys):
        sections.append({"level": 2, "name": "Assessment boundary",
                         "text": page["public_private_boundary_note"]})
    if not any("ahead" in key or "next" in key or "wrap" in key for key in section_keys):
        sections.append({"level": 2, "name": "Looking ahead", "text": page["next_week_bridge"]})
    return compose_page_body(page_anatomy["compiled"]["title_level"], week["title"], sections)


def _declared_visuals_for(visual_plan):
    """The plan's declared visual list, in the shape the attribution helper reads.

    Deliberately built from the PLAN only. The attribution helper then has to find each declared id on the
    page by an id/anchor, an asset-target, or a caption signal — so a declaration that reached no page cannot
    attribute itself to anything.
    """
    if not visual_plan or not visual_plan.get("visual_id"):
        return []
    row = {"visual_id": visual_plan["visual_id"], "caption": visual_plan.get("caption")}
    if visual_plan.get("asset_target_path"):
        row["asset_target_path"] = visual_plan["asset_target_path"]
    return [row]


def _week_runtime_evidence(request, week, slug, visual_plan, course_root=None, page_rel=None,
                           visual_standard_selected=None):
    """Build private sidecars for the active week runbook without inventing evidence.

    A normal plan is recorded as planned-but-not-inserted. The deliberately
    narrow rich-course fixture may instead reference one hash-checked local
    synthetic SVG from its manifest; neither case fabricates execution or
    rendered-accessibility evidence. Statistics-family argument details and
    executable claims must come from explicit request fields when applicable.

    THE PAGE SIDE IS NOW OBSERVED, NOT DECLARED. `page_visual_ids` and `page_source_only` used to be derived
    from the SAME request field as `visual_plan_ids` (and from the literal `[]`), so
    `check:week_visual_links` reconciled a record against itself and zero findings was guaranteed by
    construction — migration/v2-v3-enforcement-comparison.2026-07-29.yml classified it TAUTOLOGICAL and named
    this exact restoration. When `course_root`/`page_rel` are supplied, the page side is read from the WRITTEN
    artifact by the shared observer. When they are not, the fields are recorded as UNOBSERVED with a reason
    rather than as empty lists, because an empty list reads like a clean reconciliation.
    """
    visual = week.get("visual") or {}
    decision = visual.get("decision", "not_needed")
    visual_id = visual_plan.get("visual_id") if visual_plan else None
    reconciliation = {
        "schema_type": "week_slice_reconciliation",
        "week": week["week_id"],
        "visual_plan_ids": [visual_id] if visual_id else [],
    }
    if course_root is not None and page_rel:
        observation = artifact_observation.observe_instructional_file(str(course_root), page_rel)
        attribution, unattributed, unplanned = visual_evidence_check.attribute_declared_visuals(
            observation, _declared_visuals_for(visual_plan))
        swo = observation["visuals"]["source_without_output"]
        reconciliation.update({
            "page_visual_ids": sorted(attribution),
            "page_source_only": [str(r["chunk_line"]) for r in swo
                                 if r.get("status") == "source_without_output"],
            "page_evidence_basis": "observed_artifact",
            "observed_page_ref": page_rel,
            "observed_source_digest": observation["provenance"]["source_digest"],
            "observed_visual_ids": observation["visuals"]["counted_visual_ids"],
            "observed_unplanned_visual_ids": unplanned,
            "unattributed_declared_visual_ids": unattributed,
            "attribution": attribution,
        })
    else:
        reconciliation.update({
            "page_visual_ids": [],
            "page_source_only": [],
            "page_evidence_basis": "not_observed",
            "page_evidence_not_observed_reason":
                "no written artifact was supplied to this evidence build, so the page side of this "
                "reconciliation was NOT observed. The empty lists above are an absence of observation, not a "
                "finding that the page matches its plan.",
        })
    # SELECTION IS THE DISCRIMINATOR (owner-ratified `family_binding_by_discipline_name` = B, 2026-07-30).
    # It is DERIVED from the run's own resolved control-profile composition — whether that composition pins
    # control:statistics_visual_argument_standard — and never from the course's name. `course_family` is
    # still written because a plan record must say which course it belongs to; nothing reads it to decide
    # applicability. `None` is passed through as an absent declaration, which check:visual_argument_plan
    # treats as an ERROR rather than a clean skip, so a run cannot escape the standard by omission.
    argument = {
        "schema_type": "visual_argument_plan",
        "course_family": str((request.get("course") or {}).get("course_family") or ""),
        "visual_argument_standard_selection": (
            None if visual_standard_selected is None
            else ("selected" if visual_standard_selected else "not_selected")),
        "visual_need_decision": decision,
        "no_visual_rationale": visual.get("rationale") if decision == "not_needed" else None,
        "visual_argument_plan": visual.get("visual_argument_plan"),
        "visual_artifacts": visual.get("visual_artifacts") or [],
        "visual_argument_exempt_rationale": visual.get("visual_argument_exempt_rationale"),
    }
    mode = week.get("executable_claims_mode", (request.get("course") or {}).get("executable_claims_mode"))
    execution = None
    if mode:
        if mode == "intentionally_unverified":
            rationale = week.get("executable_claims_rationale", (request.get("course") or {}).get("executable_claims_rationale"))
            execution = {
                "schema_type": "executable_claims_evidence", "page_ref": "notes/%s.qmd" % slug,
                "runtime": "not run", "seed_policy": "not applicable; code execution is disabled",
                "run_date": "not run", "runner": "no execution performed", "extraction": "not applicable",
                "computed_evidence_status": "not_run", "correctness_signoff_status": "pending_human_review",
                "boundary_statement": "PRIVATE evidence record; no key, solution, or grading content.",
                "executable_claims_mode": mode, "rationale": rationale,
                "public_claim_lines": [], "records": [],
            }
        else:
            supplied = week.get("executable_claims_evidence")
            if not isinstance(supplied, dict):
                raise AuthoringRuntimeError("week %s selects executable_claims_mode %r but supplies no explicit private executable_claims_evidence record"
                                            % (week["week_id"], mode))
            execution = dict(supplied)
            execution.setdefault("schema_type", "executable_claims_evidence")
            execution.setdefault("page_ref", "notes/%s.qmd" % slug)
            execution.setdefault("executable_claims_mode", mode)
    return reconciliation, argument, execution


def _visual_decision_document(request, weeks):
    """Return the private visual-summary projection for a declared run scope."""
    scope = str(request.get("authoring_run_scope") or "week_slice")
    doc = {"schema_type": "authoring_run_report", "authoring_run_scope": scope}
    if scope in {"full_course", "full_course_express", "express", "full_course_build"}:
        rows = []
        for _slug, week, _week_plan, visual_plan, _page in weeks:
            visual = week.get("visual") or {}
            decision = visual.get("decision", "not_needed")
            row = {
                "week_id": week["week_id"], "visual_need_decision": decision,
                # Author-supplied by construction: _week_records refuses a week without visual.rationale,
                # so this projection reports what the author recorded and never a stand-in for it.
                "rationale": visual["rationale"],
            }
            if decision in {"required", "recommended"}:
                row.update({
                    "planned_status": "planned_not_rendered",
                    "proposed_visual_artifact_id": visual_plan.get("visual_id") if visual_plan else None,
                    "render_evidence": "planned_only",
                })
            elif decision == "not_needed":
                row["planned_status"] = "not_needed_with_rationale"
            rows.append(row)
        doc["visual_decision_summary"] = {"weeks": rows, "scheduled_weeks": len(rows)}
    return doc


def _declared_plan_for_observation(week, visual_plan, records, slug):
    """The DECLARED side handed to the observed-evidence checks.

    Assembled from the week plan and the visual plan — never from the observation. Everything here is a
    PROMISE; the checks' job is to test each promise against the artifact, so this function deliberately
    contains no measurement and reads no page.
    """
    focus = week.get("learning_focus") or week.get("learning_objectives") or []
    if isinstance(focus, str):
        focus = [focus]
    declared = {
        "course_family": str((week.get("course") or {}).get("course_family")
                             or week.get("course_family") or ""),
        "learning_outcomes": [str(x) for x in focus if str(x).strip()],
        "visual_artifacts": _declared_visuals_for(visual_plan),
    }
    for item_slug, _rec, _arg, execution in records.get("week_runtime_evidence", []):
        if item_slug == slug and execution is not None:
            declared["executable_claims_evidence"] = execution
    return declared


def _record_observed_evidence(record, course_root, slug, week, visual_plan, context, records):
    """Invoke the two observed-evidence checks over the WRITTEN page and record their per-property discharge.

    APPLICABILITY IS DERIVED, NOT DECLARED. Whether these checks can evaluate anything follows from the run's
    own resolved control-profile composition — specifically whether it selects a course-family anatomy profile —
    and from the artifact the run actually produced. There is no optional request field to remember. Where the
    composition selects nothing, the checks are still RECORDED, with `not_started` and the reason naming what
    the composition omitted, because an omitted entry and a passing entry are indistinguishable to a reader.
    """
    page_rel = "notes/%s.qmd" % slug
    if context is None or context.get("anatomy") is None:
        reason = ("the resolved control-profile composition for this operation selects no course-family page "
                  "anatomy profile (%s), so the written page was observed but no anatomy, extent, example, "
                  "practice or outcome expectation was available to compare it against. This is NOT a finding "
                  "that the page is sound. A BLOCKING human-reserved selection decision is recorded with this "
                  "run (weekly_page_construction_profile_selection); the artifact is a draft candidate that "
                  "nothing has been measured against."
                  % ((context or {}).get("anatomy_unresolved_reason") or "no composition was resolved"))
        record("check:page_observed_anatomy", [], status="not_started", status_reason=reason)
        record("check:page_observed_visual_evidence", [], status="not_started", status_reason=reason)
        return
    declared = _declared_plan_for_observation(week, visual_plan, records, slug)
    anatomy_result = observed_anatomy_check.run_path(
        str(course_root), page_rel, context["control_profile"], declared=declared)
    entry = anatomy_result["receipt_entry"]
    record("check:page_observed_anatomy", entry.get("errors") or [], entry.get("warnings"),
           status=entry["status"], status_reason=entry.get("status_reason"),
           properties=entry.get("properties"))
    visual_result = visual_evidence_check.run_path(
        str(course_root), page_rel, context["control_profile"], declared=declared)
    ventry = visual_result["receipt_entry"]
    record("check:page_observed_visual_evidence", ventry.get("errors") or [], ventry.get("warnings"),
           status=ventry["status"], status_reason=ventry.get("status_reason"),
           properties=ventry.get("properties"))


VISUAL_ARGUMENT_STANDARD = "control:statistics_visual_argument_standard"


def _visual_standard_selected(resolved_plans):
    """Did THIS run's resolved composition select the statistics visual-argument standard?

    Returns True / False, or None when the week-slice operation resolved no composition at all — and the
    distinction matters. `None` is written into the plan record as an ABSENT declaration, which
    check:visual_argument_plan treats as an ERROR rather than a clean skip, so a run cannot escape the
    standard by failing to say anything. `False` is a DECLARED non-selection and is an honest
    `not_applicable`.

    The course's discipline or name is not consulted anywhere in this path.
    """
    plan = (resolved_plans or {}).get("author_week_slice")
    if not plan:
        return None
    profile_ref = str((plan.get("resolved_run_plan") or {}).get("control_profile") or "").split("@", 1)[0]
    if not profile_ref:
        return None
    try:
        return observed_expectations.selects_control(profile_ref, VISUAL_ARGUMENT_STANDARD, root=str(ROOT))
    except observed_expectations.ExpectationError:
        return None


def _observed_expectation_context(resolved_plans):
    """Resolve the run's observed-evidence expectations from its OWN resolver-pinned control profile.

    The composition is not a runtime choice and is not an optional request field: the resolver already refuses
    an operation that names no `control_profile`, and it pins the whole inheritance chain into the resolved run
    plan. This reads that pin, so what the artifact is measured against is whatever the run resolved — with
    every value's source profile recorded alongside it.

    Returns (context, provenance) where `context` is None when the operation is absent. A composition that
    selects no anatomy profile is NOT an error here: it yields a context whose `anatomy` is None, and the checks
    then record each property `not_started` WITH its reason rather than passing or vanishing.
    """
    plan = (resolved_plans or {}).get("author_week_slice")
    if not plan:
        return None, None
    profile_ref = str((plan.get("resolved_run_plan") or {}).get("control_profile") or "").split("@", 1)[0]
    if not profile_ref:
        return None, None
    resolved = observed_expectations.resolve_settings(profile_ref, root=str(ROOT))
    anatomy_path = anatomy = None
    anatomy_error = None
    try:
        anatomy_path, anatomy = observed_expectations.anatomy_profile_path(resolved, root=str(ROOT))
    except observed_expectations.ExpectationError as exc:
        anatomy_error = str(exc)
    provenance = observed_expectations.provenance_record(profile_ref, resolved, root=str(ROOT))
    provenance["selected_anatomy_profile_path"] = anatomy_path
    if anatomy_error:
        provenance["anatomy_profile_unresolved_reason"] = anatomy_error
    # WHETHER THIS COMPOSITION CAN GOVERN AN ORDINARY WEEKLY ARTIFACT AT ALL, answered explicitly and carried
    # in the run's own expectation provenance. Before this, a composition supplying no page-construction
    # profile (control_profile:base_invariant is the live example) produced an artifact, observed it, and
    # reported every observed property `not_started` with an honest reason — truthful, and indistinguishable
    # at a glance from a run that had simply found nothing to say. The capability record turns that silence
    # into a named, blocking, human-reserved SELECTION decision. It installs no default: which construction a
    # course is held to is a pedagogical choice, and OPERATING_RULES.md section 5 forbids assuming one.
    capability = observed_expectations.page_construction_capability(profile_ref, resolved, root=str(ROOT))
    provenance["page_construction_capability"] = capability
    return {"control_profile": profile_ref, "resolved": resolved, "anatomy": anatomy,
            "anatomy_path": anatomy_path, "anatomy_unresolved_reason": anatomy_error,
            "capability": capability}, provenance


def _validate_generated(records, course_root, template_bindings, observed_context=None):
    checks = []

    def record(name, errors, warnings=None, status=None, status_reason=None, properties=None):
        """Record one check outcome HONESTLY.

        `passed_automated` means the check ran and found nothing. It may NOT be used for a check that
        evaluated no rule, and a check that was not evaluated may not be omitted from the receipt
        either — an omitted check and a passing check are indistinguishable to a reader, which is how
        `check:executable_claims_evidence` used to vanish whenever no mode was declared.

        `status` therefore accepts the honest gate_status values from the canonical ladder
        (docs/vocabulary.md): `not_applicable` (the check genuinely does not apply to this artifact) and
        `not_started` (nothing was built for it to evaluate). Both REQUIRE a reason, so the receipt says
        why rather than implying a pass.
        """
        # `blocked` is the ladder value for "ran and found something"; the old literal "failed" was off the
        # canonical gate_status ladder entirely (docs/vocabulary.md), so a receipt could carry a status no
        # governed vocabulary defines.
        resolved = status or ("passed_automated" if not errors else "blocked")
        if resolved not in acct.RUNTIME_ASSIGNABLE:
            raise AuthoringRuntimeError("check %s recorded an unrecognized status %r" % (name, resolved))
        if resolved in acct.NEEDS_REASON and not str(status_reason or "").strip():
            raise AuthoringRuntimeError("check %s recorded %s without a reason" % (name, resolved))
        entry = {"check": name, "errors": list(errors or []), "status": resolved}
        if status_reason:
            entry["status_reason"] = str(status_reason)
        if warnings:
            entry["warnings"] = list(warnings)
        if properties:
            # PER-PROPERTY discharge. A check that covers several product properties must say what happened to
            # each of them: a page whose anatomy is clean and whose practice section is missing would otherwise
            # show ONE status, and a reader could not tell which property was which or whether one was evaluated
            # at all. The accounting module validates the block and refuses an entry whose aggregate is better
            # than its worst property, so this cannot be padded.
            entry["properties"] = list(properties)
            findings = acct.property_findings(name, entry)
            if findings:
                raise AuthoringRuntimeError(
                    "check %s recorded a malformed per-property discharge: %s" % (name, "; ".join(findings)))
        checks.append(entry)
        if errors:
            raise AuthoringRuntimeError("%s rejected generated record: %s" % (name, "; ".join(errors)))

    if "intake" in records:
        brief, charter, model, strategy, source_map = records["intake"]
        record("check:course_brief_structure", course_brief_check.validate_brief(brief))
        record("check:derived_model_charter_consistency", model_check.validate(charter))
        record("check:derived_model_charter_consistency", model_check.validate(model))
        record("check:derived_model_charter_consistency", model_check.validate(strategy))
        record("check:source_authority_map_structure", source_check.validate_map(source_map))
    if "shell" in records:
        _config, shell, nav, syllabus, _manifest = records["shell"]
        record("check:course_shell_structure", shell_check.validate(shell))
        record("check:course_shell_structure", shell_check.validate(nav))
        record("check:course_shell_structure", shell_check.validate(syllabus))
        record("check:public_boundary_scan", public_boundary_check.scan(shell))
        record("check:public_boundary_scan", public_boundary_check.scan(nav))
        record("check:public_boundary_scan", public_boundary_check.scan(syllabus))
        record("check:accessibility_static_lint", accessibility_lint.validate_page(
            _heading_record_for_page("Syllabus summary", [], None)))
    if "outline" in records:
        record("check:public_assessment_outline_structure", outline_check.validate_outline(records["outline"]))
        record("check:public_boundary_scan", public_boundary_check.scan(records["outline"]))
    for item in records.get("weeks", []):
        slug, _week, week_plan, visual_plan, page = item
        page_anatomy = _bound_template(template_bindings, "author_week_slice", "page_anatomy")
        record("check:week_plan_structure", week_check.validate_week_plan(week_plan))
        if visual_plan:
            record("check:visual_plan_structure", visual_check.validate_visual_plan(visual_plan))
        else:
            # DERIVED not_applicable, not silence. A week whose visual_need_decision is `not_needed` builds
            # no visual plan, so there is nothing for this check to validate — but omitting the entry made
            # it indistinguishable from a pass, which is exactly the hole closed for executable_claims.
            record("check:visual_plan_structure", [], status="not_applicable",
                   status_reason="week %s recorded visual_need_decision `not_needed`, so no visual plan "
                                 "was built for this check to validate" % week_plan.get("week_id"))
        record("check:public_page_structure", page_check.validate_page(
            page, required_anatomy=page_anatomy["compiled"]["required_sections"]
        ))
        record("check:public_boundary_scan", public_boundary_check.scan(page))
        record("check:accessibility_static_lint", accessibility_lint.validate_page(
            _heading_record_for_page(page["page_id"], page["sections"], visual_plan)
        ))
        result = template_conformance.run(str(course_root / "notes" / (slug + ".qmd")), str(page_anatomy["path"]))
        record("check:template_conformance", result.get("findings") if not result.get("conformant") else [])
        _record_observed_evidence(record, course_root, slug, _week, visual_plan, observed_context, records)
    for _slug, reconciliation, argument, execution in records.get("week_runtime_evidence", []):
        record("check:week_visual_links", [], week_visual_links_check.reconcile(reconciliation))
        argument_errors, argument_warnings = visual_argument_check.validate(argument)
        if not argument_errors and not visual_argument_check.applies(argument):
            # DECLARED non-stats family: the stats visual-argument standard genuinely does not bind, which
            # is `not_applicable` — not a pass. (An UNDECLARED family is now an error inside the checker,
            # so it can no longer reach this branch and be mistaken for a considered non-applicability.)
            record("check:visual_argument_plan", [], argument_warnings, status="not_applicable",
                   status_reason="this run's resolved control-profile composition does not select "
                                 "control:statistics_visual_argument_standard, so it does not bind this "
                                 "week. The course's discipline or name is NOT what decides this: since the "
                                 "owner-ratified decision `family_binding_by_discipline_name` (option B) the "
                                 "standard binds on explicit profile SELECTION. Course %r was not consulted "
                                 "for applicability." % str(argument.get("course_family")))
        else:
            record("check:visual_argument_plan", argument_errors, argument_warnings)
        if execution is not None:
            execution_errors, execution_warnings = executable_claims_check.validate(execution)
            record("check:executable_claims_evidence", execution_errors, execution_warnings)
        else:
            # The check USED TO VANISH here. An absent entry reads exactly like a passing one, so a week
            # full of numeric claims could be authored with no execution-evidence obligation and no trace
            # that anything was skipped. It is now recorded as not_started, naming the omitted declaration.
            record("check:executable_claims_evidence", [], status="not_started",
                   status_reason="no executable_claims_mode was declared for this week, so no "
                                 "executable-claims evidence record was built and none was evaluated; "
                                 "this is NOT a finding that the page's numeric claims are supported")
    if "visual_decision_document" in records:
        summary_errors, summary_warnings = visual_summary_check.validate(records["visual_decision_document"])
        record("check:visual_decision_summary", summary_errors, summary_warnings)
    return checks


def _source_digest(root: Path, exclude_names=("_site", "_state", ".quarto", "_freeze")):
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root)
        if any(part in exclude_names for part in rel.parts):
            continue
        rows.append((rel.as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join("%s %s" % row for row in rows).encode("utf-8")).hexdigest(), rows


STATE_EVIDENCE_EXCLUDED = {
    "_state/authoring/runtime_receipt.yml",
    # Local-render evidence is written after the draft receipt and binds its
    # own source/output digests; including it here would make a render alter
    # the original structured-record evidence set.
    "_state/authoring/local_render_evidence.yml",
}


def _state_evidence_digest(root: Path):
    """Digest the generated private records independently of public source.

    Source and `_site` intentionally remain separate, but generated intake,
    shell, page, plan, resolver, and report records still need durable
    accounting.  This digest covers the exact private evidence set while
    excluding its self-referential receipt and later local-render evidence.
    """
    state_root = root / "_state"
    rows = []
    if not state_root.is_dir():
        return hashlib.sha256(b"").hexdigest(), rows
    for path in sorted(p for p in state_root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if rel in STATE_EVIDENCE_EXCLUDED:
            continue
        rows.append((rel, hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join("%s %s" % row for row in rows).encode("utf-8")).hexdigest(), rows


def execute(request_path, input_root, target_root, *, dry_run=False):
    raw_input_root, raw_target_root = Path(input_root), Path(target_root)
    if raw_input_root.exists() and _is_link_like(raw_input_root) or raw_target_root.exists() and _is_link_like(raw_target_root):
        raise AuthoringRuntimeError("input_root and target_root may not be symlinks or junctions")
    input_root = raw_input_root.resolve()
    target_root = raw_target_root.resolve()
    if not input_root.is_dir():
        raise AuthoringRuntimeError("input_root must exist and be a directory")
    request_path = _resolve_under(input_root, request_path, "request path", must_exist=True)
    if not target_root.exists() or not target_root.is_dir():
        raise AuthoringRuntimeError("target_root must exist and be a directory: %s" % target_root)
    if _unsafe_authoring_target(target_root):
        raise AuthoringRuntimeError("target_root is a public/render/export/LMS/AP surface and is refused: %s" % target_root)
    public_markers = _public_project_markers_in_lineage(target_root)
    if public_markers:
        raise AuthoringRuntimeError(
            "target_root is inside a public course/render tree and cannot receive bounded Authoring output: %s"
            % ", ".join(public_markers)
        )
    if _paths_overlap(input_root, target_root):
        raise AuthoringRuntimeError("target_root must be disjoint from input_root")
    request = load_yaml(request_path)
    validate_request(request, input_root=input_root)
    output = request.get("output")
    if not isinstance(output, dict):
        raise AuthoringRuntimeError("output must be a mapping with an explicit course_root")
    course_rel = output.get("course_root")
    course_final = _resolve_under(target_root, course_rel, "output.course_root")
    if course_final.exists():
        raise AuthoringRuntimeError("refusing to overwrite an existing course root: %s" % course_final)
    if _unsafe_authoring_target(Path(course_rel)):
        raise AuthoringRuntimeError("output.course_root may not name a public/render/export/LMS/AP target: %s" % course_rel)
    # Reject an unsafe destination before resolver work. This keeps the path guard independently testable and
    # prevents an unsafe request from being masked by an unrelated selection-record error.
    resolved_plans = _resolve_operations(request)
    template_bindings = _resolve_authoring_template_bindings(resolved_plans)
    if dry_run:
        return {"dry_run": True, "course_root": str(course_final), "resolved_operations": sorted(resolved_plans)}

    staging = Path(tempfile.mkdtemp(prefix=".authoring-stage-", dir=str(target_root)))
    try:
        stage_course = staging / Path(course_rel)
        stage_course.mkdir(parents=True)
        records = {}
        rich_manifest = _rich_course_manifest(request)
        copied_rich_assets = []
        charter_status, charter_confirmation = _charter_confirmation(request)
        if "intake_diagnose" in request["operations"]:
            records["intake"] = _course_records(request, charter_status, charter_confirmation)
            for name, record in zip(("course_brief.yml", "course_charter.yml", "derived_course_model.yml", "production_strategy.yml", "source_authority_map.yml"), records["intake"]):
                dump_yaml(record, stage_course / "_state" / "intake" / name)
        if "author_course_shell" in request["operations"]:
            site_layout = _bound_template(template_bindings, "author_course_shell", "site_layout")
            config, shell, nav, syllabus, manifest = _shell_records(request, stage_course, site_layout)
            records["shell"] = (config, shell, nav, syllabus, manifest)
            dump_yaml(config, stage_course / "_quarto.yml")
            dump_yaml(shell, stage_course / "_state" / "authoring" / "course_site_shell.yml")
            dump_yaml(nav, stage_course / "_state" / "authoring" / "course_navigation.yml")
            dump_yaml(syllabus, stage_course / "_state" / "authoring" / "public_syllabus_stub.yml")
            dump_yaml(manifest, stage_course / "public_surface_manifest.yml")
            write_text("# %s\n\nThis is a local draft course candidate. It is not released or deployed." % request["course"]["title"], stage_course / "index.qmd")
            syllabus_lines = [
                "# Syllabus summary", "", "## Course identity", "", syllabus["course_identity_summary"],
                "", "## Outcomes overview", "",
            ] + ["- %s" % outcome for outcome in syllabus["outcomes_overview"]] + [
                "", "## Public policy summary", "", syllabus["public_policy_summary"],
                "", "## Assessment overview", "", syllabus["assessment_overview_descriptive"],
                "", "## LMS boundary", "", syllabus["lms_authoritative_note"],
            ]
            write_text("\n".join(syllabus_lines), stage_course / "syllabus.qmd")
            write_text("# Notes\n\nDraft notes are listed in the site navigation." , stage_course / "notes" / "index.qmd")
            selected_sections = dict(site_layout["compiled"]["navbar_sections"] + site_layout["compiled"]["sidebar_sections"])
            if "schedule" in selected_sections:
                write_text("# %s\n\nThis draft schedule is structural only. Calendar specifics remain human-confirmed in the LMS." %
                           selected_sections["schedule"], stage_course / "schedule.qmd")
            if "resources" in selected_sections:
                resource_lines = ["# %s" % selected_sections["resources"], "",
                                  "Public resource links remain subject to human source-rights review."]
                if rich_manifest and rich_manifest.get("resources"):
                    resource_lines += ["", "## Synthetic resource index", ""]
                    for resource in rich_manifest["resources"]:
                        resource_lines += ["### %s" % _profile_public_text(resource.get("title"), "rich resource title"), "",
                                           _profile_public_text(resource.get("description"), "rich resource description"), "",
                                           "Synthetic source linkage: %s" % ", ".join(resource.get("source_ids") or []), ""]
                write_text("\n".join(resource_lines), stage_course / "resources.qmd")
            if "labs" in selected_sections:
                lab_links = _rich_lab_routes(request)
                lab_lines = ["# %s" % selected_sections["labs"], "",
                             "These are local draft lab routes. Code execution is disabled; the LMS remains authoritative for any graded work.", ""]
                if lab_links:
                    lab_lines += ["## Available labs", ""]
                    lab_lines.extend("- [%s](%s)" % (item["title"], item["href"].split("/", 1)[1]) for item in lab_links)
                else:
                    lab_lines += ["No lab drafts are included in this bounded request."]
                write_text("\n".join(lab_lines), stage_course / "labs" / "index.qmd")
            # Only the rich synthetic fixture enables project.resources for
            # this local directory. The small generic fixture keeps it empty;
            # any source asset without a checked manifest is refused.
            (stage_course / "assets").mkdir(exist_ok=True)
            if rich_manifest:
                # The manifest was validated before staging; this second
                # hash check closes a same-run input swap before copy.
                copied_rich_assets = _copy_rich_manifest_assets(rich_manifest, input_root, stage_course)
                dump_yaml(rich_manifest, stage_course / "_authoring" / "synthetic_rich_course_manifest.yml")
                dump_yaml(_rich_source_linkage_record(rich_manifest, copied_rich_assets),
                          stage_course / "_state" / "authoring" / "source_linkage.yml")
                for lab in rich_manifest.get("labs") or []:
                    slug = _safe_slug(lab.get("slug") or lab.get("lab_id") or "lab")
                    write_text(_rich_lab_text(lab, rich_manifest), stage_course / "labs" / (slug + ".qmd"))
            write_text(GENERATED_STYLESHEET, stage_course / "styles.css")
            # Quarto otherwise creates this file on first render, which would make the source digest depend on
            # whether a local render had already happened. Treat it as deliberate generated-source hygiene.
            write_text("_site/\n.quarto/\n_freeze/\n_state/\n/.quarto/\n**/*.quarto_ipynb", stage_course / ".gitignore")
        if "author_public_assessment_outline" in request["operations"]:
            assessment_layout = _bound_template(template_bindings, "author_public_assessment_outline", "assessment_layout")
            outline = _outline_record(request, assessment_layout)
            records["outline"] = outline
            dump_yaml(outline, stage_course / "_authoring" / "assessment_outline.yml")
            lines = ["# Assessment outline", "", "This public draft describes preparation shape only.", "",
                     "## Selected public layout", "",
                     _profile_public_text(assessment_layout["record"].get("title"), "assessment layout title"), "",
                     "## Overall cadence", "", outline["assessment_layout_shape"]["cadence"], ""]
            for component in outline["assessment_layout_shape"]["assessment_components"]:
                lines += ["## %s" % component["kind"].replace("_", " ").title(), "",
                          "Cadence: %s" % component["cadence"], "",
                          "Relative stakes: %s" % component["stakes"], "",
                          "Weight bucket: %s" % component["weight_bucket"], ""]
            for item in outline["purpose_and_skill_target_per_category"]:
                lines += ["## %s" % item["category"], "", item["purpose"], "", "Skill target: %s" % item["skill_target"], ""]
            lines += [outline["public_prep_path"], "", outline["public_private_boundary_note"]]
            write_text("\n".join(lines), stage_course / "assessment-outline.qmd")
        if "author_week_slice" in request["operations"]:
            records["weeks"] = []
            records["week_runtime_evidence"] = []
            page_anatomy = _bound_template(template_bindings, "author_week_slice", "page_anatomy")
            site_layout = _bound_template(template_bindings, "author_course_shell", "site_layout")
            for index in range(len(request.get("weeks") or [])):
                slug, week, week_plan, visual_plan, page = _week_records(request, index, page_anatomy, site_layout)
                records["weeks"].append((slug, week, week_plan, visual_plan, page))
                dump_yaml(week_plan, stage_course / "_authoring" / "week_plans" / (slug + ".yml"))
                if visual_plan:
                    dump_yaml(visual_plan, stage_course / "_authoring" / "visual_plans" / (slug + ".yml"))
                dump_yaml(page, stage_course / "_state" / "authoring" / "page_records" / (slug + ".yml"))
                # THE PAGE IS WRITTEN FIRST, then observed. The order is load-bearing: the reconciliation's
                # page side must come from the artifact that was actually produced, and building the evidence
                # before the page existed is what forced it to be derived from the request instead.
                page_rel = "notes/%s.qmd" % slug
                write_text(_page_text(week, page, visual_plan, page_anatomy), stage_course / page_rel)
                reconciliation, argument, execution = _week_runtime_evidence(
                    request, week, slug, visual_plan, course_root=stage_course, page_rel=page_rel,
                    visual_standard_selected=_visual_standard_selected(resolved_plans))
                records["week_runtime_evidence"].append((slug, reconciliation, argument, execution))
                dump_yaml(reconciliation, stage_course / "_state" / "authoring" / "visual_reconciliation" / (slug + ".yml"))
                dump_yaml(argument, stage_course / "_state" / "authoring" / "visual_argument" / (slug + ".yml"))
                if execution is not None:
                    dump_yaml(execution, stage_course / "_state" / "execution_evidence" / (slug + ".yml"))
            records["visual_decision_document"] = _visual_decision_document(request, records["weeks"])
            dump_yaml(records["visual_decision_document"], stage_course / "_state" / "authoring" /
                      "visual_decision_summary.yml")
        observed_context, observed_provenance = _observed_expectation_context(resolved_plans)
        if observed_provenance is not None:
            # The composition the artifacts were measured against, with EVERY value's source profile beside
            # it. This is what makes the customization visible in the run's own evidence rather than only in
            # the profile files: a reader of the receipt can see that, say, minimum_prose_words was 120 and
            # that it came from the generated-draft child rather than from the live-course default.
            dump_yaml(observed_provenance,
                      stage_course / "_state" / "authoring" / "observed_expectation_resolution.yml")
        checks = _validate_generated(records, stage_course, template_bindings, observed_context)
        operation_evidence, evidence_checks = _write_operation_evidence(
            stage_course, resolved_plans, template_bindings,
            capability=(observed_context or {}).get("capability"))
        checks.extend(evidence_checks)
        source_digest, source_rows = _source_digest(stage_course)
        state_evidence_digest, state_evidence_rows = _state_evidence_digest(stage_course)
        candidate_mode = "draft_course_candidate" if "author_course_shell" in request["operations"] else "structured_records_only"
        receipt = {
            "schema_type": "authoring_runtime_receipt", "request_id": request["request_id"],
            "execution_classification": "autonomous_executor", "authorization": request["authority"]["authorization"],
            "charter_authority_status": charter_status,
            "course_root": str(Path(course_rel).as_posix()), "operations": request["operations"],
            "artifact_mode": candidate_mode, "render_eligible": candidate_mode == "draft_course_candidate",
            "resolved_runbooks": [p["resolved_run_plan"]["runbook"]["ref"] for p in resolved_plans.values()],
            "operation_evidence": operation_evidence,
            "checks": checks, "source_digest": source_digest, "source_files": [r[0] for r in source_rows],
            "state_evidence_digest": state_evidence_digest,
            "state_evidence_files": [r[0] for r in state_evidence_rows],
            "limitations": list(AUTHORING_RUNTIME_LIMITATIONS),
        }
        if observed_provenance is not None:
            receipt["observed_expectation_resolution"] = observed_provenance
        # Hoisted to the TOP of the receipt rather than left nested inside the expectation resolution. A
        # blocking human-reserved decision that a reader has to go looking for is a decision the run has not
        # really surfaced. The list is empty (not absent) on an ordinary run, so "no blocker" and "the field
        # was never written" stay distinguishable.
        capability = (observed_context or {}).get("capability")
        receipt["page_construction_capability"] = (
            capability.get("evaluable_for_ordinary_weekly_production") if capability else None)
        receipt["blocking_human_reserved_decisions"] = (
            [capability["blocking_decision"]] if capability and capability.get("blocking_decision") else [])
        dump_yaml(receipt, stage_course / "_state" / "authoring" / "runtime_receipt.yml")
        # The record-layer checks above validate component structures.  Validate the assembled filesystem
        # candidate as well, while it is still in staging, before it can become the declared draft output.
        import check_authoring_runtime as runtime_check  # noqa: PLC0415
        focused_errors = runtime_check.validate_path(stage_course)
        if focused_errors:
            raise AuthoringRuntimeError("check:authoring_runtime refused staged candidate: %s" % "; ".join(focused_errors))
        receipt["checks"].append({"check": "check:authoring_runtime", "errors": [], "status": "passed_automated"})
        dump_yaml(receipt, stage_course / "_state" / "authoring" / "runtime_receipt.yml")
        focused_errors = runtime_check.validate_path(stage_course)
        if focused_errors:
            raise AuthoringRuntimeError("check:authoring_runtime refused final staged receipt: %s" % "; ".join(focused_errors))
        course_final.parent.mkdir(parents=True, exist_ok=True)
        os.replace(stage_course, course_final)
        return {"dry_run": False, "course_root": str(course_final), "receipt": receipt}
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def _tree_digest(root: Path):
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rows.append((path.relative_to(root).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join("%s %s" % row for row in rows).encode("utf-8")).hexdigest(), rows


def _assert_no_symlinks(root: Path, label: str):
    """Keep a render's reads and writes inside its declared candidate tree."""
    if _is_link_like(root):
        raise AuthoringRuntimeError("%s may not be a symlink or junction: %s" % (label, root))
    for path in root.rglob("*"):
        if _is_link_like(path):
            raise AuthoringRuntimeError("%s contains a symlink or junction and is refused: %s" % (label, path))


RENDER_HOOK_KEYS = {
    "pre-render", "post-render", "pre_render", "post_render", "filter", "filters", "lua-filter",
    "lua_filters", "metadata-files", "metadata_file", "profile", "include-before-body", "include-after-body",
}


def render_hook_key_hits(node, where="_quarto.yml"):
    """Every RENDER_HOOK_KEYS key of a parsed Quarto configuration, as (key, dotted location) in document order.

    The configuration's KEYS are walked, at every depth and inside lists; values are never searched, so a title such as
    "Course profile: overview" is text and not a `profile:` hook. Shared by this module's render preflight
    (_render_config_errors) and the Course Draft kernel's (_course_draft._render_tree), which once searched the dumped
    YAML for the substring "<key>:" and so refused such a title."""
    hits = []
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).lower() in RENDER_HOOK_KEYS:
                hits.append((key, where))
            hits.extend(render_hook_key_hits(value, "%s.%s" % (where, key)))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            hits.extend(render_hook_key_hits(value, "%s[%d]" % (where, index)))
    return hits


def _candidate_site_layout_binding(source_root: Path):
    """Return the exact persisted shell profile binding for render preflight."""
    operation = "author_course_shell"
    plan_path = source_root / "_state" / "resolution" / operation / "resolved_run_plan.yml"
    application_path = source_root / "_state" / "authoring" / "profile_applications" / (operation + ".yml")
    if not plan_path.is_file() or not application_path.is_file():
        return None, ["renderable candidate lacks persisted site-layout plan/application evidence"]
    try:
        plan = load_yaml(plan_path)
        application = load_yaml(application_path)
        application_errors = validate_profile_application_record(source_root, operation, plan, application)
        if application_errors:
            return None, application_errors
        bindings = _resolve_authoring_template_bindings({operation: {"resolved_run_plan": plan}})
        return _bound_template(bindings, operation, "site_layout"), []
    except (AuthoringRuntimeError, OSError, yaml.YAMLError) as exc:
        return None, ["persisted site-layout profile evidence is invalid: %s" % exc]


def _render_config_errors(config, source_root: Path):
    """Return fail-closed errors for the generated local-render configuration.

    ``--no-execute`` governs executable code blocks, not project hooks or
    filters.  A bounded draft candidate therefore accepts only the deliberately
    generated Quarto subset below; a modified project configuration is refused
    before Quarto is invoked.
    """
    errors = []

    stylesheet = source_root / "styles.css"
    if not stylesheet.is_file() or stylesheet.read_text(encoding="utf-8", errors="replace") != GENERATED_STYLESHEET:
        errors.append("styles.css is not the exact bounded local generated stylesheet")
    if not isinstance(config, dict):
        return errors + ["_quarto.yml is not a YAML mapping"]

    site_layout, profile_errors = _candidate_site_layout_binding(source_root)
    errors.extend("persisted site-layout profile: %s" % error for error in profile_errors)
    if site_layout is None:
        return errors
    chrome = site_layout["compiled"]

    def rendered_text_error(value, where, *, permit_boundary_language=False):
        if not isinstance(value, str) or not value.strip():
            errors.append("%s must be non-empty local generated text" % where)
            return
        if not permit_boundary_language:
            private = PRIVATE_VALUE_RX.search(normalize_visible_text(value))
            if private:
                errors.append("%s carries forbidden private/graded text %r" % (where, private.group(0)))
        markup = unsafe_visible_markup_match(value)
        if markup:
            errors.append("%s carries unsupported raw HTML or presentation/link TeX markup %r" %
                          (where, markup.group(0)))
        unsafe = UNSAFE_RENDER_SOURCE_RX.search(value)
        if unsafe:
            errors.append("%s carries an unsafe render directive %r" % (where, unsafe.group(0)))

    errors.extend("unsafe Quarto hook/filter key %r at %s" % hit for hit in render_hook_key_hits(config))
    if set(config) != {"project", "website", "format", "execute"}:
        errors.append("_quarto.yml contains unsupported top-level configuration")
        return errors
    navbar_roles = [key for key, _label in chrome["navbar_sections"]]
    sidebar_roles = [key for key, _label in chrome["sidebar_sections"]]
    selected_roles = set(navbar_roles) | set(sidebar_roles)
    expected_public_pages = ["index.qmd", "syllabus.qmd"]
    if "schedule" in selected_roles:
        expected_public_pages.append("schedule.qmd")
    if "labs" in selected_roles:
        expected_public_pages.append("labs/index.qmd")
    if "resources" in selected_roles:
        expected_public_pages.append("resources.qmd")
    receipt_path = source_root / "_state" / "authoring" / "runtime_receipt.yml"
    receipt = load_yaml(receipt_path) if receipt_path.is_file() else {}
    if "author_public_assessment_outline" in (receipt.get("operations") or []):
        expected_public_pages.append("assessment-outline.qmd")
    rich_manifest = (source_root / "_authoring" / "synthetic_rich_course_manifest.yml").is_file()
    expected_render = expected_public_pages + ["notes/*.qmd"] + (["labs/*.qmd"] if rich_manifest else []) + ["!_state/", "!_authoring/"]

    project = config.get("project")
    if not isinstance(project, dict) or set(project) != {"type", "output-dir", "render", "resources"}:
        errors.append("_quarto.yml project block is not the bounded generated shape")
        return errors
    expected_resources = ["assets/"] if rich_manifest else []
    if project.get("type") != "website" or project.get("output-dir") != "_site" or project.get("resources") != expected_resources:
        errors.append("_quarto.yml must remain a website with local _site output")
    if project.get("render") != expected_render:
        errors.append("_quarto.yml render list is not the selected site-layout bounded allow-list")

    website = config.get("website")
    if not isinstance(website, dict) or set(website) != {"title", "navbar", "sidebar", "page-footer"}:
        errors.append("_quarto.yml website block is not the selected site-layout shape")
    else:
        rendered_text_error(website.get("title"), "_quarto.yml website title")
        rendered_text_error(website.get("page-footer"), "_quarto.yml page footer", permit_boundary_language=True)
        if website.get("page-footer") != chrome["footer_note"]:
            errors.append("_quarto.yml page footer does not match the pinned site-layout profile")
        navbar, sidebar = website.get("navbar"), website.get("sidebar")
        expected_navbar = [{"href": SITE_SECTION_ROUTES[key], "text": label}
                           for key, label in chrome["navbar_sections"]]
        if "author_public_assessment_outline" in (receipt.get("operations") or []):
            expected_navbar.append({"href": "assessment-outline.qmd", "text": "Assessment outline"})
        notes = sorted(path.relative_to(source_root).as_posix() for path in (source_root / "notes").glob("*.qmd")
                       if path.name != "index.qmd") if (source_root / "notes").is_dir() else []
        lab_pages = sorted(path.relative_to(source_root).as_posix() for path in (source_root / "labs").glob("*.qmd")
                           if path.name != "index.qmd") if (source_root / "labs").is_dir() else []

        def qmd_title(relative):
            try:
                for line in (source_root / relative).read_text(encoding="utf-8").splitlines():
                    if line.startswith("# "):
                        return line[2:].strip()
            except OSError:
                pass
            return Path(relative).stem

        expected_sidebar = []
        for key, label in chrome["sidebar_sections"]:
            if key == "notes":
                expected_sidebar.append({"href": "notes/index.qmd", "text": label})
                expected_sidebar.extend({"href": path, "text": path.rsplit("/", 1)[-1].replace(".qmd", "")}
                                        for path in notes)
            elif key == "labs":
                expected_sidebar.append({"href": "labs/index.qmd", "text": label})
                expected_sidebar.extend({"href": path, "text": qmd_title(path)} for path in lab_pages)
            else:
                expected_sidebar.append({"href": SITE_SECTION_ROUTES[key], "text": label})
        if not isinstance(navbar, dict) or set(navbar) != {"left", "background", "pinned"} \
                or navbar.get("left") != expected_navbar or navbar.get("background") != chrome["navbar_background"] \
                or navbar.get("pinned") is not chrome["navbar_pinned"]:
            errors.append("_quarto.yml navbar does not exactly materialize the pinned site-layout profile")
        if not isinstance(sidebar, dict) or set(sidebar) != {"style", "contents"} \
                or sidebar.get("style") != chrome["sidebar_style"] or sidebar.get("contents") != expected_sidebar:
            errors.append("_quarto.yml sidebar does not exactly materialize the pinned site-layout profile")
        allowed_navigation_targets = {
            path.relative_to(source_root).as_posix()
            for path in source_root.rglob("*.qmd")
            if not any(part in {"_site", "_state", "_authoring", ".quarto", "_freeze"}
                       for part in path.relative_to(source_root).parts)
        }
        for area, items in (("navbar", navbar.get("left") if isinstance(navbar, dict) else []),
                            ("sidebar", sidebar.get("contents") if isinstance(sidebar, dict) else [])):
            for item in items or []:
                href = item.get("href") if isinstance(item, dict) and set(item) == {"href", "text"} else None
                raw = Path(str(href or ""))
                if not isinstance(item, dict) or not isinstance(item.get("text"), str) or not href \
                        or raw.is_absolute() or ".." in raw.parts or "://" in str(href) or str(href).lower().startswith("javascript:"):
                    errors.append("_quarto.yml %s contains an unsafe navigation item" % area)
                    continue
                rendered_text_error(item.get("text"), "_quarto.yml %s navigation text" % area)
                if raw.as_posix() not in allowed_navigation_targets:
                    errors.append("_quarto.yml %s points outside the bounded generated public-page set: %s" %
                                  (area, href))
    fmt = config.get("format")
    expected_html = {
        "toc": True, "html-math-method": chrome["quarto_math_method"], "css": "styles.css", "theme": chrome["theme"],
    }
    if not isinstance(fmt, dict) or set(fmt) != {"html"} or fmt.get("html") != expected_html:
        errors.append("_quarto.yml format block does not exactly materialize the pinned site-layout profile")
    execute = config.get("execute")
    if execute != {"freeze": False, "warning": False, "message": False}:
        errors.append("_quarto.yml execute block is not the bounded disabled-code shape")
    return errors


def _file_sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _system_quarto(source_root: Path):
    """Find the fixed local Quarto program; callers cannot supply an executable.

    System toolchain trust remains an explicit local operator responsibility,
    but rejecting a command-line override prevents a request from redirecting a
    draft render to an arbitrary helper. The canonical path and binary digest
    are recorded in evidence for reproducibility review.
    """
    discovered = shutil.which("quarto")
    if not discovered:
        raise AuthoringRuntimeError("system Quarto executable is unavailable on PATH")
    raw = Path(discovered)
    if not raw.is_absolute() or _is_link_like(raw):
        raise AuthoringRuntimeError("system Quarto executable must be an absolute non-symlink/non-junction program")
    executable = raw.resolve()
    if not executable.is_file() or executable.name.lower() not in {"quarto", "quarto.exe"}:
        raise AuthoringRuntimeError("system Quarto discovery did not resolve to a Quarto executable")
    try:
        executable.relative_to(source_root)
    except ValueError:
        pass
    else:
        raise AuthoringRuntimeError("system Quarto executable may not reside inside the draft candidate")
    return executable


def render_local(source_root, output_root, code_execution, *, execution_grant=None):
    """Render a local candidate only.  `code_execution` is deliberately explicit."""
    requested_source, requested_output = Path(source_root), Path(output_root)
    if _is_link_like(requested_source) or _is_link_like(requested_output):
        raise AuthoringRuntimeError("source_root and output_root may not be symlinks or junctions")
    source_root = requested_source.resolve()
    output_root = requested_output.resolve()
    if not source_root.is_dir():
        raise AuthoringRuntimeError("source_root must be a local course root created by the bounded Authoring runtime")
    if _unsafe_authoring_target(source_root):
        raise AuthoringRuntimeError("source_root is a public/render/export/LMS/AP surface and cannot be rendered as a draft candidate")
    receipt_path = source_root / "_state" / "authoring" / "runtime_receipt.yml"
    receipt = load_yaml(receipt_path) if receipt_path.is_file() else None
    if not receipt or receipt.get("schema_type") != "authoring_runtime_receipt" \
            or receipt.get("authorization") != "draft":
        raise AuthoringRuntimeError("source_root must be a draft candidate created by the bounded Authoring runtime")
    if receipt.get("artifact_mode") != "draft_course_candidate" or receipt.get("render_eligible") is not True:
        raise AuthoringRuntimeError("source_root contains structured draft records only and is not a renderable course candidate")
    if not (source_root / "_quarto.yml").is_file():
        raise AuthoringRuntimeError("renderable source_root is missing its bounded _quarto.yml")
    _assert_no_symlinks(source_root, "source_root")
    source_digest, source_rows = _source_digest(source_root)
    if receipt.get("source_digest") != source_digest or receipt.get("source_files") != [row[0] for row in source_rows]:
        raise AuthoringRuntimeError("source_root no longer matches its bounded Authoring receipt; regenerate rather than render a modified candidate")
    config_errors = _render_config_errors(load_yaml(source_root / "_quarto.yml"), source_root)
    if config_errors:
        raise AuthoringRuntimeError("local Quarto configuration is outside the bounded render profile: %s" % "; ".join(config_errors))
    # A digest is evidence, not an authorization signature. Re-run the focused
    # assembled-candidate checker so a manually recomputed receipt cannot make
    # a QMD include/front-matter/raw-content mutation renderable.
    import check_authoring_runtime as runtime_check  # noqa: PLC0415
    preflight_errors = runtime_check.validate_path(source_root)
    if preflight_errors:
        raise AuthoringRuntimeError("check:authoring_runtime refused source before local render: %s" % "; ".join(preflight_errors))
    try:
        rel_output = output_root.relative_to(source_root)
    except ValueError as e:
        raise AuthoringRuntimeError("output_root must be inside the declared source_root so Quarto cannot write elsewhere") from e
    if rel_output.as_posix() != "_site":
        raise AuthoringRuntimeError("output_root must be the separated local _site directory, not %s" % rel_output)
    if code_execution not in {"disabled", "enabled"}:
        raise AuthoringRuntimeError("code_execution must be explicitly disabled or enabled")
    if code_execution == "enabled":
        raise AuthoringRuntimeError("code_execution=enabled is deferred: this bounded local renderer has no sandboxed execution-evidence workflow")
    evidence_path = source_root / "_state" / "authoring" / "local_render_evidence.yml"
    if output_root.exists() and not output_root.is_dir():
        raise AuthoringRuntimeError("existing _site output is not a directory and cannot be replaced")
    if output_root.exists() and not evidence_path.is_file():
        raise AuthoringRuntimeError("existing _site has no bounded local render evidence; regenerate or remove it explicitly before rendering")
    quarto = _system_quarto(source_root)
    try:
        # Quarto writes UTF-8: its output is decoded as UTF-8, not with the console's code page (CURR-HARNESS-V1-AUDIT-FIX-001)
        version_proc = subprocess.run([str(quarto), "--version"], capture_output=True, text=True, encoding="utf-8",
                                      errors="replace", check=False)
    except OSError as e:
        raise AuthoringRuntimeError("system Quarto executable is unavailable: %s" % quarto) from e
    version = version_proc.stdout.strip()
    if version_proc.returncode != 0 or not version:
        raise AuthoringRuntimeError("system Quarto executable did not return a version: %s" % quarto)
    # Render a complete staged copy rather than the evidence-bearing source
    # tree itself.  Quarto may create `.quarto` state even with --no-execute;
    # keeping that state out of source prevents cache/freeze reuse from
    # weakening the explicit disabled-code posture on a later render.
    render_stage = Path(tempfile.mkdtemp(prefix=".authoring-render-stage-", dir=str(source_root.parent)))
    stage_source = render_stage / "source"
    shutil.copytree(source_root, stage_source, ignore=shutil.ignore_patterns("_site", ".quarto", "_freeze"))
    stage_output_name = "staged-local-output"
    stage_output = stage_source / stage_output_name
    previous_output = None
    try:
        cmd = [str(quarto), "render", ".", "--output-dir", stage_output_name, "--no-execute"]
        try:
            proc = subprocess.run(cmd, cwd=str(stage_source), capture_output=True, text=True, encoding="utf-8",
                                  errors="replace")
        except OSError as e:
            raise AuthoringRuntimeError("local Quarto render could not start: %s" % e) from e
        if proc.returncode != 0:
            raise AuthoringRuntimeError("local Quarto render failed (exit %d): %s" % (proc.returncode, (proc.stderr or proc.stdout)[-1200:]))
        if not stage_output.is_dir():
            raise AuthoringRuntimeError("Quarto reported success but did not create the staged local output")
        _assert_no_symlinks(render_stage, "staged local render output")
        output_digest, output_rows = _tree_digest(stage_output)
        if output_root.exists():
            previous_output = source_root / (render_stage.name + "-previous-site")
            os.replace(output_root, previous_output)
        try:
            _replace_directory_with_retry(stage_output, output_root)
        except Exception:
            if previous_output and previous_output.exists():
                os.replace(previous_output, output_root)
            raise
        if previous_output and previous_output.exists():
            shutil.rmtree(previous_output, ignore_errors=True)
    finally:
        shutil.rmtree(render_stage, ignore_errors=True)
    _assert_no_symlinks(source_root, "rendered candidate")
    evidence = {
        "schema_type": "authoring_local_render_evidence", "surface": "local_draft_candidate",
        "source_root": ".", "output_root": "_site", "quarto_version": version,
        "quarto_executable": str(quarto), "quarto_executable_sha256": _file_sha256(quarto),
        "command": "quarto render . --output-dir <staged-local-output> --no-execute",
        "output_promotion": "atomic_replace_staged_local_output_to__site",
        "code_execution": code_execution, "source_digest": source_digest, "output_digest": output_digest,
        "source_files": [r[0] for r in source_rows], "output_files": [r[0] for r in output_rows],
        "posture": "local_render_evidence_only",
        "limitations": list(LOCAL_RENDER_EVIDENCE_LIMITATIONS),
    }
    dump_yaml(evidence, evidence_path)
    postflight_errors = runtime_check.validate_path(source_root)
    if postflight_errors:
        raise AuthoringRuntimeError("check:authoring_runtime refused completed local render evidence: %s" % "; ".join(postflight_errors))
    return evidence
