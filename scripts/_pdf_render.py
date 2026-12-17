#!/usr/bin/env python3
"""curriculum-agent-v3 — FIXTURE-ONLY assessment-PDF render + page-evidence extractor (Tranche 5C2b). NOT a
check (no record) and NOT a production renderer: it renders the ONE constant, synthetic, key-free body
(examples/assessment_pdf_fixtures/body.tex) through a private assessment_pdf_style, into ISOLATED TEMP output,
and extracts PAGE-LEVEL positional evidence from the rendered PDF via plain `pdftotext` (form-feed page split +
reading order). It builds no general PDF generator and inspects no real assessment content.

Shared so the pagination check + the render driver use ONE render + extraction path (no drift). Layout SENTINELS
(uppercase SENT... body tokens + CHR... chrome tokens) are located in the rendered text — this is rendered-PDF
page evidence, never source-macro or page-count inspection.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

import _pdf_programs as pdf_programs  # the one stated way to find pdftotext (its importers put scripts/ on the path)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_pdf_fixtures")
BODY_PATH = os.path.join(FIXDIR, "body.tex")
BODY_BAD_PATH = os.path.join(FIXDIR, "body_bad.tex")

# the layout sentinels the pagination check reconciles (body elements + private-review chrome)
BODY_SENTINELS = ("SENTPHEAD", "SENTPBODY", "SENTRLABEL", "SENTRAREA", "SENTCODEA", "SENTCODEB", "SENTTBLA", "SENTTBLB")
CHROME_DRAFT = "CHRDRAFT"
_SENT_RE = re.compile(r"(SENT[A-Z]+|CHR[A-Z]+)")


class RenderError(Exception):
    pass


def _have(tool):
    return shutil.which(tool) is not None


# THE TOOLCHAIN IS PROBED LAZILY, ONCE (CURR-HARNESS-V1-AUDIT-FIX-001). It used to be computed at import
# (`TOOLCHAIN_OK = ...` at module level), so a CURRICULUM_AGENT_V3_PDFTOTEXT naming no program that runs
# raised PdfProgramError while this module was being IMPORTED, and every command line that imports it
# (assessment_production_cli.py, polish_cli.py, even for `--help`) died with a traceback before it could
# parse an argument. The probe now runs at the first question, and its answer is cached for the process,
# exactly as the import-time value was. A misnamed program still raises PdfProgramError AT CALL TIME and is
# never folded into False (_pdf_programs forbids turning a misnamed program into "missing"); the refusal is
# not cached, so every asker hears it.
_TOOLCHAIN_PROBED = []


def toolchain_ok():
    """Whether pdflatex (PATH) and pdftotext (_pdf_programs' rule) are both present, probed once per process.

    A value pinned on this module by a caller (`_pdf_render.TOOLCHAIN_OK = False`, the monkeypatch idiom the
    validators use on modules that read this) wins over the probe."""
    pinned = globals().get("TOOLCHAIN_OK")
    if pinned is not None:
        return pinned
    if not _TOOLCHAIN_PROBED:
        _TOOLCHAIN_PROBED.append(_have("pdflatex") and pdf_programs.available("pdftotext"))
    return _TOOLCHAIN_PROBED[0]


def __getattr__(name):
    """`_pdf_render.TOOLCHAIN_OK` keeps working for every outside reader (PEP 562): it is answered by
    toolchain_ok() at the moment it is read, never at import."""
    if name == "TOOLCHAIN_OK":
        return toolchain_ok()
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


def read_body(bad=False):
    p = BODY_BAD_PATH if bad else BODY_PATH
    with open(p, "rb") as f:
        raw = f.read()
    return raw.decode("utf-8"), hashlib.sha256(raw).hexdigest()


def body_hash():
    with open(BODY_PATH, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_style(profile_path):
    d = yaml.safe_load(open(profile_path, encoding="utf-8"))
    return d.get("style_params") or {}, d.get("id")


def _esc(s):
    out = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}")):
        out = out.replace(a, b)
    return out


def build_preamble(params, draft=True):
    fs = int(params.get("fontsize_pt", 11))
    margin = float(params.get("margin_in", 1.0))
    spacing = float(params.get("line_spacing", 1.0))
    header = _esc(params.get("header_label", "Assessment"))
    draft_txt = _esc(params.get("draft_marking", "PRIVATE REVIEW DRAFT"))
    area_cm = float(params.get("response_area_height_cm", 4))
    lines = [
        r"\documentclass[%dpt]{article}" % fs,
        r"\usepackage[margin=%.3gin]{geometry}" % margin,
        r"\usepackage{fancyhdr}",
        r"\usepackage{setspace}",
        r"\setstretch{%.3g}" % spacing,
        r"\pagestyle{fancy}",
        r"\fancyhf{}",
        r"\renewcommand{\headrulewidth}{0.4pt}",
        r"\lhead{%s}" % header,
    ]
    if draft:
        # CHRDRAFT is the machine sentinel the pagination check reads to confirm private-review draft chrome.
        lines.append(r"\rhead{%s %s}" % (CHROME_DRAFT, draft_txt))
    if str(params.get("footer_shows_page", True)).lower() not in ("false", "0", "no"):
        lines.append(r"\cfoot{\thepage}")
    lines.append(r"\newcommand{\responsearea}[1]{\par\noindent\fbox{\parbox[t][%.3gcm][t]{\dimexpr\linewidth-2\fboxsep\relax}{#1}}}" % area_cm)
    return "\n".join(lines)


def build_tex(params, body_str, draft=True):
    return build_preamble(params, draft) + "\n\\begin{document}\n" + body_str + "\n\\end{document}\n"


def render(tex_str, workdir, name="doc"):
    """Compile tex_str with pdflatex in workdir (isolated). Return the PDF path or raise RenderError.

    The workdir is made ABSOLUTE and the TeX input is passed as a BARE BASENAME relative to `cwd=workdir`.
    Both matter on Windows and neither changes what is compiled:

      * a RELATIVE `-output-directory` would resolve against `cwd` (which is already the workdir), so a
        relative caller would silently nest a second output directory inside the first;
      * pdfTeX reads its command line as TeX input, so a path argument containing Windows separators can be
        parsed as a control sequence rather than a filename (it fails with "Undefined control sequence" on the
        directory component). A bare basename has no separators to misread.

    Existing callers pass an absolute tempdir and are unaffected: abspath is a no-op on them and the basename
    resolves in the cwd that was already being set.
    """
    workdir = os.path.abspath(workdir)
    tp = os.path.join(workdir, name + ".tex")
    with open(tp, "w", encoding="utf-8", newline="\n") as f:
        f.write(tex_str)
    # DECODED AS UTF-8 WITH REPLACEMENT (CURR-HARNESS-V1-AUDIT-FIX-001). pdflatex's log echoes the UTF-8 source it
    # read, so its output is UTF-8 (with stray bytes when it cuts a line mid-character). Decoded with the locale's
    # code page (cp1252 on Windows), an undecodable byte made subprocess.run itself raise UnicodeDecodeError, so the
    # log this refusal quotes was lost; with replacement the log always reaches the message.
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape",
                        "-output-directory", workdir, name + ".tex"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=workdir)
    pdf = os.path.join(workdir, name + ".pdf")
    if not os.path.exists(pdf) or os.path.getsize(pdf) < 200:
        raise RenderError("pdflatex produced no usable PDF (exit %d):\n%s" % (r.returncode, (r.stdout or "")[-1500:]))
    return pdf


def extract_page_evidence(pdf_path):
    """Return {n_pages, sentinels:{TOKEN:{page,order}}} from the rendered PDF via plain pdftotext (form-feed
    page split, reading order preserved), or None if the PDF is missing/unreadable/malformed. Records the FIRST
    occurrence of each sentinel (chrome sentinels repeat per page)."""
    if not pdf_path or not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 200:
        return None
    # `-enc UTF-8` is passed to pdftotext, so the OUTPUT must be decoded as UTF-8 too. Without the explicit
    # encoding, Python decodes with the locale codepage (cp1252 on this platform) and any non-ASCII glyph in
    # the rendered document raises UnicodeDecodeError inside subprocess's reader thread. The existing
    # assessment fixtures are pure ASCII and never exposed the mismatch; a real document does.
    r = subprocess.run([pdf_programs.require("pdftotext"), "-enc", "UTF-8", pdf_path, "-"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not r.stdout:
        return None
    chunks = r.stdout.split("\x0c")
    sentinels, n_pages = {}, 0
    for pidx, page in enumerate(chunks):
        if page.strip():
            n_pages = pidx + 1
        for order, tok in enumerate(_SENT_RE.findall(page)):
            if tok not in sentinels:
                sentinels[tok] = {"page": pidx + 1, "order": order}
    return {"n_pages": n_pages, "sentinels": sentinels}


def render_and_extract(params, workdir, draft=True, bad=False, name="doc"):
    body_str, _ = read_body(bad=bad)
    pdf = render(build_tex(params, body_str, draft=draft), workdir, name=name)
    return extract_page_evidence(pdf)


def with_tempdir(fn):
    d = tempfile.mkdtemp(prefix="v3_pdf_")
    try:
        return fn(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    print("toolchain pdflatex+pdftotext:", "OK" if toolchain_ok() else "MISSING")
    print("body_hash:", body_hash())
    sys.exit(0)
