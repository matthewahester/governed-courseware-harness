#!/usr/bin/env python3
"""curriculum-agent-v3 — the Accessibility Readiness Polish OPERATION adapter (layer 4).

    artifact extraction -> structural + accessibility observation -> profile evaluation -> POLISH FINDINGS
                                                                                           ^^^^^^^^^^^^^^^^^

A file-supplied, PROOF-NEUTRAL, READ-ONLY, SOURCE-LEVEL accessibility inspection of existing PUBLIC
Markdown/Quarto course pages against a selected, ACTIVE artifact accessibility profile
(template_kind: artifact_accessibility_profile) for a named WCAG technical target. A SIBLING of the
Format-and-Course-Consistency inspection, not a subclass and not a proof scenario: it registers no scenario,
declares `proof_id = None`, and has NO write path at all — `preview`/`approve`/`apply` fail closed by
construction, because repairing something this inspection finds is a separate, separately-authorized
owner-scoped operation with its own preview, preview-bound approval, and recheck.

It REUSES rather than forks: the hardened corpus enumerator and the private-exclusion discipline come from
polish_format_consistency; page extraction from polish_page_anatomy; the static source-level predicates from
check_accessibility_static_lint (one-H1 / no-skipped-levels, live-text math, alt on meaning-bearing figures,
and the alt / accessible-alternative boundary-leak ERROR); the boundary core from _boundary_terms (via the
lint); the profile authority-safety + activation gate from check_artifact_accessibility_profile; the offline
source-register structural check from check_accessibility_source_register (INVOKED, and its real verdict
traced — path existence is not checker execution); and durable state, findings, questions, and reporting
from the ordinary polish_workbench. It adds only the source-level extraction and predicates the reused lint
does not carry — declared title, declared language, discernible link text, and media caption/transcript
routing — and the profile-driven classification of each finding.

It prepares EVIDENCE only. It caps at ready_for_human_review, traces the conformance verdict to the
human-reserved control:accessibility_rendered_review, and never says "accessible" or "WCAG/ADA compliant".
"""
import fnmatch
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import polish_engine as pe  # noqa: E402
import polish_format_consistency as fcx  # noqa: E402  (REUSE the hardened corpus enumerator + exclusion probes)
import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_workbench as wb  # noqa: E402
import check_accessibility_source_register as regchk  # noqa: E402  (REUSE the canonical register checker)
import check_accessibility_static_lint as lint  # noqa: E402  (REUSE the static source-level predicates)
import check_artifact_accessibility_profile as profchk  # noqa: E402  (REUSE the profile + activation gate)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA_TYPE = "polish_accessibility_readiness_operation"
ENTRY_TYPE = "accessibility_readiness_operation"
TOOL_FAMILY = "accessibility_readiness"
KNOWN_ANALYZERS = ("source_accessibility",)
TEMPLATE_KIND = "artifact_accessibility_profile"
GOVERNED_BY = "policy:accessibility_readiness"
AUTH_KINDS = ("read_only_inspection",)
CEILINGS = ("diagnose",)
DEPTHS = ("normal", "detailed", "audit")
# ONE surface model, shared with the bounded resolver and the write engine. OWNER and SURFACE are
# ORTHOGONAL (docs/run-model.md section 3a); see _boundary_terms.LANE_PERMITTED_SURFACES for why the
# old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import LANE_PERMITTED_SURFACES  # noqa: E402,F401
# TWO distinct surfaces (run-model §5): the OUTPUT target_surface is `private` (findings/state under _state/,
# a lane-less read-only run has no write authority to any other surface); the INSPECTED (read) surface is
# `public` (this family reads public Markdown/Quarto pages — the selected profile's surface). They are decoupled.
OUTPUT_SURFACE = "private"
INSPECTED_SURFACE = "public"
CONFORMANCE_AUTHORITY = "control:accessibility_rendered_review"
BOUNDARY_CONTROL = "control:boundary_public_private_lms"
CONFORMANCE_CEILING = "ready_for_human_review"
# The three runbook-required checks this operation traces. Named once so the run report's Gates section is
# DERIVED from the trace the run actually wrote, never from a restated constant that can drift away from it.
PROFILE_CHECK_ID = "check:artifact_accessibility_profile"
REGISTER_CHECK_ID = "check:accessibility_source_register"
LINT_CHECK_ID = "check:accessibility_static_lint"
TRACED_CHECK_IDS = (PROFILE_CHECK_ID, REGISTER_CHECK_ID, LINT_CHECK_ID)

REQUIRED_SPEC_FIELDS = ("schema_type", "entry_type", "operation_id", "human_authorization", "artifact_root",
                        "readable_scope", "excluded_paths", "operation", "analyzers", "accessibility_profile",
                        "resolver_selection_request", "workspace_location", "permitted_checks", "inspection_depth")

# A spec that carries ANY of these is trying to grow a write path, a private-content path, a proof, or a
# self-supplied profile/activation decision. There is no such path in this entry type, so the spec is
# refused rather than "ignored" — a silently-ignored write field is a trap.
FORBIDDEN_SPEC_FIELDS = ("writable_scope", "write_authorization_ref", "write_authorized", "repair_record",
                         "private_content_grants", "proof_id", "adapter", "findings_seed",
                         # activation and posture are RECORDED decisions bound to the profile, never restated
                         # by an inspection spec; course_family_profile is the sibling FC kind, refused here.
                         "course_family_profile", "activation_decision", "profile_decisions", "profile_posture",
                         "profile_approval", "posture_decisions", "selection", "institutional_policy")

# The eight source-level check ids (model §6; CLOSED). The profile is the source of each check's posture /
# evidence_class / satisfied_by / claim_ceiling / non_claim; this tuple only fixes the routing + severity.
GOVERNED_CHECK_IDS = ("page_title_present", "document_language_declared", "heading_structure",
                      "image_text_alternative_present", "math_live_text", "boundary_safety",
                      "link_text_discernible", "media_review_routing")
# finding_class + default severity by check (authority routing; docs/polish-model.md §5). A boundary leak is
# human-reserved (a stop-and-flag boundary call); the two assisted reviews are interpretive (a reviewer
# judges adequacy in context); the mechanical hygiene checks are mechanically repairable.
CHECK_ROUTING = {
    "page_title_present":            ("mechanical", "automated", "medium"),
    "document_language_declared":    ("mechanical", "automated", "medium"),
    "heading_structure":             ("mechanical", "automated", "medium"),
    "image_text_alternative_present": ("mechanical", "automated", "medium"),
    "math_live_text":                ("mechanical", "automated", "medium"),
    "boundary_safety":               ("human_reserved", "human_reserved", "high"),
    "link_text_discernible":         ("interpretive", "reviewer", "low"),
    "media_review_routing":          ("interpretive", "reviewer", "medium"),
}
ASSISTED_CHECKS = ("link_text_discernible", "media_review_routing")
PRIORITY = {"high": "high", "medium": "medium", "low": "low"}
GENERIC_LINK_TEXT = ("click here", "here", "read more", "more", "link", "this", "this link",
                     "go", "see here", "learn more", "details")

# ============================ technology-aware source semantics =================================
# A profile is keyed by artifact type + TECHNOLOGY + surface + selected target (model §3), so an observation
# must read the source AS THE NAMED TECHNOLOGY DEFINES IT (model §6a; policy:accessibility_readiness
# `technology_aware_source_semantics`). Reading Quarto source as if it were plain Markdown reports defects the
# rendered artifact does not have. These are OBSERVATION semantics ONLY: they add no check, posture, evidence
# class, satisfied_by, or claim, and they change no profile record — the profile already NAMES its technology,
# and this table is what honouring that name means, exactly as GOVERNED_CHECK_IDS / CHECK_ROUTING are adapter
# constants the model owns.
TECHNOLOGY_SEMANTICS = {
    "markdown_quarto": {
        # Quarto renders front-matter `title` as the document H1 (<h1 class="title">), so a declared title
        # CONTRIBUTES the effective H1 that check #3 counts. Without this, the very title source that
        # SATISFIES check #1 makes check #3 report "found 0" on a well-formed page — the two checks would
        # contradict each other on the same front matter.
        "front_matter_title_renders_h1": True,
        # Quarto/Pandoc emit a document language even when the source declares none. Falling through to that
        # implicit default is ONE project-level review question (is the default the right language?), not a
        # defect on every page.
        "implicit_document_language": "en",
    },
}
# An unmodelled technology gets NO implicit semantics: nothing is synthesized and nothing is assumed to be
# supplied at render. Conservative by construction — a technology we have not modelled is read literally.
DEFAULT_TECHNOLOGY_SEMANTICS = {"front_matter_title_renders_h1": False,
                                "implicit_document_language": None}


def technology_semantics(profile):
    """The source semantics for the technology the PINNED PROFILE names (never guessed from the artifact)."""
    return TECHNOLOGY_SEMANTICS.get(str((profile or {}).get("technology") or ""),
                                    DEFAULT_TECHNOLOGY_SEMANTICS)


MODEL_TOKENS = pev.MODEL_AUTHOR_TOKENS


class AccessibilityReadinessError(Exception):
    """Any fail-closed violation of an Accessibility Readiness operation."""


# ============================ spec validation (the SINGLE source of the shape rules) ============
def validate_spec(spec_path, root=ROOT):
    """Return a list of structural/authority errors for one operation spec (empty = valid)."""
    errs = []
    if not os.path.exists(spec_path):
        return ["operation spec not found: %s" % spec_path]
    try:
        d = yaml.safe_load(open(spec_path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["operation spec is malformed YAML (%s)" % str(e).splitlines()[0]]
    if not isinstance(d, dict):
        return ["operation spec is not a mapping"]

    for f in REQUIRED_SPEC_FIELDS:
        if f not in d:
            errs.append("missing required field: %s" % f)
    if d.get("schema_type") != SCHEMA_TYPE:
        errs.append("schema_type must be %s (found %r)" % (SCHEMA_TYPE, d.get("schema_type")))
    if d.get("entry_type") != ENTRY_TYPE:
        errs.append("entry_type must be %s (found %r)" % (ENTRY_TYPE, d.get("entry_type")))
    for f in FORBIDDEN_SPEC_FIELDS:
        if f in d:
            errs.append("carries %r — an accessibility-readiness inspection has NO write path, NO private-content "
                        "path, and NO self-supplied profile/activation decision; it may not be converted into "
                        "one by a spec field" % f)

    ha = d.get("human_authorization") or {}
    if ha.get("authorization_kind") not in AUTH_KINDS:
        errs.append("human_authorization.authorization_kind must be one of %s (found %r)"
                    % (list(AUTH_KINDS), ha.get("authorization_kind")))
    who = str(ha.get("authorized_by") or "").strip()
    if not who:
        errs.append("human_authorization.authorized_by must name a human")
    elif any(t in who.lower() for t in MODEL_TOKENS):
        errs.append("human_authorization.authorized_by %r reads as a model, not a human" % who)
    for f in ("authorization_ref", "date", "scope_statement"):
        if not str(ha.get(f) or "").strip():
            errs.append("human_authorization.%s is required" % f)

    op = d.get("operation") or {}
    if op.get("purpose") != "polish":
        errs.append("operation.purpose must be polish (found %r)" % op.get("purpose"))
    lane, surface = op.get("owner_lane"), op.get("target_surface")
    if lane not in (None, "none"):
        errs.append("operation.owner_lane must be `none` — an Accessibility Readiness inspection is LANE-LESS "
                    "(no owner-scoped writer); found %r" % lane)
    if surface != OUTPUT_SURFACE:
        errs.append("operation.target_surface must be `private` — the OUTPUT of a lane-less read-only "
                    "inspection is findings/state under _state/ (run-model §5); the PUBLIC pages it reads are "
                    "the profile's inspected surface, decoupled from this output surface (found %r)" % surface)
    if op.get("authorization_ceiling") not in CEILINGS:
        errs.append("operation.authorization_ceiling must be one of %s (found %r)"
                    % (list(CEILINGS), op.get("authorization_ceiling")))

    ans = d.get("analyzers") or []
    if not isinstance(ans, list) or not ans:
        errs.append("analyzers must be a non-empty list")
    else:
        for a in ans:
            if a not in KNOWN_ANALYZERS:
                errs.append("unknown analyzer %r (available in this tranche: %s)" % (a, list(KNOWN_ANALYZERS)))
    if d.get("inspection_depth") not in DEPTHS:
        errs.append("inspection_depth must be one of %s (found %r)" % (list(DEPTHS), d.get("inspection_depth")))
    if not str(d.get("accessibility_profile") or "").startswith("template_profile:"):
        errs.append("accessibility_profile must name a template_profile id (found %r)" % d.get("accessibility_profile"))

    aroot = d.get("artifact_root")
    if not aroot:
        errs.append("artifact_root is required")
    else:
        full = aroot if os.path.isabs(aroot) else os.path.join(root, aroot)
        if not os.path.isdir(full):
            errs.append("artifact_root is not a directory: %s" % aroot)
        else:
            ra = os.path.realpath(full)
            for p in (d.get("readable_scope") or []):
                if os.path.isabs(str(p)) or ".." in str(p).replace("\\", "/").split("/"):
                    errs.append("readable_scope pattern escapes the artifact root: %s" % p)
                if pa.is_private_path(str(p)):
                    errs.append("readable_scope pattern reaches a private-marked path: %s" % p)
            if os.path.realpath(os.path.join(ra, ".")) != ra:
                errs.append("artifact_root does not resolve to itself (symlink/junction ambiguity)")
    if not (d.get("readable_scope") or []):
        errs.append("readable_scope must name at least one pattern")

    # BEHAVIOURAL, not textual: each private marker must actually cause a representative path to be excluded
    # (reused probes — private material is excluded by the spec, not merely left unread).
    excluded = d.get("excluded_paths") or []
    for marker, probe in fcx.REQUIRED_EXCLUSION_PROBES:
        if not fcx._excluded(probe, excluded):
            errs.append("excluded_paths does not actually exclude %r (probe path %r is not excluded)"
                        % (marker, probe))

    if not str(d.get("resolver_selection_request") or "").strip():
        errs.append("resolver_selection_request is required")
    if not (d.get("permitted_checks") or []):
        errs.append("permitted_checks must name at least one check")
    return errs


def load_spec(spec_path, root=ROOT):
    errs = validate_spec(spec_path, root)
    if errs:
        raise AccessibilityReadinessError("accessibility-readiness operation spec is not valid: %s" % "; ".join(errs))
    return yaml.safe_load(open(spec_path, encoding="utf-8"))


# ============================ source-level accessibility extraction =============================
# The reused polish_page_anatomy.observe() gives the structural spine (headings, front-matter fields, the
# title block) but deliberately discards alt text, the meaning-bearing flag, math rendering, per-passage
# language, link text, and media embeds (a structural observation "judges nothing"). This extraction adds
# ONLY those accessibility-specific facts, deterministically and from source, and assembles the record the
# reused check_accessibility_static_lint.validate_page consumes for checks #3/#4/#5/#6.
_FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
# An inline code span: a backtick run, content, and a MATCHING run. Matched per line (a span that wraps
# across lines is vanishingly rare in course prose and is left alone rather than over-stripped).
_INLINE_CODE = re.compile(r"(?P<t>`+)(?:(?!(?P=t)).)+(?P=t)")
_IMG = re.compile(r"!\[(?P<alt>.*?)\]\((?P<url>[^)\s]+)(?:\s+\"[^\"]*\")?\)(?:\{(?P<attr>[^}]*)\})?")
_LINK = re.compile(r"(?<!\!)\[(?P<text>[^\]]*)\]\((?P<url>[^)\s]+)(?:\s+\"[^\"]*\")?\)")
# reference-style / collapsed link: [text][ref] or [text][] — a link definition [ref]: url has `]:` not `][`,
# so it is never matched here. Only the TEXT is observed (the target resolves elsewhere).
_REFLINK = re.compile(r"(?<!\!)\[(?P<text>[^\]]+)\]\[[^\]]*\]")
_AUTOLINK = re.compile(r"<((?:https?|ftp)://[^>\s]+)>")
_BARE_URL = re.compile(r"(?<![\(<\"])\b(https?://[^\s)>\]]+)")
# Pandoc inline-math delimiters (avoids reading ordinary currency prose "$10 ... $40" as math): an opening
# `$` is NOT followed by whitespace, and the closing `$` is NOT preceded by whitespace and NOT followed by a
# digit. Plus `\(...\)`.
_MATH_INLINE = re.compile(r"(?<!\\)\$(?=[^\s$])[^$\n]*?(?<=[^\s])\$(?!\d)|\\\([^\n]+\\\)")
_MATH_BLOCK = re.compile(r"(?<!\\)\$\$|\\\[|```\{?=?(?:latex|tex)|::: *\{?\.?(?:math)\b")
_MEDIA_HTML = re.compile(r"<(video|audio|iframe)\b[^>]*>", re.IGNORECASE)
_MEDIA_SHORTCODE = re.compile(r"\{\{<\s*(video|audio)\b(?P<args>[^>]*)>\}\}", re.IGNORECASE)
_CAPTION_MARK = re.compile(r"<track\b|caption|transcript|subtitles?|\.vtt\b|\.srt\b", re.IGNORECASE)
_DECORATIVE_ATTR = re.compile(r"(?:^|\s)(?:\.decorative|role\s*=\s*[\"']presentation[\"']|"
                              r"aria-hidden\s*=\s*[\"']true[\"'])", re.IGNORECASE)
_FIGALT = re.compile(r"fig-alt\s*=\s*\"(?P<v>[^\"]*)\"")
# A math IMAGE is detected ONLY from an explicit authored class (.math / .equation). Inferring "math" from a
# filename/alt token (e.g. figures/math-lab.png, fig-eq3.png) would falsely assert a math-free page has
# image-only math — a false failure the human rendered review cannot un-assert.
_MATH_IMG_CLASSES = (".math", ".equation")


def _strip_code(body):
    """Drop fenced code blocks AND inline code spans so an image/link/media/math token inside a code sample is
    never observed as real page content (the same fence-awareness the reused observe() applies to headings).

    Inline spans matter as much as fences on a course site that TEACHES the markup: a page documenting
    `![](figure.png)` or `[click here](url)` in running prose is showing a literal example, not embedding a
    figure or a link. Observing them produced a phantom figure on a real course page. Backtick spans are
    CommonMark, not a Quarto extension, so this is unconditional rather than a technology semantic.
    """
    out, in_code = [], False
    for line in body.splitlines():
        if _FENCE.match(line):
            in_code = not in_code
            out.append("")            # keep line count roughly stable, drop the fence content
            continue
        out.append("" if in_code else _INLINE_CODE.sub(" ", line))
    return "\n".join(out)


def _quarto_lang(artifact_root):
    """A Quarto project may declare `lang` in _quarto.yml at the project root (model check #2 honours the
    project config as well as per-page front matter). Read-only, fail-open on absence."""
    for name in ("_quarto.yml", "_quarto.yaml"):
        p = os.path.join(artifact_root, name)
        if os.path.exists(p):
            try:
                q = yaml.safe_load(open(p, encoding="utf-8")) or {}
            except yaml.YAMLError:
                return None
            lang = q.get("lang") if isinstance(q, dict) else None
            if lang:
                return str(lang)
    return None


def observe_accessibility(rel, text, obs, artifact_root, semantics=None):
    """Assemble the source-level accessibility record for ONE page from the reused structural observation
    (`obs`) plus the accessibility-specific extraction this module owns. Pure over (text, obs, semantics); the
    record is the `public_page` shape the reused static lint consumes, extended for the source-level checks the
    lint does not carry (title source, declared language, link text, media embeds).

    `semantics` are the PINNED PROFILE's technology semantics (model §6a). They affect only what the source is
    observed to EXPRESS — an observation still judges nothing.
    """
    sem = semantics or DEFAULT_TECHNOLOGY_SEMANTICS
    fm, body, _ = pa.split_front_matter(text)
    scan = _strip_code(body)

    headings = [{"level": h.get("level")} for h in (obs.get("headings") or [])]
    h1_labels = [str(x) for x in ((obs.get("title") or {}).get("markdown_h1_labels") or [])]
    non_empty_h1 = [x for x in h1_labels if x.strip()]
    fm_title = fm.get("title") if isinstance(fm.get("title"), str) else None
    has_fm_title = bool(str(fm_title or "").strip())
    title_present = has_fm_title or len(non_empty_h1) == 1
    # THE EFFECTIVE HEADING SPINE. Under a technology whose front-matter title renders the document H1, that
    # title is the page's H1 and leads the outline the reused lint counts. This is why check #1 and check #3
    # can no longer contradict each other on the same front matter.
    effective_h1_from_title = bool(sem.get("front_matter_title_renders_h1")) and has_fm_title
    if effective_h1_from_title:
        headings.insert(0, {"level": 1, "source": "front_matter_title"})

    fm_lang = fm.get("lang") or fm.get("language")
    proj_lang = _quarto_lang(artifact_root)
    implicit_lang = sem.get("implicit_document_language")
    # RESOLUTION ORDER: page front matter -> project configuration -> the technology's implicit default.
    # Only the first two are an EXPLICIT declaration; the third is the render-time fallback, and it is a
    # project-level question raised once for the corpus, never a per-page defect (model §6a).
    if str(fm_lang or "").strip():
        language_scope = "page"
    elif str(proj_lang or "").strip():
        language_scope = "project"
    elif implicit_lang:
        language_scope = "technology_default"
    else:
        language_scope = "none"
    lang_declared = language_scope in ("page", "project")

    figures, math_image = [], False
    for i, m in enumerate(_IMG.finditer(scan)):
        alt_md, url, attr = m.group("alt"), m.group("url"), (m.group("attr") or "")
        fa = _FIGALT.search(attr)
        alt = fa.group("v") if fa else alt_md
        decorative = (fa is not None and fa.group("v").strip() == "") or bool(_DECORATIVE_ATTR.search(attr))
        figures.append({"id": os.path.basename(url) or ("figure_%d" % (i + 1)),
                        "alt": alt, "meaning_bearing": not decorative})
        if not decorative and any(c in attr for c in _MATH_IMG_CLASSES):
            math_image = True

    live_math = bool(_MATH_INLINE.search(scan) or _MATH_BLOCK.search(scan))
    if live_math:
        math_rendering = "mathml_live_text"
    elif math_image:
        math_rendering = "image_only"
    else:
        math_rendering = None

    links = []
    for m in _LINK.finditer(scan):
        links.append({"text": (m.group("text") or "").strip(), "url": m.group("url")})
    for m in _REFLINK.finditer(scan):
        links.append({"text": (m.group("text") or "").strip(), "url": None, "reference_style": True})
    for m in _AUTOLINK.finditer(scan):
        links.append({"text": "", "url": m.group(1), "autolink": True})

    media = []
    for m in _MEDIA_HTML.finditer(scan):
        tag = m.group(0)
        # look at the element plus a short following window for a caption/transcript reference
        window = scan[m.start():m.start() + 400]
        media.append({"kind": m.group(1).lower(),
                      "has_caption_or_transcript": bool(_CAPTION_MARK.search(window))
                      or bool(_CAPTION_MARK.search(tag))})
    for m in _MEDIA_SHORTCODE.finditer(scan):
        args = m.group("args") or ""
        media.append({"kind": m.group(1).lower(),
                      "has_caption_or_transcript": bool(_CAPTION_MARK.search(args))})

    return {
        "schema_type": "public_page",           # the shape the reused static lint consumes
        "artifact": rel,
        "headings": headings,
        "math_rendering": math_rendering,
        "figures": figures,
        "accessible_alternative": fm.get("accessible_alternative"),
        # source-level accessibility facts the reused lint does not carry:
        "title_present": title_present,
        "title_sources": {"front_matter_title": has_fm_title,
                          "non_empty_h1_count": len(non_empty_h1)},
        "effective_h1_source": "front_matter_title" if effective_h1_from_title else "markdown_heading",
        "effective_h1_count": len([h for h in headings if h.get("level") == 1]),
        "lang_declared": lang_declared,
        "language_scope": language_scope,
        "lang_sources": {"front_matter_lang": bool(str(fm_lang or "").strip()),
                         "quarto_project_lang": bool(str(proj_lang or "").strip()),
                         "technology_default": implicit_lang},
        "links": links,
        "media": media,
    }


# ============================ the eight source-level predicates =================================
def _static_lint_by_check(record):
    """Run the REUSED static predicate and attribute each finding string to its source-level check id.

    The boundary-leak branch is tested FIRST and anchored on the `ERROR:` prefix: only the two boundary
    messages start with it, so a leak can never be mis-attributed to a mechanical check (and thereby
    weakened to advisory) even if a figure basename echoed another check's keyword — model §7 forbids
    weakening a leak by ANY means.
    """
    out = {}
    for msg in lint.validate_page(record):
        low = msg.lower()
        if low.startswith("error:"):
            cid = "boundary_safety"
        elif "exactly one h1" in low or "skipped heading level" in low:
            cid = "heading_structure"
        elif "math is image-only" in low:
            cid = "math_live_text"
        elif "missing alt text" in low:
            cid = "image_text_alternative_present"
        else:                                     # a future lint message is surfaced, never silently dropped
            cid = "heading_structure"
        out.setdefault(cid, []).append(msg)
    return out


def evaluate_page(record):
    """Return a list of fired checks: {check_id, message, severity_hint}. A check that does not fire is a
    conforming (or not-applicable) evaluation and produces NO finding — so a clean page yields nothing."""
    fired = []
    lint_hits = _static_lint_by_check(record)
    for cid in ("heading_structure", "image_text_alternative_present", "math_live_text", "boundary_safety"):
        for msg in lint_hits.get(cid, []):
            fired.append({"check_id": cid, "message": msg})

    # #1 page title present (front-matter title OR exactly one non-empty H1)
    if not record.get("title_present"):
        fired.append({"check_id": "page_title_present",
                      "message": "no page title source: neither a front-matter `title` nor exactly one "
                                 "non-empty H1 (non-empty H1 count = %d)"
                                 % record.get("title_sources", {}).get("non_empty_h1_count", 0)})
    # #2 document language declared. A PAGE-level defect only when the technology supplies NO implicit
    # default — then nothing declares a language anywhere and the page genuinely lacks one. When the source
    # falls through to the technology's implicit default, the question ("is that default the right language?")
    # is a PROJECT-level one and is raised ONCE for the corpus by the operation, never once per page
    # (model §6a). Silence here is therefore not silence in the report.
    if record.get("language_scope") == "none":
        fired.append({"check_id": "document_language_declared",
                      "message": "no document language declared and the technology supplies no implicit "
                                 "default: neither a front-matter `lang` nor a project `lang`"})
    # #7 discernible, non-generic link text
    bad_links = []
    for lk in (record.get("links") or []):
        t = (lk.get("text") or "").strip()
        url = lk.get("url") or ""
        if not t or t.lower() in GENERIC_LINK_TEXT or t == url or _BARE_URL.fullmatch(t or ""):
            bad_links.append(t or url)
    if bad_links:
        fired.append({"check_id": "link_text_discernible",
                      "message": "link text is empty, generic, or a bare URL: %s" % ", ".join(bad_links[:6])})
    # #8 media caption/transcript routing
    uncaptioned = [m for m in (record.get("media") or []) if not m.get("has_caption_or_transcript")]
    if uncaptioned:
        fired.append({"check_id": "media_review_routing",
                      "message": "embedded media without a caption/transcript reference: %s"
                                 % ", ".join(sorted({m.get("kind") for m in uncaptioned}))})
    return fired


# ============================ profile-driven classification ====================================
def _checks_map(profile):
    return {c.get("check_id"): c for c in (profile.get("checks") or []) if isinstance(c, dict)}


def _effective_posture(check_id, decl_posture, grounded_boundary, target_grounded):
    """Derive posture. The boundary check is grounded by the EXERCISED boundary invariant, never by an
    accessibility need, and stays required (an ERROR). EVERY other check the profile marks `required` is
    grounded by the recorded human TECHNICAL-TARGET selection that activated the profile (`target_grounded`) —
    the human selection of the target IS the grounding, so a required check stays REQUIRED. This holds for a
    required AUTOMATED condition and a required ASSISTED review alike: posture (whether the review must
    happen) is independent of satisfied_by (who may satisfy it). Institutional policy (whether the
    institution adopts the target as binding) and legal applicability remain SEPARATE and unresolved — they
    do not gate the required posture. A check the profile declares `advisory` stays advisory; a criterion
    belonging only to an unselected forward target would be advisory, but the profile declares only
    selected-target checks."""
    if check_id == "boundary_safety":
        if grounded_boundary:
            return "required", None
        return "advisory", "the boundary control %s is not exercised in this run" % BOUNDARY_CONTROL
    if decl_posture != "required":
        return decl_posture, None
    if target_grounded:
        return "required", None
    return "advisory", "no active human technical-target selection grounds this required check"


def _finding_id(profile_id, check_id, rel, key=""):
    payload = "%s|%s|%s|%s" % (profile_id, check_id, rel, key)
    return "AR-%s-%s" % (check_id.replace("_", "")[:12], pe.sha256_bytes(payload.encode("utf-8"))[:12])


# ============================ the adapter =======================================================
class AccessibilityReadinessOperation:
    """A read-only, source-level Accessibility Readiness inspection. NEVER a proof (`proof_id` stays None)."""

    proof_id = None
    entry_type = ENTRY_TYPE
    tool_family = TOOL_FAMILY

    def __init__(self, run, root, spec, spec_path):
        self.run, self.root, self.spec, self.spec_path = run, root, spec, spec_path
        self.op_id = spec["operation_id"]
        ha = spec.get("human_authorization") or {}
        self.date = ha.get("date") or "read-only"
        self.title = spec.get("title") or "Accessibility readiness inspection"
        aroot = spec["artifact_root"]
        self.artifact_root = os.path.realpath(aroot if os.path.isabs(aroot) else os.path.join(root, aroot))
        self.readable_scope = list(spec.get("readable_scope") or [])
        self.excluded_paths = list(spec.get("excluded_paths") or [])
        self.analyzers = list(spec.get("analyzers") or [])
        self.profile_ref = spec["accessibility_profile"]
        self.depth = spec.get("inspection_depth", "normal")
        op = spec.get("operation") or {}
        self.owner_lane, self.target_surface = op.get("owner_lane"), op.get("target_surface")
        self.ceiling, self.purpose = op.get("authorization_ceiling"), op.get("purpose")
        self.permitted_checks = list(spec.get("permitted_checks") or [])
        self.workspace_id = "%s-workspace" % self.op_id
        self.ledger_id = "%s-ledger" % self.op_id
        self.selection = os.path.relpath(
            os.path.join(os.path.dirname(spec_path), spec["resolver_selection_request"]), root).replace(os.sep, "/")
        try:
            self.corpus = fcx.enumerate_corpus(self.artifact_root, self.readable_scope, self.excluded_paths)
        except fcx.FormatConsistencyError as e:
            raise AccessibilityReadinessError(str(e))
        if not self.corpus:
            raise AccessibilityReadinessError("the declared readable_scope matched no artifact under %s"
                                              % self.artifact_root)
        self.corpus_scope_ref = "corpus:" + ",".join(self.readable_scope)

    # ---- lifecycle -----------------------------------------------------------------------------
    @classmethod
    def open(cls, run, root, spec_path):
        spec = load_spec(spec_path, root)
        self = cls(run, root, spec, spec_path)
        if os.path.exists(wb.sp(run, wb.WORKSPACE)):
            existing = wb.load_workspace(run)
            if existing.get("entry_type") != ENTRY_TYPE:
                raise AccessibilityReadinessError("the workspace at %s is not an accessibility-readiness "
                                                  "operation (entry_type=%r)" % (run, existing.get("entry_type")))
            if existing.get("workspace_id") != self.workspace_id:
                raise AccessibilityReadinessError("workspace id mismatch: on disk %r, spec %r"
                                                  % (existing.get("workspace_id"), self.workspace_id))
            self._verify_plan()
            wb.append_session(run, "reopen", "reopened accessibility-readiness operation %s" % self.op_id, self.date)
            return self
        self._init(run)
        return self

    @classmethod
    def from_workspace(cls, run, root):
        ws = wb.load_workspace(run)
        if ws.get("entry_type") != ENTRY_TYPE:
            raise AccessibilityReadinessError("workspace at %s is not an accessibility-readiness operation" % run)
        ref = ws.get("operation_spec_ref")
        if not ref:
            raise AccessibilityReadinessError("workspace at %s records no operation_spec_ref" % run)
        spec_path = ref if os.path.isabs(ref) else os.path.join(root, ref)
        spec = load_spec(spec_path, root)
        return cls(run, root, spec, spec_path)

    def _init(self, run):
        os.makedirs(wb.sp(run, "working"), exist_ok=True)
        os.makedirs(wb.sp(run, "observations"), exist_ok=True)
        scs, plan, profile, tp_path = wb.resolve_plan(run, self.root, self.selection, template_kind=TEMPLATE_KIND)
        self._bind(plan, profile, tp_path)
        ha = self.spec.get("human_authorization") or {}
        spec_rel = os.path.relpath(self.spec_path, self.root).replace(os.sep, "/")
        targets = [{"artifact_ref": "working/" + rel, "role": "public_course_page", "surface": "public",
                    "owner": self.owner_lane, "baseline_ref": "course:%s" % rel} for rel in self.corpus]
        ws, ledger, baseline = wb.init_workspace(run, {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "ledger_mode": "inspection",
            "course_ref": {"artifact_root": self.artifact_root, "bound_by": "path, role and status only",
                           "git": self.git_report()},
            "target_artifacts": targets,
            "selected_tools": [TOOL_FAMILY],
            "preferences": {"analyzers": self.analyzers, "inspection_depth": self.depth,
                            "accessibility_profile": self.profile_ref},
            "allowed_scope": "read-only source-level inspection of the declared public corpus; no course file is written",
            "no_change_boundaries": "the course working tree, private assessment material, and every excluded path",
            "non_goals": "repair, preview, apply, render, run assistive technology, or any certification",
            "authorization": {"value": self.ceiling, "granted_by": ha.get("authorized_by"),
                              "date": ha.get("date"), "scope": ha.get("scope_statement")},
            "private_content_grants": [],
            "current_focus": "workspace initialized; read-only accessibility inspection pending",
        }, self.date)
        ws["entry_type"] = ENTRY_TYPE
        ws["operation_spec_ref"] = spec_rel
        ws["scenario_ref"] = None
        ws["analyzer_family"] = TOOL_FAMILY
        ws["governed_by"] = GOVERNED_BY
        wb.save_workspace(run, ws)
        for rel in self.corpus:
            wb.stage_artifact(run, os.path.join(self.artifact_root, *rel.split("/")), "working/" + rel)
        wb.append_session(run, "open", "opened read-only accessibility-readiness operation %s over %d artifact(s)"
                          % (self.op_id, len(self.corpus)), self.date)
        return {"workspace": ws, "ledger": ledger, "baseline": baseline}

    def _bind(self, plan, profile, tp_path):
        """Fail closed on any mismatch between the spec, the resolved plan, and the pinned ACTIVE profile."""
        rb = wb.load_yaml(os.path.join(self.root, plan["runbook"]["canonical_path"]))
        if rb.get("proof_pilot"):
            raise AccessibilityReadinessError("an accessibility-readiness operation may not resolve a "
                                              "proof-gated pilot runbook %s" % plan["runbook"]["ref"])
        req = wb.load_yaml(os.path.join(self.root, self.selection))
        if req.get("proof_id"):
            raise AccessibilityReadinessError("the selection request declares proof_id %r — this operation is "
                                              "never a proof" % req.get("proof_id"))
        if plan["target_surface"] != self.target_surface:
            raise AccessibilityReadinessError("resolved target_surface %r != the spec's %r"
                                              % (plan["target_surface"], self.target_surface))
        if plan["lane"] != self.owner_lane:
            raise AccessibilityReadinessError("resolved lane %r != the spec's owner_lane %r"
                                              % (plan["lane"], self.owner_lane))
        if plan["authorization"] != self.ceiling:
            raise AccessibilityReadinessError("resolved authorization %r != the declared ceiling %r"
                                              % (plan["authorization"], self.ceiling))
        pid = pev.profile_id(profile)
        if pid != self.profile_ref:
            raise AccessibilityReadinessError("the resolver pinned %r but the spec selects %r — refusing to "
                                              "inspect against a profile the operation did not declare"
                                              % (pid, self.profile_ref))
        if profile.get("template_kind") != TEMPLATE_KIND:
            raise AccessibilityReadinessError("pinned profile %s is not an %s profile" % (pid, TEMPLATE_KIND))
        # the profile's surface is the INSPECTED (read) surface (public), NOT the operation's OUTPUT surface
        # (private, findings/state) — the two are decoupled for this lane-less inspection (run-model §5).
        if profile.get("surface") != INSPECTED_SURFACE:
            raise AccessibilityReadinessError("pinned profile surface %r != the inspected surface %r (this "
                                              "family reads PUBLIC pages)" % (profile.get("surface"), INSPECTED_SURFACE))
        esc = pev.profile_authority_escalations(profile)
        if esc:
            raise AccessibilityReadinessError("pinned profile %s is not authority-safe: %s" % (pid, "; ".join(esc)))
        prof_errs = profchk.validate(os.path.join(self.root, tp_path))
        if prof_errs:
            raise AccessibilityReadinessError("pinned profile %s fails check:artifact_accessibility_profile: %s"
                                              % (pid, "; ".join(prof_errs)))
        # THE ACCESSIBILITY-SPECIFIC GATE: a profile is a basis ONLY if a human technical-target selection
        # activated it. A proposed profile is refused, so an unselected target can never be treated as active.
        self._verify_activation(profile)
        return plan, profile, tp_path

    def _verify_activation(self, profile):
        """Fail closed unless the pinned profile is ACTIVE under a resolvable human activation decision bound
        to this profile id + version (contract:artifact_accessibility_activation_decision)."""
        pid = pev.profile_id(profile)
        if profile.get("lifecycle") != "active":
            raise AccessibilityReadinessError(
                "pinned profile %s has lifecycle %r — the Accessibility Readiness operation runs ONLY against an "
                "ACTIVE profile (a proposed profile is not selected; activation is a recorded human "
                "technical-target selection)" % (pid, profile.get("lifecycle")))
        adr = str(profile.get("activation_decision_ref") or "")
        if not adr:
            raise AccessibilityReadinessError("active profile %s carries no activation_decision_ref" % pid)
        p = os.path.join(self.root, adr.replace("\\", "/"))
        if not os.path.exists(p):
            raise AccessibilityReadinessError("activation_decision_ref does not resolve to a tracked file: %s" % adr)
        d = wb.load_yaml(p)
        entries = d.get("decisions") if isinstance(d, dict) else None
        binder = None
        for e in (entries or []):
            if e.get("profile_ref") == pid:
                binder = e
                break
        if binder is None:
            raise AccessibilityReadinessError("the activation decision at %s binds no decision to profile %s" % (adr, pid))
        # Enforce the FULL binding_rule the activation contract states
        # (contracts/accessibility/artifact_accessibility_activation_decision.yml): a record that does not
        # bind on EVERY clause activates nothing. _verify_activation is the sole runtime gate on this file.
        problems = []
        if d.get("schema_type") != "artifact_accessibility_activation_decision":
            problems.append("record schema_type is not artifact_accessibility_activation_decision")
        if binder.get("decision_type") != "accessibility_technical_target_selection":
            problems.append("decision_type is not accessibility_technical_target_selection")
        if binder.get("decision_source") not in ("direct_human_response", "explicit_decision_file"):
            problems.append("decision_source %r is not a governed value" % binder.get("decision_source"))
        if not str(binder.get("date") or "").strip():
            problems.append("decision carries no date")
        if binder.get("status") != "passed_by_human":
            problems.append("status is not passed_by_human")
        dm = str(binder.get("decision_maker") or "")
        if not dm.strip() or any(t in dm.lower() for t in MODEL_TOKENS):
            problems.append("decision_maker is not a genuine human")
        if binder.get("profile_version") != profile.get("version"):
            problems.append("profile_version %r != pinned profile version %r"
                            % (binder.get("profile_version"), profile.get("version")))
        sel = binder.get("selection") or {}
        if sel.get("selected") is not True:
            problems.append("selection.selected is not true")
        if sel.get("selected_technical_target") != profile.get("selected_technical_target"):
            problems.append("selection.selected_technical_target %r != the profile's %r"
                            % (sel.get("selected_technical_target"), profile.get("selected_technical_target")))
        if problems:
            raise AccessibilityReadinessError("the activation decision does not bind profile %s: %s"
                                              % (pid, "; ".join(problems)))
        self.activation = {"ref": adr, "decision_id": binder.get("decision_id"),
                           "decision_maker": dm, "date": binder.get("date"),
                           "selected_technical_target": sel.get("selected_technical_target"),
                           "forward_target": sel.get("forward_target")}
        return self.activation

    def _verify_plan(self):
        scs, plan, profile, tp_path = wb.reresolve_and_verify(self.run, self.root, self.selection,
                                                              template_kind=TEMPLATE_KIND)
        self._bind(plan, profile, tp_path)
        return scs, plan, profile, tp_path

    def verify(self):
        scs, plan, profile, tp_path = self._verify_plan()
        return {"resolved_run_plan": plan, "selected_control_set": scs, "profile": profile,
                "profile_path": tp_path, "activation": getattr(self, "activation", None),
                "git": self.git_report(), "corpus_size": len(self.corpus)}

    # ---- the inspection -------------------------------------------------------------------------
    def inspect(self, run):
        """Read-only: observe every page, evaluate the eight source-level checks against the ACTIVE profile,
        and record findings + questions. Re-running REFINES rather than duplicates."""
        scs, plan, profile, tp_path = self._verify_plan()
        pid = pev.profile_id(profile)
        checks_map = _checks_map(profile)
        grounded = {c.get("ref") for c in (scs.get("selected_controls") or [])
                    if c.get("applicability") == "exercised"}
        grounded_boundary = BOUNDARY_CONTROL in grounded
        # The recorded human TECHNICAL-TARGET selection that activated the profile GROUNDS its required checks:
        # the selection IS the grounding, so a required check evaluates as required, not downgraded to advisory.
        # Institutional policy and legal applicability remain SEPARATE and unresolved (they do not gate posture).
        # _bind guarantees the activation, so a required check is grounded whenever the operation runs.
        target_grounded = bool(getattr(self, "activation", None))
        course_before = {row["artifact"]: row["sha256"] for row in self.course_source_hashes()}

        rec = wb.open_workspace(run)
        ws, led = rec["workspace"], rec["ledger"]
        existing_ids = {f["finding_id"] for f in led.get("findings", [])}

        # re-stage before observing so a resumed inspection reads current bytes and reports drift
        drifted = []
        for rel in self.corpus:
            ref = "working/" + rel
            src = os.path.join(self.artifact_root, *rel.split("/"))
            existing = wb.artifact_hash(run, ref) if os.path.exists(wb.artifact_full(run, ref)) else None
            fresh = wb.stage_artifact(run, src, ref)
            if existing is not None and existing != fresh:
                drifted.append(rel)

        hashes, page_reports, obs_index, seen = {}, [], [], set()
        counts = {cid: 0 for cid in GOVERNED_CHECK_IDS}
        downgrades = 0
        # the source semantics of the technology the PINNED PROFILE names (model §6a)
        semantics = technology_semantics(profile)
        language_scopes = {}
        for rel in self.corpus:
            ref = "working/" + rel
            text, base_hash = wb.begin_inspection(run, ref)
            structural = pa.observe(rel, text, profile_scope=pid)
            leaks = pa.observation_private_leaks(structural)
            if leaks:
                raise AccessibilityReadinessError("observation of %s carries private content: %s" % (rel, leaks))
            record = observe_accessibility(rel, text, structural, self.artifact_root, semantics)
            language_scopes[rel] = record.get("language_scope")
            fired = evaluate_page(record)
            hashes[ref] = base_hash
            page_fired = []
            for ev in fired:
                cid = ev["check_id"]
                attrs = checks_map.get(cid) or {}
                decl_posture = attrs.get("posture", "advisory")
                ec = attrs.get("evidence_class", "automated")
                sb = attrs.get("satisfied_by", "automation")
                eff_posture, downgrade = _effective_posture(cid, decl_posture, grounded_boundary, target_grounded)
                if downgrade:
                    downgrades += 1
                fclass, dauth, severity = CHECK_ROUTING[cid]
                evidence = {
                    "check_id": cid, "artifact": rel, "wcag_basis": attrs.get("wcag_basis"),
                    "message": ev["message"], "evidence_class": ec, "declared_posture": decl_posture,
                    "effective_posture": eff_posture, "posture_downgrade_reason": downgrade,
                    "satisfied_by": sb, "claim_ceiling": attrs.get("claim_ceiling"),
                    "non_claim": attrs.get("non_claim"), "severity": severity,
                }
                fid = _finding_id(pid, cid, rel, ev.get("message", "")[:40])
                if fid in seen:
                    continue
                seen.add(fid)
                counts[cid] += 1
                if fid in existing_ids:
                    wb.refresh_finding_evidence(led, fid, evidence, seen_in_run=run)
                    page_fired.append(fid)
                    continue
                wb.create_finding(led, fid, ref, base_hash, TOOL_FAMILY, fclass, evidence, dauth,
                                  PRIORITY[severity], "open")
                if cid in ASSISTED_CHECKS:
                    q = ("Assisted review (%s, satisfied_by human): %s on %s. Automation prepared this evidence "
                         "but cannot decide it — %s" % (cid, ev["message"], rel, attrs.get("non_claim")))
                    wb.ask_question(ws, led, fid, "Q-%s" % fid, q, self.date)
                page_fired.append(fid)
            obs_ref = self._save_observation(run, rel, record, fired, checks_map)
            obs_index.append({"artifact": rel, "observation_ref": obs_ref})
            page_reports.append({"artifact": rel, "findings": page_fired,
                                 "fired_checks": sorted({e["check_id"] for e in fired})})

        corpus_hash = wb.corpus_digest(hashes.items())
        # THE SINGLE PROJECT-SCOPED IMPLICIT-DEFAULT ITEM (model §6a). Pages that declare no language at page
        # or project level fall through to the technology's implicit default. That is ONE project question —
        # "is the implicit default the right document language, and should it be declared explicitly?" — so it
        # is raised ONCE, against the corpus, with the affected pages named. It is emphatically not the same
        # claim as a per-page defect, and it is never both.
        implicit_pages = sorted(r for r, sc in language_scopes.items() if sc == "technology_default")
        if implicit_pages:
            attrs = checks_map.get("document_language_declared") or {}
            eff_posture, downgrade = _effective_posture("document_language_declared",
                                                        attrs.get("posture", "advisory"),
                                                        grounded_boundary, target_grounded)
            if downgrade:
                downgrades += 1
            fclass, dauth, severity = CHECK_ROUTING["document_language_declared"]
            shown = implicit_pages[:6]
            more = "" if len(implicit_pages) <= 6 else " (+%d more)" % (len(implicit_pages) - 6)
            lang_evidence = {
                "check_id": "document_language_declared", "artifact": self.corpus_scope_ref,
                "scope": "corpus", "wcag_basis": attrs.get("wcag_basis"),
                "message": ("%d of %d inspected page(s) declare no document language at page or project level, "
                            "so the rendered output falls through to the %s implicit default (%r): confirm that "
                            "default is the correct document language, or declare `lang` once in the project "
                            "configuration. Affected: %s%s"
                            % (len(implicit_pages), len(self.corpus), profile.get("technology"),
                               semantics.get("implicit_document_language"), ", ".join(shown), more)),
                "pages_affected": implicit_pages,
                "implicit_document_language": semantics.get("implicit_document_language"),
                "evidence_class": attrs.get("evidence_class", "automated"),
                "declared_posture": attrs.get("posture", "advisory"), "effective_posture": eff_posture,
                "posture_downgrade_reason": downgrade,
                "satisfied_by": attrs.get("satisfied_by", "automation"),
                "claim_ceiling": attrs.get("claim_ceiling"), "non_claim": attrs.get("non_claim"),
                "severity": severity,
            }
            lfid = _finding_id(pid, "document_language_declared", self.corpus_scope_ref, "implicit_default")
            counts["document_language_declared"] += 1
            if lfid in existing_ids:
                wb.refresh_finding_evidence(led, lfid, lang_evidence, seen_in_run=run)
            else:
                wb.create_finding(led, lfid, self.corpus_scope_ref, corpus_hash, TOOL_FAMILY, fclass,
                                  lang_evidence, dauth, PRIORITY[severity], "open")

        # THE STANDING human-reserved conformance-routing finding: this operation NEVER establishes
        # conformance; it prepares evidence and defers the verdict to the human-reserved rendered review.
        # It also guarantees the inspection produces a finding (finalize requires one) even for a clean corpus.
        cfid = _finding_id(pid, "accessibility_conformance", self.corpus_scope_ref, "corpus")
        conf_evidence = {
            "check_id": "accessibility_conformance", "verdict_authority": CONFORMANCE_AUTHORITY,
            "claim_ceiling": CONFORMANCE_CEILING,
            "message": ("the accessibility conformance verdict for this %d-page set is HUMAN-RESERVED; this "
                        "source-level inspection prepared evidence against %s but reached no verdict"
                        % (len(self.corpus), profile.get("selected_technical_target"))),
            "requires": "a rendered human review AND an assistive-technology review",
            "non_claim": "no output of this operation says accessible / WCAG-ADA compliant / screen-reader certified",
            "excluded_source_level_checks": [e.get("check_id") for e in (profile.get("excluded_checks") or [])],
        }
        if cfid in existing_ids:
            wb.refresh_finding_evidence(led, cfid, conf_evidence, seen_in_run=run)
        else:
            wb.create_finding(led, cfid, self.corpus_scope_ref, corpus_hash, TOOL_FAMILY, "human_reserved",
                              conf_evidence, "human_reserved", "high", "deferred",
                              disposition_reason=("the accessibility conformance verdict is reserved to %s (a "
                                                  "rendered human + assistive-technology review); this "
                                                  "source-level inspection prepares evidence and defers it"
                                                  % CONFORMANCE_AUTHORITY))

        ws["current_focus"] = ("read-only accessibility inspection complete over %d page(s); %d finding(s) "
                               "recorded, 0 course files changed" % (len(self.corpus), len(led["findings"])))
        ws["observation_index"] = obs_index
        if drifted:
            ws["course_drift_since_last_inspection"] = sorted(drifted)
        # the effective posture of ALL eight checks (fired or not) — grounded by the technical-target selection
        check_posture = {}
        for c in (profile.get("checks") or []):
            cid = c.get("check_id")
            ep, dr = _effective_posture(cid, c.get("posture"), grounded_boundary, target_grounded)
            check_posture[cid] = {"declared_posture": c.get("posture"), "effective_posture": ep,
                                  "evidence_class": c.get("evidence_class"), "satisfied_by": c.get("satisfied_by"),
                                  "downgrade_reason": dr, "wcag_basis": c.get("wcag_basis")}
        wb.finalize_corpus_inspection(run, hashes, led, ws, self.date)
        untouched = self._assert_course_untouched(course_before)
        self._save_evaluation_summary(run, profile, plan, scs, page_reports, counts, downgrades, untouched,
                                      check_posture, target_grounded, language_scopes)
        self._save_traces(run, profile, tp_path)
        return led

    @staticmethod
    def _observation_name(rel):
        return os.path.join("observations", re.sub(r"[^A-Za-z0-9._-]", "_", rel) + ".yml")

    def _save_observation(self, run, rel, record, fired, checks_map):
        name = self._observation_name(rel)
        payload = {"accessibility_observation": record,
                   "fired_checks": [e["check_id"] for e in fired]}
        if self.depth in ("detailed", "audit"):
            payload["fired_detail"] = fired
            payload["conforming_checks"] = sorted(set(GOVERNED_CHECK_IDS)
                                                  - {e["check_id"] for e in fired})
        else:
            payload["fired_count"] = len(fired)
        wb.dump_yaml(payload, wb.sp(run, name))
        return name.replace(os.sep, "/")

    def _save_evaluation_summary(self, run, profile, plan, scs, page_reports, counts, downgrades, untouched,
                                 check_posture=None, target_grounded=False, language_scopes=None):
        cp = check_posture or {}
        ls = language_scopes or {}
        required_automated = sorted(cid for cid, p in cp.items()
                                    if p.get("effective_posture") == "required" and p.get("satisfied_by") == "automation")
        required_assisted = sorted(cid for cid, p in cp.items()
                                   if p.get("effective_posture") == "required" and p.get("satisfied_by") == "human")
        summary = {
            "operation_id": self.op_id, "tool_family": TOOL_FAMILY, "analyzers": self.analyzers,
            "profile": {"ref": pev.profile_id(profile), "version": profile.get("version"),
                        "lifecycle": profile.get("lifecycle"),
                        "selected_technical_target": profile.get("selected_technical_target"),
                        "forward_targets": profile.get("forward_targets") or [],
                        "inherited_controls": list(profile.get("inherited_controls") or [])},
            "activation": getattr(self, "activation", None),
            # the technology the profile NAMES and the source semantics honouring it (model §6a) — recorded so
            # a reader can see WHY a front-matter title counted as the H1 and why language is corpus-scoped
            "technology": profile.get("technology"),
            "technology_semantics": technology_semantics(profile),
            "language_resolution": {"by_scope": {s: sorted(r for r, v in ls.items() if v == s)
                                                 for s in sorted(set(ls.values()))},
                                    "counts": {s: sum(1 for v in ls.values() if v == s)
                                               for s in sorted(set(ls.values()))}},
            "artifact_root": self.artifact_root, "corpus": list(self.corpus),
            "page_reports": page_reports,
            "check_counts": counts,
            "posture_downgrades": downgrades,
            "check_posture": cp,
            "required_checks_grounded_by_selection": target_grounded,
            "required_automated_checks": required_automated,
            "required_assisted_checks": required_assisted,
            "institutional_policy": "separate and unresolved — not decided by this operation (model §§3-4, §12)",
            "legal_applicability": "human/legal and unresolved — not decided by this operation (model §9, §12)",
            "excluded_source_level_checks": profile.get("excluded_checks") or [],
            "inherited_control_refs": sorted({c.get("ref") for c in (scs.get("selected_controls") or [])}),
            "exercised_control_refs": sorted({c.get("ref") for c in (scs.get("selected_controls") or [])
                                              if c.get("applicability") == "exercised"}),
            "runbook": plan["runbook"]["ref"], "lane": plan["lane"], "authorization": plan["authorization"],
            "target_surface": plan["target_surface"],
            "conformance_verdict_authority": CONFORMANCE_AUTHORITY,
            "operation_claim_ceiling": CONFORMANCE_CEILING,
            "course_files_written": [],
            "course_untouched_verification": untouched or {},
            "inspection_depth": self.depth,
        }
        wb.dump_yaml(summary, wb.sp(run, "evaluation_summary.yml"))
        return summary

    def _register_check_result(self, profile):
        """INVOKE check:accessibility_source_register and return its REAL trace entry.

        The runbook REQUIRES this check (runbooks/polish/polish_accessibility_readiness.yml `checks:`), and
        docs/trace-reporting.md holds that a control counts as used only when it is selected -> resolved ->
        INVOKED -> traced -> checked -> reported; a reference claimed as applied without that chain is
        theatrical and is reported as such. `_bind`'s profile check establishes only that
        `source_register_ref` RESOLVES to a tracked path (check_artifact_accessibility_profile's
        `_tracked_path_problem` ends at os.path.exists) — PATH EXISTENCE IS NOT CHECKER EXECUTION, so every
        status below is derived from the canonical checker's own verdict, and `passed_automated` is returned
        on exactly one path: the checker ran and returned no error.

        `evidence_missing` and `warning` are the two honest non-passing outcomes and they mean different
        things: `evidence_missing` = the checker could not be run at all, so this run establishes nothing
        about a register; `warning` = the checker RAN and reported structural problems. The check record is
        `blocking: false` and a bad register is not a runbook stop condition, so a structural failure is
        reported and the inspection continues — the register governs the currency of the external-standards
        citation, not the source-level observation of any page, so no finding, posture, effective-posture
        derivation, or conformance routing depends on its shape.
        """
        ref = str(profile.get("source_register_ref") or "").replace("\\", "/")
        if not ref:
            return {"check_id": REGISTER_CHECK_ID, "input_artifacts": [], "gate_status": "evidence_missing",
                    "note": "the pinned profile names no source_register_ref, so %s had nothing to run "
                            "against; this run establishes nothing about a register" % REGISTER_CHECK_ID}
        full = os.path.join(self.root, ref)
        if not os.path.exists(full):
            return {"check_id": REGISTER_CHECK_ID, "input_artifacts": [ref], "gate_status": "evidence_missing",
                    "note": "source_register_ref does not resolve to a file, so %s was NOT run; this run "
                            "establishes nothing about a register" % REGISTER_CHECK_ID}
        try:
            errs = regchk.validate(full)
        except OSError as e:                  # unreadable on this filesystem: report it, never claim a pass
            return {"check_id": REGISTER_CHECK_ID, "input_artifacts": [ref], "gate_status": "evidence_missing",
                    "note": "the register could not be read, so %s was NOT run (%s); this run establishes "
                            "nothing about a register" % (REGISTER_CHECK_ID, e)}
        if errs:
            return {"check_id": REGISTER_CHECK_ID, "input_artifacts": [ref], "gate_status": "warning",
                    "note": "%s WAS RUN over the offline register the profile pins and reported %d structural "
                            "problem(s): %s" % (REGISTER_CHECK_ID, len(errs), "; ".join(errs))}
        return {"check_id": REGISTER_CHECK_ID, "input_artifacts": [ref], "gate_status": "passed_automated",
                "note": "%s WAS RUN over the offline register the profile pins and reported no structural "
                        "problem" % REGISTER_CHECK_ID}

    def _save_traces(self, run, profile, tp_path):
        """The reused check-result trace + human-decision trace: evidence prepared, never a verdict."""
        entries = [
            {"check_id": PROFILE_CHECK_ID, "input_artifacts": [tp_path],
             "gate_status": "passed_automated",
             "note": "the pinned profile is structurally valid, authority-safe, and ACTIVE under a human selection"},
            self._register_check_result(profile),
            {"check_id": LINT_CHECK_ID, "input_artifacts": list(self.corpus),
             "gate_status": "ready_for_human_review",
             "note": "source-level accessibility EVIDENCE prepared for the human-reserved rendered review; "
                     "it certifies nothing"},
        ]
        wb.save_check_result_trace(run, wb.build_check_result_trace(
            entries, "read-only accessibility inspection over %d page(s); no course file written" % len(self.corpus)))
        decisions = [{
            "decision_id": "accessibility_conformance_%s" % self.op_id,
            "decision_type": "accessibility_conformance",
            "prepared_evidence": ("source-level readiness evidence for %d public page(s) against %s; the "
                                  "verdict needs a rendered human + assistive-technology review"
                                  % (len(self.corpus), profile.get("selected_technical_target"))),
            "status": "ready_for_human_review",
            "verdict_authority": CONFORMANCE_AUTHORITY,
        }]
        act = getattr(self, "activation", None)
        if act:
            decisions.append({
                "decision_id": act.get("decision_id"),
                "decision_type": "accessibility_technical_target_selection",
                "prepared_evidence": "the recorded human technical-target selection that activated the profile",
                "status": "passed_by_human", "decision_maker": act.get("decision_maker"),
            })
        wb.save_human_decision_trace(run, wb.build_human_decision_trace(
            decisions, "automation PREPARES accessibility evidence; the conformance verdict is human-reserved"))

    # ---- read-only re-inspection ----------------------------------------------------------------
    def run_recheck(self, run):
        before = {f["finding_id"] for f in wb.load_ledger(run).get("findings", [])}
        self.inspect(run)
        after_ids = [f["finding_id"] for f in wb.load_ledger(run).get("findings", [])]
        after = set(after_ids)
        duplicated = sorted({i for i in after_ids if after_ids.count(i) > 1})
        new_ids = sorted(after - before)
        status = "passed_automated" if not new_ids and not duplicated else "warning"
        return {"gate_status": status, "duplicated_finding_ids": duplicated, "new_finding_ids": new_ids,
                "stable_finding_ids": sorted(after & before), "course_files_written": [],
                "note": "re-inspection is read-only; it prepares a human decision and certifies nothing"}

    # ---- the write verbs: absent by construction ------------------------------------------------
    def _refuse_write(self, verb):
        raise AccessibilityReadinessError(
            "%s refused: %s is a READ-ONLY accessibility-readiness inspection (authorization ceiling %r, no lane "
            "writer, no writable scope, no write-authorization path). Repairing a finding is a SEPARATE, "
            "separately-authorized owner-scoped Polish operation under lane: authoring, with its own preview, "
            "preview-bound approval, apply, and recheck." % (verb, self.op_id, self.ceiling))

    def preview(self, run, fids=None):
        self._refuse_write("preview/Prepare")

    def approve(self, run, decision_maker=None, response=None, answer_text=None):
        self._refuse_write("approve")

    def apply(self, run):
        self._refuse_write("apply")

    # ---- reporting: three levels from ONE durable state -----------------------------------------
    def _summary(self, run):
        return wb.load_yaml(wb.sp(run, "evaluation_summary.yml"))

    def _trace_entries(self, run):
        """The check-result trace this run actually WROTE, indexed by check_id. Gates and Warnings below are
        built from this, so a check can never be reported at a status the trace does not carry."""
        try:
            tr = wb.load_yaml(wb.sp(run, wb.CHECK_RESULT_TRACE))
        except wb.WorkbenchError:
            return {}
        return {e.get("check_id"): e for e in (tr.get("trace") or []) if isinstance(e, dict)}

    def _gates_text(self, run):
        """Gates, DERIVED from the trace rather than restated. docs/trace-reporting.md requires each gate's
        honest typed status; a hard-coded sentence can drift away from what the run actually established."""
        tr = self._trace_entries(run)
        rows = ["- %s: %s — %s" % (cid, (tr.get(cid) or {}).get("gate_status", "not_started"),
                                   (tr.get(cid) or {}).get("note") or "no trace entry was written")
                for cid in TRACED_CHECK_IDS]
        rows.append("- No release, accessibility-conformance, correctness, or source gate is asserted or "
                    "closed by this run; the operation caps at %s." % CONFORMANCE_CEILING)
        return "\n".join(rows)

    def _register_warning(self, run):
        """A required check that did not pass belongs in Warnings too, not only in the trace
        (OPERATING_RULES §10: an unmet gate is reported unmet, never quietly)."""
        e = self._trace_entries(run).get(REGISTER_CHECK_ID) or {}
        st = e.get("gate_status", "not_started")
        if st == "passed_automated":
            return []
        return ["- %s did NOT pass (%s): %s" % (REGISTER_CHECK_ID, st,
                                                e.get("note") or "no trace entry was written")]

    def decision_views(self, run):
        s = self._summary(run)
        led = wb.load_ledger(run)
        ws = wb.load_workspace(run)
        baseline = wb.load_baseline(run)
        findings = led.get("findings", [])
        questions = ws.get("active_questions") or []
        by_check = {}
        for f in findings:
            ev = f.get("evidence") if isinstance(f.get("evidence"), dict) else {}
            by_check.setdefault(ev.get("check_id", "unknown"), []).append(f)
        counts = s.get("check_counts") or {}
        prof = s.get("profile") or {}
        normal = {
            "scope_inspected": {"artifact_root": s["artifact_root"], "patterns": self.readable_scope,
                                "pages_inspected": len(s.get("corpus") or [])},
            "profile_selected": "%s @ %s (%s) — target %s" % (prof.get("ref"), prof.get("version"),
                                                              prof.get("lifecycle"),
                                                              prof.get("selected_technical_target")),
            "activation": s.get("activation"),
            "required_posture_grounded_by_selection": s.get("required_checks_grounded_by_selection", False),
            "required_automated_checks": s.get("required_automated_checks") or [],
            "required_assisted_checks": s.get("required_assisted_checks") or [],
            "check_posture": s.get("check_posture") or {},
            "institutional_policy": s.get("institutional_policy"),
            "legal_applicability": s.get("legal_applicability"),
            "findings_by_check": {k: v for k, v in sorted(counts.items()) if v},
            "required_automated_findings": sum(v for k, v in counts.items()
                                               if k in ("page_title_present", "document_language_declared",
                                                        "heading_structure", "image_text_alternative_present",
                                                        "math_live_text")),
            "boundary_safety_errors": counts.get("boundary_safety", 0),
            "required_assisted_reviews_awaiting_human": len([q for q in questions if q.get("status") == "awaiting_human"]),
            "posture_downgrades": s.get("posture_downgrades", 0),
            "excluded_source_level_checks": [e.get("check_id") for e in (s.get("excluded_source_level_checks") or [])],
            "findings_recorded": len(findings),
            "conformance_verdict": "%s — ready_for_human_review (PREPARED, not finalized)" % CONFORMANCE_AUTHORITY,
            "course_files_changed": 0,
            "any_write_performed": False,
            "next_useful_decision": ("route the prepared evidence to the human-reserved rendered + "
                                     "assistive-technology accessibility review (%s); repair any mechanical "
                                     "finding as a separate owner-scoped operation" % CONFORMANCE_AUTHORITY),
        }
        detailed = {
            "findings_by_check": {k: [self._finding_row(f) for f in v] for k, v in sorted(by_check.items())},
            "open_questions": questions,
            "check_posture": s.get("check_posture") or {},
            "required_automated_checks": s.get("required_automated_checks") or [],
            "required_assisted_checks": s.get("required_assisted_checks") or [],
            "required_posture_grounded_by_selection": s.get("required_checks_grounded_by_selection", False),
            "institutional_policy": s.get("institutional_policy"),
            "legal_applicability": s.get("legal_applicability"),
            "excluded_source_level_checks": s.get("excluded_source_level_checks") or [],
            "posture_downgrades": s.get("posture_downgrades", 0),
            "exercised_controls": s.get("exercised_control_refs"),
            "activation": s.get("activation"),
            "analyzers": s.get("analyzers"),
        }
        audit = {
            "corpus": [{"artifact": a["artifact_ref"], "discovery_hash": a.get("discovery_hash")}
                       for a in baseline.get("artifacts", [])],
            "corpus_digest": baseline.get("discovery_hash"),
            "course_source_hashes": self.course_source_hashes(),
            "profile": s.get("profile"),
            "activation": s.get("activation"),
            "technology": s.get("technology"),
            "technology_semantics": s.get("technology_semantics"),
            "language_resolution": s.get("language_resolution"),
            "inherited_control_refs": s.get("inherited_control_refs"),
            "exercised_control_refs": s.get("exercised_control_refs"),
            "runbook": s.get("runbook"), "lane": s.get("lane"), "authorization": s.get("authorization"),
            "target_surface": s.get("target_surface"),
            "observation_index": ws.get("observation_index"),
            "page_reports": s.get("page_reports"),
            "check_posture": s.get("check_posture") or {},
            "required_automated_checks": s.get("required_automated_checks") or [],
            "required_assisted_checks": s.get("required_assisted_checks") or [],
            "required_posture_grounded_by_selection": s.get("required_checks_grounded_by_selection", False),
            "institutional_policy": s.get("institutional_policy"),
            "legal_applicability": s.get("legal_applicability"),
            "finding_lifecycle": [{"finding_id": f["finding_id"], "disposition": f.get("disposition"),
                                   "class": f.get("finding_class"), "priority": f.get("priority"),
                                   "check_id": (f.get("evidence") or {}).get("check_id")
                                   if isinstance(f.get("evidence"), dict) else None,
                                   "active_question_ref": f.get("active_question_ref")} for f in findings],
            "excluded_source_level_checks": s.get("excluded_source_level_checks") or [],
            "conformance": {"verdict_authority": CONFORMANCE_AUTHORITY, "claim_ceiling": CONFORMANCE_CEILING,
                            "note": "prepared, never finalized; the verdict needs a rendered human + AT review"},
            "untouched_verification": {
                "course_files_written": [], "change_batch": None, "write_path_present": False,
                "course_git": self.git_report(),
                "byte_comparison": s.get("course_untouched_verification") or {},
                "note": "every course artifact was re-hashed at the end of the inspection and compared with the "
                        "hash taken before it began; this entry type also has no writable scope and no "
                        "write-authorization path, and preview/approve/apply fail closed",
            },
            "authorization_record": {k: v for k, v in (self.spec.get("human_authorization") or {}).items()},
            "run_state": {"session_log": wb.load_yaml(wb.sp(run, wb.SESSION_LOG)).get("sessions", []),
                          "workspace_id": ws.get("workspace_id"), "entry_type": ws.get("entry_type")},
        }
        return {"normal": normal, "detailed": detailed, "audit": audit}

    @staticmethod
    def _finding_row(f):
        ev = f.get("evidence") if isinstance(f.get("evidence"), dict) else {}
        return {"finding_id": f["finding_id"], "artifact_ref": f.get("artifact_ref"),
                "check_id": ev.get("check_id"), "wcag_basis": ev.get("wcag_basis"),
                "finding_class": f.get("finding_class"), "evidence_class": ev.get("evidence_class"),
                "declared_posture": ev.get("declared_posture"), "effective_posture": ev.get("effective_posture"),
                "posture_downgrade_reason": ev.get("posture_downgrade_reason"),
                "satisfied_by": ev.get("satisfied_by"), "claim_ceiling": ev.get("claim_ceiling"),
                "non_claim": ev.get("non_claim"), "disposition": f.get("disposition"),
                "priority": f.get("priority"), "message": ev.get("message")}

    def report(self, run):
        v = self.decision_views(run)
        n, d = v["normal"], v["detailed"]
        s = self._summary(run)
        excluded = s.get("excluded_source_level_checks") or []
        req_auto = n.get("required_automated_checks") or []
        req_assist = n.get("required_assisted_checks") or []
        lines = [
            "%d page(s) inspected using %s." % (n["scope_inspected"]["pages_inspected"], n["profile_selected"]),
            "",
            "The recorded human technical-target selection GROUNDS the profile's required checks (no downgrade): "
            "%d required automated condition(s) + %d required assisted review(s) + boundary safety."
            % (len(req_auto), len(req_assist)),
            "%d required-automated finding(s) machine-evaluated (declared-title / language / heading structure / "
            "image alt / live-text math)" % n["required_automated_findings"],
            "%d boundary-safety ERROR(s) (required; a leak is never weakened by an accessibility need)"
            % n["boundary_safety_errors"],
            "%d required assisted review(s) awaiting human satisfaction (link purpose in context; media "
            "caption/transcript) — automation prepares evidence, never satisfies them"
            % n["required_assisted_reviews_awaiting_human"],
            "Institutional policy and legal applicability remain SEPARATE and unresolved (not grounding, not "
            "decided here).",
            "%d course file(s) changed" % n["course_files_changed"],
        ]
        excl_line = ("Not evaluated at source level (routed to the rendered human review): %s."
                     % ", ".join("%s (%s)" % (e.get("check_id"), e.get("wcag_basis")) for e in excluded)
                     if excluded else "None.")
        act = n.get("activation") or {}
        sections = {
            "Run identity": ("operation %s (entry type %s — not a proof) · runbook %s · lane %s (LANE-LESS: no "
                             "owner, no writer) · authorization %s · output surface %s (findings/state in "
                             "_state/) · inspected surface %s (the public pages read) · tool family %s · "
                             "analyzers %s · profile %s @ %s (%s) · target %s · activated by %s"
                             % (self.op_id, ENTRY_TYPE, s.get("runbook"), s.get("lane"), s.get("authorization"),
                                s.get("target_surface"), INSPECTED_SURFACE, TOOL_FAMILY, ", ".join(self.analyzers),
                                (s.get("profile") or {}).get("ref"), (s.get("profile") or {}).get("version"),
                                (s.get("profile") or {}).get("lifecycle"),
                                (s.get("profile") or {}).get("selected_technical_target"),
                                act.get("decision_maker"))),
            "Changed files": "None. This is a read-only, LANE-LESS inspection: it has no owner lane, no writable "
                             "scope, and no write-authorization path, and preview/approve/apply fail closed.",
            "Unresolved issues": self._issues_text(d["findings_by_check"]),
            "Warnings": "\n".join(
                (["- %d posture downgrade(s): a required check was NOT grounded (see the detailed view)"
                  % n["posture_downgrades"]] if n.get("posture_downgrades") else [])
                + self._register_warning(run)
                + ["- %s" % excl_line]) or "None.",
            "Gates": self._gates_text(run),
            "Human-reserved decisions": self._human_reserved_text(d["open_questions"], act,
                                                                  n.get("required_assisted_checks")),
        }
        text = wb.assemble_run_report("Polish — accessibility readiness (%s)" % self.op_id, sections)
        text = text.rstrip("\n") + "\n\n## Summary\n\n" + "\n".join(lines) + "\n"
        wb.save_run_report(run, text)
        ws = wb.load_workspace(run)
        refs = list(ws.get("run_report_refs") or [])
        if wb.RUN_REPORT not in refs:
            refs.append(wb.RUN_REPORT)
        ws["run_report_refs"] = refs
        wb.save_workspace(run, ws)
        return text

    @staticmethod
    def _issues_text(findings_by_check):
        rows = []
        for cid in sorted(findings_by_check):
            for r in findings_by_check[cid]:
                rows.append("- [%s · %s · %s · %s] %s: %s (a pass would NOT prove: %s)"
                            % (r.get("check_id"), r.get("evidence_class"), r.get("effective_posture"),
                               r.get("disposition"), r.get("artifact_ref"), r.get("message"), r.get("non_claim")))
        return "\n".join(rows) or "None."

    @staticmethod
    def _human_reserved_text(questions, activation, required_assisted=None):
        rows = ["- accessibility conformance verdict: reserved to %s (a rendered human + assistive-technology "
                "review); this source-level inspection PREPARES evidence and reaches no verdict"
                % CONFORMANCE_AUTHORITY]
        if required_assisted:
            rows.append("- REQUIRED assisted reviews (%s): required under the selected target and satisfied ONLY "
                        "by a human — awaiting human satisfaction; automation prepares evidence and never "
                        "satisfies them" % ", ".join(required_assisted))
        rows.append("- institutional policy (whether the institution ADOPTS the target as binding) and legal "
                    "applicability (coverage / population tier / compliance date / exceptions): SEPARATE and "
                    "unresolved — not grounding, and not decided by this operation")
        if activation:
            rows.append("- technical-target selection (already made, passed_by_human): %s selected %s (which "
                        "GROUNDS the profile's required checks); forward target %s is advisory only"
                        % (activation.get("decision_maker"), activation.get("selected_technical_target"),
                           (activation.get("forward_target") or {}).get("target")))
        for q in questions:
            rows.append("- %s: %s" % (q.get("question_id"), q.get("question")))
        return "\n".join(rows)

    # ---- the course working tree: REPORTED, never touched ---------------------------------------
    def course_source_hashes(self):
        out = []
        for rel in self.corpus:
            full = os.path.join(self.artifact_root, *rel.split("/"))
            out.append({"artifact": rel, "sha256": pe.sha256_file(full), "size": os.path.getsize(full)})
        return out

    def _assert_course_untouched(self, before):
        after = {row["artifact"]: row["sha256"] for row in self.course_source_hashes()}
        missing = sorted(set(before) - set(after))
        if missing:
            raise AccessibilityReadinessError("course artifact(s) disappeared during a read-only inspection: %s"
                                              % missing)
        changed = sorted(r for r in before if before[r] != after.get(r))
        if changed:
            raise AccessibilityReadinessError("course artifact(s) CHANGED during a read-only inspection (this "
                                              "operation has no writer — investigate): %s" % changed)
        git = self.git_report()
        recorded = self._recorded_head()
        if git.get("available") and recorded and git.get("head") != recorded:
            raise AccessibilityReadinessError("the course HEAD moved during the inspection (recorded %s, now %s)"
                                              % (recorded, git.get("head")))
        return {"artifacts_verified": len(after), "byte_identical": True}

    def _recorded_head(self):
        try:
            ws = wb.load_workspace(self.run)
            return ((ws.get("course_ref") or {}).get("git") or {}).get("head")
        except wb.WorkbenchError:
            return None

    def git_report(self):
        # Git writes path names as the UTF-8 bytes it stores them as (status --porcelain prints them raw when
        # core.quotePath is off), and its messages may name a path too. Decoding with the platform's codec (cp1252
        # on a Windows desktop) raised UnicodeDecodeError on a byte it does not define, which nothing below
        # catches; both calls decode UTF-8 with replacement (CURR-HARNESS-V1-AUDIT-FIX-001).
        try:
            head = subprocess.run(["git", "-C", self.artifact_root, "rev-parse", "HEAD"],
                                  capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            if head.returncode != 0:
                return {"available": False, "note": "artifact root is not under git; byte-hash proof stands alone"}
            status = subprocess.run(["git", "-C", self.artifact_root, "status", "--porcelain"],
                                    capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            return {"available": True, "head": head.stdout.strip(),
                    "dirty": bool(status.stdout.strip())}
        except (OSError, subprocess.SubprocessError):
            return {"available": False, "note": "git unavailable; byte-hash proof stands alone"}


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Read-only Accessibility Readiness inspection (evidence, not "
                                             "certification). Driven by validate_v3_accessibility_readiness.py.")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    run = a.run if os.path.isabs(a.run) else os.path.join(ROOT, a.run)
    os.makedirs(run, exist_ok=True)
    spec = a.spec if os.path.isabs(a.spec) else os.path.join(ROOT, a.spec)
    op = AccessibilityReadinessOperation.open(run, ROOT, spec)
    op.inspect(run)
    if a.report:
        print(op.report(run))
    else:
        print("accessibility-readiness inspection complete: %d finding(s), 0 course files changed"
              % len(wb.load_ledger(run).get("findings", [])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
