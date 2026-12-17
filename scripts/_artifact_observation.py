#!/usr/bin/env python3
"""curriculum-agent-v3 — the shared read-only INSTRUCTIONAL ARTIFACT OBSERVER.

    artifact bytes
        -> STRUCTURAL observation          scripts/polish_page_anatomy.py  (reused, not duplicated)
        -> INSTRUCTIONAL observation       this module
        -> profile-bound ROLE projection   this module + polish_profile_eval.bind_roles (reused)
        -> declared-vs-observed evaluation check_page_observed_anatomy.py
                                           check_page_observed_visual_evidence.py

WHY THIS EXISTS. Every page-level property v3 had migrated was read off a RECORD the runtime wrote from its
own inputs. `page_visual_ids` was the request's own visual id copied into both sides of a reconciliation;
`page_source_only` was the literal `[]`; `public_claim_lines` was author-supplied. Those checks could not
observe the failure they were named for, and they read GREEN
(migration/v2-v3-enforcement-comparison.2026-07-29.yml). This module is the missing side: it derives
evidence from the ARTIFACT and nothing else, so a declaration can no longer be its own proof.

DELIBERATE PROPERTIES

* **One observer, two consumers.** The structural layer is NOT reimplemented here. `polish_page_anatomy`
  already owns fence-aware Quarto/Markdown extraction, deterministic label normalisation, the private-path
  refusal, and the artifact-root containment rule; this module calls it and adds the instructional layer on
  top. Authoring and Polish therefore share one parser, one normalisation, and one boundary.
* **No course knows itself here.** This module contains no course id, course name, week number, section
  label, or role vocabulary. It measures generic constructs — headings, spans, fences, chunk options,
  figures, list items, callouts, tables — and leaves every SEMANTIC name to profile data.
  `family_specific_tokens()` is the executable evidence, asserted by the focused validator exactly as it is
  for the structural observer.
* **Observation is not evaluation.** Nothing here compares an observation to an expectation, and nothing
  here returns a verdict, a severity, or a status. A measure this module cannot take is reported
  `not_evaluated` with a reason; it is never defaulted, inferred, or rounded up into a pass.
* **Deterministic and read-only.** Pure string and path operations over a closed rule set. No model
  inference, no fuzzy matching, no execution of any observed code, and no write of any kind. The one
  filesystem read beyond the artifact itself is an EXISTENCE probe for a locally-referenced visual asset,
  and it is confined to the declared artifact root.

WHAT IT CANNOT SEE, STATED ONCE. It reads authored SOURCE. It does not render, does not execute a chunk,
and does not inspect rendered HTML or PDF. It can therefore observe that a referenced local asset EXISTS;
it can never certify that a figure renders correctly, is correct, is accessible, or is licensed. Those stay
separate layers and human-reserved verdicts (OPERATING_RULES.md sections 8-9).

The observation object shape is specified by `contract:page_instructional_observation`.
"""
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402

OBSERVATION_SCHEMA = "page_instructional_observation"
OBSERVATION_VERSION = "0.1.0"


class ArtifactObservationError(Exception):
    """Fail-closed observation violation (unreadable artifact, refused private path, escaped root)."""


# =====================================================================================================
# Evidence-status vocabulary.
#
# These are the words this module may put on a MEASURE. They are deliberately NOT the gate_status ladder:
# a ladder value is a DISPOSITION a check assigns, and an observer assigns no dispositions. `not_evaluated`
# is the load-bearing one — it is what the observer says when it could not look, and a consumer that turns
# it into a pass has re-created the hole this module exists to close.
# =====================================================================================================
EVIDENCE_OBSERVED = "observed"          # the property is present in the artifact, and here is where
EVIDENCE_ABSENT = "absent"              # the observer looked for it and it is not there
EVIDENCE_NOT_EVALUATED = "not_evaluated"  # the observer could not look, and says why
EVIDENCE_STATUSES = (EVIDENCE_OBSERVED, EVIDENCE_ABSENT, EVIDENCE_NOT_EVALUATED)


# =====================================================================================================
# Tooling vocabulary (language/library terms, never course terms)
# =====================================================================================================
# Executable-chunk languages whose plotting calls are worth detecting. This is TOOLCHAIN vocabulary, not
# course vocabulary: it names what a code fence is written in, and no course owns it.
EXECUTABLE_LANGUAGES = ("r", "python", "py", "julia", "sas", "stata")
DIAGRAM_LANGUAGES = ("mermaid", "dot", "graphviz")

# Plotting calls. Ported from curriculum-agent-v2 scripts/check_page_visual_evidence.py PLOT_CALL_RE and
# widened to the libraries the corpus actually uses. A match means "this chunk draws something", which is
# the precondition for asking whether the drawing was ever produced.
_PLOT_CALL_RE = re.compile(
    r"\b(ggplot|geom_[a-z_]+|qplot|autoplot|boxplot|hist|barplot|curve|abline|matplot|pairs|image|contour|"
    r"persp|plot|lines|points|plt\.[a-z_]+|matplotlib|pyplot|sns\.[a-z_]+|seaborn|plotnine|altair|"
    r"Plots\.|scatter|heatmap|densityplot|xyplot)\s*\(", re.I)

_CHUNK_OPT_RE = re.compile(r"^\s*#\|\s*([A-Za-z0-9_.-]+)\s*:\s*(.*?)\s*$")
_FENCE_INFO_LANG_RE = re.compile(r"^\s*\{?\s*\.?([A-Za-z][A-Za-z0-9_+-]*)")
_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")

# Figure/visual markup. Alt text and captions in the corpus routinely wrap across several lines, so these
# run over the fence-blanked body as a whole rather than line by line; matching line-wise would silently
# miss every multi-line figure, which reads as "the page has no figures".
_MD_IMAGE_RE = re.compile(
    r"!\[(?P<alt>[^\]]*)\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)(?P<attrs>\{[^}]*\})?", re.S)
_HTML_IMAGE_RE = re.compile(r"<img\b(?P<attrs>[^>]*)>", re.I | re.S)
_HTML_ALT_RE = re.compile(r"\balt\s*=\s*\"(?P<alt>[^\"]*)\"", re.I)
_HTML_SRC_RE = re.compile(r"\bsrc\s*=\s*\"(?P<src>[^\"]*)\"", re.I)
_FIG_DIV_OPEN_RE = re.compile(r"^:::+\s*(?P<attrs>.*)$")
_ATTR_ID_RE = re.compile(r"#([A-Za-z][A-Za-z0-9_\-:.]*)")
_ATTR_KV_RE = re.compile(r"([A-Za-z_][\w.-]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s}]+))")
_FIG_ID_PREFIX = "fig-"
_TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_LIST_ITEM_RE = re.compile(r"^\s{0,7}(?:[-*+]|\d{1,3}[.)])\s+\S")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_URI_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")

# A capability statement, for OUTCOME COUNTING ONLY. It counts enumerated items in whatever section the
# PROFILE binds to the outcome function; it does not judge whether an outcome is well written, which is
# reviewer work. The verb list is generic pedagogical English and names no course.
_CAPABILITY_OPENER_RE = re.compile(
    r"^\s*(?:\*\*)?(?P<verb>[A-Za-z]+)\b", re.I)


def _words(text):
    """Whitespace-token count, matching the convention a reader gets from `wc -w`."""
    return len(str(text or "").split())


def _norm_ws(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def source_digest(text):
    """sha256 over newline-normalised text.

    Newline normalisation is load-bearing and is the same rule curriculum-agent-v2 used
    (check_executable_claims_evidence.page_digest): without it a CRLF checkout of an unchanged page would
    read as a changed page, and every execution record would look stale for a reason that has nothing to do
    with the page's content.
    """
    t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


# =====================================================================================================
# One-pass line scan
# =====================================================================================================
def _blank_fenced_regions(body_lines):
    """Return (plain_lines, code_blocks).

    `plain_lines` is `body_lines` with every fenced-code line replaced by the empty string, so line
    NUMBERING is preserved while fenced content can never be mistaken for prose, a table, a div, or figure
    markup. A pipe table or an `![](...)` shown verbatim inside a fence is documentation of syntax, not a
    visual, and curriculum-agent-v2 refused to count it too (`strip_fences`).

    `code_blocks` carries one record per fenced block: its language, its `#|` chunk options, its body, and
    its line span.
    """
    plain, blocks = [], []
    in_code = False
    marker = None
    current = None
    for i, line in enumerate(body_lines):
        m = _FENCE_RE.match(line)
        if m:
            found = m.group(2)
            if not in_code:
                in_code, marker = True, found
                info = (m.group(3) or "").strip()
                lang_m = _FENCE_INFO_LANG_RE.match(info)
                current = {"language": (lang_m.group(1).lower() if lang_m else None),
                           "info_string": info, "options": {}, "body_lines": [],
                           "line_start": i, "line_end": None, "closed": False}
                plain.append("")
                continue
            if found[0] == marker[0] and len(found) >= len(marker):
                in_code, marker = False, None
                if current is not None:
                    current["line_end"] = i
                    current["closed"] = True
                    blocks.append(current)
                    current = None
                plain.append("")
                continue
        if in_code:
            if current is not None:
                opt = _CHUNK_OPT_RE.match(line)
                if opt:
                    current["options"][opt.group(1).lower()] = opt.group(2)
                else:
                    current["body_lines"].append(line)
            plain.append("")
            continue
        plain.append(line)
    if current is not None:
        # An unterminated fence is an observation, not a crash: record it and let the consumer decide.
        current["line_end"] = len(body_lines) - 1
        blocks.append(current)
    return plain, blocks


def _line_of(text, index):
    """0-based line index of a character offset in `text`."""
    return text.count("\n", 0, index)


def _attrs_of(attr_text):
    """Parse a Pandoc/Quarto attribute block into (ids, classes, key_values)."""
    raw = str(attr_text or "").strip()
    if raw.startswith("{") and raw.endswith("}"):
        raw = raw[1:-1]
    ids = _ATTR_ID_RE.findall(raw)
    classes = re.findall(r"\.([A-Za-z][A-Za-z0-9_\-]*)", raw)
    kv = {}
    for m in _ATTR_KV_RE.finditer(raw):
        kv[m.group(1).lower()] = m.group(2) or m.group(3) or m.group(4) or ""
    return ids, classes, kv


def _truthy_option(value):
    return str(value or "").strip().strip("\"'").lower() in ("true", "yes", "1")


def _falsy_option(value):
    return str(value or "").strip().strip("\"'").lower() in ("false", "no", "0")


# =====================================================================================================
# Visual observation
# =====================================================================================================
def _observe_visuals(plain_lines, code_blocks, offset):
    """Every visual construct the artifact carries, with where it is and what evidence it offers.

    `visual_id` is the artifact's OWN identifier where it has one (a `#fig-` anchor on the image, its div,
    or its chunk label). Where it has none, a positional identity is synthesised so the construct can still
    be referred to — a synthesised id is marked `identified: false` and can never match a planned id, which
    is the honest outcome: an unlabelled figure is not evidence for a planned one.
    """
    plain_text = "\n".join(plain_lines)
    visuals = []

    def add(kind, line_start, line_end, **kw):
        rec = {"kind": kind, "line_start": offset + line_start + 1, "line_end": offset + line_end + 1}
        rec.update(kw)
        visuals.append(rec)
        return rec

    # --- markdown images (possibly spanning lines) ---
    for m in _MD_IMAGE_RE.finditer(plain_text):
        ls = _line_of(plain_text, m.start())
        le = _line_of(plain_text, m.end())
        ids, classes, kv = _attrs_of(m.group("attrs"))
        fig_ids = [i for i in ids if i.startswith(_FIG_ID_PREFIX)]
        alt_attr = kv.get("fig-alt") or kv.get("alt")
        alt_inline = _norm_ws(m.group("alt"))
        add("markdown_image", ls, le,
            visual_id=(fig_ids[0] if fig_ids else "image@%d" % (offset + ls + 1)),
            identified=bool(fig_ids), anchor=(fig_ids[0] if fig_ids else None),
            target=m.group("target"),
            caption_present=bool(alt_inline), caption_words=_words(alt_inline),
            # A bounded caption excerpt. Kept short on purpose: it exists so a consumer can reconcile a
            # DECLARED caption fragment against the artifact (the attribution rule v2 used), not so an
            # observation can carry a page's prose around.
            caption_text=alt_inline[:240],
            alt_text_present=bool(str(alt_attr or "").strip()),
            alt_text_words=_words(alt_attr), div_classes=classes)

    # --- html images ---
    for m in _HTML_IMAGE_RE.finditer(plain_text):
        ls = _line_of(plain_text, m.start())
        le = _line_of(plain_text, m.end())
        attrs = m.group("attrs") or ""
        alt_m = _HTML_ALT_RE.search(attrs)
        src_m = _HTML_SRC_RE.search(attrs)
        add("html_image", ls, le,
            visual_id="html_image@%d" % (offset + ls + 1), identified=False, anchor=None,
            target=(src_m.group("src") if src_m else None),
            caption_present=False, caption_words=0, caption_text="",
            alt_text_present=bool(alt_m and alt_m.group("alt").strip()),
            alt_text_words=_words(alt_m.group("alt") if alt_m else ""), div_classes=[])

    # --- fenced divs: figure divs, and callout/other divs (the interpretation carriers) ---
    div_stack = []
    divs = []
    for i, line in enumerate(plain_lines):
        dm = _FIG_DIV_OPEN_RE.match(line or "")
        if not dm:
            continue
        attrs = (dm.group("attrs") or "").strip()
        if attrs:
            ids, classes, kv = _attrs_of(attrs)
            if not ids and not classes and not kv:
                # `::: word` shorthand — the bare word is the class
                bare = attrs.strip()
                classes = [bare] if re.match(r"^[A-Za-z][A-Za-z0-9_\-]*$", bare) else []
            entry = {"line_start": i, "ids": ids, "classes": classes, "kv": kv, "line_end": None}
            div_stack.append(entry)
            divs.append(entry)
        elif div_stack:
            div_stack.pop()["line_end"] = i
    for entry in divs:
        if entry["line_end"] is None:
            entry["line_end"] = len(plain_lines) - 1
        fig_ids = [i for i in entry["ids"] if i.startswith(_FIG_ID_PREFIX)]
        if fig_ids:
            inner = "\n".join(plain_lines[entry["line_start"] + 1:entry["line_end"]])
            # The div's CAPTION is the prose it wraps, not the markup of the image inside it. Counting the
            # image construct would fold a long fig-alt description into the caption measure and report a
            # generous caption for a figure that has none.
            caption_only = _HTML_IMAGE_RE.sub("", _MD_IMAGE_RE.sub("", inner))
            add("figure_div", entry["line_start"], entry["line_end"],
                visual_id=fig_ids[0], identified=True, anchor=fig_ids[0],
                target=None,
                caption_present=bool(_norm_ws(caption_only)), caption_words=_words(caption_only),
                caption_text=_norm_ws(caption_only)[:240],
                alt_text_present=bool(str(entry["kv"].get("fig-alt") or "").strip()),
                alt_text_words=_words(entry["kv"].get("fig-alt")),
                div_classes=entry["classes"],
                contains_image=bool(_MD_IMAGE_RE.search(inner) or _HTML_IMAGE_RE.search(inner)))

    # --- code-fence visuals: diagram languages, and executed figure-labelled chunks ---
    for blk in code_blocks:
        lang = (blk.get("language") or "").lower()
        opts = blk.get("options") or {}
        label = str(opts.get("label") or "").strip().strip("\"'")
        is_fig_label = label.startswith(_FIG_ID_PREFIX)
        eval_disabled = _falsy_option(opts.get("eval"))
        if lang in DIAGRAM_LANGUAGES:
            add("diagram_block", blk["line_start"], blk["line_end"],
                visual_id=(label if is_fig_label else "diagram@%d" % (offset + blk["line_start"] + 1)),
                identified=is_fig_label, anchor=(label if is_fig_label else None),
                target=None, language=lang,
                caption_present=bool(opts.get("fig-cap")), caption_words=_words(opts.get("fig-cap")),
                caption_text=_norm_ws(opts.get("fig-cap"))[:240],
                alt_text_present=bool(str(opts.get("fig-alt") or "").strip()),
                alt_text_words=_words(opts.get("fig-alt")), div_classes=[],
                eval_disabled=eval_disabled)
        elif is_fig_label:
            add("labeled_code_figure", blk["line_start"], blk["line_end"],
                visual_id=label, identified=True, anchor=label, target=None, language=lang,
                caption_present=bool(opts.get("fig-cap")), caption_words=_words(opts.get("fig-cap")),
                caption_text=_norm_ws(opts.get("fig-cap"))[:240],
                alt_text_present=bool(str(opts.get("fig-alt") or "").strip()),
                alt_text_words=_words(opts.get("fig-alt")), div_classes=[],
                eval_disabled=eval_disabled)
        elif lang == "" and blk.get("closed"):
            # A plain fence with no language. In one produced course generation this is where the visual
            # move lives (a hand-built diagram with a legend), so it is recorded as a CANDIDATE and never
            # counted as rendered output on its own: only a plan or a profile may say what it is.
            body = "\n".join(blk.get("body_lines") or [])
            if _words(body) >= 3 and len(blk.get("body_lines") or []) >= 3:
                add("fenced_block_candidate", blk["line_start"], blk["line_end"],
                    visual_id="fenced_block@%d" % (offset + blk["line_start"] + 1),
                    identified=False, anchor=None, target=None, language=None,
                    caption_present=False, caption_words=0, caption_text="",
                    alt_text_present=False, alt_text_words=0, div_classes=[],
                    body_lines=len(blk.get("body_lines") or []), body_words=_words(body))

    visuals.sort(key=lambda v: (v["line_start"], v["kind"]))
    # A markdown image that sits INSIDE a figure div is that figure; recording both would double-count one
    # visual, which is the same honesty rule the structural observer already applies.
    div_spans = [(v["line_start"], v["line_end"]) for v in visuals if v["kind"] == "figure_div"]
    for v in visuals:
        v["nested_in_figure_div"] = (
            v["kind"] in ("markdown_image", "html_image")
            and any(a < v["line_start"] <= b for a, b in div_spans))
    return visuals, divs


def _probe_targets(visuals, asset_probe):
    """Attach rendered-output evidence to every visual that names a target.

    THE HONEST BOUNDARY. A visual whose evidence is a local asset reference can be checked for EXISTENCE,
    and that is a strictly stronger observation than the frozen v2 reconciler had (it was source-text only
    by its own declaration). Everything else is reported `not_evaluated` WITH ITS REASON:

      * no probe supplied              — the caller asked for a pure observation with no filesystem access
      * a non-local (scheme) reference — resolving it would mean reaching outside the artifact root
      * a construct with no target     — an executed chunk or diagram block produces its output at RENDER
                                         time, and this observer does not render

    `not_evaluated` is never upgraded to `observed`. A consumer that treats it as a pass has re-created the
    hole this module exists to close.
    """
    for v in visuals:
        target = v.get("target")
        if not target:
            v["rendered_output"] = {
                "status": EVIDENCE_NOT_EVALUATED, "resolved_path": None, "bytes": None,
                "reason": "this visual names no source-resolvable target: %s output is produced at render "
                          "time, and this observer does not render or execute" % v["kind"]}
            continue
        if _URI_SCHEME_RE.match(str(target)) or str(target).startswith("//"):
            v["rendered_output"] = {
                "status": EVIDENCE_NOT_EVALUATED, "resolved_path": None, "bytes": None,
                "reason": "target %r is not a local artifact-relative reference, so its existence cannot be "
                          "observed from inside the artifact root" % target}
            continue
        if asset_probe is None:
            v["rendered_output"] = {
                "status": EVIDENCE_NOT_EVALUATED, "resolved_path": None, "bytes": None,
                "reason": "no asset probe was supplied: this is a pure text observation with no filesystem "
                          "access, so local-asset existence was not evaluated"}
            continue
        v["rendered_output"] = asset_probe(str(target))


def _propagate_nested_evidence(visuals):
    """A figure div's rendered evidence is the image it WRAPS.

    A `::: {#fig-x}` div carries the identity and the caption; the asset reference lives on the image
    inside it. The nested image is deliberately excluded from counting (it is the same one visual), so
    without this step the COUNTED visual would report `not_evaluated` while the construct that actually
    resolves to an existing file sits one line below it, excluded. That would understate real rendered
    evidence — the mirror image of the overstatement this module exists to prevent, and just as dishonest.
    """
    divs = [v for v in visuals if v["kind"] == "figure_div"]
    for div in divs:
        nested = [v for v in visuals
                  if v.get("nested_in_figure_div")
                  and div["line_start"] < v["line_start"] <= div["line_end"]]
        if not nested:
            continue
        div["nested_visual_targets"] = [v.get("target") for v in nested if v.get("target")]
        best = None
        for v in nested:
            status = (v.get("rendered_output") or {}).get("status")
            if status == EVIDENCE_OBSERVED:
                best = v
                break
            if status == EVIDENCE_ABSENT and best is None:
                best = v
        if best is None:
            continue
        inherited = dict(best.get("rendered_output") or {})
        inherited["inherited_from"] = best["visual_id"]
        inherited["reason"] = ("%s (evidence carried from the image nested inside this figure div)"
                               % inherited.get("reason", ""))
        div["rendered_output"] = inherited
        div["target"] = best.get("target")
        if not div.get("alt_text_present") and best.get("alt_text_present"):
            div["alt_text_present"] = True
            div["alt_text_words"] = best.get("alt_text_words", 0)
            div["alt_text_inherited_from"] = best["visual_id"]


def _pair_source_without_output(code_blocks, visuals, offset, pairing_distance):
    """Which shown code draws something the student never sees.

    Ported from curriculum-agent-v2 check_page_visual_evidence (eval:false and unlabelled plotting chunks),
    with one addition the produced corpus requires: PAIRING. The mature courses deliberately show a
    `eval: false` simulation chunk and place the separately-produced figure immediately after it, saying so
    in the prose. That is the property being honoured, not broken, so a plotting chunk with an adjacent
    rendered visual is recorded as `paired` rather than reported. A chunk with neither execution nor a
    neighbouring figure is `source_without_output`.
    """
    rendered = [v for v in visuals
                if v["kind"] in ("markdown_image", "html_image", "figure_div", "diagram_block",
                                 "labeled_code_figure")
                and not v.get("nested_in_figure_div")
                and not v.get("eval_disabled")]
    rows = []
    for blk in code_blocks:
        lang = (blk.get("language") or "").lower()
        if lang not in EXECUTABLE_LANGUAGES:
            continue
        body = "\n".join(blk.get("body_lines") or [])
        calls = sorted({m.group(1) for m in _PLOT_CALL_RE.finditer(body)})
        if not calls:
            continue
        opts = blk.get("options") or {}
        label = str(opts.get("label") or "").strip().strip("\"'")
        eval_disabled = _falsy_option(opts.get("eval"))
        eval_declared = "eval" in opts
        labelled_as_figure = label.startswith(_FIG_ID_PREFIX) or bool(opts.get("fig-cap"))
        start_line = offset + blk["line_start"] + 1
        end_line = offset + blk["line_end"] + 1
        if labelled_as_figure and not eval_disabled:
            rows.append({"chunk_line": start_line, "language": lang, "plot_calls": calls,
                         "eval_disabled": False, "eval_declared": eval_declared,
                         "labelled_as_figure": True, "paired_visual_id": label or None,
                         "status": "rendered_by_execution",
                         "reason": "an executed figure-labelled chunk produces its own output at render "
                                   "time; this observer does not render, so the output itself is "
                                   "not_evaluated"})
            continue
        near = [v for v in rendered
                if 0 <= (v["line_start"] - end_line) <= pairing_distance
                or 0 <= (start_line - v["line_end"]) <= pairing_distance]
        if near:
            paired = min(near, key=lambda v: abs(v["line_start"] - end_line))
            rows.append({"chunk_line": start_line, "language": lang, "plot_calls": calls,
                         "eval_disabled": eval_disabled, "eval_declared": eval_declared,
                         "labelled_as_figure": labelled_as_figure,
                         "paired_visual_id": paired["visual_id"],
                         "paired_visual_line": paired["line_start"],
                         "status": "paired_with_rendered_visual",
                         "reason": "shown-but-not-run plotting code paired with a rendered visual within "
                                   "%d line(s)" % pairing_distance})
            continue
        rows.append({"chunk_line": start_line, "language": lang, "plot_calls": calls,
                     "eval_disabled": eval_disabled, "eval_declared": eval_declared,
                     "labelled_as_figure": labelled_as_figure, "paired_visual_id": None,
                     "status": "source_without_output",
                     "reason": ("plotting code is shown with execution disabled and no rendered visual "
                                "within %d line(s)" % pairing_distance) if eval_disabled else
                               ("plotting code carries no figure label and no rendered visual within "
                                "%d line(s)" % pairing_distance)})
    return rows


def _observe_interpretation(visuals, plain_lines, divs, offset, max_distance):
    """Is there an interpretation CARRIER beside each visual, and how substantial is it?

    v2 scored page prose against a fixed list of English cue phrases and warned "may be pasted, not
    taught". That list is NOT ported: v3 already recorded that an automated prose-quality verdict is out of
    bounds under control:multiple_representations_visual_reasoning, whose authority is advisory and
    reviewer-owned. What IS observable without claiming a pedagogy verdict is STRUCTURE: whether a carrier
    of explanatory text sits next to the visual, what kind of carrier it is, how far away it is, and how
    many words it contains. The produced corpus makes that a strong signal, because its interpretation is
    carried in a named callout div immediately after each figure cluster.

    The observation records the carrier. Whether the interpretation is any GOOD is not recorded, because
    this module cannot know it.
    """
    div_by_start = {d["line_start"]: d for d in divs}
    rows = []
    for v in visuals:
        if v.get("nested_in_figure_div"):
            continue
        v_start = v["line_start"] - offset - 1
        v_end = v["line_end"] - offset - 1
        found = None
        for direction, rng in (("after", range(v_end + 1, min(len(plain_lines), v_end + 1 + max_distance))),
                               ("before", range(v_start - 1, max(-1, v_start - 1 - max_distance), -1))):
            for i in rng:
                line = plain_lines[i] or ""
                if not line.strip():
                    continue
                if _HEADING_RE.match(line):
                    break                       # a new section is not this visual's interpretation
                if _MD_IMAGE_RE.match(line.strip()) or _HTML_IMAGE_RE.match(line.strip()):
                    break                       # the next visual, not prose about this one
                d = div_by_start.get(i)
                if d is not None:
                    if any(cid.startswith(_FIG_ID_PREFIX) for cid in d["ids"]):
                        break                   # another figure div
                    inner = "\n".join(plain_lines[i + 1:(d["line_end"] or i)])
                    found = {"carrier_kind": "fenced_div", "carrier_classes": d["classes"],
                             "carrier_line": offset + i + 1, "direction": direction,
                             "distance_lines": abs(i - (v_end if direction == "after" else v_start)),
                             "carrier_words": _words(inner)}
                    break
                if line.strip().startswith(":::"):
                    break
                if _TABLE_ROW_RE.match(line):
                    block = []
                    j = i
                    while j < len(plain_lines) and _TABLE_ROW_RE.match(plain_lines[j] or ""):
                        block.append(plain_lines[j])
                        j += 1
                    found = {"carrier_kind": "table", "carrier_classes": [],
                             "carrier_line": offset + i + 1, "direction": direction,
                             "distance_lines": abs(i - (v_end if direction == "after" else v_start)),
                             "carrier_words": _words("\n".join(block))}
                    break
                block, j = [], i
                step = 1 if direction == "after" else -1
                while 0 <= j < len(plain_lines) and (plain_lines[j] or "").strip() \
                        and not _HEADING_RE.match(plain_lines[j] or "") \
                        and not (plain_lines[j] or "").strip().startswith(":::"):
                    block.append(plain_lines[j])
                    j += step
                kind = "list" if _LIST_ITEM_RE.match(line) else "prose"
                found = {"carrier_kind": kind, "carrier_classes": [],
                         "carrier_line": offset + i + 1, "direction": direction,
                         "distance_lines": abs(i - (v_end if direction == "after" else v_start)),
                         "carrier_words": _words("\n".join(block))}
                break
            if found:
                break
        row = {"visual_id": v["visual_id"], "visual_kind": v["kind"], "visual_line": v["line_start"]}
        if found:
            row.update(found)
            row["status"] = EVIDENCE_OBSERVED
        else:
            row.update({"carrier_kind": None, "carrier_classes": [], "carrier_line": None,
                        "direction": None, "distance_lines": None, "carrier_words": 0,
                        "status": EVIDENCE_ABSENT,
                        "reason": "no explanatory carrier (callout div, prose, list, or table) within %d "
                                  "line(s) of the visual" % max_distance})
        rows.append(row)
    return rows


# =====================================================================================================
# Executable-claim observation (pure text; executes nothing)
# =====================================================================================================
# Ported from curriculum-agent-v2 check_executable_claims_evidence.detect_claims_qmd. The categories are
# kept as v2 named them so the provenance is legible, and the scan is widened from R-only fences to the
# executable languages above. It reads text and executes nothing; that property is the reason the port is
# admissible at all.
_C1_TOKEN_RX = re.compile(
    r"(->|~=|≈|\\approx|~\s*[+-]?[\d.]|\b(?:should|lands?|near|about|match(?:es)?|recovers?)\b|"
    r"\bthis\s+seed\b)", re.I)
_C2_TICK_RX = re.compile(r"`[^`]+`")
_VERIFY_HEAD_RX = re.compile(r"^#{1,6}\s+.*verif", re.I)
_C3_TOKEN_RX = re.compile(
    r"\b(clusters?\s+near|centers?\s+(?:on|at|near)|cent(?:er|re)ed\s+(?:at|near|on)|"
    r"lands?\s+(?:at|near)|settles\s+(?:toward|near|at))\b", re.I)
_C4_CODE_RX = re.compile(r"\b(?:nrow|ncol|table|length)\s*\(")
_C4_TEXT_RX = re.compile(
    r"(\b(?:nrow|ncol)\s*\(|\blength\s+\d|\b\d+\s+rows?\b|\brows?\s*=\s*\d|\b[nN]\s*=\s*\d|\block(?:ed)?\b)",
    re.I)
_DIGIT_RX = re.compile(r"\d")
_CAPTION_LINE_RX = re.compile(r"^!\[(?P<cap>.*)\]\(")
_FIGCAP_RX = re.compile(r"fig-cap\s*[:=]\s*(?P<cap>.+)$", re.I)


def _comment_part(line):
    return line.split("#", 1)[1] if "#" in line else ""


_NUMBER_RE = re.compile(r"[+-]?\d+(?:\.\d+)?")


def _observe_numeric_lines(body_lines, code_blocks, offset):
    """Every digit-bearing body line, with its numbers already parsed.

    WHY THIS IS IN THE OBSERVATION. The claim-integrity guards have to answer two questions about an evidence
    record: does the anchor it cites still locate anything in the artifact, and do the numbers on the lines it
    pins actually include the value the record claims? Both are questions about the ARTIFACT, so the evidence
    for them belongs in the artifact observation rather than being re-derived from page text inside a checker
    that would then need its own parser.

    It is deliberately bounded: only lines that contain a digit, only outside code fences, only a normalised
    excerpt, and the numbers pre-parsed so no consumer re-parses prose. It carries no whole-page prose.
    """
    rows = []
    fence_spans = [(b["line_start"], b["line_end"]) for b in code_blocks]
    for i, raw in enumerate(body_lines):
        if any(a <= i <= b for a, b in fence_spans):
            continue
        if not _DIGIT_RX.search(raw or ""):
            continue
        clean = str(raw).replace("{,}", "").replace(",", "")
        numbers = []
        for tok in _NUMBER_RE.findall(clean):
            try:
                numbers.append(float(tok))
            except ValueError:
                continue
        rows.append({"line": offset + i + 1, "text": _norm_ws(raw)[:200], "numbers": numbers})
    return rows


def _observe_claims(body_lines, code_blocks, offset):
    """Concrete numeric promises the page makes, located by line.

    A claim here is a DETECTION, not an accusation: it means "this line promises a number a reader will
    expect to hold". Whether it is supported is the evidence record's business, and whether the number is
    right stays human-reserved.
    """
    exec_spans = []
    for blk in code_blocks:
        if (blk.get("language") or "").lower() in EXECUTABLE_LANGUAGES:
            exec_spans.append((blk["line_start"], blk["line_end"], blk))
    claims = []

    def in_exec(i):
        for a, b, blk in exec_spans:
            if a < i < b:
                return blk
        return None

    in_verify = False
    for i, raw in enumerate(body_lines):
        line = raw.rstrip("\n")
        lineno = offset + i + 1
        blk = in_exec(i)
        if blk is not None:
            com = _comment_part(line)
            if com and _DIGIT_RX.search(com) and _C1_TOKEN_RX.search(com):
                claims.append({"line": lineno, "category": "C1", "carrier": "code_comment",
                               "language": blk.get("language"), "text": _norm_ws(line)[:200]})
            elif com and _DIGIT_RX.search(com) and (_C4_CODE_RX.search(line) or _C4_TEXT_RX.search(com)):
                claims.append({"line": lineno, "category": "C4", "carrier": "code_comment",
                               "language": blk.get("language"), "text": _norm_ws(line)[:200]})
            continue
        if any(a <= i <= b for a, b, _blk in exec_spans):
            continue                                    # the fence lines themselves
        hm = _HEADING_RE.match(line)
        if hm:
            in_verify = bool(_VERIFY_HEAD_RX.match(line))
            continue
        cap = _CAPTION_LINE_RX.match(line.strip()) or _FIGCAP_RX.search(line)
        if cap:
            cap_text = cap.group("cap")
            if _DIGIT_RX.search(cap_text) and _C3_TOKEN_RX.search(cap_text):
                claims.append({"line": lineno, "category": "C3", "carrier": "caption",
                               "language": None, "text": _norm_ws(line)[:200]})
            continue
        if in_verify and _C2_TICK_RX.search(line) and _DIGIT_RX.search(line):
            claims.append({"line": lineno, "category": "C2", "carrier": "verification_prose",
                           "language": None, "text": _norm_ws(line)[:200]})
            continue
        if _DIGIT_RX.search(line) and _C4_TEXT_RX.search(line):
            claims.append({"line": lineno, "category": "C4", "carrier": "prose",
                           "language": None, "text": _norm_ws(line)[:200]})
    return claims


# =====================================================================================================
# Section spans and extent
# =====================================================================================================
def _observe_sections(structural, plain_lines, code_blocks, visuals, divs, offset):
    """Per-heading spans with their instructional measures.

    Two extents are recorded per section because they answer different questions and conflating them would
    mislead: `words_including_subsections` is what a reader experiences under that heading, and
    `own_words` stops at the next heading of ANY level, which is what tells you whether the heading itself
    carries content or is only a container.

    This function names no role. It measures spans; the profile decides what a span MEANS.
    """
    headings = structural.get("headings") or []
    total_lines = len(plain_lines)
    rows = []
    for idx, h in enumerate(headings):
        start = h["line"] - offset - 1
        own_end = total_lines
        span_end = total_lines
        for later in headings[idx + 1:]:
            later_start = later["line"] - offset - 1
            if own_end == total_lines:
                own_end = later_start
            if later["level"] <= h["level"]:
                span_end = later_start
                break
        span_end = max(span_end, start + 1)
        own_end = max(min(own_end, span_end), start + 1)

        def measure(a, b):
            seg = plain_lines[a + 1:b]
            body = "\n".join(seg)
            list_items = sum(1 for ln in seg if _LIST_ITEM_RE.match(ln or ""))
            table_rows = sum(1 for ln in seg if _TABLE_ROW_RE.match(ln or "")
                             and not _TABLE_SEP_RE.match(ln or ""))
            prose_lines = [ln for ln in seg
                           if (ln or "").strip() and not _TABLE_ROW_RE.match(ln or "")
                           and not (ln or "").strip().startswith(":::")]
            return {"words": _words(body), "prose_words": _words("\n".join(prose_lines)),
                    "list_items": list_items, "table_rows": table_rows,
                    "lines": max(0, b - a - 1)}

        span = measure(start, span_end)
        own = measure(start, own_end)
        abs_start, abs_end = offset + start + 1, offset + span_end
        rows.append({
            "order": h["order"], "level": h["level"], "observed_label": h["observed_label"],
            "normalized_label": h["normalized_label"], "anchor": h.get("anchor"),
            "line_start": abs_start, "line_end": abs_end,
            "words_including_subsections": span["words"],
            "prose_words_including_subsections": span["prose_words"],
            "own_words": own["words"], "own_prose_words": own["prose_words"],
            "list_items": span["list_items"], "own_list_items": own["list_items"],
            "table_rows": span["table_rows"],
            "code_blocks": sum(1 for b in code_blocks
                               if abs_start <= offset + b["line_start"] + 1 < abs_end),
            "visuals": sorted(v["visual_id"] for v in visuals
                              if abs_start <= v["line_start"] < abs_end
                              and not v.get("nested_in_figure_div")),
            "callout_divs": sorted({c for d in divs
                                    if abs_start <= offset + d["line_start"] + 1 < abs_end
                                    for c in d["classes"]}),
            "subheadings": [x["order"] for x in headings[idx + 1:]
                            if abs_start < x["line"] < abs_end and x["level"] > h["level"]],
        })
    return rows


# =====================================================================================================
# The observation
# =====================================================================================================
DEFAULT_INTERPRETATION_DISTANCE = 8
DEFAULT_PAIRING_DISTANCE = 14


def observe_instructional(rel_path, text, *, profile_scope=None, variant_evidence=None, asset_probe=None,
                          interpretation_distance=DEFAULT_INTERPRETATION_DISTANCE,
                          pairing_distance=DEFAULT_PAIRING_DISTANCE):
    """Build the full instructional observation for ONE artifact. Pure: no I/O except the supplied probe.

    The structural observation is produced by `polish_page_anatomy.observe` and embedded whole, so both
    Polish and Authoring read the SAME structural record and there is no second parser to drift.
    """
    front_matter, body, offset = pa.split_front_matter(text)
    body_lines = body.splitlines()
    plain_lines, code_blocks = _blank_fenced_regions(body_lines)
    structural = pa.observe(rel_path, text, profile_scope=profile_scope, variant_evidence=variant_evidence)

    visuals, divs = _observe_visuals(plain_lines, code_blocks, offset)
    _probe_targets(visuals, asset_probe)
    _propagate_nested_evidence(visuals)
    swo = _pair_source_without_output(code_blocks, visuals, offset, pairing_distance)
    interpretation = _observe_interpretation(visuals, plain_lines, divs, offset, interpretation_distance)
    claims = _observe_claims(body_lines, code_blocks, offset)
    numeric_lines = _observe_numeric_lines(body_lines, code_blocks, offset)
    sections = _observe_sections(structural, plain_lines, code_blocks, visuals, divs, offset)

    prose_lines = [ln for ln in plain_lines
                   if (ln or "").strip() and not _TABLE_ROW_RE.match(ln or "")
                   and not (ln or "").strip().startswith(":::")]
    counted_visuals = [v for v in visuals if not v.get("nested_in_figure_div")]

    fm_inventory = {}
    for key, value in (front_matter or {}).items():
        if isinstance(value, list):
            kind, length = "list", len(value)
        elif isinstance(value, dict):
            kind, length = "mapping", len(value)
        elif value is None:
            kind, length = "null", 0
        else:
            kind, length = "scalar", _words(value)
        fm_inventory[str(key)] = {"kind": kind, "length": length,
                                  "empty": (length == 0 and kind != "scalar")}

    return {
        "observation_schema": OBSERVATION_SCHEMA,
        "observation_version": OBSERVATION_VERSION,
        "structural": structural,
        "provenance": {
            "artifact_path": str(rel_path).replace("\\", "/"),
            "source_digest": source_digest(text),
            "digest_algorithm": "sha256_newline_normalized",
            "characters": len(text or ""),
            "lines": len((text or "").splitlines()),
            "front_matter_line_offset": offset,
            "front_matter_fields": fm_inventory,
            "profile_scope": profile_scope,
            "derived_from": "artifact_bytes_only",
            "independence_statement": (
                "Every measure in this record is derived from the artifact's own bytes (plus, for local "
                "asset existence only, a probe confined to the declared artifact root). No field is "
                "copied from an authoring request, a plan, or a runtime input."),
        },
        "extent": {
            "body_words": _words(body),
            "prose_words": _words("\n".join(prose_lines)),
            "body_lines": len(body_lines),
            "heading_count": len(structural.get("headings") or []),
            "level_2_section_count": sum(1 for h in (structural.get("headings") or [])
                                         if h["level"] == 2),
            "list_items": sum(1 for ln in plain_lines if _LIST_ITEM_RE.match(ln or "")),
            "table_rows": sum(1 for ln in plain_lines if _TABLE_ROW_RE.match(ln or "")
                              and not _TABLE_SEP_RE.match(ln or "")),
            "code_block_count": len(code_blocks),
        },
        "sections": sections,
        "visuals": {
            "declared": visuals,
            "counted_visual_ids": sorted(v["visual_id"] for v in counted_visuals),
            "identified_visual_ids": sorted(v["visual_id"] for v in counted_visuals if v.get("identified")),
            "rendered_output_observed": sorted(
                v["visual_id"] for v in counted_visuals
                if (v.get("rendered_output") or {}).get("status") == EVIDENCE_OBSERVED),
            "rendered_output_absent": sorted(
                v["visual_id"] for v in counted_visuals
                if (v.get("rendered_output") or {}).get("status") == EVIDENCE_ABSENT),
            "rendered_output_not_evaluated": sorted(
                v["visual_id"] for v in counted_visuals
                if (v.get("rendered_output") or {}).get("status") == EVIDENCE_NOT_EVALUATED),
            "source_without_output": swo,
            "source_without_output_ids": [r["chunk_line"] for r in swo
                                          if r["status"] == "source_without_output"],
            "interpretation": interpretation,
            "counts": {
                "markdown_images": sum(1 for v in counted_visuals if v["kind"] == "markdown_image"),
                "html_images": sum(1 for v in counted_visuals if v["kind"] == "html_image"),
                "figure_divs": sum(1 for v in visuals if v["kind"] == "figure_div"),
                "diagram_blocks": sum(1 for v in visuals if v["kind"] == "diagram_block"),
                "labeled_code_figures": sum(1 for v in visuals if v["kind"] == "labeled_code_figure"),
                "fenced_block_candidates": sum(1 for v in visuals
                                               if v["kind"] == "fenced_block_candidate"),
                "counted_visuals": len(counted_visuals),
            },
        },
        "executable": {
            "code_blocks": [{"line_start": offset + b["line_start"] + 1,
                             "line_end": offset + b["line_end"] + 1,
                             "language": b.get("language"),
                             # `chunk_options`, not `options`. The shared boundary vocabulary lists `options`
                             # as a PRIVATE assessment field name (multiple-choice options), and the
                             # observation leak guard rightly refuses any record carrying it. The Quarto
                             # sense of the word is unrelated, so the field is named unambiguously rather
                             # than the guard being loosened.
                             "chunk_options": dict(b.get("options") or {}),
                             "eval_disabled": _falsy_option((b.get("options") or {}).get("eval")),
                             "eval_declared": "eval" in (b.get("options") or {}),
                             "has_plot_call": bool(_PLOT_CALL_RE.search("\n".join(b.get("body_lines") or []))),
                             "body_words": _words("\n".join(b.get("body_lines") or [])),
                             "closed": bool(b.get("closed"))}
                            for b in code_blocks],
            "executable_block_count": sum(1 for b in code_blocks
                                          if (b.get("language") or "").lower() in EXECUTABLE_LANGUAGES),
            "detected_claim_lines": claims,
            "claim_categories": sorted({c["category"] for c in claims}),
            "claim_count": len(claims),
            # The anchor-resolution surface the claim-integrity guards read. See _observe_numeric_lines.
            "numeric_lines": numeric_lines,
        },
    }


def _asset_probe_for(root, artifact_rel):
    """A local-asset existence probe confined to `root`.

    Containment is enforced with the same realpath rule the structural observer uses for the artifact
    itself, so a `../../..` target cannot be used to probe the filesystem outside the declared root. A
    refused target is reported `not_evaluated` with the refusal as its reason — never `absent`, because "we
    would not look there" and "it is not there" are different facts.
    """
    real_root = os.path.realpath(root)
    artifact_dir = os.path.dirname(os.path.join(real_root, *str(artifact_rel).replace("\\", "/").split("/")))

    def probe(target):
        clean = str(target).split("#", 1)[0].split("?", 1)[0]
        if not clean:
            return {"status": EVIDENCE_NOT_EVALUATED, "resolved_path": None, "bytes": None,
                    "reason": "empty target reference"}
        base = real_root if clean.startswith("/") else artifact_dir
        candidate = os.path.realpath(os.path.join(base, *clean.lstrip("/").split("/")))
        try:
            contained = os.path.commonpath([candidate, real_root]) == real_root
        except ValueError:
            contained = False
        if not contained:
            return {"status": EVIDENCE_NOT_EVALUATED, "resolved_path": None, "bytes": None,
                    "reason": "target %r resolves outside the declared artifact root, so its existence was "
                              "not probed" % target}
        rel = os.path.relpath(candidate, real_root).replace(os.sep, "/")
        if pa.is_private_path(rel):
            return {"status": EVIDENCE_NOT_EVALUATED, "resolved_path": rel, "bytes": None,
                    "reason": "target %r bears a private marker; a public-page observation refuses to open "
                              "or stat it" % rel}
        if os.path.isfile(candidate):
            try:
                size = os.path.getsize(candidate)
            except OSError:
                size = None
            return {"status": EVIDENCE_OBSERVED, "resolved_path": rel, "bytes": size,
                    "reason": "a local asset exists at this path. Existence is not correctness, rendered "
                              "quality, accessibility conformance, or source rights."}
        return {"status": EVIDENCE_ABSENT, "resolved_path": rel, "bytes": None,
                "reason": "no file exists at this artifact-relative path"}

    return probe


def observe_instructional_file(root, rel_path, *, profile_scope=None, variant_evidence=None,
                               probe_assets=True, **kw):
    """Observe one artifact from disk, refusing a private path outright. Read-only.

    The private-path refusal and the artifact-root containment rule are the structural observer's, reused
    rather than restated, so the boundary cannot drift between the two layers.
    """
    if pa.is_private_path(rel_path):
        raise ArtifactObservationError(
            "refusing to open a private-marked path in a public artifact observation: %s" % rel_path)
    full = os.path.join(root, *str(rel_path).replace("\\", "/").split("/"))
    real_root, real_full = os.path.realpath(root), os.path.realpath(full)
    try:
        contained = os.path.commonpath([real_full, real_root]) == real_root
    except ValueError:
        contained = False
    if not contained:
        raise ArtifactObservationError("artifact path escapes the declared artifact root: %s" % rel_path)
    if not os.path.isfile(real_full):
        raise ArtifactObservationError("artifact not found: %s" % rel_path)
    with open(real_full, encoding="utf-8") as fh:
        text = fh.read()
    probe = _asset_probe_for(root, rel_path) if probe_assets else None
    obs = observe_instructional(rel_path, text, profile_scope=profile_scope,
                               variant_evidence=variant_evidence, asset_probe=probe, **kw)
    obs["provenance"]["artifact_root"] = os.path.basename(real_root)
    obs["provenance"]["asset_existence_probed"] = bool(probe_assets)
    return obs


# =====================================================================================================
# Profile-bound role and FUNCTION projection
# =====================================================================================================
# The INSTRUCTIONAL FUNCTION vocabulary. These are the ENGINE's own governed field values — the semantic
# jobs a section can do — and a course-family anatomy profile declares which of its roles performs which.
# They are deliberately prefixed so they can never collide with a family's own role_id or label, which
# keeps the structural observer's derived-token purity guard fully intact while still giving a checker a
# vocabulary it may branch on. A course term belongs in profile data; a FUNCTION is engine vocabulary.
FUNCTIONS = (
    "fn_orientation",             # names the week's question / what this week is about
    "fn_motivation",              # why it matters
    "fn_learning_outcomes",       # what the student will be able to DO
    "fn_vocabulary",              # the terms in play
    "fn_concept_development",     # the exposition
    "fn_worked_example",          # an example worked all the way through
    "fn_guided_practice",         # practice worked WITH the student
    "fn_independent_practice",    # ungraded practice the student attempts alone
    "fn_misconception",           # the characteristic error
    "fn_source_provenance",       # what this page is grounded in
    "fn_verification_status",     # what is and is not verified on this page
    "fn_boundary_note",           # public/ungraded vs LMS-authoritative
    "fn_accessibility_note",      # nonvisual equivalents / access guidance
    "fn_forward_link",            # what comes next
    "fn_lateral_links",           # related pages and shared resources
    "fn_synthesis",               # pulls the course together (review/synthesis weeks)
)

# Functions whose evidence is COUNTED IN ITEMS rather than in words: an outcome set and a practice set are
# enumerations, and "five outcomes" is the honest measure where "two hundred words" is not.
ITEMISED_FUNCTIONS = ("fn_learning_outcomes", "fn_independent_practice", "fn_guided_practice")


def profile_functions(profile):
    """{role_id: instructional_function} as the profile declares it. A role may declare none."""
    out = {}
    for role in (profile.get("structural_roles") or []):
        if not isinstance(role, dict):
            continue
        rid, fn = role.get("role_id"), role.get("instructional_function")
        if rid and fn:
            out[str(rid)] = str(fn)
    return out


def undeclared_functions(profile):
    """Functions a profile names that are not in the governed vocabulary (empty = clean)."""
    return sorted({fn for fn in profile_functions(profile).values() if fn not in FUNCTIONS})


def project_roles(observation, profile, variant_id=None):
    """Join the profile's semantic roles onto the observed section spans.

    `polish_profile_eval.bind_roles` is reused verbatim for the label/anchor matching, so Authoring and
    Polish resolve a role the same way, under the same three governed match modes, with the same ambiguity
    refusal. This function only carries the INSTRUCTIONAL measures across the join.
    """
    structural = observation.get("structural") or {}
    # The variant resolver is reused rather than re-implemented, and its whole evidence record is carried
    # through: an AMBIGUOUS or UNRESOLVED variant must stay visible to the consumer. Silently falling back
    # to the default would pick the convenient reading of the page, which is precisely what the resolver's
    # own fail-closed design refuses to do.
    resolution = pev.resolve_variant(
        profile, (structural.get("artifact") or {}).get("path") or "", structural)
    if variant_id is None:
        variant_id = resolution.get("variant_id")
    bindings, ambiguous = pev.bind_roles(structural, profile, variant_id)
    by_order = {s["order"]: s for s in (observation.get("sections") or [])}
    functions = profile_functions(profile)

    roles = {}
    for role in (profile.get("structural_roles") or []):
        if not isinstance(role, dict) or not role.get("role_id"):
            continue
        rid = str(role["role_id"])
        roles[rid] = {
            "role_id": rid,
            "instructional_function": functions.get(rid),
            "applicability": pev.role_applicability(role, variant_id),
            "expected_level": role.get("expected_level"),
            "bound": False, "sections": [], "instances": 0,
            "words": 0, "prose_words": 0, "list_items": 0, "visuals": [], "code_blocks": 0,
            "callout_divs": [], "table_rows": 0,
        }

    role_levels = {str(r.get("role_id")): r.get("expected_level")
                   for r in (profile.get("structural_roles") or [])
                   if isinstance(r, dict) and r.get("role_id")}
    nested_bindings = {}
    for binding in bindings:
        rid = binding.get("normalized_role")
        if not rid or rid not in roles:
            continue
        section = by_order.get((binding.get("location") or {}).get("order"))
        if section is None:
            continue
        # A role occupies headings at ITS declared level. A DEEPER heading that matches the same role is a
        # further INSTANCE of the role's move inside the role's own section, not a second section: the
        # produced corpus puts two "Worked example - <topic>" H3s beneath one "Worked examples" H2, and
        # treating those as three bound sections would count the same span three times over — reporting four
        # worked examples where a reader sees two, and summing the enclosing span's words repeatedly.
        expected = role_levels.get(rid)
        if isinstance(expected, int) and section["level"] != expected:
            nested_bindings.setdefault(rid, []).append(section["order"])
            continue
        row = roles[rid]
        row["bound"] = True
        row["sections"].append({
            "order": section["order"], "observed_label": section["observed_label"],
            "line_start": section["line_start"], "line_end": section["line_end"],
            "matched_via": binding.get("matched_via"), "matched_alias": binding.get("matched_alias"),
            "confidence": binding.get("confidence"),
            "words": section["words_including_subsections"],
            "prose_words": section["prose_words_including_subsections"],
            "own_words": section["own_words"], "list_items": section["list_items"],
            "own_list_items": section["own_list_items"],
            "subheadings": section["subheadings"],
        })
        row["words"] += section["words_including_subsections"]
        row["prose_words"] += section["prose_words_including_subsections"]
        row["list_items"] += section["list_items"]
        row["table_rows"] += section["table_rows"]
        row["code_blocks"] += section["code_blocks"]
        row["visuals"] = sorted(set(row["visuals"]) | set(section["visuals"]))
        row["callout_divs"] = sorted(set(row["callout_divs"]) | set(section["callout_divs"]))

    # INSTANCE counting. A role bound to one heading may still carry SEVERAL instances of its move: the
    # produced corpus puts two worked examples under one "Worked examples" heading as sub-sections that
    # repeat the role's own label. Counting the heading alone would report one worked example where a
    # reader sees two, and counting every sub-heading would report a worked example for every paragraph
    # break. The rule is narrow and label-driven: a deeper heading INSIDE the bound span that matches the
    # SAME role's accepted labels is another instance of it; otherwise the section itself is the instance.
    role_records = {str(r.get("role_id")): r for r in (profile.get("structural_roles") or [])
                    if isinstance(r, dict) and r.get("role_id")}
    default_mode, default_seps = pev._match_policy(profile)
    for rid, row in roles.items():
        if not row["bound"]:
            continue
        role = role_records.get(rid) or {}
        labels = list(role.get("accepted_labels") or [])
        if role.get("preferred_label") and role["preferred_label"] not in labels:
            labels.append(role["preferred_label"])
        mode = role.get("match_mode") or default_mode
        seps = tuple(role.get("prefix_separators") or default_seps)
        anchors = {str(a) for a in (role.get("accepted_anchors") or [])}
        total = 0
        claimed = set()
        for section in row["sections"]:
            nested = 0
            for order in section["subheadings"]:
                sub = by_order.get(order)
                if sub is None or order in claimed:
                    continue
                if any(pa.label_matches(sub["observed_label"], cand, mode, seps) for cand in labels) \
                        or (sub.get("anchor") and sub["anchor"] in anchors):
                    nested += 1
                    claimed.add(order)
            section["instances"] = nested or 1
            section["nested_instance_orders"] = sorted(o for o in section["subheadings"] if o in claimed)
            total += section["instances"]
        row["instances"] = total
        row["nested_bindings_folded_in"] = sorted(nested_bindings.get(rid, []))

    functions_view = {}
    for fn in FUNCTIONS:
        members = [r for r in roles.values() if r["instructional_function"] == fn]
        if not members:
            continue
        bound = [r for r in members if r["bound"]]
        functions_view[fn] = {
            "declared_by_profile": True,
            "roles": sorted(r["role_id"] for r in members),
            "bound_roles": sorted(r["role_id"] for r in bound),
            "status": EVIDENCE_OBSERVED if bound else EVIDENCE_ABSENT,
            "applicability": _strongest_applicability(members),
            "instances": sum(r["instances"] for r in bound),
            "items": sum(r["list_items"] for r in bound),
            "words": sum(r["words"] for r in bound),
            "prose_words": sum(r["prose_words"] for r in bound),
            "visuals": sorted({v for r in bound for v in r["visuals"]}),
            "code_blocks": sum(r["code_blocks"] for r in bound),
            "itemised": fn in ITEMISED_FUNCTIONS,
            "evidence_lines": [s["line_start"] for r in bound for s in r["sections"]],
        }
        if not bound:
            functions_view[fn]["reason"] = (
                "no heading on the artifact matched any accepted label or anchor of role(s) %s"
                % ", ".join(sorted(r["role_id"] for r in members)))

    return {
        "profile_id": pev.profile_id(profile),
        "variant_id": variant_id,
        "variant_resolution": resolution.get("resolution"),
        "variant_candidates": resolution.get("candidates") or [],
        "variant_refused": resolution.get("refused_variants") or [],
        "role_sequence": [b["normalized_role"] for b in bindings if b.get("normalized_role")],
        "roles": roles,
        "functions": functions_view,
        "ambiguous_headings": ambiguous,
        "unmatched_headings": [b["observed_label"] for b in bindings
                               if b.get("confidence") == "unmatched"],
        "undeclared_functions": undeclared_functions(profile),
    }


def _strongest_applicability(members):
    """The strongest applicability among the roles that share one function."""
    best, best_rank = None, -1
    for r in members:
        rank = pev.APPLICABILITY_RANK.get(r["applicability"], 0)
        if rank > best_rank:
            best, best_rank = r["applicability"], rank
    return best


# =====================================================================================================
# Corpus-scoped observation (cross-week consistency)
# =====================================================================================================
def observe_corpus(root, rel_paths, profile=None, **kw):
    """Observe several artifacts of one course and record their SHAPE AGREEMENT.

    Cross-week consistency is the one recovered property a single page cannot exhibit: it is a statement
    about a COURSE, and it is observable only over a corpus. A consumer given ONE page must therefore report
    it unevaluated rather than passed, which is why this function exists separately.

    THE BASIS MATTERS AND IS DECLARED. Grouping weeks by their raw heading labels fragments any real course
    whose section titles carry a per-week topic suffix — the produced corpus does exactly that ("Worked
    example - transforming e^{at} ..."), so a label basis reports fifteen different shapes for a course that
    a reader experiences as one shape fifteen times. Where a PROFILE is supplied, agreement is therefore
    computed over the bound ROLE SEQUENCE, which is suffix-independent by construction. Where none is
    supplied, the label basis is used and `shape_basis` says so, so nobody reads a fragmented grouping as
    evidence of drift.
    """
    observations = []
    for rel in rel_paths:
        observations.append(observe_instructional_file(root, rel, **kw))

    shape_basis = "role_sequence" if profile else "normalized_level_2_labels"
    shapes, projections = {}, {}
    for obs in observations:
        path = obs["provenance"]["artifact_path"]
        if profile:
            proj = project_roles(obs, profile)
            projections[path] = proj
            key = tuple(proj["role_sequence"])
        else:
            key = tuple(h["normalized_label"] for h in (obs["structural"].get("headings") or [])
                        if h["level"] == 2)
        shapes.setdefault(key, []).append(path)

    counts = [obs["extent"]["level_2_section_count"] for obs in observations]
    words = [obs["extent"]["prose_words"] for obs in observations]
    visuals = [obs["visuals"]["counts"]["counted_visuals"] for obs in observations]
    modal = max(shapes.items(), key=lambda kv: (len(kv[1]), -len(kv[0])))[0] if shapes else ()
    modal_set = set(modal)
    divergences = []
    for key, paths in shapes.items():
        if key == modal:
            continue
        for path in sorted(paths):
            divergences.append({
                "artifact": path,
                "missing_from_modal_shape": sorted(modal_set - set(key)),
                "extra_beyond_modal_shape": sorted(set(key) - modal_set),
                "beat_count": len(key),
            })
    count_modal = max(set(counts), key=counts.count) if counts else None
    return {
        "observation_schema": "page_instructional_corpus_observation",
        "observation_version": OBSERVATION_VERSION,
        "artifact_count": len(observations),
        "observations": observations,
        "shape_basis": shape_basis,
        "shape_basis_note": (
            "agreement computed over profile-bound semantic roles; per-week heading suffixes cannot "
            "fragment a group" if profile else
            "agreement computed over raw normalized level-2 labels because no anatomy profile was "
            "supplied; a course whose headings carry per-week topic suffixes will fragment here, and that "
            "fragmentation is NOT evidence of structural drift"),
        "shape_groups": [{"beats": list(k), "artifacts": sorted(v)} for k, v in
                         sorted(shapes.items(), key=lambda kv: (-len(kv[1]), kv[0]))],
        "modal_shape": list(modal),
        "conforming_artifacts": sorted(shapes.get(modal, [])),
        "divergent_artifacts": sorted(d["artifact"] for d in divergences),
        "divergences": sorted(divergences, key=lambda d: d["artifact"]),
        "level_2_section_counts": counts,
        "modal_level_2_section_count": count_modal,
        "level_2_count_agreement": (
            sum(1 for c in counts if c == count_modal) / float(len(counts))) if counts else None,
        "prose_words": words,
        "counted_visuals": visuals,
        "extent_range": [min(words), max(words)] if words else None,
        "visual_range": [min(visuals), max(visuals)] if visuals else None,
        "profile_id": pev.profile_id(profile) if profile else None,
        "role_projections": projections,
    }


# =====================================================================================================
# generic-code purity evidence
# =====================================================================================================
def family_specific_tokens(path=None, root=None):
    """Return the course-family-specific tokens found in THIS module (empty = generic).

    Delegates to the structural observer's guard so there is one definition of "course-agnostic" across the
    observation layer. The focused validator asserts this returns [] — a course id, a section label, or a
    family role identifier hard-coded here would mean the observer had stopped being reusable, which is the
    exact failure that made v2's page checks unportable.
    """
    return pa.family_specific_tokens(path or os.path.abspath(__file__), root)


def main(argv=None):
    """Read-only CLI: observe one artifact and print the observation as YAML. Writes nothing."""
    import argparse
    import yaml
    ap = argparse.ArgumentParser(description="Observe one course artifact (read-only).")
    ap.add_argument("--root", required=True, help="the declared artifact root")
    ap.add_argument("--path", required=True, help="artifact path relative to --root")
    ap.add_argument("--no-asset-probe", action="store_true",
                    help="pure text observation; local-asset existence is reported not_evaluated")
    a = ap.parse_args(argv)
    obs = observe_instructional_file(a.root, a.path, probe_assets=not a.no_asset_probe)
    print(yaml.safe_dump(obs, sort_keys=False, allow_unicode=True, width=120))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
