#!/usr/bin/env python3
"""curriculum-agent-v3 — materialize the PAGE-OBSERVATION BENCHMARK cases.

One reference artifact, a declared mutation per damaged case, and a materializer that applies them into
off-mirror scratch. The point of the indirection is auditability: a damaged benchmark that differs from the
strong reference by a NAMED mutation can be verified by a reader, whereas eight hand-retyped near-copies
cannot — nobody could tell whether a case failed from the damage under test or from an unrelated slip.

The mutation vocabulary is closed and deliberately small. Every operation is a deletion or a declared
insertion over the reference text; nothing here generates instructional content, and nothing here writes
inside the repository.

    delete_section              remove an H2 heading and everything up to the next H2
    delete_figure              remove one figure construct by its anchor, optionally with the callout after it
    delete_callout_after_figure remove only the explanatory callout that follows a figure
    delete_asset               remove a materialized asset file (source keeps referencing it)
    insert_lines               insert declared lines after the first line matching a regex
    keep_prose_fraction        drop trailing PROSE paragraphs per section, preserving headings, lists,
                               figures, callouts, and code fences

Read-only with respect to the repository: the reference artifact and its assets are COPIED into a caller-
supplied scratch directory and every mutation is applied to the copy.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
import shutil

import yaml

import _scratch  # the shared scratch allocator's root resolution (its importers put scripts/ on the path)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCHDIR = os.path.join(ROOT, "examples", "page_observation_benchmarks")
CASES_FILE = os.path.join(BENCHDIR, "benchmark_cases.yml")

_H2_RE = re.compile(r"^##\s+(?!#)(.*?)\s*$")
_IMG_START_RE = re.compile(r"^!\[")
# The same multi-line image grammar scripts/_artifact_observation.py uses, so a figure the observer sees as
# one construct is the construct this materializer deletes or preserves as a unit.
_MD_IMAGE_SPAN_RE = re.compile(
    r"!\[(?P<alt>[^\]]*)\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)(?P<attrs>\{[^}]*\})?", re.S)
_CALLOUT_OPEN_RE = re.compile(r"^:::+\s*\{?\s*\.")
_CLOSE_RE = re.compile(r"^:::+\s*$")
_FENCE_RE = re.compile(r"^(```+|~~~+)")
_LIST_RE = re.compile(r"^\s{0,7}(?:[-*+]|\d{1,3}[.)])\s+\S")
_TABLE_RE = re.compile(r"^\s*\|")
_COMMENT_OPEN_RE = re.compile(r"^<!--")
_COMMENT_CLOSE_RE = re.compile(r"-->")


class BenchmarkError(Exception):
    """A benchmark case that cannot be materialized as declared — always fatal, never skipped."""


def load_cases(path=None):
    with open(path or CASES_FILE, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _norm(text):
    return re.sub(r"\s+", " ", str(text or "")).strip().casefold().rstrip(" .:;,")


# =====================================================================================================
# block segmentation
# =====================================================================================================
def _blocks(lines):
    """Segment lines into typed blocks: (kind, start, end_exclusive).

    Kinds: `heading`, `fence`, `callout`, `figure`, `list`, `table`, `comment`, `prose`, `blank`.
    A figure block runs from the `![` line to the line whose bracket/paren nesting closes, because the
    produced style wraps figure captions and alt text across several lines.
    """
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            out.append(("blank", i, i + 1))
            i += 1
            continue
        if _H2_RE.match(line) or line.startswith("#"):
            out.append(("heading", i, i + 1))
            i += 1
            continue
        if _COMMENT_OPEN_RE.match(line):
            j = i
            while j < n and not _COMMENT_CLOSE_RE.search(lines[j]):
                j += 1
            out.append(("comment", i, min(j + 1, n)))
            i = min(j + 1, n)
            continue
        m = _FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            j = i + 1
            while j < n and not (lines[j].startswith(marker[0] * 3) and not lines[j].strip().startswith(marker + "{")):
                j += 1
            out.append(("fence", i, min(j + 1, n)))
            i = min(j + 1, n)
            continue
        if _CALLOUT_OPEN_RE.match(line):
            j = i + 1
            while j < n and not _CLOSE_RE.match(lines[j]):
                j += 1
            out.append(("callout", i, min(j + 1, n)))
            i = min(j + 1, n)
            continue
        if _IMG_START_RE.match(line):
            # A figure construct routinely wraps its caption and its attribute block across several lines in
            # the produced style, so the span is found by matching the SAME multi-line image grammar the
            # observer uses rather than by counting brackets. Getting this wrong silently turns a figure into
            # prose, which would let the thinning mutation delete figures it was supposed to preserve.
            blob = "\n".join(lines[i:])
            m = _MD_IMAGE_SPAN_RE.match(blob)
            span = blob[:m.end()].count("\n") + 1 if m else 1
            out.append(("figure", i, min(i + span, n)))
            i = min(i + span, n)
            continue
        if _LIST_RE.match(line):
            j = i
            while j < n and (lines[j].strip() and (_LIST_RE.match(lines[j]) or lines[j].startswith("  "))):
                j += 1
            out.append(("list", i, j))
            i = j
            continue
        if _TABLE_RE.match(line):
            j = i
            while j < n and _TABLE_RE.match(lines[j]):
                j += 1
            out.append(("table", i, j))
            i = j
            continue
        j = i
        while j < n and lines[j].strip() and not (
                _H2_RE.match(lines[j]) or lines[j].startswith("#") or _FENCE_RE.match(lines[j])
                or _CALLOUT_OPEN_RE.match(lines[j]) or _IMG_START_RE.match(lines[j])
                or _LIST_RE.match(lines[j]) or _TABLE_RE.match(lines[j])):
            j += 1
        out.append(("prose", i, max(j, i + 1)))
        i = max(j, i + 1)
    return out


def _front_matter_end(lines):
    if not lines or lines[0].strip() != "---":
        return 0
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            return i + 1
    return 0


# =====================================================================================================
# mutations
# =====================================================================================================
def _op_delete_section(lines, op):
    label = op.get("label")
    target = _norm(label)
    start = None
    for i, line in enumerate(lines):
        m = _H2_RE.match(line)
        if m and _norm(m.group(1)) == target:
            start = i
            break
    if start is None:
        raise BenchmarkError("delete_section: no H2 section matching %r in the reference artifact" % label)
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if _H2_RE.match(lines[j]):
            end = j
            break
    return lines[:start] + lines[end:]


def _figure_span(lines, visual_id):
    for kind, a, b in _blocks(lines):
        if kind != "figure":
            continue
        blob = "\n".join(lines[a:b])
        if ("#" + visual_id) in blob or ("{#" + visual_id + "}") in blob:
            return a, b
    raise BenchmarkError("no figure construct carrying anchor %r in the reference artifact" % visual_id)


def _callout_after(lines, index):
    """The first callout block starting at or after `index`, skipping blanks only."""
    for kind, a, b in _blocks(lines):
        if a < index:
            continue
        if kind == "blank":
            continue
        return (a, b) if kind == "callout" else None
    return None


def _op_delete_figure(lines, op):
    a, b = _figure_span(lines, op["visual_id"])
    end = b
    if op.get("with_following_callout"):
        span = _callout_after(lines, b)
        if span is None:
            raise BenchmarkError("delete_figure(with_following_callout) found no callout after figure %r"
                                 % op["visual_id"])
        end = span[1]
    return lines[:a] + lines[end:]


def _op_delete_callout_after_figure(lines, op):
    _a, b = _figure_span(lines, op["visual_id"])
    span = _callout_after(lines, b)
    if span is None:
        raise BenchmarkError("delete_callout_after_figure found no callout after figure %r" % op["visual_id"])
    return lines[:span[0]] + lines[span[1]:]


def _op_isolate_figure(lines, op):
    """Strip the content blocks immediately before and after a figure, leaving it with no adjacent carrier.

    Deleting only the callout after a figure is NOT enough to create a "visual without interpretation" case,
    and finding that out is itself evidence the detector is sound: the produced style surrounds a figure with
    explanatory prose on both sides, so removing the callout leaves the prose, and the observer correctly
    still reports a carrier. A genuine no-interpretation case has to isolate the figure on both sides.
    """
    a, b = _figure_span(lines, op["visual_id"])
    before, after = int(op.get("before", 0)), int(op.get("after", 0))
    blocks = _blocks(lines)
    drop = set()
    if after:
        taken = 0
        for kind, s, e in blocks:
            if s < b or kind == "blank":
                continue
            if taken >= after:
                break
            drop.update(range(s, e))
            taken += 1
    if before:
        taken = 0
        for kind, s, e in reversed(blocks):
            if e > a or kind == "blank":
                continue
            if taken >= before:
                break
            drop.update(range(s, e))
            taken += 1
    if not drop:
        raise BenchmarkError("isolate_figure(%r) found no adjacent block to remove" % op["visual_id"])
    return [ln for i, ln in enumerate(lines) if i not in drop]


def _op_insert_lines(lines, op):
    pat = re.compile(op["after_regex"])
    for i, line in enumerate(lines):
        if pat.search(line):
            return lines[:i + 1] + list(op.get("lines") or []) + lines[i + 1:]
    raise BenchmarkError("insert_lines: no line matching %r" % op["after_regex"])


def _op_keep_prose_fraction(lines, op):
    """Drop trailing PROSE paragraphs per H2 section, keeping structure intact.

    Headings, lists, figures, callouts, tables, code fences, and the front matter are preserved exactly, so
    the mutation changes EXTENT and nothing else. That isolation is what makes the thinned case a test of
    substance rather than a test of everything at once.
    """
    fraction = float(op.get("fraction", 0.25))
    fm_end = _front_matter_end(lines)
    head, body = lines[:fm_end], lines[fm_end:]
    blocks = _blocks(body)
    # group blocks by the section they belong to
    sections, current = [], []
    for blk in blocks:
        if blk[0] == "heading" and _H2_RE.match(body[blk[1]]):
            if current:
                sections.append(current)
            current = [blk]
        else:
            current.append(blk)
    if current:
        sections.append(current)
    keep = [True] * len(body)
    for section in sections:
        prose = [blk for blk in section if blk[0] == "prose"]
        if len(prose) <= 1:
            continue
        n_keep = max(1, int(math.ceil(len(prose) * fraction)))
        for blk in prose[n_keep:]:
            for i in range(blk[1], blk[2]):
                keep[i] = False
    return head + [ln for i, ln in enumerate(body) if keep[i]]


_OPS = {
    "delete_section": _op_delete_section,
    "delete_figure": _op_delete_figure,
    "delete_callout_after_figure": _op_delete_callout_after_figure,
    "isolate_figure": _op_isolate_figure,
    "insert_lines": _op_insert_lines,
    "keep_prose_fraction": _op_keep_prose_fraction,
}


def _digest(text):
    t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def materialize(case, scratch_dir, cases=None, bench_dir=None):
    """Materialize ONE case into `scratch_dir`. Returns (root, rel_path, declared_plan).

    `scratch_dir` must be supplied by the caller and must be outside the repository: these benchmarks write
    mutated copies, and writing them into the repo would put generated artifacts beside the reference one.
    """
    cases = cases or load_cases()
    bench = bench_dir or BENCHDIR
    rel = cases.get("reference_artifact") or "strong_weekly_note.qmd"
    assets_dir = cases.get("reference_assets_dir") or "assets"

    os.makedirs(scratch_dir, exist_ok=True)
    src_assets = os.path.join(bench, assets_dir)
    dst_assets = os.path.join(scratch_dir, assets_dir)
    # Copy asset FILES individually and overwrite in place. A rmtree/copytree cycle is the obvious way to
    # write this and it is unreliable here: on Windows a directory that a previous run touched can still be
    # held open, and the tree removal fails with an access error that has nothing to do with the benchmark.
    # Per-file overwrite is idempotent and needs no directory deletion at all.
    os.makedirs(dst_assets, exist_ok=True)
    if os.path.isdir(src_assets):
        for name in sorted(os.listdir(src_assets)):
            src = os.path.join(src_assets, name)
            if os.path.isfile(src):
                shutil.copyfile(src, os.path.join(dst_assets, name))

    with open(os.path.join(bench, rel), encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    deleted_assets = []
    for op in (case.get("mutations") or []):
        name = op.get("op")
        if name == "delete_asset":
            path = os.path.join(scratch_dir, *str(op["path"]).split("/"))
            if not os.path.isfile(path):
                raise BenchmarkError("delete_asset: %s is not present to delete" % op["path"])
            os.remove(path)
            deleted_assets.append(op["path"])
            continue
        if name not in _OPS:
            raise BenchmarkError("unknown benchmark mutation op %r (governed ops: %s)"
                                 % (name, sorted(list(_OPS) + ["delete_asset"])))
        lines = _OPS[name](lines, op)

    text = "\n".join(lines) + "\n"
    out_rel = "%s.qmd" % case["case_id"]
    with open(os.path.join(scratch_dir, out_rel), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)

    # ---- the declared side ----
    plan = dict(cases.get("reference_plan") or {})
    for key, val in (case.get("plan_overrides") or {}).items():
        plan[key] = val
    # AUTO / STALE digest substitution. A record that must legitimately match this artifact gets the
    # artifact's real digest; a record that must read STALE gets one that is deliberately wrong. Writing
    # either by hand would make the fixture break on any whitespace edit for the wrong reason.
    record = plan.get("executable_claims_evidence")
    if isinstance(record, dict):
        record = dict(record)
        declared_digest = str(record.get("source_digest") or "")
        if declared_digest == "AUTO_DIGEST":
            record["source_digest"] = _digest(text)
        elif declared_digest == "STALE_DIGEST":
            record["source_digest"] = _digest(text + "\n<!-- a later edit this record never saw -->\n")
        plan["executable_claims_evidence"] = record
    if deleted_assets:
        plan["_benchmark_deleted_assets"] = deleted_assets
    return scratch_dir, out_rel, plan


def scratch_root():
    """The off-mirror scratch root these benchmarks materialize into: `page-observation-benchmarks` under the root
    scripts/_scratch.py resolves (CURRICULUM_AGENT_V3_SCRATCH, which the runner gives each tool its own value of;
    else the machine's `.scratch-root` file; else `curriculum-agent-v3-scratch` in the system temp), which refuses a
    root inside the repository or inside a synced mirror. Until CURR-PDF-TOOLS-AND-SCRATCH-V01-001 this read
    CURRICULUM_V3_SCRATCH, which the runner does not set, so an inherited value sent every tool's copies into one
    shared folder outside its world.

    Deliberately NOT inside the repository and not inside the Drive-mirrored tree: a mutated copy of a
    fixture is generated evidence, and the repository holds the reference artifact only.
    """
    return os.path.join(str(_scratch.scratch_root()), "page-observation-benchmarks")
