#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only RENDERED pagination / layout check (Tranche 5C2b). Evidence, not
certification. Exit 0 = clean. Writes nothing (the --render generator is a SEPARATE mode).

It reconciles PAGE-LEVEL / POSITIONAL evidence extracted from an ACTUAL rendered PDF (page assignment + reading
order of layout sentinels, via _pdf_render over plain pdftotext) — NOT source macros, NOT declared page counts,
NOT successful compilation alone. It verifies, over the one constant synthetic body rendered through each private
assessment_pdf_style: the prompt heading is retained with its content; the response label is retained with its
response area; the code and table blocks are not split across a page break; a private-review PDF carries its
required draft marking; and the body is byte-identical across styles (no body-content hash drift). A
missing/unreadable/malformed render, or a claim backed only by source/page-count, fails closed. It certifies NO
correctness, accessibility, student-final readiness, LMS readiness, or release.

Self-tests over examples/assessment_pdf_fixtures/rendered/*.yml (rendered from real pdflatex renders by
`--render`) + a live render smoke when the toolchain is present.
"""
import glob
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _pdf_render as r  # noqa: E402  the shared fixture render + page-extraction path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERED = os.path.join(ROOT, "examples", "assessment_pdf_fixtures", "rendered")
TP = os.path.join(ROOT, "template_profiles")
CHECK_KEY = "pdf_pagination_layout"

STYLES = [
    ("assessment_pdf_style.department_standard.yml", "department_standard"),
    ("assessment_pdf_style.compact_exam.yml", "compact_exam"),
    ("assessment_pdf_style.guided_worksheet_lab.yml", "guided_worksheet_lab"),
    ("assessment_pdf_style.analytic_brief.yml", "analytic_brief"),
]


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate(ev, private_review=True):
    """Verify layout claims over page-level evidence {n_pages, sentinels:{TOKEN:{page,order}}} from a rendered PDF."""
    errs = []
    if not isinstance(ev, dict) or not ev.get("sentinels"):
        return ["rendered PDF evidence missing/unreadable/malformed — no page-level sentinel evidence "
                "(successful compilation / source macros / page counts are insufficient)"]
    s = ev["sentinels"]
    missing = [t for t in r.BODY_SENTINELS if t not in s]
    if missing:
        return ["rendered PDF is malformed/incomplete — missing body element(s) %s" % missing]

    # prompt heading retained WITH its content (same page) and above it (reading order)
    if s["SENTPHEAD"]["page"] != s["SENTPBODY"]["page"]:
        errs.append("orphaned prompt heading — heading (SENTPHEAD p%d) separated from its content (SENTPBODY p%d)"
                    % (s["SENTPHEAD"]["page"], s["SENTPBODY"]["page"]))
    elif s["SENTPHEAD"]["order"] > s["SENTPBODY"]["order"]:
        errs.append("prompt heading is not above its content in reading order (SENTPHEAD after SENTPBODY on p%d)"
                    % s["SENTPHEAD"]["page"])
    # response label retained WITH its response area
    if s["SENTRLABEL"]["page"] != s["SENTRAREA"]["page"]:
        errs.append("response label separated from its response area (SENTRLABEL p%d, SENTRAREA p%d)"
                    % (s["SENTRLABEL"]["page"], s["SENTRAREA"]["page"]))
    # code / table blocks not split across a page break
    if s["SENTCODEA"]["page"] != s["SENTCODEB"]["page"]:
        errs.append("code block split across a page break (SENTCODEA p%d, SENTCODEB p%d)"
                    % (s["SENTCODEA"]["page"], s["SENTCODEB"]["page"]))
    if s["SENTTBLA"]["page"] != s["SENTTBLB"]["page"]:
        errs.append("table block split across a page break (SENTTBLA p%d, SENTTBLB p%d)"
                    % (s["SENTTBLA"]["page"], s["SENTTBLB"]["page"]))
    # private-review PDFs must carry the required draft marking
    if private_review and r.CHROME_DRAFT not in s:
        errs.append("private review PDF missing required draft marking (%s absent)" % r.CHROME_DRAFT)
    return errs


def validate_body_hashes(renders):
    """The one constant body must be byte-identical across styles — reject body-content hash drift."""
    errs = []
    hashes = {}
    for e in (renders or []):
        if isinstance(e, dict) and str(e.get("body_hash") or "").strip():
            hashes[str(e.get("style_ref") or e.get("style") or len(hashes))] = str(e["body_hash"]).strip()
    if len(set(hashes.values())) > 1:
        errs.append("body-content hash drift between styles — the constant body must be byte-identical across "
                    "styles: %s" % hashes)
    return errs


def self_test():
    errs = []
    fx = sorted(glob.glob(os.path.join(RENDERED, "*.yml")))
    if not fx:
        return ["no rendered pdf layout-evidence fixtures under examples/assessment_pdf_fixtures/rendered/ "
                "(generate them with: python scripts/check_pdf_pagination.py --render)"]
    clean_hashes = {}
    for p in fx:
        d = _load(p)
        b = os.path.basename(p)
        st = d.get("schema_type")
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if st == "pdf_layout_evidence":
            e = validate(d, d.get("private_review", True))
            if not bad and not e and d.get("body_hash"):
                clean_hashes[b] = d["body_hash"]
        elif st == "pdf_body_hash_case":
            e = validate_body_hashes(d.get("renders") or [])
        else:
            continue
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if not bad and e:
            errs.append("clean fixture %s rejected: %s" % (b, e))
    # cross-fixture: the constant body is byte-identical across every clean style render
    if len(set(clean_hashes.values())) > 1:
        errs.append("body-content hash drift between clean style renders: %s" % clean_hashes)
    # LIVE render smoke (actual rendered-PDF page evidence) when the toolchain is present
    if r.TOOLCHAIN_OK:
        try:
            params, _sid = r.load_style(os.path.join(TP, "assessment_pdf_style.department_standard.yml"))
            ev = r.with_tempdir(lambda d: r.render_and_extract(params, d, draft=True, name="live"))
            le = validate(ev, private_review=True)
            if le:
                errs.append("live department_standard render failed layout inspection: %s" % le)
        except r.RenderError as ex:
            errs.append("live render smoke failed: %s" % ex)
    return errs


# ---------------------------------------------------------------------------------------------------------
# --render : FIXTURE GENERATOR (separate mode; writes rendered evidence). Bounded to the synthetic fixture tree
# + isolated temp output. NOT part of the check gate (checks write nothing).
# ---------------------------------------------------------------------------------------------------------
def _dump(obj, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(obj, f, sort_keys=True, default_flow_style=False, width=100000, allow_unicode=True)


def render_all():
    if not r.TOOLCHAIN_OK:
        raise SystemExit("render requires pdflatex + pdftotext on PATH")
    os.makedirs(RENDERED, exist_ok=True)
    bh = r.body_hash()
    produced = []
    for prof_file, short in STYLES:
        params, style_id = r.load_style(os.path.join(TP, prof_file))
        ev = r.with_tempdir(lambda d: r.render_and_extract(params, d, draft=True, bad=False, name=short))
        rec = {"schema_type": "pdf_layout_evidence", "bad_for": [], "style_ref": style_id,
               "private_review": True, "body_hash": bh, "rendered_by": "pdflatex + pdftotext (fixture render)",
               "n_pages": ev["n_pages"], "sentinels": ev["sentinels"]}
        _dump(rec, os.path.join(RENDERED, "%s.layout_evidence.yml" % short))
        produced.append((short, validate(rec, True)))
    # bad: orphan heading + split code block (body_bad through department_standard)
    params, style_id = r.load_style(os.path.join(TP, "assessment_pdf_style.department_standard.yml"))
    evb = r.with_tempdir(lambda d: r.render_and_extract(params, d, draft=True, bad=True, name="bad"))
    recb = {"schema_type": "pdf_layout_evidence", "bad_for": ["pdf_pagination_layout"],
            "expect_error_contains": "orphaned prompt heading", "style_ref": style_id, "private_review": True,
            "body_hash": r.read_body(bad=True)[1], "rendered_by": "pdflatex + pdftotext (fixture render)",
            "n_pages": evb["n_pages"], "sentinels": evb["sentinels"]}
    _dump(recb, os.path.join(RENDERED, "bad.orphan_split.layout_evidence.yml"))
    # bad: missing draft marking (good body, draft chrome disabled)
    evn = r.with_tempdir(lambda d: r.render_and_extract(params, d, draft=False, bad=False, name="nodraft"))
    recn = {"schema_type": "pdf_layout_evidence", "bad_for": ["pdf_pagination_layout"],
            "expect_error_contains": "missing required draft marking", "style_ref": style_id,
            "private_review": True, "body_hash": bh, "rendered_by": "pdflatex + pdftotext (fixture render)",
            "n_pages": evn["n_pages"], "sentinels": evn["sentinels"]}
    _dump(recn, os.path.join(RENDERED, "bad.missing_draft.layout_evidence.yml"))
    print("rendered evidence written to", RENDERED)
    for short, e in produced:
        print("  %-24s pages=%d layout_errors=%d" % (short, _load(os.path.join(RENDERED, "%s.layout_evidence.yml" % short))["n_pages"], len(e)))
    print("  bad.orphan_split       layout_errors=%d" % len(validate(recb, True)))
    print("  bad.missing_draft      layout_errors=%d" % len(validate(recn, True)))


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args(argv)
    if a.render:
        render_all()
        return 0
    print("check:pdf_pagination_layout (inspects rendered-PDF page-level evidence; executes no assessment computation)")
    if a.path:
        d = _load(a.path)
        errs = validate_body_hashes(d.get("renders") or []) if d.get("schema_type") == "pdf_body_hash_case" \
            else validate(d, d.get("private_review", True))
    else:
        errs = self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
