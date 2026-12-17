#!/usr/bin/env python3
"""curriculum-agent-v3 — the ONE stated way the scripts find the two PDF text programs, `pdftotext` and `pdfinfo`.

THE RULE. For each program, one environment name may name the program's file:

    pdftotext    CURRICULUM_AGENT_V3_PDFTOTEXT
    pdfinfo      CURRICULUM_AGENT_V3_PDFINFO

  1. If the name is set (to anything but blank), the file it names is the program, and nothing else is consulted.
     A name that is set but names no program that runs (no such file, a file that cannot be started, or a program
     whose `-v` output does not say it is that program) is REFUSED with a message that names the variable and the
     path. It never falls back to PATH: an explicit choice that cannot be honoured is an error, not a hint.
  2. If the name is not set, the program is the first one on PATH (`shutil.which`), exactly as before this module.

A blank value counts as not set, as it does for the scratch allocator's CURRICULUM_AGENT_V3_SCRATCH. Nothing here is
Windows-only: the names, the PATH lookup and the `-v` probe are the same on Linux, where the programs are Poppler's.

WHO USES IT. Every script of scripts/ that starts either program, or asks whether one is present, does so through
this module; check:pdf_programs_and_scratch (scripts/check_pdf_programs_and_scratch.py) fails if one does not. The runner (scripts/run_validators.py) finds both programs once, at its start, sets both names in every
tool's environment, and writes each program's path and version line into its summary, so every tool of a run uses
the run's programs and the summary says which they were.

WHAT IT GIVES.
  * find(program)       the program's path, or None when the name is unset and PATH has none;
  * require(program)    the path, or FileNotFoundError (an OSError, as a start by bare name raised before);
  * available(*names)   whether every named program is found;
  * reader_note()       one sentence when the pdftotext in use is not Poppler's, else "" (it decides nothing);
  * identity(program)   {program, path, source, version_line, kind} or None: `source` is the environment name or
                        "PATH"; `version_line` the first line of the program's `-v` output that says
                        "<program> version ..." (for example "pdftotext version 24.04.0"); `kind` "Poppler" when that
                        output names Poppler, "Xpdf" when it names Glyph & Cog (or Xpdf) and not Poppler, else None.
A refusal is PdfProgramError, which is not an OSError, so a caller that turns a missing program into its own message
cannot turn a misnamed one into that message by accident.

It reads the environment and runs `<program> -v`; it writes nothing, and it never changes os.environ.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess

PROGRAMS = ("pdftotext", "pdfinfo")
ENV_NAMES = {"pdftotext": "CURRICULUM_AGENT_V3_PDFTOTEXT", "pdfinfo": "CURRICULUM_AGENT_V3_PDFINFO"}
VERSION_PROBE_SECONDS = 60

# (program, absolute path, size, mtime) -> the probe's result, so a named program is started with -v once per file
# state per process rather than once per call
_PROBED = {}


class PdfProgramError(RuntimeError):
    """An environment name for a PDF program is set but names no program that runs. The message names both."""


def _program(program):
    if program not in ENV_NAMES:
        raise ValueError("not a PDF program this module finds: %r (it finds %s)" % (program, ", ".join(PROGRAMS)))
    return program


def _probe(program, path):
    """Start `<path> -v` and return (version_line, kind), or raise PdfProgramError naming the reason. Xpdf's -v exits
    99 and Poppler's 0, so the exit code is not the test: the output must say "<program> version"."""
    try:
        st = os.stat(path)
    except OSError as exc:
        raise PdfProgramError("%s is not there (%s)" % (path, exc.strerror or exc))
    if not os.path.isfile(path):
        raise PdfProgramError("%s is not a file" % path)
    key = (program, path, st.st_size, st.st_mtime_ns)
    if key in _PROBED:
        return _PROBED[key]
    try:
        proc = subprocess.run([path, "-v"], capture_output=True, timeout=VERSION_PROBE_SECONDS)
    except (OSError, subprocess.SubprocessError) as exc:
        raise PdfProgramError("%s could not be started with -v (%s)" % (path, exc))
    said = (proc.stdout or b"").decode("utf-8", "replace") + "\n" + (proc.stderr or b"").decode("utf-8", "replace")
    line = next((ln.strip() for ln in said.splitlines()
                 if re.match(r"\s*%s version\b" % re.escape(program), ln, re.I)), None)
    if line is None:
        raise PdfProgramError("%s ran, but its -v output does not say it is %s" % (path, program))
    lowered = said.lower()
    kind = "Poppler" if "poppler" in lowered else ("Xpdf" if ("glyph & cog" in lowered or "xpdf" in lowered) else None)
    _PROBED[key] = (line, kind)
    return line, kind


def _named(program):
    """The path the environment name gives, verified to run, or None when the name is not set."""
    name = ENV_NAMES[program]
    value = os.environ.get(name, "").strip()
    if not value:
        return None
    path = os.path.abspath(os.path.expanduser(value))
    try:
        _probe(program, path)
    except PdfProgramError as exc:
        raise PdfProgramError("REFUSED: %s is set to %r, which names no %s that runs: %s. Unset it to use the first "
                              "%s on PATH, or set it to that program's file" % (name, value, program, exc, program))
    return path


def find(program):
    """The program's path by THE RULE above, or None when its name is unset and PATH holds none."""
    _program(program)
    named = _named(program)
    if named is not None:
        return named
    return shutil.which(program)


def require(program):
    """The program's path, or FileNotFoundError naming where it was looked for."""
    path = find(program)
    if path is None:
        raise FileNotFoundError(2, "%s was not found: %s is not set and PATH holds no %s"
                                % (program, ENV_NAMES[program], program), program)
    return path


def available(*programs):
    """Whether every named program is found by the rule (a misnamed one still raises PdfProgramError)."""
    return all(find(p) is not None for p in programs)


def identity(program):
    """{program, path, source, version_line, kind} for the program the rule finds, or None if none is found. A program
    found on PATH whose -v output does not name it is reported with version_line None rather than refused: the rule
    refuses only an explicit name."""
    _program(program)
    named = _named(program)
    if named is not None:
        line, kind = _probe(program, named)
        return {"program": program, "path": named, "source": ENV_NAMES[program], "version_line": line, "kind": kind}
    path = shutil.which(program)
    if path is None:
        return None
    try:
        line, kind = _probe(program, os.path.abspath(path))
    except PdfProgramError:
        line, kind = None, None
    return {"program": program, "path": path, "source": "PATH", "version_line": line, "kind": kind}


def reader_note():
    """One sentence when the pdftotext in use is not Poppler's, else "". Xpdf 4.00 can split a printed formula, so
    that "... solution" and the next row's "=" read as one answer label (CURR-HARNESS-V1-FINAL-TIDY-001)."""
    try:
        found = identity("pdftotext")
    except PdfProgramError:
        return ""               # a misnamed program is refused where the program is used, not here
    if not found or found["kind"] == "Poppler":
        return ""
    return ("the PDF's text is read with %s, which is not Poppler's and can misread a formula; if words the page does "
            "not print are refused, set %s to Poppler's pdftotext and run the check again"
            % (found["version_line"] or "a pdftotext that names no version", ENV_NAMES["pdftotext"]))


if __name__ == "__main__":
    import sys
    for _p in PROGRAMS:
        try:
            _i = identity(_p)
        except PdfProgramError as _exc:
            print("%s: %s" % (_p, _exc))
            continue
        print("%s: %s" % (_p, "not found" if _i is None else
                          "%s (%s; %s; %s)" % (_i["path"], _i["source"], _i["version_line"], _i["kind"] or "kind unknown")))
    sys.exit(0)
