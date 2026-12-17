"""The gch command: one entry point that forwards to the harness's own scripts (CURR-HARNESS-V1-FINAL-POLISH-001).

usage: gch <subcommand> [arguments ...]
       gch --version | --help

  authoring          python scripts/authoring_cli.py [arguments ...]
  assessment         python scripts/assessment_production_cli.py [arguments ...]
  polish             python scripts/polish_cli.py [arguments ...]
  technical-review   python scripts/technical_review_cli.py [arguments ...]
  check              python scripts/validate_v3_bootstrap.py [arguments ...]   (the foundation check)
  doctor             report what the harness finds on this machine (writes nothing)

A FORWARDER, NOTHING MORE. Every subcommand but doctor runs its script with the Python that runs gch, in the current
folder, with every argument passed unchanged and the environment inherited. Output is not captured, and gch exits
with the script's exit code. The scripts stay the commands: `python scripts\\authoring_cli.py ...` works exactly as
before, and every rule, refusal and approval lives in the scripts, not here.

FROM A CHECKOUT ONLY. The harness reads its records from its checkout. gch finds the checkout from the location of
this file, which sits in the checkout's gch/ folder when `pip install -e .` was run in the clone (or when it runs as
`python -m gch` from the clone). When this file is not inside a checkout, as after a non-editable install, gch
refuses with exit 2 and says how to install it.

DOCTOR reports:
- the Python version and executable (3.12 or later);
- PyYAML's version against the pin in requirements.txt;
- the checkout;
- `git --version`;
- for each setting the harness reads from the environment, whether it is set and, if set, whether the path it names
  exists. The settings are V3_TAGGED_TOOLCHAIN_ROOT, CURRICULUM_AGENT_V3_PDFTOTEXT, CURRICULUM_AGENT_V3_PDFINFO,
  CURRICULUM_AGENT_V3_EDGE and CURRICULUM_AGENT_V3_SCRATCH;
- whether `quarto` is on PATH and, if so, the version its `--version` prints (CURR-HARNESS-V1-ONBOARDING-001);
- which pdftotext the harness's one rule finds and what it is (CURR-HARNESS-V1-ONBOARDING-001): the file
  CURRICULUM_AGENT_V3_PDFTOTEXT names if it is set to anything but blank (never PATH then), otherwise the first
  pdftotext on PATH; its `-v` output says whether it is Poppler's or Xpdf's. A 0.2.0 weekly guide needs Poppler's.
Then RESULT, and one line pointing an AI coding assistant at AGENTS.md and OPERATING_RULES.md.

An unset setting is not a problem: the harness then follows its own rule (docs/requirements.md). The Quarto and
pdftotext lines are information, never a problem: an ok line, or a - line when the program is absent, is not Poppler's,
or does not answer. doctor exits 0 when nothing is wrong and 1 otherwise; the only problems are a Python older than
3.12, a PyYAML that is not the pin, no git that runs, and a setting that names a path that does not exist. It checks
no record and runs no validator; `gch check` runs the foundation check.

The pdftotext rule and the Poppler/Xpdf reading repeat scripts/_pdf_programs.py's (THE RULE, `identity`), because gch
imports nothing from scripts/. They report and decide nothing; scripts/check_gch_cli.py --self-test (GCL17) holds
doctor's reading to that module's on the same stand-in programs.
"""
import os
import re
import shutil
import subprocess
import sys

from gch import __version__

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORWARDS = {
    "authoring": "authoring_cli.py",
    "assessment": "assessment_production_cli.py",
    "polish": "polish_cli.py",
    "technical-review": "technical_review_cli.py",
    "check": "validate_v3_bootstrap.py",
}
SETTINGS = ("V3_TAGGED_TOOLCHAIN_ROOT", "CURRICULUM_AGENT_V3_PDFTOTEXT", "CURRICULUM_AGENT_V3_PDFINFO",
            "CURRICULUM_AGENT_V3_EDGE", "CURRICULUM_AGENT_V3_SCRATCH")
MIN_PYTHON = (3, 12)
PDFTOTEXT_SETTING = "CURRICULUM_AGENT_V3_PDFTOTEXT"
PROBE_SECONDS = 60
TIP = ("Tip: if operating via an AI coding assistant, start with AGENTS.md and OPERATING_RULES.md "
       "(docs/using-with-ai-assistants.md).")


def _usage():
    doc = __doc__ or ""
    return doc.split("A FORWARDER")[0].strip().split("\n", 2)[2] + "\n"


def is_checkout(root=ROOT):
    """True when `root` holds the harness: the foundation check and the four command scripts, and requirements.txt."""
    scripts = os.path.join(root, "scripts")
    return os.path.isfile(os.path.join(root, "requirements.txt")) and all(
        os.path.isfile(os.path.join(scripts, name)) for name in FORWARDS.values())


def _refuse_not_checkout():
    sys.stderr.write(
        "gch: REFUSED: %s is not a checkout of the harness (no scripts/ with the four commands and the foundation "
        "check beside it). The harness runs from its checkout: in the clone, run `python -m pip install -e .`, or run "
        "`python -m gch` there.\n" % ROOT)
    return 2


def forward(subcommand, args):
    """Run scripts/<script> with this Python, the given arguments and the inherited environment; its exit code."""
    script = os.path.join(ROOT, "scripts", FORWARDS[subcommand])
    try:
        return subprocess.run([sys.executable, script] + list(args)).returncode
    except KeyboardInterrupt:
        return 130


def _pin():
    try:
        with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as fh:
            m = re.search(r"^PyYAML==(\S+)\s*$", fh.read(), re.M)
    except OSError:
        return None
    return m.group(1) if m else None


def _quarto_line(line):
    """Whether quarto is on PATH, as the authoring kernels look for it, and the version it prints. Never a problem."""
    quarto = shutil.which("quarto")
    if not quarto:
        line(None, "Quarto is not on PATH: a Course Draft render needs it (docs/requirements.md)")
        return
    try:
        proc = subprocess.run([quarto, "--version"], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=PROBE_SECONDS)
    except (OSError, subprocess.SubprocessError) as exc:
        line(None, "Quarto at %s could not be run with --version: %s" % (quarto, exc))
        return
    said = [ln.strip() for ln in (proc.stdout or "").splitlines() if ln.strip()]
    if proc.returncode == 0 and said:
        line(True, "Quarto %s (%s)" % (said[0], quarto))
    else:
        line(None, "Quarto at %s printed no version (exit %d)" % (quarto, proc.returncode))


def _probe_pdftotext(path):
    """(version_line, kind, reason): `<path> -v`, read as scripts/_pdf_programs.py reads it. Xpdf's -v exits 99 and
    Poppler's 0, so the output decides: it must say "pdftotext version"; Poppler's output names Poppler (and may also
    name Glyph & Cog), Xpdf's names Glyph & Cog or Xpdf and not Poppler. `reason` says why there is no version line."""
    if not os.path.isfile(path):
        return None, None, "it is not a file"
    try:
        proc = subprocess.run([path, "-v"], capture_output=True, timeout=PROBE_SECONDS)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, None, "it could not be started with -v (%s)" % exc
    said = (proc.stdout or b"").decode("utf-8", "replace") + "\n" + (proc.stderr or b"").decode("utf-8", "replace")
    version = next((ln.strip() for ln in said.splitlines() if re.match(r"\s*pdftotext version\b", ln, re.I)), None)
    if version is None:
        return None, None, "its -v output does not say it is pdftotext"
    lowered = said.lower()
    kind = "Poppler" if "poppler" in lowered else ("Xpdf" if ("glyph & cog" in lowered or "xpdf" in lowered) else None)
    return version, kind, None


def _pdftotext_line(line):
    """Which pdftotext the harness's one rule finds, and whether it is Poppler's. Never a problem: a setting that names
    no file is already the FAIL line of the settings above."""
    value = os.environ.get(PDFTOTEXT_SETTING, "").strip()
    if value:
        source, path = PDFTOTEXT_SETTING, os.path.abspath(os.path.expanduser(value))
        if not os.path.exists(path):
            line(None, "pdftotext was not probed: %s names no file (the line above)" % PDFTOTEXT_SETTING)
            return
    else:
        source, path = "PATH", shutil.which("pdftotext")
        if not path:
            line(None, "no pdftotext on PATH: every kernel that builds a PDF reads it back with pdftotext, and a 0.2.0 "
                       "weekly guide needs Poppler's (docs/requirements.md)")
            return
    version, kind, reason = _probe_pdftotext(os.path.abspath(path))
    where = "%s, from %s" % (path, source)
    if reason:
        line(None, "pdftotext at %s: %s%s" % (where, reason, "" if source == "PATH" else
                                              "; the harness refuses this setting (scripts/_pdf_programs.py)"))
    elif kind == "Poppler":
        line(True, "pdftotext is Poppler's: %s (%s)" % (version, where))
    else:
        line(None, "pdftotext is %s: %s (%s); a 0.2.0 weekly guide needs Poppler's pdftotext (docs/requirements.md)"
             % ("Xpdf's" if kind == "Xpdf" else "neither Poppler's nor Xpdf's by its -v output", version, where))


def doctor(out=None):
    out = out or sys.stdout
    problems = 0

    def line(ok, text):
        nonlocal problems
        problems += ok is False
        out.write("  %-5s %s\n" % ({True: "ok", False: "FAIL", None: "-"}[ok], text))

    out.write("gch doctor (governed-courseware-harness %s)\n" % __version__)
    v = sys.version_info
    line(v[:2] >= MIN_PYTHON, "Python %d.%d.%d at %s (needs %d.%d or later)" % (v[0], v[1], v[2], sys.executable,
                                                                             MIN_PYTHON[0], MIN_PYTHON[1]))
    pin = _pin()
    try:
        import yaml
        have = getattr(yaml, "__version__", "unknown")
        line(pin is not None and have == pin, "PyYAML %s (requirements.txt pins %s)" % (have, pin))
    except ImportError:
        line(False, "PyYAML is not importable (requirements.txt pins %s): python -m pip install -r requirements.txt"
             % pin)
    line(True, "checkout %s" % ROOT)
    git = shutil.which("git")
    if git:
        try:
            proc = subprocess.run([git, "--version"], capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=60)
            line(proc.returncode == 0, "%s (%s)" % (proc.stdout.strip() or "git exited %d" % proc.returncode, git))
        except (OSError, subprocess.SubprocessError) as exc:
            line(False, "git could not be run: %s" % exc)
    else:
        line(False, "git is not on PATH")
    for name in SETTINGS:
        value = os.environ.get(name)
        if value is None:
            line(None, "%s is not set (the harness follows its own rule: docs/requirements.md)" % name)
        else:
            exists = os.path.exists(value)
            line(exists, "%s is set to %s (%s)" % (name, value, "exists" if exists else "no such file or folder"))
    _quarto_line(line)
    _pdftotext_line(line)
    out.write("RESULT: %d problem(s)\n" % problems)
    out.write(TIP + "\n")
    return 1 if problems else 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        sys.stderr.write(_usage())
        return 2
    first, rest = args[0], args[1:]
    if first in ("-h", "--help"):
        sys.stdout.write(_usage())
        return 0
    if first == "--version":
        sys.stdout.write("gch %s (governed-courseware-harness)\n" % __version__)
        return 0
    if first != "doctor" and first not in FORWARDS:
        sys.stderr.write("gch: unknown subcommand %r\n%s" % (first, _usage()))
        return 2
    if not is_checkout():
        return _refuse_not_checkout()
    if first == "doctor":
        if rest:
            sys.stderr.write("gch: doctor takes no arguments\n")
            return 2
        return doctor()
    return forward(first, rest)


if __name__ == "__main__":
    sys.exit(main())
