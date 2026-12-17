#!/usr/bin/env python3
"""curriculum-agent-v3 — the GENERIC page-anatomy OBSERVER (layer 1 + 2 of the Format and Course
Consistency Polish tool family).

    artifact extraction  ->  STRUCTURAL OBSERVATION  ->  profile evaluation  ->  findings
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^      (polish_profile_eval)   (polish_format_consistency)

This module records WHAT EXISTS on a public lesson page. It decides NOTHING about whether what exists is
correct, complete, well-designed, accessible, legal, or releasable — those are other layers, other controls,
and (for several of them) human-reserved decisions that no observer may make.

Deliberate properties:

* **No course knows itself here.** This module contains no course id, course name, file name, week number,
  section label, alias, or role vocabulary. Every one of those lives in a declarative course-family profile.
  `family_specific_tokens()` is the executable evidence of that (used by the focused validator).
* **Semantic, not raw-token.** The observation expresses page structure (title sources, headings with a
  deterministic normalized form, features, page shape). It understands Quarto/Markdown syntax to get there,
  but the record it emits is not a parser dump.
* **Deterministic.** Normalization and matching are pure string operations with a closed rule set. There is
  no model inference, no fuzzy distance, and no probabilistic role guessing anywhere in this file.
* **Read-only.** Nothing in this module writes a file.

The observation object shape is specified by `contract:polish_structural_observation`.
"""
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402


class PageAnatomyError(Exception):
    """Fail-closed extraction/observation violation (unreadable artifact, malformed front matter,
    a refused private path)."""


# ---------------------------------------------------------------------------------------------
# Boundary: an observation of a PUBLIC page may never absorb private material. The observer refuses
# to open a path bearing a private marker at all (bind, do not absorb) — it does not "read it and
# then filter". The marker list is the shared engine one, so the boundary cannot drift.
# ---------------------------------------------------------------------------------------------
from polish_engine import PRIVATE_MARKERS  # noqa: E402


def is_private_path(rel):
    """Case-INSENSITIVELY true for a path bearing a private marker.

    Case folding is deliberate and strictly widening: on a case-insensitive filesystem (Windows, and macOS
    by default) `Assessment_Production/` and `assessment_production/` are the SAME directory, so a
    case-sensitive marker test would let a differently-cased private directory through the boundary.
    """
    p = ("/" + str(rel).replace("\\", "/").lstrip("/")).casefold()
    return any(m.casefold() in p for m in PRIVATE_MARKERS)


# ============================ deterministic label normalization ==============================
# A trailing Pandoc/Quarto attribute block. The id may sit ANYWHERE inside it and may be accompanied by
# classes and key=value pairs — `{#sec-a}`, `{#sec-a .unnumbered}`, `{.unnumbered #sec-a}` all carry the
# same anchor. Matching only the bare `{#id}` form would silently drop the anchor for the combined form,
# which would make the governed anchor-matching channel disappear exactly where a family relies on it.
_ATTR_RE = re.compile(r"\s*(\{[^}]*\})\s*$")
_ATTR_ID_RE = re.compile(r"(?:^|\s)#([^\s}]+)")
# A trailing brace block is an ATTRIBUTE block only when its contents are attribute-shaped: an id (#x), a
# class (.x), or a key=value pair. Ordinary braces that are part of the heading text — `## The set {1, 2}`,
# `## The interval $\{a,b\}$` — must survive into the observed label rather than being silently stripped.
_ATTR_SHAPE_RE = re.compile(r"^\s*(?:[#.][^\s}]+|[A-Za-z_][\w.-]*\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s}]+))"
                            r"(?:\s+(?:[#.][^\s}]+|[A-Za-z_][\w.-]*\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s}]+)))*\s*$")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
_DIV_OPEN_RE = re.compile(r"^:::+\s*(.*)$")
_DASHES = re.compile(r"[‐-―−]")
_CLASS_RE = re.compile(r"\.([A-Za-z][A-Za-z0-9_\-]*)")
_ID_RE = re.compile(r"#([A-Za-z][A-Za-z0-9_\-:.]*)")
_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")

# The canonical separator set a profile may name for prefix matching. Every unicode dash normalizes to
# "-", so a profile naming an em dash and a profile naming a hyphen mean the same thing after normalization.
KNOWN_SEPARATORS = ("-", ":", "|", "/", ",", ";")
DEFAULT_PREFIX_SEPARATORS = ("-", ":")
# Separators that can also occur WORD-INTERNALLY. These count as a separator only when space-padded.
WORD_INTERNAL_SEPARATORS = ("-", "/")

MATCH_MODES = ("exact", "normalized", "normalized_prefix")


def strip_anchor(label):
    """Return (label_without_trailing_attribute_block, anchor_or_None).

    The attribute block is stripped whether or not it carries an id, and the id is read from anywhere
    inside it, so `{#a}`, `{#a .cls}`, and `{.cls #a}` all yield the same anchor. Only the FIRST id is
    taken (a block with two ids is malformed markup); a block with none yields anchor=None.
    """
    s = (label or "").strip()
    anchor = None
    # peel every trailing ATTRIBUTE-SHAPED block (a heading may carry `{#a}{.b}`); stop at the first
    # trailing brace block that is ordinary heading text
    while True:
        m = _ATTR_RE.search(s)
        if not m:
            break
        inner = m.group(1)[1:-1]
        if not _ATTR_SHAPE_RE.match(inner):
            break
        ids = _ATTR_ID_RE.findall(inner)
        if ids and anchor is None:
            anchor = ids[0]
        s = s[:m.start()].strip()
    return s, anchor


def normalize_label(label):
    """The ONE deterministic normalization used for every label comparison in this tool family.

    Rules (closed set, in order): drop a trailing attribute/anchor block; NFKC; `&` -> `and`; every unicode
    dash -> `-`; casefold; collapse whitespace; tidy spacing around `-`; drop trailing `.:;,`.

    It is intentionally conservative: it does NOT drop parentheticals, does NOT stem, does NOT drop
    stop-words, and does NOT compute any distance. Two labels that differ in wording stay different.
    """
    s, _ = strip_anchor(label or "")
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("&", " and ")
    s = _DASHES.sub("-", s)
    s = s.casefold()
    s = re.sub(r"\s+", " ", s).strip()
    # Canonicalize a DASH SEPARATOR (a dash with whitespace on at least one side) to " - ". An INTRA-WORD
    # hyphen is left alone: rewriting "wrap-up" to "wrap - up" would make a `normalized_prefix` role named
    # "Wrap" match the unrelated section "Wrap-up".
    s = re.sub(r"(?:\s+-\s*|\s*-\s+)", " - ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(" .:;,")


def normalize_separator(sep):
    """Normalize a profile-declared prefix separator into its post-normalization form."""
    s = _DASHES.sub("-", unicodedata.normalize("NFKC", str(sep or ""))).strip()
    return s


def label_matches(observed_label, candidate_label, mode, prefix_separators=None):
    """Deterministic label match under one of the three governed modes. Returns True/False; never a score.

    * `exact`             — byte-equal after only the attribute block is stripped (case- and space-sensitive)
    * `normalized`        — equal under `normalize_label`
    * `normalized_prefix` — the normalized observed label begins with the normalized candidate AND the
                            remainder begins with a profile-declared separator (so "worked example" never
                            matches "worked examples in practice" by accident)
    """
    if mode not in MATCH_MODES:
        raise PageAnatomyError("unknown match mode %r (governed modes: %s)" % (mode, list(MATCH_MODES)))
    obs_raw, _ = strip_anchor(observed_label)
    cand_raw, _ = strip_anchor(candidate_label)
    if mode == "exact":
        return obs_raw == cand_raw
    obs = normalize_label(observed_label)
    cand = normalize_label(candidate_label)
    if mode == "normalized":
        return obs == cand
    if obs == cand:
        return True
    if not obs.startswith(cand):
        return False
    rest = obs[len(cand):]
    if not rest.strip():
        return True
    for raw in (prefix_separators or DEFAULT_PREFIX_SEPARATORS):
        sep = normalize_separator(raw)
        if not sep:
            continue
        if sep in WORD_INTERNAL_SEPARATORS:
            # a dash or slash only separates when it is SPACE-PADDED. Normalization canonicalizes a real
            # dash separator to " - ", so an intra-word hyphen never qualifies: role "Wrap" must not match
            # the unrelated section "Wrap-up".
            if rest.startswith(" " + sep):
                return True
        elif rest.lstrip().startswith(sep):
            return True
    return False


# ============================ front matter + body split ======================================
def split_front_matter(text):
    """Split a Quarto/Markdown document into (front_matter_dict, body_text, body_line_offset).

    A document with no leading `---` fence has no front matter — that is an observation, not an error.
    A malformed front-matter block fails closed (an observer may not guess what the author meant).
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, 0
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            raw = "\n".join(lines[1:i])
            try:
                fm = yaml.safe_load(raw)
            except yaml.YAMLError as e:
                raise PageAnatomyError("malformed YAML front matter: %s" % str(e).splitlines()[0])
            if fm is None:
                fm = {}
            if not isinstance(fm, dict):
                raise PageAnatomyError("YAML front matter is not a mapping")
            return fm, "\n".join(lines[i + 1:]), i + 1
    raise PageAnatomyError("unterminated YAML front-matter block")


_BAREWORD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_\-]*$")


def _div_classes(attrs):
    """Classes on a fenced div, in BOTH documented Pandoc/Quarto forms.

    `::: {.callout-note}` (braced, dot-prefixed) and `::: callout-note` (the bare-word shorthand) declare
    the same class. Recognizing only the braced form would silently under-observe a family that uses the
    shorthand, which would then read as "the pattern is absent" rather than "the parser did not look".
    """
    a = attrs.strip()
    if a.startswith("{"):
        return _CLASS_RE.findall(a)
    hits = _CLASS_RE.findall(a)
    if hits:
        return hits
    return [a] if _BAREWORD_RE.match(a) else []


def _fence_scan(body_lines):
    """Yield (index, line, in_code, is_fence_toggle) for each body line.

    `in_code` is True for lines inside a fenced code block AND for the fence lines themselves, so a `#`
    comment or a `:::` inside a code fence is never mistaken for a heading or a div. `is_fence_toggle` is
    True only for a line that actually opened or closed the block (a `~~~` inside a ``` block is content).
    """
    in_code = False
    fence_marker = None
    for i, line in enumerate(body_lines):
        m = _FENCE_RE.match(line)
        if m:
            marker = m.group(2)
            if not in_code:
                in_code, fence_marker = True, marker
                yield i, line, True, True
                continue
            if marker[0] == fence_marker[0] and len(marker) >= len(fence_marker):
                in_code, fence_marker = False, None
                yield i, line, True, True
                continue
        yield i, line, in_code, False


# ============================ the observation =================================================
def observe(rel_path, text, profile_scope=None, variant_evidence=None):
    """Build the structural observation for ONE page. Pure: no I/O, no profile, no judgement.

    `profile_scope` and `variant_evidence` are recorded as supplied by the caller (the operation records
    which family scope the page was inspected under, and what evidence the variant resolver was given).
    Neither influences what is observed.
    """
    fm, body, offset = split_front_matter(text)
    body_lines = body.splitlines()

    headings = []
    callout_classes = {}
    div_ids = []
    figure_div_count = 0
    images_outside_figure_divs = []
    table_count = 0
    code_block_count = 0
    in_table = False
    order = 0
    first_body_construct = None
    div_stack = []                    # each entry: True when the open div is a figure div
    plain_lines = []                  # body lines outside code fences (for link/image scanning)

    for i, line, in_code, is_toggle in _fence_scan(body_lines):
        lineno = offset + i + 1
        if is_toggle:
            code_block_count += 1     # both the opener and the closer toggle; halved below
            if first_body_construct is None:
                first_body_construct = "code_block"
            in_table = False
            continue
        if in_code:
            continue
        plain_lines.append(line)

        hm = _HEADING_RE.match(line)
        if hm:
            level = len(hm.group(1))
            label, anchor = strip_anchor(hm.group(2).strip())
            order += 1
            headings.append({
                "level": level,
                "observed_label": label,
                "normalized_label": normalize_label(label),
                "anchor": anchor,
                "order": order,
                "line": lineno,
            })
            if first_body_construct is None:
                first_body_construct = "heading_h%d" % level
            in_table = False
            continue

        dm = _DIV_OPEN_RE.match(line)
        if dm:
            attrs = dm.group(1).strip()
            if attrs:                                        # an OPENING fenced div carries its attributes
                is_fig = False
                for cls in _div_classes(attrs):
                    callout_classes[cls] = callout_classes.get(cls, 0) + 1
                for did in _ID_RE.findall(attrs):
                    div_ids.append(did)
                    if did.startswith("fig-"):
                        is_fig = True
                if is_fig:
                    figure_div_count += 1
                div_stack.append(is_fig)
                if first_body_construct is None:
                    first_body_construct = "fenced_div"
            elif div_stack:                                  # a bare `:::` closes the innermost open div
                div_stack.pop()
            in_table = False
            continue

        # an image inside a figure div IS that figure — counting both would double-count it
        imgs = _IMAGE_RE.findall(line)
        if imgs and not any(div_stack):
            images_outside_figure_divs.extend(imgs)

        if _TABLE_ROW_RE.match(line):
            if not in_table and not _TABLE_SEP_RE.match(line):
                in_table = True
                table_count += 1
                if first_body_construct is None:
                    first_body_construct = "table"
            continue
        in_table = False

        if line.strip() and first_body_construct is None:
            first_body_construct = "prose"

    body_no_code = "\n".join(plain_lines)
    image_refs = sorted(set(_IMAGE_RE.findall(body_no_code)))
    figure_count = figure_div_count + len(set(images_outside_figure_divs))

    links = sorted(set(_LINK_RE.findall(body_no_code)))
    internal_links = [l for l in links if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", l) and not l.startswith("#")]

    fm_title = fm.get("title")
    h1s = [h for h in headings if h["level"] == 1]
    visible_title_sources = []
    if isinstance(fm_title, str) and fm_title.strip():
        visible_title_sources.append("yaml_title")
    if h1s:
        visible_title_sources.append("markdown_h1")

    obs = {
        "observation_schema": "polish_structural_observation",
        "observation_version": "0.1.0",
        "artifact": {
            "path": str(rel_path).replace("\\", "/"),
            "profile_scope": profile_scope,
            "variant_evidence": variant_evidence or {},
        },
        "front_matter_fields": sorted(str(k) for k in fm.keys()),
        "title": {
            "yaml_title": fm_title if isinstance(fm_title, str) else None,
            "markdown_h1_count": len(h1s),
            "markdown_h1_labels": [h["observed_label"] for h in h1s],
            "visible_title_sources": visible_title_sources,
        },
        "headings": headings,
        "structural_roles": [],          # profile-bound projection; filled by polish_profile_eval.bind_roles
        "features": {
            "callout_classes": dict(sorted(callout_classes.items())),
            "figure_count": figure_count,
            "table_count": table_count,
            "code_block_count": (code_block_count + 1) // 2,
            "internal_links": internal_links,
            "public_asset_refs": image_refs,
            "div_ids": sorted(set(div_ids)),
        },
        "page_shape": {
            "opening_pattern": first_body_construct or "empty",
            "closing_pattern": headings[-1]["normalized_label"] if headings else None,
            "maximum_heading_depth": max([h["level"] for h in headings], default=0),
            "heading_count": len(headings),
        },
    }
    return obs


def observe_file(root, rel_path, profile_scope=None, variant_evidence=None):
    """Observe one page from disk, refusing a private path outright. Read-only."""
    if is_private_path(rel_path):
        raise PageAnatomyError("refusing to open a private-marked path in a public page observation: %s" % rel_path)
    full = os.path.join(root, *str(rel_path).replace("\\", "/").split("/"))
    real_root = os.path.realpath(root)
    real_full = os.path.realpath(full)
    try:
        contained = os.path.commonpath([real_full, real_root]) == real_root
    except ValueError:
        contained = False
    if not contained:
        raise PageAnatomyError("artifact path escapes the declared artifact root: %s" % rel_path)
    if not os.path.exists(real_full):
        raise PageAnatomyError("artifact not found: %s" % rel_path)
    with open(real_full, encoding="utf-8") as f:
        text = f.read()
    return observe(rel_path, text, profile_scope=profile_scope, variant_evidence=variant_evidence)


def observation_private_leaks(obs):
    """Adversarial guard: an observation record that carries a private path or a private field name has
    leaked the boundary. Returns the offending locations (empty = clean)."""
    hits = []
    from _boundary_terms import PRIVATE_FIELDS

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k).lower() in PRIVATE_FIELDS:
                    hits.append("%s%s (private field name)" % (path, k))
                walk(v, path + str(k) + ".")
        elif isinstance(node, list):
            for v in node:
                walk(v, path)
        elif isinstance(node, str):
            if is_private_path(node):
                hits.append("%s -> %s (private path)" % (path.rstrip("."), node))

    walk(obs, "")
    return sorted(set(hits))


# ============================ generic-code purity evidence ====================================
# Executable proof that the OBSERVER is course-agnostic. The focused validator asserts this returns []
# for this module and for the evaluator. A course-family term belongs in profile DATA, never here.
FAMILY_SPECIFIC_TOKENS = (
    "integral_transforms", "integral transforms", "transform-viewpoint", "week-01", "week-15",
    "fourier", "laplace", "mellin", "hankel", "fractional",
    "convention & verification audit", "convention and verification audit", "a convention trap",
    "learning goals", "looking ahead", "reading guide", "accessibility notes", "check your understanding",
    "orientation_unit", "instructional_unit", "synthetic_contrast",
)


_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Vocabulary that is generic by construction and must never be treated as family-specific, even though it
# appears inside profiles (these are the engine's own governed field values, not one family's terms).
_GENERIC_VOCABULARY = {
    "default", "public", "private", "required", "advisory", "optional", "topic_dependent",
    "not_applicable", "human_decision_pending", "exact", "normalized", "normalized_prefix",
    "preferred_enforced", "aliases_equal", "strict_relative", "none", "variant", "course_wide",
    "page_specific", "proposed", "active", "deprecated", "template_profile", "page_anatomy",
    "course_family_page_anatomy", "inherited_control", "department_invariant", "human_profile_decision",
    "expectation_group", "profile_decision", "direct_human_response", "explicit_decision_file",
    "callout_class", "internal_link", "code_block", "table", "figure", "front_matter_field",
    "profile_declared_path_pattern", "artifact_metadata", "decisive", "corroborating",
}


def declared_family_tokens(root=None):
    """DERIVE the course-family vocabulary from the shipped course-family profiles themselves.

    A fixed denylist can only catch the terms someone thought to list. This reads every canonical
    course-family profile and collects the identifiers a module would have to hard-code in order to be
    course-specific — role ids, pattern ids, variant ids, exception ids, decision ids, and every accepted
    or preferred LABEL. A module that hard-codes any of them is not generic, whether or not anyone
    anticipated that particular term.
    """
    tokens = set()
    base = root or _ROOT
    try:
        import glob as _glob
        paths = _glob.glob(os.path.join(base, "template_profiles", "**", "*.yml"), recursive=True)
    except OSError:
        return tokens
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                d = yaml.safe_load(f)
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(d, dict) or d.get("template_kind") != "course_family_page_anatomy":
            continue
        for r in (d.get("structural_roles") or []):
            tokens.add(str(r.get("role_id") or ""))
            tokens.add(str(r.get("preferred_label") or ""))
            tokens.update(str(x) for x in (r.get("accepted_labels") or []))
            tokens.update(str(x) for x in (r.get("accepted_anchors") or []))
        for x in (d.get("optional_patterns") or []):
            tokens.add(str(x.get("pattern_id") or ""))
            tokens.add(str(x.get("value") or ""))
        for x in (d.get("variants") or []):
            tokens.add(str(x.get("variant_id") or ""))
        for x in (d.get("permitted_exceptions") or []):
            tokens.add(str(x.get("exception_id") or ""))
        for x in (d.get("unresolved_decisions") or []):
            tokens.add(str(x.get("decision_id") or ""))
        # Expectation-group names are family vocabulary too — a scope anchor a family invents. Harvesting
        # them keeps the course-agnosticism guarantee complete: the engine may READ a group from profile
        # data, never branch on one by literal.
        tokens.add(str((d.get("title_policy") or {}).get("expectation_group") or ""))
        for x in (d.get("structural_roles") or []) + (d.get("optional_patterns") or []):
            tokens.add(str(x.get("expectation_group") or ""))
    out = set()
    for t in tokens:
        low = t.strip().lower()
        # Keep only DISTINCTIVE terms: a compound identifier (learning_goals, exc_orientation_unit,
        # source-basis) or a multi-word label ("a convention trap"). Bare single words like "assessment",
        # "method", or "summary" are ordinary vocabulary and would false-positive on any prose.
        distinctive = ("_" in low) or ("-" in low) or (" " in low)
        if low and len(low) > 3 and distinctive and low not in _GENERIC_VOCABULARY:
            out.add(low)
    return out


def family_specific_tokens(path=None, root=None):
    """Return the course-family-specific tokens found in a module that claims to be generic (empty = generic).

    Two sources: the static list above (course names, module names, and display labels that may not appear
    in any profile) plus every identifier and label DERIVED from the shipped course-family profiles. The
    token literals in THIS module's own definition block are excluded from the scan, exactly as the
    workbench's runtime-purity guard excludes its own tuple.
    """
    target = path or os.path.abspath(__file__)
    with open(target, encoding="utf-8") as f:
        text = f.read()
    start = text.find("FAMILY_SPECIFIC_TOKENS")
    end = text.find("def family_specific_tokens")
    if start != -1 and end != -1 and start < end:
        text = text[:start] + text[end:]
    low = text.lower()
    hits = {t for t in FAMILY_SPECIFIC_TOKENS if t in low}
    # A DERIVED token counts only when it appears as a string literal in EXECUTABLE code: hard-coding a
    # family means writing its identifier into the logic, whereas naming a concept in a docstring or a
    # comment is how generic code explains the mechanism it implements. (The static list above is matched
    # anywhere — a course NAME has no business in generic code at all, even in prose.)
    code = _executable_only(low)
    for t in declared_family_tokens(root):
        if re.search(r"[\"']%s[\"']" % re.escape(t), code):
            hits.add(t)
    return sorted(hits)


_TRIPLE_RE = re.compile(r'""".*?"""|\'\'\'.*?\'\'\'', re.S)
_COMMENT_RE = re.compile(r"(?m)#.*$")


def _executable_only(text):
    """Drop triple-quoted blocks (docstrings) and `#` comments, leaving the executable body."""
    return _COMMENT_RE.sub("", _TRIPLE_RE.sub("", text))
