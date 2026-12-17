#!/usr/bin/env python3
"""check:course_draft_public_separation — no machine/governance terminology on a student-visible surface.

Course Draft kernel v0.2 (decisions/authoring/course_draft_kernel_v02.yml): student-visible QMD and
rendered pages must not carry AW-2, grant or ledger identifiers, hashes or _state paths,
model_drafted_under_grant, grantor/approver names, receipt terminology, or internal candidate/governance
explanations. Complete provenance lives in PRIVATE sidecars and receipts (the draft's own _state), which
this check deliberately does not scan. Human-readable "draft" labeling is acceptable and is not matched.

The vocabulary is CLOSED and literal: identifiers, machine terms, and phrase forms — never bare everyday
words ("grant", "ledger", "receipt" alone are course-content words a finance or accounting course may
legitimately teach). Evidence, not certification: a clean scan is lexical evidence, and the genuinely
ambiguous boundary call stays human-reserved. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _key_free_draft_safety import normalize_visible_text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_public_separation"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_fixtures")

# The closed machine/governance vocabulary. Each entry is (compiled pattern, what it names). Patterns are
# deliberately identifier- and phrase-shaped so ordinary teaching prose cannot collide with them.
GOVERNANCE_TERMS = (
    (re.compile(r"\bAW-?2\b"), "the AW-2 path identifier"),
    (re.compile(r"model[\s_‐-―-]?drafted", re.I), "the model-drafted provenance label"),
    (re.compile(r"\bdrafted[\s_-]under[\s_-](grant|approval)\b", re.I), "a drafting-provenance phrase"),
    (re.compile(r"\bcpg-[a-z0-9][a-z0-9-]{2,}\b", re.I), "a course-production grant identifier"),
    (re.compile(r"\bcda-[a-z0-9][a-z0-9-]{2,}\b", re.I), "a course-draft approval identifier"),
    (re.compile(r"\b[0-9a-f]{40,64}\b", re.I), "a content hash"),
    (re.compile(r"\bsha-?256\b", re.I), "hash terminology"),
    (re.compile(r"_state[/\\]"), "an internal _state path"),
    (re.compile(r"\bgrant_exercises\b"), "the grant-exercise ledger path"),
    (re.compile(r"\bapproval_exercises\b"), "the approval-exercise ledger path"),
    (re.compile(r"\b(exercise|grant|approval)\s+ledger\b", re.I), "ledger terminology"),
    (re.compile(r"\bboundary\s+witness\b", re.I), "boundary-witness terminology"),
    (re.compile(r"\b(production|runtime|approval)\s+receipt\b", re.I), "receipt terminology"),
    (re.compile(r"\bcourse\s+production\s+grant\b", re.I), "grant terminology"),
    (re.compile(r"\bsingle-?use\s+grant\b", re.I), "grant terminology"),
    (re.compile(r"\bgrants?_no_authority\b"), "the negative-authority block name"),
    (re.compile(r"\bchain_sha256\b"), "the ledger chain field name"),
    (re.compile(r"\brunnable_verdict\b"), "the grant-verdict seam name"),
    (re.compile(r"\b(charter|canonical|plan|source)\s+digest\b", re.I), "digest terminology"),
    (re.compile(r"\bdraft\s+candidate\b", re.I), "internal candidate vocabulary"),
    (re.compile(r"\bwrite\s+boundary\b", re.I), "write-boundary terminology"),
    (re.compile(r"\bhuman[\s_-]reserved\b", re.I), "internal governance vocabulary"),
    (re.compile(r"\brelease[\s_-]ready\b", re.I), "internal governance vocabulary"),
)

# Student-visible surfaces below a draft course root: authored/composed source pages, the emitted site
# configuration, and (when present) the rendered site. The draft's own private state is DELIBERATELY not
# scanned — that is where complete provenance is supposed to live.
_PRIVATE_PARTS = {"_state", ".quarto", "_freeze", ".git"}

# Markers that render to nothing and would otherwise split a prohibited term in the bytes.
EMPHASIS_RX = re.compile(r"[*`~​‌‍﻿]+")

# Student DOWNLOADS (the instructional-lab family, active since 2026-09-26) are student-visible too: plain-text R, CSV,
# Quarto and TeX sources a student opens and runs. They are scanned staged and rendered alike. No notes-only
# draft carries any of these suffixes, so its scan is unchanged.
DOWNLOAD_SUFFIXES = (".R", ".r", ".csv", ".tex", ".bib")


def scan_text(text, forbidden_names=()):
    """Every (what, matched) governance hit in one student-visible text. Empty list = clean.

    Scanned RAW and NORMALIZED: normalize_visible_text collapses the markdown emphasis, entities, and
    separator tricks that would otherwise split a prohibited term into two innocuous halves while a
    student still reads it whole. The shared normalizer is the repository's one anti-obfuscation aid,
    reused here rather than re-implemented.
    """
    hits = []
    raw = str(text or "")
    normalized = normalize_visible_text(raw)
    # Emphasis and code markers render to nothing, so `model_*drafted*_under_grant` reads whole on the
    # page while splitting the term in the bytes. They are removed for a third pass; underscores are
    # KEPT, because they carry meaning in the terms themselves (`_state/`, `model_drafted`) and
    # intraword underscores do not emphasize in Pandoc anyway.
    # Stripped from the RAW text as well as the normalized one: the shared normalizer turns
    # underscores into separators, which is right for label scanning but erases exactly the
    # underscores these terms are made of (`_state/`, `model_drafted`).
    unemphasized_raw = EMPHASIS_RX.sub("", raw)
    unemphasized = EMPHASIS_RX.sub("", normalized)
    variants = (raw, normalized, unemphasized_raw, unemphasized, " ".join(unemphasized.split()))
    for pattern, what in GOVERNANCE_TERMS:
        for variant in variants:
            m = pattern.search(variant)
            if m:
                hits.append((what, m.group(0)))
                break
    for name in forbidden_names:
        cleaned = str(name or "").strip()
        if not cleaned:
            continue
        pattern = r"\b%s\b" % re.escape(cleaned)
        if any(re.search(pattern, variant, re.I) for variant in variants):
            hits.append(("a grantor/approver/recorder name", cleaned))
    return hits


def _visible_files(root, include_rendered=True):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_parts = set(os.path.relpath(dirpath, root).replace("\\", "/").split("/"))
        if rel_parts & _PRIVATE_PARTS:
            dirnames[:] = []
            continue
        if "_site" in rel_parts and not include_rendered:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in _PRIVATE_PARTS
                       and (include_rendered or d != "_site")]
        for name in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace("\\", "/")
            in_site = rel.startswith("_site/")
            # .svg is student-visible: its <text>/<title>/<desc> is read on the page, so it is
            # scanned exactly like prose, in the staged tree and in the rendered site alike.
            if name.endswith((".qmd", ".svg") + DOWNLOAD_SUFFIXES) and not in_site:
                out.append(rel)
            elif name == "_quarto.yml" and not in_site:
                out.append(rel)
            elif in_site and name.endswith((".html", ".txt", ".xml", ".json", ".svg", ".qmd")
                                           + DOWNLOAD_SUFFIXES):
                out.append(rel)
    return out


def validate_tree(root, forbidden_names=(), include_rendered=True):
    """Scan every student-visible file below a draft course root. Returns error strings."""
    errors = []
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        return ["course root does not exist: %s" % root]
    for rel in _visible_files(root, include_rendered=include_rendered):
        try:
            with io.open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            errors.append("%s: unreadable student-visible file (%s)" % (rel, exc))
            continue
        if rel == "_quarto.yml":
            # The ONE admitted machine form: the render exclusion that keeps the private state out of
            # the rendered site. Everything else in the config is scanned unchanged.
            text = text.replace("!_state/", "")
        for what, matched in scan_text(text, forbidden_names=forbidden_names):
            errors.append("%s: student-visible surface carries %s: %r" % (rel, what, matched))
    return errors


def self_test():
    errs = []
    clean = ("# Week 3 — Sampling distributions\n\nThis draft page teaches the sampling distribution "
             "of the mean, with a worked example and low-stakes practice. The LMS remains authoritative "
             "for section logistics and graded details. See the [syllabus](../syllabus.qmd).\n")
    if scan_text(clean):
        errs.append("clean instructional prose was flagged: %s" % scan_text(clean))
    ordinary = "The federal grant program's general ledger shows each receipt as a separate row."
    if scan_text(ordinary):
        errs.append("ordinary course prose using everyday words was flagged: %s" % scan_text(ordinary))
    planted = {
        "AW-2 candidate": "the AW-2 path identifier",
        "model_drafted_under_grant": "the model-drafted provenance label",
        "grant cpg-2026-08-05-math-21003-f26-001 spent": "a course-production grant identifier",
        "approval cda-2026-08-05-demo-001": "a course-draft approval identifier",
        "digest 0f4b6c1d2e3a4b5c6d7e8f901234567890abcdef0123456789abcdef01234567": "a content hash",
        "recorded sha256 evidence": "hash terminology",
        "see _state/authoring/production_receipt.yml": "an internal _state path",
        "the exercise ledger settled": "ledger terminology",
        "the production receipt records it": "receipt terminology",
        "this is a draft candidate": "internal candidate vocabulary",
        "correctness stays human-reserved": "internal governance vocabulary",
    }
    for text, expected in planted.items():
        hits = scan_text(text)
        if not any(expected == what for what, _m in hits):
            errs.append("planted %r was not flagged as %s (got %s)" % (text, expected, hits))
    named = scan_text("Course notes prepared with help from Pat Q. Approver.",
                      forbidden_names=("Pat Q. Approver",))
    if not named:
        errs.append("a forbidden approver name was not flagged")
    bad = sorted(glob.glob(os.path.join(FIXTURES, "bundle", "pages", "*governance*bad*.qmd")))
    if not bad:
        errs.append("self-test found no governance-term bad fixture page")
    for path in bad:
        with io.open(path, encoding="utf-8") as fh:
            if not scan_text(fh.read()):
                errs.append("bad fixture %s was NOT flagged" % os.path.basename(path))
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--course-root", help="a draft course root whose student-visible surfaces to scan")
    ap.add_argument("--path", help="one student-visible file to scan")
    ap.add_argument("--forbid-name", action="append", default=[],
                    help="a grantor/approver/recorder name that may not appear (repeatable)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    if a.course_root:
        errs += validate_tree(a.course_root, forbidden_names=tuple(a.forbid_name))
    if a.path:
        with io.open(a.path, encoding="utf-8", errors="replace") as fh:
            for what, matched in scan_text(fh.read(), forbidden_names=tuple(a.forbid_name)):
                errs.append("%s: student-visible surface carries %s: %r" % (a.path, what, matched))
    if not a.self_test and not a.course_root and not a.path:
        errs.append("nothing to scan: pass --course-root, --path, or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
