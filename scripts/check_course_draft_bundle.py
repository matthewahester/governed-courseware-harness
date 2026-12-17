#!/usr/bin/env python3
"""check:course_draft_bundle — structural verification of ONE Course Draft artifact bundle.

The bundle (contract:course_draft_bundle) is the REAL production input of a Course Draft run: a manifest
binding complete model-authored QMD pages and local assets to one resolved plan. This check verifies what
can be verified from the manifest and the supplied files alone — shape, the closed destination
vocabulary, path safety, hashes, sizes, alt text, the v0.2 QMD grammar, asset inertness, and two-way
page/asset reconciliation. Plan-digest binding, role-evidence anchoring, and production-scope measurement
belong to the Course Draft kernel (scripts/_course_draft.py), which runs this check's own functions plus
the plan-bound half before the target boundary.

Everything here refuses BEFORE any target or lifecycle-state mutation: this check writes nothing.
Evidence, not certification. Exit 0 = clean.
"""
import argparse
import glob
import io
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import authoring_draft_grant as _adg  # noqa: E402  (file_digest, _link_like, _ancestors — shared, not rebuilt)
from _authoring_runtime import PRIVATE_VALUE_RX, private_value_match  # noqa: E402  (the SINGLE private/graded lexicon)
from _key_free_draft_safety import normalize_visible_text, unsafe_visible_markup_match  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_bundle"
SCHEMA = "course_draft_bundle"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_fixtures")

MANIFEST_FIELDS = ("schema_type", "bundle_id", "plan_ref", "plan_digest", "bundle_root", "pages", "assets")
PAGE_FIELDS = ("unit_id", "dest", "source", "sha256", "title", "role_evidence")
# Every asset states its INSTRUCTIONAL PURPOSE; an asset may additionally declare `decorative: true`,
# which keeps it stageable but excludes it from the meaning-bearing-visual counts the kernel measures.
ASSET_FIELDS = ("unit_id", "dest", "source", "sha256", "alt_text", "caption", "purpose")

# Structural-evidence floors: an anchor is a MEANINGFUL BOUNDED SPAN, not a token. Whitespace-collapsed
# length and word-token floors; anchors are pairwise distinct across every role of a page.
ANCHOR_MIN_CHARS = 18
ANCHOR_MIN_TOKENS = 3
MIN_PURPOSE_CHARS = 12

SLUG_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
# Unit ids that would collide with a compiler-owned route. `index` would make the closed page
# destination notes/index.qmd — the notes index the kernel itself composes and the navigation points at.
RESERVED_UNIT_IDS = frozenset({"index", "syllabus", "schedule", "resources", "assets", "styles", "site"})
SHA_RX = re.compile(r"^[0-9a-f]{64}$")
ASSET_NAME_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{0,95}\.(svg|png)$")
MAX_PAGE_BYTES = 512 * 1024
MAX_ASSET_BYTES = 4 * 1024 * 1024
MAX_DISPLAY_TEXT = 240

# --- the v0.2 QMD grammar: what a complete model-authored lesson page may and may not carry -------------
SHORTCODE_RX = re.compile(r"\{\{<")
HTML_COMMENT_RX = re.compile(r"<!--")
# an EXECUTABLE (brace-form) code cell or an execution-enabling cell option; plain fenced code blocks,
# including language-tagged ones, are shown-not-run and admitted.
EXEC_CELL_RX = re.compile(r"(?m)^\s*```+\s*\{[A-Za-z]")
EXEC_OPTION_RX = re.compile(r"(?mi)^\s*#\|\s*(eval|execute|include|freeze|cache)\s*:\s*true\b")
IMAGE_RX = re.compile(r"!\[([^\]\r\n]*)\]\(([^)\r\n]+)\)(\{[^}\r\n]*\})?")
LINK_RX = re.compile(r"(?<!\!)\[([^\]\r\n]*)\]\(([^)\r\n]+)\)")
# Reference-style links/images and autolinks are RESOLVED BY PANDOC AT RENDER TIME, so an inline-only
# scan would let `![alt][ref]` + `[ref]: https://…` put a remote image on a student page unmeasured.
# The admitted grammar is inline forms only; the reference and autolink shapes are refused outright.
REFERENCE_USE_RX = re.compile(r"!?\[[^\]\r\n]*\]\s*\[[^\]\r\n]*\]")
REFERENCE_DEF_RX = re.compile(r"(?m)^\s{0,3}\[[^\]\r\n]+\]:\s*\S+")
AUTOLINK_RX = re.compile(r"<((?:https?|ftp|file|javascript|vbscript|data|mailto):[^>\s]*)>", re.I)
FENCE_RX = re.compile(r"(?ms)^(?P<fence>```+|~~~+)[^\n]*\n.*?^(?P=fence)[ \t]*$\n?")
FIG_ALT_RX = re.compile(r'fig-alt="([^"\r\n]{1,240})"')
REMOTE_RX = re.compile(r"^(https?:|data:|ftp:)", re.I)
UNSAFE_LINK_RX = re.compile(r"^(javascript:|file:|vbscript:)", re.I)
# Internal link targets a lesson page may carry, relative to notes/<unit>.qmd. Both resources routes
# are admitted: the root-level `../resources.qmd` that 0.2.0 and 0.3.0 stage, and the
# `../resources/index.qmd` a profile that gives every public family its own directory stages. Which one
# actually exists is decided by the resolved profile, so the grammar admits both rather than guessing.
INTERNAL_LINK_RX = re.compile(r"^(\.\./(index|syllabus|schedule|resources)\.qmd|\.\./resources/index\.qmd|"
                              r"\.\./notes/[a-z0-9][a-z0-9-]*\.qmd|"
                              r"[a-z0-9][a-z0-9-]*\.qmd|#[A-Za-z0-9._-]+)(#[A-Za-z0-9._-]+)?$")
# LAB-BEARING bundles only (the public instructional-lab family, check:course_draft_instructional_lab).
# A notes page there may also link a lab page (its companion lab), and a LAB page (labs/<unit>.qmd) links the
# course pages, notes, sibling labs, and the manifest-bound student downloads under ../downloads/<unit>/.
# Every bundle that carries no lab entry keeps INTERNAL_LINK_RX exactly; whether a linked page or download
# actually exists is settled against the manifest and the staged tree, never by this grammar.
NOTES_WITH_LABS_LINK_RX = re.compile(r"^(\.\./(index|syllabus|schedule|resources)\.qmd|\.\./resources/index\.qmd|"
                                     r"\.\./notes/[a-z0-9][a-z0-9-]*\.qmd|\.\./labs/[a-z0-9][a-z0-9-]*\.qmd|"
                                     r"[a-z0-9][a-z0-9-]*\.qmd|#[A-Za-z0-9._-]+)(#[A-Za-z0-9._-]+)?$")
LAB_PAGE_LINK_RX = re.compile(r"^(\.\./(index|syllabus|schedule|resources)\.qmd|\.\./resources/index\.qmd|"
                              r"\.\./notes/[a-z0-9][a-z0-9-]*\.qmd|\.\./labs/[a-z0-9][a-z0-9-]*\.qmd|"
                              r"\.\./downloads/[a-z0-9][a-z0-9-]{0,63}/[a-z0-9][a-z0-9_-]{0,63}"
                              r"\.(?:R|csv|qmd|tex|bib)|"
                              r"[a-z0-9][a-z0-9-]*\.qmd|#[A-Za-z0-9._-]+)(#[A-Za-z0-9._-]+)?$")
# The one admitted external token is the standard SVG namespace declaration, stripped before the scan;
# xlink is banned outright because it is the external-reference mechanism.
SVG_XMLNS = 'xmlns="http://www.w3.org/2000/svg"'
UNSAFE_SVG_RX = re.compile(r"(?is)<\s*(script|foreignObject|iframe|object|embed|image|use|a|set|animate)\b"
                           r"|on[a-z]+\s*=|javascript:|vbscript:|data:|url\s*\(|https?:|xlink|href|"
                           r"<!DOCTYPE|<\?xml|&#")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

REQUIRED_ROLES = ("orientation", "motivation", "outcomes", "conceptual_exposition", "worked_examples",
                  "misconception_treatment", "low_stakes_practice", "source_guidance", "course_navigation")
OPTIONAL_ROLES = ("vocabulary", "transfer_example")


def unsafe_destination(dest, label, errors):
    """Every way a manifest DESTINATION could leave the approved target tree. True = refused.

    The destination is joined onto the approved target root and written, so it is measured with the
    same suspicion as a source: a lexical prefix check alone would admit
    `assets/figures/unit-01/../../../evil.png`, which pathlib does not collapse and the filesystem
    does. Refusing traversal, absolute, drive, and UNC forms here is what keeps every staged byte
    inside the one root the human approved.
    """
    raw = str(dest or "").replace("\\", "/")
    if not raw:
        errors.append("%s declares no destination" % label)
        return True
    parts = raw.split("/")
    if os.path.isabs(raw) or raw.startswith("//") or (len(raw) > 1 and raw[1] == ":"):
        errors.append("%s destination %r is absolute, drive-qualified, or a UNC path" % (label, raw))
        return True
    if any(p in ("", ".", "..") for p in parts):
        errors.append("%s destination %r contains a traversal or empty segment — a destination is "
                      "joined onto the approved target root and written, so it may never point "
                      "outside it" % (label, raw))
        return True
    return False


def _display_text(value, label, errors):
    text = str(value or "").strip()
    if not text:
        errors.append("%s is empty" % label)
    elif len(text) > MAX_DISPLAY_TEXT:
        errors.append("%s exceeds %d characters" % (label, MAX_DISPLAY_TEXT))
    elif "\n" in text or "\r" in text:
        errors.append("%s carries a line break" % label)
    return text


def page_titles(text):
    """The H1 of one authored page, outside any code fence."""
    return tuple(re.findall(r"(?m)^# (\S.*?)\s*$", strip_fences(str(text or "")))[:1])


def bundle_titles(manifest):
    """Every page and lab title the manifest declares: a page may name another unit."""
    lists = [manifest.get(key) for key in ("pages", "labs")]
    return tuple(str(row.get("title") or "") for rows in lists if isinstance(rows, list)
                 for row in rows if isinstance(row, dict))


def scan_page_text(text, label="page", internal_link_rx=None, topic_titles=()):
    """Every way one QMD page falls outside the v0.2 grammar. Empty list = admitted.

    Structure the grammar ADMITS: markdown H1 title, H2/H3+ structure, TeX math, pipe tables, Quarto
    callout divs (:::), plain fenced code blocks (shown, never executed), HTTPS source links, internal
    relative links, and figure references with fig-alt. Everything refused here is refused BEFORE the
    target boundary. `internal_link_rx` defaults to INTERNAL_LINK_RX; only a lab-bearing bundle passes one
    of the two lab forms above.
    """
    link_rx = internal_link_rx or INTERNAL_LINK_RX
    errors = []
    body = str(text or "")
    if body.lstrip("﻿").startswith("---\n"):
        errors.append("%s: carries YAML front matter; a Course Draft page is a complete markdown "
                      "document whose title is its H1" % label)
    if SHORTCODE_RX.search(body):
        errors.append("%s: carries a Quarto shortcode/include directive" % label)
    if HTML_COMMENT_RX.search(body):
        errors.append("%s: carries an HTML comment" % label)
    if EXEC_CELL_RX.search(body):
        errors.append("%s: carries an executable (brace-form) code cell; code execution stays disabled, "
                      "and shown code uses plain fenced blocks" % label)
    if EXEC_OPTION_RX.search(body):
        errors.append("%s: carries an execution-enabling cell option" % label)
    if REFERENCE_USE_RX.search(body) or REFERENCE_DEF_RX.search(body):
        errors.append("%s: carries a reference-style link or image. Pandoc resolves those at render "
                      "time, so a reference target would reach the student page unmeasured; the "
                      "admitted grammar is inline links and figures only" % label)
    autolink = AUTOLINK_RX.search(body)
    if autolink:
        errors.append("%s: carries an autolink %r; the admitted link form is an inline "
                      "[label](target)" % (label, autolink.group(0)))
    # Fenced code blocks are SHOWN, never executed, and the grammar admits them — so their contents
    # (tibble column types like <chr>, XML/HTML samples, generics) are exempt from the raw-markup
    # scan that governs rendered prose. The executable-cell and execution-option scans above already
    # ran over the whole body, so an executable fence never reaches this exemption. strip_fences
    # carries the full CommonMark fence semantics (indented openers, longer closers, unterminated
    # fences blanked to the end), so the exemption and the prose/anchor model agree exactly.
    prose_only = strip_fences(IMAGE_RX.sub("", body))
    markup = unsafe_visible_markup_match(prose_only)
    if markup:
        errors.append("%s: carries raw HTML or presentation/link TeX markup %r" % (label, markup.group(0)))
    errors.extend(link_shape_problems(body, label=label)[0])
    titles = page_titles(body) + tuple(topic_titles)
    private = private_value_match(body, titles) or private_value_match(normalize_visible_text(body), titles)
    if private:
        errors.append("%s: carries forbidden private/graded content %r" % (label, private.group(0)))
    if not re.search(r"(?m)^# \S", body):
        errors.append("%s: has no markdown H1 title" % label)
    for m in IMAGE_RX.finditer(body):
        target, attrs = m.group(2).strip(), m.group(3) or ""
        if REMOTE_RX.match(target):
            errors.append("%s: embeds a remote asset %r — remote embedded assets are refused; an "
                          "https SOURCE LINK is the admitted form" % (label, target))
            continue
        if not target.startswith("../assets/figures/"):
            errors.append("%s: image target %r is not a staged ../assets/figures/ reference" % (label, target))
            continue
        if not FIG_ALT_RX.search(attrs):
            errors.append("%s: figure %r carries no fig-alt text" % (label, target))
    for m in LINK_RX.finditer(body):
        target = m.group(2).strip().split(" ")[0]
        if UNSAFE_LINK_RX.match(target):
            errors.append("%s: link target %r is unsafe" % (label, target))
        elif REMOTE_RX.match(target):
            if not target.lower().startswith("https:"):
                errors.append("%s: remote link %r is not https" % (label, target))
        elif target.startswith("../assets/"):
            continue  # already validated as an image form or a figure-adjacent reference
        elif not link_rx.match(target):
            errors.append("%s: internal link target %r is outside the admitted relative-link forms"
                          % (label, target))
    return errors


def page_image_targets(text):
    """The normalized staged-asset destinations one page references (../assets/… -> assets/…)."""
    out = []
    for m in IMAGE_RX.finditer(str(text or "")):
        target = m.group(2).strip()
        if target.startswith("../assets/"):
            out.append(target[3:])
    return out


# ------------------------------------------------------------------------------------------------------
# STRUCTURAL EVIDENCE PRIMITIVES — the parsed-section model role/example anchors are verified against.
# These measure structural completeness and extent ONLY: an anchor in a distinct section is evidence
# that the page carries a bounded span for the role, never that the teaching under it is any good.
# ------------------------------------------------------------------------------------------------------
_HEADING_LINE_RX = re.compile(r"(?m)^(#{1,6})\s+(.*)$")
_FENCE_OPEN_RX = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_WORD_RX = re.compile(r"[A-Za-z0-9]")


def strip_fences(text):
    """The page's PROSE: fenced code blocks blanked (length-preserving), so anchors and headings that
    exist only inside shown code evidence nothing and offsets stay stable.

    CommonMark fence semantics, scanned line by line rather than by a single regex: a fence opens on a
    line starting (after at most 3 spaces) with three or more backticks or tildes, and closes only on
    a line whose fence character matches with AT LEAST the opening run's length (a longer closer is
    valid; a shorter one is content). An UNTERMINATED fence runs to the end of the page — everything
    inside it is shown code, never prose, so it is blanked to the end rather than silently admitted."""
    body = str(text or "")
    lines = body.split("\n")
    out = []
    open_char, open_len = None, 0
    for line in lines:
        if open_char is None:
            match = _FENCE_OPEN_RX.match(line)
            if match:
                run = match.group(1)
                open_char, open_len = run[0], len(run)
                out.append(" " * len(line))
                continue
            out.append(line)
        else:
            stripped = line.lstrip(" ")
            indent = len(line) - len(stripped)
            run_len = 0
            while run_len < len(stripped) and stripped[run_len] == open_char:
                run_len += 1
            closes = (indent <= 3 and run_len >= open_len
                      and not stripped[run_len:].strip())
            out.append(" " * len(line))
            if closes:
                open_char, open_len = None, 0
    return "\n".join(out)


def page_sections(text):
    """The heading-bounded sections of one page's prose: [(level, title, start, end)], computed over
    the fence-stripped text. Content before the first heading is section (0, '', 0, first_start)."""
    prose = strip_fences(text)
    headings = [(len(m.group(1)), m.group(2).strip(), m.start())
                for m in _HEADING_LINE_RX.finditer(prose)]
    sections = []
    if headings and headings[0][2] > 0:
        sections.append((0, "", 0, headings[0][2]))
    elif not headings:
        return [(0, "", 0, len(prose))]
    for index, (level, title, start) in enumerate(headings):
        end = headings[index + 1][2] if index + 1 < len(headings) else len(prose)
        sections.append((level, title, start, end))
    return sections


def anchor_section_index(sections, prose, anchor):
    """The index of the section containing the anchor's first PROSE occurrence, or None."""
    position = prose.find(str(anchor or ""))
    if position < 0:
        return None
    for index, (_level, _title, start, end) in enumerate(sections):
        if start <= position < end:
            return index
    return len(sections) - 1 if sections else None


def section_body_words(prose, section):
    """Significant words in one section EXCLUDING its own heading line — a heading with an empty body
    is a label, not evidence."""
    level, _title, start, end = section
    body = prose[start:end]
    if level and "\n" in body:
        body = body.split("\n", 1)[1]
    elif level:
        body = ""
    return sum(1 for token in body.split() if _WORD_RX.search(token))


MIN_SECTION_BODY_WORDS = 5


def section_is_substantive(sections, index, prose):
    """A section evidences something when its DIRECT body carries substantive words, or when it is a
    structural CONTAINER whose immediately following section is a deeper subsection (an H2 that opens
    straight into its H3 children is real structure; an empty heading followed by a sibling or
    nothing is a label)."""
    if section_body_words(prose, sections[index]) >= MIN_SECTION_BODY_WORDS:
        return True
    level = sections[index][0]
    return index + 1 < len(sections) and sections[index + 1][0] > level


_ESCAPED_BRACKET_RX = re.compile(r"\\[\[\]]")
_LINK_SEAM_RX = re.compile(r"\]\(")
_URL_TOKEN_RX = re.compile(r"(?i)(?<![\w.-])[a-z][a-z0-9+.-]*://")


def link_shape_problems(text, label="page"):
    """CONSERVATIVE PARITY between what this grammar can parse and what a renderer would.

    The admitted link/image forms are single-line inline `[label](target)` and
    `![alt](target){fig-alt=…}` with no bracket inside the label. A renderer accepts more than that —
    balanced or backslash-escaped brackets in a label, and a destination continued on the next line —
    and anything this scanner cannot parse it also cannot measure: it would reach the student page
    unchecked and outside the approved source posture. So every link-shaped seam and every URL token
    in the page's PROSE must be accounted for by a match of the admitted forms; whatever is not is
    refused rather than guessed at. (Fenced code is shown, not rendered as prose, and is excluded.)

    Returns (errors, accounted_targets): the destinations the admitted forms actually matched.
    """
    errors = []
    body = strip_fences(str(text or ""))
    escaped = _ESCAPED_BRACKET_RX.search(body)
    if escaped:
        errors.append("%s: carries an escaped bracket %r; the admitted link grammar has no escaped "
                      "brackets, and a label a renderer parses differently cannot be measured"
                      % (label, escaped.group(0)))
    accounted_seams, accounted_spans, targets = set(), [], []
    for pattern in (IMAGE_RX, LINK_RX):
        for match in pattern.finditer(body):
            accounted_seams.add(match.start(2) - 2)
            accounted_spans.append((match.start(2), match.end(2)))
            targets.append(match.group(2).strip().split(" ")[0])
    for seam in _LINK_SEAM_RX.finditer(body):
        if seam.start() not in accounted_seams:
            errors.append("%s: carries a link-shaped '](' at offset %d that the admitted inline "
                          "grammar cannot parse (a bracket inside the label, or a destination "
                          "continued on the next line) — refused rather than left unmeasured"
                          % (label, seam.start()))
    for token in _URL_TOKEN_RX.finditer(body):
        if not any(start <= token.start() < end for start, end in accounted_spans):
            errors.append("%s: carries the URL token %r outside any admitted inline link destination "
                          "— every external address on a lesson page is an inline link whose "
                          "destination the approved source posture covers"
                          % (label, token.group(0)))
    return errors, targets


def _anchor_shape_problems(anchor, role, label):
    """A trivially short anchor is refused: the same throwaway string must not be able to discharge
    every role. Returns error strings."""
    text = " ".join(str(anchor or "").split())
    problems = []
    if len(text) < ANCHOR_MIN_CHARS or len(text.split()) < ANCHOR_MIN_TOKENS:
        problems.append("%s role_evidence anchor %r for %s is below the meaningful-span floor "
                        "(%d+ characters, %d+ words) — trivial evidence discharges nothing"
                        % (label, text[:40], role, ANCHOR_MIN_CHARS, ANCHOR_MIN_TOKENS))
    return problems


def _resolve_source(input_root, value, label, errors):
    raw = str(value or "").replace("\\", "/")
    if not raw:
        errors.append("%s names no source" % label)
        return None
    if os.path.isabs(raw) or (len(raw) > 1 and raw[1] == ":"):
        errors.append("%s source is an absolute path: %s" % (label, raw))
        return None
    if ".." in [p for p in raw.split("/") if p]:
        errors.append("%s source contains a traversal segment: %s" % (label, raw))
        return None
    path = os.path.abspath(os.path.join(input_root, *raw.split("/")))
    try:
        inside = os.path.commonpath([os.path.realpath(path), os.path.realpath(input_root)]) \
            == os.path.realpath(input_root)
    except ValueError:
        inside = False
    if not inside:
        errors.append("%s source escapes the input root: %s" % (label, raw))
        return None
    for anc in _adg._ancestors(path):
        if os.path.exists(anc) and _adg._link_like(anc):
            errors.append("%s source reaches through a symlink/junction at %s" % (label, anc))
            return None
    if not os.path.isfile(path):
        errors.append("%s source file does not exist: %s" % (label, raw))
        return None
    return path


def validate_bundle(manifest, input_root=None):
    """Every structural way this bundle fails. Empty list = verified (structure and files).

    With input_root, sources are resolved, hashed, grammar-scanned, and reconciled two-way, and the
    bundle_root is swept for supplied files no manifest entry accounts for.
    """
    errors = []
    if not isinstance(manifest, dict):
        return ["the bundle manifest is not a mapping"]
    if manifest.get("schema_type") != SCHEMA:
        errors.append("schema_type %r is not %r" % (manifest.get("schema_type"), SCHEMA))
    for field in MANIFEST_FIELDS:
        if not manifest.get(field) and manifest.get(field) != []:
            errors.append("the manifest declares no %s" % field)
    digest = str(manifest.get("plan_digest") or "")
    if digest and not SHA_RX.match(digest):
        errors.append("plan_digest is not a 64-hex canonical digest")
    pages = manifest.get("pages")
    assets = manifest.get("assets")
    # A LAB-BEARING bundle (the instructional-lab family) is recognized by its own keys, and only
    # it may carry an empty notes list: a lab-led course has no notes wrappers to fabricate. Every other
    # bundle is measured exactly as before.
    lab_bearing = "labs" in manifest or "downloads" in manifest
    lab_entries = manifest.get("labs") if isinstance(manifest.get("labs"), list) else []
    lab_units = {str(e.get("unit_id")) for e in lab_entries if isinstance(e, dict) and e.get("unit_id")}
    if not isinstance(pages, list) or not pages:
        if not (lab_bearing and isinstance(pages, list) and lab_entries):
            errors.append("pages must be a non-empty list")
        pages = []
    if assets is None:
        assets = []
    if not isinstance(assets, list):
        errors.append("assets must be a list")
        assets = []

    dests, page_rows = set(), []
    for index, page in enumerate(pages, start=1):
        label = "pages[%d]" % index
        if not isinstance(page, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for field in PAGE_FIELDS:
            if not page.get(field):
                errors.append("%s declares no %s" % (label, field))
        unit = str(page.get("unit_id") or "")
        if unit and not SLUG_RX.match(unit):
            errors.append("%s unit_id %r is not in slug form" % (label, unit))
        elif unit in RESERVED_UNIT_IDS:
            errors.append("%s unit_id %r collides with a compiler-owned route; a unit may not claim "
                          "one of %s" % (label, unit, sorted(RESERVED_UNIT_IDS)))
        dest = str(page.get("dest") or "").replace("\\", "/")
        unsafe_destination(dest, label, errors)
        if unit and dest and dest != "notes/%s.qmd" % unit:
            errors.append("%s dest %r is outside the closed vocabulary (notes/%s.qmd)" % (label, dest, unit))
        if dest in dests:
            errors.append("%s duplicates destination %s" % (label, dest))
        dests.add(dest)
        sha = str(page.get("sha256") or "")
        if sha and not SHA_RX.match(sha):
            errors.append("%s sha256 is not 64-hex" % label)
        _display_text(page.get("title"), "%s title" % label, errors)
        roles = page.get("role_evidence")
        if not isinstance(roles, dict):
            errors.append("%s role_evidence is not a mapping" % label)
            roles = {}
        seen_anchors = {}
        for role in REQUIRED_ROLES + OPTIONAL_ROLES:
            anchors = roles.get(role)
            if anchors in (None, "", []):
                if role in REQUIRED_ROLES:
                    errors.append("%s role_evidence declares no anchor for required role %s"
                                  % (label, role))
                continue
            anchor_list = anchors if isinstance(anchors, list) else [anchors]
            if role == "worked_examples" and not isinstance(anchors, list):
                errors.append("%s role_evidence.worked_examples is not a list — each worked example "
                              "declares its own distinct anchor" % label)
            for anchor in anchor_list:
                errors.extend(_anchor_shape_problems(anchor, role, label))
                normalized = " ".join(str(anchor or "").split()).casefold()
                for other_norm, other_role in sorted(seen_anchors.items()):
                    # equality AND containment: two overlapping substrings of one visible sentence
                    # are one span, and one span discharges one role
                    if normalized and (normalized == other_norm or normalized in other_norm
                                       or other_norm in normalized):
                        errors.append("%s role_evidence anchor %r for %s overlaps the anchor already "
                                      "declared for %s — one span discharges one role, and a "
                                      "duplicated or nested example anchor cannot inflate a count"
                                      % (label, str(anchor)[:40], role, other_role))
                        break
                else:
                    seen_anchors[normalized] = role
        for role in sorted(set(roles) - set(REQUIRED_ROLES) - set(OPTIONAL_ROLES)):
            errors.append("%s role_evidence names %r, which is not a recognized role" % (label, role))
        page_rows.append((label, unit, dest, sha, roles, page))

    asset_rows = []
    for index, asset in enumerate(assets, start=1):
        label = "assets[%d]" % index
        if not isinstance(asset, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for field in ASSET_FIELDS:
            if not asset.get(field):
                errors.append("%s declares no %s" % (label, field))
        unit = str(asset.get("unit_id") or "")
        dest = str(asset.get("dest") or "").replace("\\", "/")
        name = dest.rsplit("/", 1)[-1] if dest else ""
        if unsafe_destination(dest, label, errors):
            dest = ""
        if unit and dest:
            if not dest.startswith("assets/figures/%s/" % unit):
                errors.append("%s dest %r is outside assets/figures/%s/" % (label, dest, unit))
            elif not ASSET_NAME_RX.match(name):
                errors.append("%s asset name %r is outside the bounded name/suffix vocabulary" % (label, name))
        if dest in dests:
            errors.append("%s duplicates destination %s" % (label, dest))
        dests.add(dest)
        sha = str(asset.get("sha256") or "")
        if sha and not SHA_RX.match(sha):
            errors.append("%s sha256 is not 64-hex" % label)
        _display_text(asset.get("alt_text"), "%s alt_text" % label, errors)
        _display_text(asset.get("caption"), "%s caption" % label, errors)
        purpose = _display_text(asset.get("purpose"), "%s purpose" % label, errors)
        if purpose and len(purpose) < MIN_PURPOSE_CHARS:
            errors.append("%s purpose %r does not state an instructional purpose (%d+ characters) — "
                          "a visual that cannot say what it teaches is declared decorative instead"
                          % (label, purpose, MIN_PURPOSE_CHARS))
        if asset.get("decorative") not in (None, True, False):
            errors.append("%s decorative is %r, not a boolean" % (label, asset.get("decorative")))
        if unit and (page_rows or lab_units) \
                and unit not in {u for _l, u, _d, _s, _r, _p in page_rows} | lab_units:
            errors.append("%s belongs to unit %r, which no page declares" % (label, unit))
        asset_rows.append((label, unit, dest, sha, asset))

    lab_result = None
    if lab_bearing:
        import check_course_draft_lab as lab_check  # lazy: only a lab-bearing bundle reaches the lab grammar
        lab_result = lab_check.validate_lab_entries(manifest, input_root, asset_rows, dests)
        errors.extend(lab_result["errors"])

    if input_root is None:
        return errors

    input_root = os.path.abspath(str(input_root))
    declared_sources = set()
    referenced_assets = set()
    for label, unit, dest, sha, roles, page in page_rows:
        path = _resolve_source(input_root, page.get("source"), label, errors)
        if path is None:
            continue
        declared_sources.add(os.path.normcase(path))
        size = os.path.getsize(path)
        if not size or size > MAX_PAGE_BYTES:
            errors.append("%s is empty or exceeds the bounded page size" % label)
            continue
        actual = _adg.file_digest(path)
        if sha and actual != sha:
            errors.append("%s sha256 %s… does not match the file's bytes %s… — refused, never re-hashed "
                          "into agreement" % (label, sha[:12], actual[:12]))
            continue
        with io.open(path, encoding="utf-8", errors="strict") as fh:
            try:
                text = fh.read()
            except UnicodeDecodeError:
                errors.append("%s is not UTF-8 text" % label)
                continue
        errors.extend(scan_page_text(text, label="%s (%s)" % (label, dest),
                                     internal_link_rx=NOTES_WITH_LABS_LINK_RX if lab_bearing else None,
                                     topic_titles=bundle_titles(manifest)))
        prose = strip_fences(text)
        sections = page_sections(text)
        for role, anchors in sorted((roles or {}).items()):
            for anchor in (anchors if isinstance(anchors, list) else [anchors]):
                if not str(anchor or ""):
                    continue
                if prose.find(str(anchor)) < 0:
                    errors.append("%s role_evidence anchor %r for %s does not appear in the page's "
                                  "PROSE — a declaration the page does not carry (or carries only "
                                  "inside a code fence) evidences nothing"
                                  % (label, str(anchor)[:60], role))
                    continue
                section_index = anchor_section_index(sections, prose, str(anchor))
                if section_index is not None \
                        and not section_is_substantive(sections, section_index, prose):
                    errors.append("%s role_evidence anchor %r for %s sits in a section with neither "
                                  "a substantive body (%d+ words) nor nested subsections — a heading "
                                  "label with no content under it evidences nothing"
                                  % (label, str(anchor)[:60], role, MIN_SECTION_BODY_WORDS))
        for target in page_image_targets(text):
            referenced_assets.add(target)
            row = next((r for r in asset_rows if r[2] == target), None)
            if row is None:
                errors.append("%s references image %s, which the manifest does not declare" % (label, target))
            elif row[1] != unit:
                errors.append("%s references %s, which the manifest binds to unit %r" % (label, target, row[1]))

    if lab_result is not None:
        # lab pages and downloads are declared sources for the sweep below, and a lab page's figures count
        # as references exactly as a notes page's do
        declared_sources.update(lab_result["sources"])
        referenced_assets.update(lab_result["referenced_assets"])

    for label, unit, dest, sha, asset in asset_rows:
        path = _resolve_source(input_root, asset.get("source"), label, errors)
        if path is None:
            continue
        declared_sources.add(os.path.normcase(path))
        size = os.path.getsize(path)
        if not size or size > MAX_ASSET_BYTES:
            errors.append("%s is empty or exceeds the bounded asset size" % label)
            continue
        actual = _adg.file_digest(path)
        if sha and actual != sha:
            errors.append("%s sha256 %s… does not match the file's bytes %s…" % (label, sha[:12], actual[:12]))
            continue
        if dest.endswith(".svg"):
            with io.open(path, encoding="utf-8", errors="replace") as fh:
                svg = fh.read()
            if "<svg" not in svg:
                errors.append("%s is not an SVG document" % label)
            unsafe = UNSAFE_SVG_RX.search(svg.replace(SVG_XMLNS, ""))
            if unsafe:
                errors.append("%s carries active or external SVG content %r — a matching hash cannot "
                              "launder active content" % (label, unsafe.group(0).strip()))
            # An SVG's <text>/<title>/<desc> is READ BY STUDENTS, so it answers to the same
            # private/graded lexicon the page prose does.
            visible = " ".join(re.findall(r"(?is)<(?:text|title|desc)[^>]*>(.*?)</(?:text|title|desc)>",
                                          svg))
            leak = PRIVATE_VALUE_RX.search(visible) or PRIVATE_VALUE_RX.search(
                normalize_visible_text(visible))
            if leak:
                errors.append("%s carries forbidden private/graded content in its visible text %r"
                              % (label, leak.group(0)))
        elif dest.endswith(".png"):
            with open(path, "rb") as fh:
                if fh.read(8) != PNG_MAGIC:
                    errors.append("%s does not carry PNG magic bytes" % label)
        if dest not in referenced_assets:
            errors.append("%s (%s) is declared and staged for unit %s but referenced by no page — an "
                          "asset no page accounts for is refused" % (label, dest, unit))

    bundle_root = str(manifest.get("bundle_root") or "").replace("\\", "/")
    if bundle_root:
        swept = _resolve_source(input_root, bundle_root + "/.", "bundle_root", [])
        base = os.path.abspath(os.path.join(input_root, *bundle_root.split("/")))
        if not os.path.isdir(base):
            errors.append("bundle_root %s is not a directory under the input root" % bundle_root)
        else:
            del swept
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = sorted(dirnames)
                for name in sorted(filenames):
                    full = os.path.normcase(os.path.abspath(os.path.join(dirpath, name)))
                    if full not in declared_sources:
                        rel = os.path.relpath(full, input_root).replace("\\", "/")
                        errors.append("supplied file %s sits under bundle_root and no manifest entry "
                                      "accounts for it" % rel)
    return errors


def load_manifest(path):
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if isinstance(record, dict) and isinstance(record.get("course_draft_bundle"), dict):
        record = record["course_draft_bundle"]  # convenience unwrap of an enclosing request document
    return record


def self_test():
    errs = []
    clean = os.path.join(FIXTURES, "bundle", "bundle.clean.yml")
    if not os.path.isfile(clean):
        return ["self-test found no clean bundle fixture at %s" % clean]
    findings = validate_bundle(load_manifest(clean), input_root=FIXTURES)
    if findings:
        errs.append("the clean bundle fixture was rejected: %s" % findings[:3])
    bad = sorted(glob.glob(os.path.join(FIXTURES, "bundle", "bundle.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad bundle fixtures")
    for path in bad:
        if not validate_bundle(load_manifest(path), input_root=FIXTURES):
            errs.append("bad bundle fixture %s was NOT rejected" % os.path.basename(path))
    page = os.path.join(FIXTURES, "bundle", "pages", "unit-92-front-matter.bad.qmd")
    if os.path.isfile(page):
        with io.open(page, encoding="utf-8") as fh:
            if not scan_page_text(fh.read()):
                errs.append("the front-matter bad page was NOT rejected by the grammar scan")
    else:
        errs.append("self-test found no front-matter bad page fixture")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path", help="a course_draft_bundle manifest YAML")
    ap.add_argument("--input-root", help="the root bundle sources resolve under")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.path:
        errs += validate_bundle(load_manifest(a.path), input_root=a.input_root)
    else:
        errs.append("nothing to check: pass --path or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
