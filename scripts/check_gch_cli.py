#!/usr/bin/env python3
"""check:gch_cli: the packaging metadata and the gch command stay what they say they are.

pyproject.toml (at the repository root) makes the checkout installable with `python -m pip install -e .`, which puts
one command, `gch`, on the PATH. gch (the root gch/ package, gch/cli.py) only forwards to the scripts in scripts/
(CURR-HARNESS-V1-FINAL-POLISH-001). This check holds both to that.

WHAT IT CHECKS (read from the files; nothing is installed and nothing is imported from gch/):
  GCL01  one version: pyproject.toml's [project] version, CITATION.cff's version and gch/__init__.py's __version__
         are equal.
  GCL02  one pin: [project] dependencies is exactly the PyYAML pin in requirements.txt (its only requirement).
  GCL03  the shape: build backend setuptools.build_meta; [project.scripts] gch = "gch.cli:main"; [tool.setuptools]
         packages = ["gch"] and no package-dir, so an editable install exposes the gch package only and scripts/
         stays a folder of scripts, never an installed package.
  GCL04  every script gch forwards to (FORWARDS in gch/cli.py) exists in scripts/.
  GCL05  nothing under scripts/ imports gch: the scripts stay the commands and never depend on the forwarder.

MODES. With no argument it checks the repository and prints each finding. --self-test plants small trees in a world
of its own, allocated through scripts/_scratch.py: each rule fails on its planted tree and the clean tree passes
(GCL10); the repository passes (GCL11); then gch is run as `python -m gch`, so nothing need be installed:
  GCL12  `gch --help` exits 0 and names every subcommand; `gch --version` prints the version.
  GCL13  in the repository, `gch <command> --help` exits 0 for each of the four commands (the foundation check takes
         no --help; GCL14 covers its forwarding).
  GCL14  in a planted checkout whose five scripts are stubs, each subcommand passes every argument unchanged and
         returns its script's own exit code.
  GCL15  outside a checkout (gch/ alone) a subcommand refuses with exit 2; an unknown subcommand exits 2;
         --version still answers.
  GCL16  doctor names every setting; one naming a missing path is a FAIL line and exit 1; one naming an existing
         file is an ok line; the exit code is 1 exactly when a FAIL line is printed.
  GCL17  doctor's Quarto and pdftotext lines (CURR-HARNESS-V1-ONBOARDING-001), with stand-in programs the self-test
         writes into its world (.cmd files on Windows, sh scripts elsewhere) and PATH set to their folder alone:
         a quarto on PATH is an ok line with the version it prints, and none is a - line; a Poppler pdftotext is an
         ok line and an Xpdf one a - line naming Poppler, each saying it came from PATH; a pdftotext that
         CURRICULUM_AGENT_V3_PDFTOTEXT names wins over PATH; a setting naming no file stays the one FAIL about
         pdftotext and its probe line is a - line; a setting naming a file that is not a program is an ok setting
         line and a - line saying the harness refuses it; neither line is ever a FAIL, the exit code is still 1
         exactly when a FAIL line is printed, and the Tip line is printed once. doctor's Poppler/Xpdf reading equals
         scripts/_pdf_programs.py's identity() on the same stand-ins, so the repeated rule cannot drift unseen.
The planted trees are GCL20 (clean) and GCL21 to GCL26 (one fault each; GCL10 says every rule failed on one).
Every child runs with PYTHONDONTWRITEBYTECODE=1. The world is discarded through scripts/_scratch.py at the end and
what that discard returned is printed. It writes nothing but the self-test's world. Exit 0 = clean. Evidence, not
certification.
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import _scratch as scratch  # noqa: E402

CHECK_ID = "check:gch_cli"
CODES = {
    "GCL01": "pyproject.toml, CITATION.cff and gch/__init__.py carry one version",
    "GCL02": "[project] dependencies is exactly requirements.txt's PyYAML pin",
    "GCL03": "setuptools backend, the gch entry point, packages = [\"gch\"] and no package-dir",
    "GCL04": "every script gch forwards to exists in scripts/",
    "GCL05": "nothing under scripts/ imports gch",
}
SUBCOMMANDS = ("authoring", "assessment", "polish", "technical-review", "check", "doctor")
SETTINGS = ("V3_TAGGED_TOOLCHAIN_ROOT", "CURRICULUM_AGENT_V3_PDFTOTEXT", "CURRICULUM_AGENT_V3_PDFINFO",
            "CURRICULUM_AGENT_V3_EDGE", "CURRICULUM_AGENT_V3_SCRATCH")
GCH_FILES = ("__init__.py", "__main__.py", "cli.py")
IMPORTS_GCH = re.compile(r"^\s*(?:import\s+gch\b|from\s+gch\b)", re.M)


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def _assigned(source, name):
    """The literal value a module assigns to `name` at its top level, or None."""
    try:
        tree = ast.parse(source or "")
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except ValueError:
                return None
    return None


def check_tree(root):
    """[(code, message)] over the tree at `root` (its pyproject.toml, CITATION.cff, requirements.txt, gch/, scripts/)."""
    found = []
    text = _read(os.path.join(root, "pyproject.toml"))
    try:
        meta = tomllib.loads(text) if text is not None else None
    except tomllib.TOMLDecodeError as exc:
        meta = None
        found.append(("GCL03", "pyproject.toml does not parse: %s" % exc))
    if meta is None:
        if text is None:
            found.append(("GCL03", "no pyproject.toml"))
        return found
    project = meta.get("project") or {}
    cff = re.search(r"^version:\s*['\"]?([^'\"\s]+)", _read(os.path.join(root, "CITATION.cff")) or "", re.M)
    init = _assigned(_read(os.path.join(root, "gch", "__init__.py")), "__version__")
    versions = {"pyproject.toml": project.get("version"), "CITATION.cff": cff.group(1) if cff else None,
                "gch/__init__.py": init}
    if None in versions.values() or len(set(versions.values())) != 1:
        found.append(("GCL01", "the versions differ or one is missing: %s" % versions))
    reqs = [ln.strip() for ln in (_read(os.path.join(root, "requirements.txt")) or "").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]
    pins = [r for r in reqs if re.fullmatch(r"PyYAML==\S+", r)]
    if len(reqs) != 1 or len(pins) != 1 or project.get("dependencies") != pins:
        found.append(("GCL02", "dependencies %r, requirements.txt %r" % (project.get("dependencies"), reqs)))
    tool = (meta.get("tool") or {}).get("setuptools") or {}
    shape = []
    if (meta.get("build-system") or {}).get("build-backend") != "setuptools.build_meta":
        shape.append("build-backend is not setuptools.build_meta")
    if (project.get("scripts") or {}) != {"gch": "gch.cli:main"}:
        shape.append("[project.scripts] is %r, not gch = \"gch.cli:main\" alone" % project.get("scripts"))
    if tool.get("packages") != ["gch"]:
        shape.append("[tool.setuptools] packages is %r, not [\"gch\"]" % tool.get("packages"))
    if "package-dir" in tool:
        shape.append("[tool.setuptools] sets package-dir %r (an editable install would expose more than gch)"
                     % tool.get("package-dir"))
    if shape:
        found.append(("GCL03", "; ".join(shape)))
    forwards = _assigned(_read(os.path.join(root, "gch", "cli.py")), "FORWARDS")
    if not isinstance(forwards, dict) or not forwards:
        found.append(("GCL04", "gch/cli.py has no literal FORWARDS table"))
    else:
        missing = sorted(s for s in forwards.values() if not os.path.isfile(os.path.join(root, "scripts", s)))
        if missing:
            found.append(("GCL04", "gch forwards to scripts that do not exist: %s" % missing))
    scripts = os.path.join(root, "scripts")
    for folder, dirs, files in os.walk(scripts):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for fn in sorted(files):
            if fn.endswith(".py") and IMPORTS_GCH.search(_read(os.path.join(folder, fn)) or ""):
                found.append(("GCL05", "scripts/%s imports gch" % os.path.relpath(os.path.join(folder, fn),
                                                                                scripts).replace(os.sep, "/")))
    return found


def check_repository():
    found = check_tree(ROOT)
    print("%s: pyproject.toml, gch/ and their pins in %s" % (CHECK_ID, ROOT))
    for code, message in found:
        print("  FAIL %s %s" % (code, message))
    print("RESULT: %d ERROR" % len(found))
    print("VERDICT: %s" % ("OK (one version, one pin, the gch package alone, every forward target present, no "
                           "script imports gch; evidence, not certification)" if not found else "FAIL"))
    return 1 if found else 0


def _copy_clean(dest):
    """The files check_tree reads, copied from the repository into `dest`, with an empty stub for every forward."""
    os.makedirs(os.path.join(dest, "gch"))
    os.makedirs(os.path.join(dest, "scripts"))
    for name in ("pyproject.toml", "CITATION.cff", "requirements.txt"):
        shutil.copyfile(os.path.join(ROOT, name), os.path.join(dest, name))
    for name in GCH_FILES:
        shutil.copyfile(os.path.join(ROOT, "gch", name), os.path.join(dest, "gch", name))
    for script in _assigned(_read(os.path.join(ROOT, "gch", "cli.py")), "FORWARDS").values():
        with open(os.path.join(dest, "scripts", script), "x", encoding="utf-8", newline="\n") as fh:
            fh.write("# stub\n")


def _edit(path, old, new):
    text = _read(path)
    if old not in text:
        raise AssertionError("planting failed: %r not in %s" % (old, path))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text.replace(old, new, 1))


def _plants(world):
    """[(case id, title, tree root, expected codes)]: the clean tree and one planted fault per rule."""
    version = tomllib.loads(_read(os.path.join(ROOT, "pyproject.toml")))["project"]["version"]
    pin = tomllib.loads(_read(os.path.join(ROOT, "pyproject.toml")))["project"]["dependencies"][0]
    first = sorted(_assigned(_read(os.path.join(ROOT, "gch", "cli.py")), "FORWARDS").values())[0]
    plants = []

    def plant(case, title, expected, change):
        root = os.path.join(world, "planted", case)
        _copy_clean(root)
        if change:
            change(root)
        plants.append((case, title, root, expected))

    plant("GCL20", "GCL20 the clean tree passes", set(), None)
    plant("GCL21", "GCL21 a version that differs in pyproject.toml fails GCL01", {"GCL01"},
          lambda r: _edit(os.path.join(r, "pyproject.toml"), 'version = "%s"' % version, 'version = "9.9.9"'))
    plant("GCL22", "GCL22 a version that differs in gch/__init__.py fails GCL01", {"GCL01"},
          lambda r: _edit(os.path.join(r, "gch", "__init__.py"), '"%s"' % version, '"9.9.9"'))
    plant("GCL23", "GCL23 a dependency pin that differs from requirements.txt fails GCL02", {"GCL02"},
          lambda r: _edit(os.path.join(r, "pyproject.toml"), '"%s"' % pin, '"PyYAML==0.0.1"'))
    plant("GCL24", "GCL24 a package-dir that would install scripts/ fails GCL03", {"GCL03"},
          lambda r: _edit(os.path.join(r, "pyproject.toml"), 'packages = ["gch"]',
                          'packages = ["gch"]\npackage-dir = {"" = "scripts"}'))
    plant("GCL25", "GCL25 a missing forward target fails GCL04", {"GCL04"},
          lambda r: os.remove(os.path.join(r, "scripts", first)))

    def importer(r):
        with open(os.path.join(r, "scripts", "uses_gch.py"), "x", encoding="utf-8", newline="\n") as fh:
            fh.write("from gch import cli\n")
    plant("GCL26", "GCL26 a script that imports gch fails GCL05", {"GCL05"}, importer)
    return plants


def _run(args, cwd, env=None):
    base = dict(os.environ if env is None else env, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-B", "-m", "gch"] + list(args), cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=base, timeout=600)
    return proc.returncode, proc.stdout, proc.stderr


STUB = '''import json, sys
print("STUB-ARGS " + json.dumps(sys.argv[1:]))
sys.exit(%d)
'''

# What the real programs print (GCL17): Quarto prints its version on stdout; pdftotext -v prints on stderr, Poppler's
# with exit 0 and a line naming Poppler beside one naming Glyph & Cog, Xpdf's with exit 99 and Glyph & Cog alone.
QUARTO_STUB_VERSION = "9.9.9-stub"
POPPLER_SAYS = ["pdftotext version 24.04.0",
                "Copyright 2005-2024 The Poppler Developers - http://poppler.freedesktop.org",
                "Copyright 1996-2011, 2022 Glyph & Cog, LLC"]
XPDF_SAYS = ["pdftotext version 4.00", "Copyright 1996-2017 Glyph & Cog, LLC"]


def _stand_in(folder, name, lines, exit_code, stderr):
    """Write a stand-in program `name` into `folder` that prints `lines` and exits with `exit_code`; its path. A .cmd
    file on Windows (found by name through PATHEXT, started by CreateProcess), a sh script elsewhere."""
    if os.name == "nt":
        path = os.path.join(folder, name + ".cmd")
        body = "@echo off\r\n" + "".join("%secho %s\r\n" % ("1>&2 " if stderr else "", ln.replace("&", "^&"))
                                         for ln in lines) + "exit /b %d\r\n" % exit_code
        with open(path, "x", encoding="ascii", newline="") as fh:
            fh.write(body)
    else:
        path = os.path.join(folder, name)
        body = "#!/bin/sh\n" + "".join("printf '%%s\\n' '%s'%s\n" % (ln, " >&2" if stderr else "") for ln in lines) \
            + "exit %d\n" % exit_code
        with open(path, "x", encoding="ascii", newline="\n") as fh:
            fh.write(body)
        os.chmod(path, 0o755)
    return path


def _doctor_lines(out):
    """{'quarto': [(status, text)], 'pdftotext': [...], 'fail': [text], 'tips': n} from doctor's output. A line is
    "  <status:5> <text>"; the probe line's text starts "pdftotext " or "no pdftotext ", the settings lines start with
    the setting's name."""
    found = {"quarto": [], "pdftotext": [], "fail": [], "tips": 0}
    for ln in out.splitlines():
        if ln.startswith("Tip: "):
            found["tips"] += 1
            continue
        if not ln.startswith("  ") or len(ln) < 9:
            continue
        status, text = ln[2:7].strip(), ln[8:]
        if status == "FAIL":
            found["fail"].append(text)
        if text.startswith("Quarto "):
            found["quarto"].append((status, text))
        elif text.startswith("pdftotext ") or text.startswith("no pdftotext "):
            # two string methods, not one call on a tuple: check:pdf_programs_and_scratch reads a tuple literal whose
            # first element names the program as a start by name (PDF01)
            found["pdftotext"].append((status, text))
    return found


def _module_kind(stand_in, env):
    """scripts/_pdf_programs.py's identity('pdftotext')['kind'] for a pdftotext named by the setting, in a child."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import _pdf_programs as p; i = p.identity('pdftotext'); "
            "print('KIND %s' % (i and i['kind']))")
    proc = subprocess.run([sys.executable, "-B", "-c", code, HERE], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=dict(env, CURRICULUM_AGENT_V3_PDFTOTEXT=stand_in,
                                                     PYTHONDONTWRITEBYTECODE="1"), timeout=600)
    said = [ln for ln in proc.stdout.splitlines() if ln.startswith("KIND ")]
    return said[0][len("KIND "):] if said else "no answer (exit %d): %s" % (proc.returncode, proc.stderr[-200:])


def self_test():
    world = str(scratch.new_scratch_dir("v3-gch-cli-"))
    errors = 0
    print("%s --self-test (world %s, discarded through scripts/_scratch.py at the end)" % (CHECK_ID, world))

    def report(case, ok, title, detail=""):
        nonlocal errors
        errors += not ok
        print("  %-4s %s %s%s" % ("ok" if ok else "FAIL", case, title, "" if ok else " (%s)" % detail))

    try:
        seen = set()
        for case, title, root, expected in _plants(world):
            codes = {c for c, _m in check_tree(root)}
            ok = codes == expected
            seen |= codes if ok else set()
            print("  %-4s %s" % ("ok" if ok else "FAIL", title)
                  + ("" if ok else " (expected %s, found %s)" % (sorted(expected), sorted(codes))))
            errors += not ok
        missing = sorted(set(CODES) - seen)
        report("GCL10", not missing, "every rule code fails on a planted tree", "missing %s" % missing)
        found = check_tree(ROOT)
        report("GCL11", not found, "the repository passes every rule", found[:4])

        version = _assigned(_read(os.path.join(ROOT, "gch", "__init__.py")), "__version__")
        rc, out, err = _run(["--help"], ROOT)
        rc2, out2, _err2 = _run(["--version"], ROOT)
        absent = [s for s in SUBCOMMANDS if s not in out]
        report("GCL12", rc == 0 and not absent and rc2 == 0 and out2.strip() == "gch %s (governed-courseware-harness)"
               % version, "gch --help exits 0 and names every subcommand; --version prints the version",
               {"help": rc, "absent": absent, "version": (rc2, out2.strip()), "stderr": err[-200:]})

        codes = {}
        for sub in ("authoring", "assessment", "polish", "technical-review"):
            codes[sub] = _run([sub, "--help"], ROOT)[0]
        report("GCL13", all(c == 0 for c in codes.values()),
               "in the repository, gch <command> --help exits 0 for each of the four commands", codes)

        fake = os.path.join(world, "checkout")
        _copy_clean(fake)
        forwards = _assigned(_read(os.path.join(ROOT, "gch", "cli.py")), "FORWARDS")
        expected_rc = {sub: 3 + i for i, sub in enumerate(sorted(forwards))}
        for sub, script in forwards.items():
            with open(os.path.join(fake, "scripts", script), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(STUB % expected_rc[sub])
        sent = ["--flag", "two words", "", "caf\u00e9", "a\"quote", "C:\\path with space\\x.yml"]
        wrong = {}
        for sub in sorted(forwards):
            rc, out, err = _run([sub] + sent, fake)
            line = next((ln for ln in out.splitlines() if ln.startswith("STUB-ARGS ")), None)
            got = json.loads(line[len("STUB-ARGS "):]) if line else None
            if rc != expected_rc[sub] or got != sent:
                wrong[sub] = {"exit": rc, "expected": expected_rc[sub], "args": got, "stderr": err[-200:]}
        report("GCL14", not wrong, "in a planted checkout each subcommand passes every argument unchanged and returns "
               "its script's own exit code", wrong)

        bare = os.path.join(world, "bare")
        os.makedirs(os.path.join(bare, "gch"))
        for name in GCH_FILES:
            shutil.copyfile(os.path.join(ROOT, "gch", name), os.path.join(bare, "gch", name))
        rc, _out, err = _run(["authoring", "--help"], bare)
        rc_unknown = _run(["no-such-subcommand"], fake)[0]
        rc_version = _run(["--version"], bare)[0]
        report("GCL15", rc == 2 and "REFUSED" in err and rc_unknown == 2 and rc_version == 0,
               "outside a checkout a subcommand refuses with exit 2; an unknown subcommand exits 2; --version answers",
               {"outside": rc, "unknown": rc_unknown, "version": rc_version, "stderr": err[-200:]})

        env = {k: v for k, v in os.environ.items() if k not in SETTINGS}
        missing_path = os.path.join(world, "no-such-program.exe")
        rc_a, out_a, _e = _run(["doctor"], fake, dict(env, CURRICULUM_AGENT_V3_EDGE=missing_path))
        existing = os.path.join(fake, "scripts", forwards["check"])
        rc_b, out_b, _e = _run(["doctor"], fake, dict(env, CURRICULUM_AGENT_V3_EDGE=existing))
        edge_a = [ln for ln in out_a.splitlines() if "CURRICULUM_AGENT_V3_EDGE" in ln]
        edge_b = [ln for ln in out_b.splitlines() if "CURRICULUM_AGENT_V3_EDGE" in ln]
        unset = [s for s in SETTINGS if s != "CURRICULUM_AGENT_V3_EDGE"
                 and not any(s in ln and "is not set" in ln for ln in out_b.splitlines())]
        fails_b = [ln for ln in out_b.splitlines() if ln.lstrip().startswith("FAIL")]
        ok = (rc_a == 1 and len(edge_a) == 1 and edge_a[0].lstrip().startswith("FAIL")
              and len(edge_b) == 1 and edge_b[0].lstrip().startswith("ok") and "exists" in edge_b[0]
              and not unset and rc_b == (1 if fails_b else 0))
        report("GCL16", ok, "doctor names every setting; a missing path is a FAIL line and exit 1, an existing file an "
               "ok line, and the exit code is 1 exactly when a FAIL line is printed",
               {"missing": (rc_a, edge_a), "existing": (rc_b, edge_b), "not reported unset": unset,
                "other FAIL lines": fails_b})

        stands = os.path.join(world, "stand-ins")
        poppler_dir, xpdf_dir, empty_dir = (os.path.join(stands, n) for n in ("poppler", "xpdf", "empty"))
        for folder in (poppler_dir, xpdf_dir, empty_dir):
            os.makedirs(folder)
        poppler = _stand_in(poppler_dir, "pdftotext", POPPLER_SAYS, 0, True)
        _stand_in(poppler_dir, "quarto", [QUARTO_STUB_VERSION], 0, False)
        xpdf = _stand_in(xpdf_dir, "pdftotext", XPDF_SAYS, 99, True)
        not_a_program = os.path.join(stands, "not-a-program.txt")
        with open(not_a_program, "x", encoding="utf-8", newline="\n") as fh:
            fh.write("plain text, not a program\n")
        cases = {
            "poppler on PATH": ([poppler_dir], None),
            "xpdf on PATH": ([xpdf_dir], None),
            "setting wins": ([xpdf_dir], poppler),
            "nothing on PATH": ([empty_dir], None),
            "setting names no file": ([empty_dir], os.path.join(stands, "no-such-pdftotext.exe")),
            "setting names no program": ([empty_dir], not_a_program),
        }
        wrong = {}
        for case, (path_dirs, setting) in cases.items():
            case_env = dict(env, PATH=os.pathsep.join(path_dirs))
            if setting is not None:
                case_env["CURRICULUM_AGENT_V3_PDFTOTEXT"] = setting
            rc, out, err = _run(["doctor"], fake, case_env)
            found = _doctor_lines(out)
            quarto, probe = found["quarto"], found["pdftotext"]
            problems = []
            if len(quarto) != 1 or len(probe) != 1:
                problems.append("expected one Quarto line and one pdftotext line, found %r and %r" % (quarto, probe))
            elif "FAIL" in (quarto[0][0], probe[0][0]):
                problems.append("a Quarto or pdftotext line is a FAIL")
            if found["tips"] != 1:
                problems.append("the Tip line was printed %d times" % found["tips"])
            if rc != (1 if found["fail"] else 0):
                problems.append("exit %d with FAIL lines %r" % (rc, found["fail"]))
            if problems:
                wrong[case] = {"problems": problems, "stdout": out[-600:], "stderr": err[-200:]}
                continue
            q_status, q_text = quarto[0]
            p_status, p_text = probe[0]
            setting_fails = [t for t in found["fail"] if t.startswith("CURRICULUM_AGENT_V3_PDFTOTEXT ")]
            expect = {
                "poppler on PATH": q_status == "ok" and ("Quarto %s (" % QUARTO_STUB_VERSION) in q_text
                and p_status == "ok" and p_text.startswith("pdftotext is Poppler's: pdftotext version 24.04.0")
                and p_text.endswith(", from PATH)"),
                "xpdf on PATH": q_status == "-" and "not on PATH" in q_text and p_status == "-"
                and p_text.startswith("pdftotext is Xpdf's: pdftotext version 4.00") and ", from PATH)" in p_text
                and "needs Poppler's" in p_text,
                "setting wins": p_status == "ok" and p_text.startswith("pdftotext is Poppler's")
                and p_text.endswith(", from CURRICULUM_AGENT_V3_PDFTOTEXT)"),
                "nothing on PATH": p_status == "-" and p_text.startswith("no pdftotext on PATH"),
                "setting names no file": p_status == "-" and p_text.startswith("pdftotext was not probed")
                and len(setting_fails) == 1 and rc == 1,
                "setting names no program": p_status == "-" and "the harness refuses this setting" in p_text
                and not setting_fails,
            }[case]
            if not expect:
                wrong[case] = {"quarto": quarto, "pdftotext": probe, "fail": found["fail"], "exit": rc}
        kinds = {"poppler": _module_kind(poppler, env), "xpdf": _module_kind(xpdf, env)}
        if kinds != {"poppler": "Poppler", "xpdf": "Xpdf"}:
            wrong["scripts/_pdf_programs.py identity() on the same stand-ins"] = kinds
        report("GCL17", not wrong, "doctor reports Quarto on PATH and which pdftotext the rule finds (Poppler ok; "
               "Xpdf, absent or refused -), never as a FAIL, with the Tip line once; its reading equals "
               "scripts/_pdf_programs.py's", wrong)
    finally:
        gone = scratch.discard(world)
    print("  world %s: scripts/_scratch.py discard returned %s" % ("discarded" if gone else "NOT discarded", gone))
    print("RESULT: %d ERROR" % errors)
    print("self-test: %s" % ("OK" if not errors else "FAIL"))
    return 1 if errors else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=CHECK_ID)
    ap.add_argument("--self-test", action="store_true",
                    help="prove each rule on planted trees and run gch in a discarded world, then check the repository")
    a = ap.parse_args(argv)
    return self_test() if a.self_test else check_repository()


if __name__ == "__main__":
    sys.exit(main())
