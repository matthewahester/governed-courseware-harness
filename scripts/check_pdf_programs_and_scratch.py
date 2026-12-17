#!/usr/bin/env python3
"""check:pdf_programs_and_scratch: the scripts find pdftotext and pdfinfo one way, and a scratch folder by one name.

THE TWO INVARIANTS (CURR-PDF-TOOLS-AND-SCRATCH-V01-001):
  1. No script of scripts/ starts `pdftotext` or `pdfinfo`, or asks whether one is present, other than through
     scripts/_pdf_programs.py, whose rule is CURRICULUM_AGENT_V3_PDFTOTEXT or CURRICULUM_AGENT_V3_PDFINFO if set,
     otherwise the first program on PATH. Before it, a validator's verdict depended on which pdftotext came first on
     PATH, and the runner could not give every tool the same one.
  2. No script of scripts/ reads an environment name for a scratch folder other than CURRICULUM_AGENT_V3_SCRATCH, the
     name scripts/_scratch.py resolves and the runner gives each tool its own value of. Before it, the page
     benchmarks read CURRICULUM_V3_SCRATCH, which the runner does not set, so an inherited value sent four tools'
     files into one shared folder outside their worlds.

WHAT IT MATCHES, in every file of scripts/*.py, parsed with ast (scripts/_pdf_programs.py is exempt from PDF01 to
PDF03, since it is the one stated way). A program's NAME is "pdftotext" or "pdfinfo", with or without ".exe", in any
case, written as a string or as a name the same file binds to such a string.
  PDF01  a start by name: a call whose first argument (or its `args=`) is a list or tuple literal, or a `+` whose
         leftmost operand is one, whose first element is a program's name; or a call to a process starter
         (system, popen, run, Popen, call, check_call, check_output, getoutput, getstatusoutput) whose first
         argument is a command string that begins with a program's name.
  PDF02  presence by name: a call whose first positional argument is a program's name (shutil.which("pdftotext"),
         or a helper such as _have("pdfinfo")), unless the call goes into scripts/_pdf_programs.py itself (under any
         import name, or a function imported from it) or is a record's or a string's own method (get, pop,
         setdefault, count, index, startswith, endswith, find, rfind, replace, split, rsplit, partition, rpartition,
         strip, lstrip, rstrip, join, format, encode, decode, lower, upper, append, add, remove, discard, extend,
         insert, update).
  PDF03  presence by a loop over names: a for statement or comprehension over a literal list, tuple or set holding a
         program's name, whose body or element passes the loop variable as the first argument of a call that is
         neither into the module nor one of those methods.
  SCR01  a read of an environment name for a scratch folder other than CURRICULUM_AGENT_V3_SCRATCH: `X.get(N)`,
         `X.pop(N)`, `X.setdefault(N)`, `X[N]` read, and `N in X`, where X is `os.environ` (any `<name>.environ`)
         or a name `environ`; and `getenv(N)` or `<name>.getenv(N)`. N is a string, a name the same file binds to
         one, or `M.NAME` where M is another file of scripts/ imported under that name and NAME is bound there to a
         string. A scratch folder's name is one holding SCRATCH, or TEMP, TMP, TMPDIR or TEMPDIR (any case): a
         script that needs the system temp uses `tempfile`, which the runner gives each tool its own value of.

WHAT IT CANNOT SEE: a program's name or an environment name built at run time (joined, formatted, read from a
record or another variable); a start through a helper of another file that receives the name as an argument; a
lookup function taken from a table and called on a name (`for t, look in (("pdftotext", shutil.which),)`); an
environment read through a copy (`env = dict(os.environ); env.get(N)`); a program started by a non-Python child
(a shell, a TeX engine, a browser); and any file outside scripts/ (handbook/tools/, system-map/).

MODES. With no argument it checks the repository's scripts/ and prints each finding with its file and line.
--self-test plants scripts in a world of its own, allocated through scripts/_scratch.py off this repository: each
rule fails on its planted script and its clean twin passes, the exemption holds for the module's own name only, and
then the repository's scripts/ is checked; the world is discarded through scripts/_scratch.py at the end, and what
that discard returned is printed. It reads only scripts/ (never a `_state` folder) and writes nothing but the
self-test's world. Exit 0 = clean. Evidence, not certification.
"""
import argparse
import ast
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import _scratch as scratch  # noqa: E402

CHECK_ID = "check:pdf_programs_and_scratch"
MODULE_FILE = "_pdf_programs.py"
ALLOWED_SCRATCH_NAME = "CURRICULUM_AGENT_V3_SCRATCH"
PROGRAM_NAMES = ("pdftotext", "pdfinfo")
STARTERS = {"system", "popen", "run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}
NOT_LOOKUPS = {"get", "pop", "setdefault", "count", "index", "startswith", "endswith", "find", "rfind", "replace",
               "split", "rsplit", "partition", "rpartition", "strip", "lstrip", "rstrip", "join", "format", "encode",
               "decode", "lower", "upper", "append", "add", "remove", "discard", "extend", "insert", "update"}
CODES = {
    "PDF01": "a start of pdftotext or pdfinfo by name, not through scripts/_pdf_programs.py",
    "PDF02": "a presence test of pdftotext or pdfinfo by name, not through scripts/_pdf_programs.py",
    "PDF03": "a presence test over a list of names holding pdftotext or pdfinfo, not through scripts/_pdf_programs.py",
    "SCR01": "an environment name for a scratch folder other than CURRICULUM_AGENT_V3_SCRATCH",
}
_COMMAND_RX = re.compile(r'^\s*"?(?:pdftotext|pdfinfo)(?:\.exe)?"?(?:\s|$)', re.I)


def program_of(value):
    """The program a string names, or None."""
    if not isinstance(value, str):
        return None
    low = value.strip().lower()
    if low.endswith(".exe"):
        low = low[:-4]
    return low if low in PROGRAM_NAMES else None


def scratch_name(value):
    """Whether an environment name names a scratch folder (and is not the allowed one)."""
    if not isinstance(value, str) or value == ALLOWED_SCRATCH_NAME:
        return False
    up = value.strip().upper()
    if "SCRATCH" in up:
        return True
    return any(part in ("TEMP", "TMP", "TMPDIR", "TEMPDIR") for part in re.split(r"[^A-Z0-9]+", up))


def _bound_strings(tree):
    """Every name the file binds to a string by a plain assignment, anywhere in it: name -> set of strings."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    out.setdefault(target.id, set()).add(node.value.value)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) \
                and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            out.setdefault(node.target.id, set()).add(node.value.value)
    return out


def _module_aliases(tree, modules):
    """Names under which the file imports another file of scripts/ (or the module, which is always recognised):
    alias -> module; and names it imports from one: name -> (module, attribute)."""
    known = set(modules) | {MODULE_FILE[:-3]}
    aliases, names = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in known:
                    aliases[a.asname or a.name] = a.name
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module in known:
            for a in node.names:
                names[a.asname or a.name] = (node.module, a.name)
    return aliases, names


class _File:
    def __init__(self, rel, tree, bound, aliases, names, constants):
        self.rel, self.tree, self.bound = rel, tree, bound
        self.aliases, self.names, self.constants = aliases, names, constants

    def into_module(self, call):
        """Whether a call goes into scripts/_pdf_programs.py itself (`pdf_programs.find("pdftotext")`, or a
        function imported from it): the stated way, so never a finding."""
        fn, module = call.func, MODULE_FILE[:-3]
        if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
            return self.aliases.get(fn.value.id) == module
        if isinstance(fn, ast.Name):
            return self.names.get(fn.id, ("", ""))[0] == module
        return False

    def strings(self, node):
        """The strings an expression can be, as far as this check can resolve it statically."""
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return {node.value}
        if isinstance(node, ast.Name):
            if node.id in self.bound:
                return set(self.bound[node.id])
            if node.id in self.names:
                module, attr = self.names[node.id]
                return set(self.constants.get(module, {}).get(attr, ()))
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in self.aliases:
            return set(self.constants.get(self.aliases[node.value.id], {}).get(node.attr, ()))
        return set()

    def program(self, node):
        return next((p for p in map(program_of, self.strings(node)) if p), None)


def _callee(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else None)


def _first_arg(call):
    if call.args:
        return call.args[0]
    for k in call.keywords:
        if k.arg == "args":
            return k.value
    return None


def _leftmost_sequence(node):
    while isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        node = node.left
    return node if isinstance(node, (ast.List, ast.Tuple)) else None


def _is_environ(node):
    return (isinstance(node, ast.Attribute) and node.attr == "environ") or \
        (isinstance(node, ast.Name) and node.id == "environ")


def _pdf_findings(f):
    out = []
    loops = []
    for node in ast.walk(f.tree):
        if isinstance(node, ast.Call):
            arg = _first_arg(node)
            seq = _leftmost_sequence(arg) if arg is not None else None
            if seq is not None and seq.elts and f.program(seq.elts[0]):
                out.append(("PDF01", node.lineno, "%s started by name" % f.program(seq.elts[0])))
                continue
            if _callee(node) in STARTERS and isinstance(arg, ast.Constant) and isinstance(arg.value, str) \
                    and _COMMAND_RX.match(arg.value):
                out.append(("PDF01", node.lineno, "a command string that starts %s" % arg.value.split()[0]))
                continue
            if node.args and _callee(node) not in NOT_LOOKUPS and not f.into_module(node) \
                    and f.program(node.args[0]):
                out.append(("PDF02", node.lineno, "%s(%s) asks for the program by name"
                            % (_callee(node), f.program(node.args[0]))))
        if isinstance(node, ast.For):
            loops.append((node.target, node.iter, node.body + node.orelse, node.lineno))
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            parts = [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
            for gen in node.generators:
                loops.append((gen.target, gen.iter, parts + list(gen.ifs), node.lineno))
    for target, iterable, body, line in loops:
        if not isinstance(target, ast.Name) or not isinstance(iterable, (ast.List, ast.Tuple, ast.Set)):
            continue
        held = [f.program(e) for e in iterable.elts if f.program(e)]
        if not held:
            continue
        for part in body:
            hit = next((c for c in ast.walk(part) if isinstance(c, ast.Call) and c.args
                        and isinstance(c.args[0], ast.Name) and c.args[0].id == target.id
                        and _callee(c) not in NOT_LOOKUPS and not f.into_module(c)), None)
            if hit is not None:
                out.append(("PDF03", line, "a loop over names holding %s calls %s(%s)"
                            % ("+".join(held), _callee(hit), target.id)))
                break
    return out


def _scratch_findings(f):
    out = []
    for node in ast.walk(f.tree):
        names = []
        if isinstance(node, ast.Call) and node.args:
            fn = node.func
            if isinstance(fn, ast.Attribute) and fn.attr in ("get", "pop", "setdefault") and _is_environ(fn.value):
                names = f.strings(node.args[0])
            elif (isinstance(fn, ast.Attribute) and fn.attr == "getenv") or \
                    (isinstance(fn, ast.Name) and fn.id == "getenv"):
                names = f.strings(node.args[0])
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load) and _is_environ(node.value):
            names = f.strings(node.slice)
        elif isinstance(node, ast.Compare) and any(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops) \
                and any(_is_environ(c) for c in node.comparators):
            names = f.strings(node.left)
        for n in sorted(n for n in names if scratch_name(n)):
            out.append(("SCR01", node.lineno, "reads the environment name %s" % n))
    return out


def check_folder(scripts_dir):
    """Every finding over the .py files of one folder: [(code, file, line, message)], sorted."""
    files = sorted(fn for fn in os.listdir(scripts_dir) if fn.endswith(".py")
                   and os.path.isfile(os.path.join(scripts_dir, fn)))
    modules = {fn[:-3] for fn in files}
    parsed, constants = {}, {}
    for fn in files:
        with open(os.path.join(scripts_dir, fn), "rb") as fh:
            tree = ast.parse(fh.read(), filename=fn)
        parsed[fn] = tree
        constants[fn[:-3]] = {k: v for k, v in _bound_strings_module(tree).items()}
    findings = []
    for fn in files:
        tree = parsed[fn]
        aliases, names = _module_aliases(tree, modules)
        f = _File(fn, tree, _bound_strings(tree), aliases, names, constants)
        if fn != MODULE_FILE:
            findings.extend((c, fn, ln, m) for c, ln, m in _pdf_findings(f))
        findings.extend((c, fn, ln, m) for c, ln, m in _scratch_findings(f))
    return sorted(set(findings), key=lambda x: (x[1], x[2], x[0], x[3]))


def _bound_strings_module(tree):
    """The strings bound to names at the file's top level only (what another file can read as M.NAME)."""
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    out.setdefault(target.id, set()).add(node.value.value)
    return out


def check_repository():
    findings = check_folder(HERE)
    print("%s: scripts/ of %s (%d files)" % (CHECK_ID, ROOT, len([f for f in os.listdir(HERE) if f.endswith(".py")])))
    for code, fn, line, message in findings:
        print("  FINDING %s scripts/%s:%d: %s (%s)" % (code, fn, line, message, CODES[code]))
    print("RESULT: %d ERROR" % len(findings))
    print("VERDICT: %s" % ("OK (every start and presence test of pdftotext and pdfinfo goes through "
                           "scripts/_pdf_programs.py, and no script reads a scratch folder's name other than "
                           "CURRICULUM_AGENT_V3_SCRATCH; evidence, not certification)" if not findings else "FAIL"))
    return 1 if findings else 0


# =====================================================================================================
# the self-test: planted scripts, each in a folder of its own inside one world
# =====================================================================================================
# (case id, title, {file name: source}, the exact set of codes expected)
PLANTED = [
    ("PSC01", "a start by an argument list naming pdftotext fails PDF01",
     {"planted.py": 'import subprocess\nsubprocess.run(["pdftotext", "-enc", "UTF-8", "a.pdf", "-"])\n'},
     {"PDF01"}),
    ("PSC02", "a start of pdfinfo.exe by a tuple joined to more arguments fails PDF01",
     {"planted.py": 'import subprocess\nsubprocess.check_output(("PDFINFO.EXE",) + ("a.pdf",))\n'},
     {"PDF01"}),
    ("PSC03", "a start through a name bound to the program's name fails PDF01",
     {"planted.py": 'import subprocess\nTOOL = "pdftotext"\n\ndef go(p):\n    return subprocess.Popen([TOOL, p, "-"])\n'},
     {"PDF01"}),
    ("PSC04", "a command string that starts pdftotext fails PDF01",
     {"planted.py": 'import os\nos.system("pdftotext a.pdf out.txt")\n'},
     {"PDF01"}),
    ("PSC05", "shutil.which on pdfinfo fails PDF02",
     {"planted.py": 'import shutil\nHAVE = shutil.which("pdfinfo") is not None\n'},
     {"PDF02"}),
    ("PSC06", "a helper asked for pdftotext by name fails PDF02",
     {"planted.py": 'import shutil\n\ndef _have(t):\n    return shutil.which(t) is not None\n\nOK = _have("pdftotext")\n'},
     {"PDF02"}),
    ("PSC07", "a loop over tool names holding pdftotext that asks shutil.which fails PDF03",
     {"planted.py": 'import shutil\nfor tool in ("xelatex", "pdftotext"):\n    path = shutil.which(tool)\n'},
     {"PDF03"}),
    ("PSC08", "a comprehension over names holding pdfinfo that asks shutil.which fails PDF03",
     {"planted.py": 'import shutil\nfound = [shutil.which(t) for t in ["pdfinfo", "pdffonts"]]\n'},
     {"PDF03"}),
    ("PSC09", "a read of CURRICULUM_V3_SCRATCH fails SCR01",
     {"planted.py": 'import os\nbase = os.environ.get("CURRICULUM_V3_SCRATCH") or "."\n'},
     {"SCR01"}),
    ("PSC10", "a read of TEMP by subscript, and TMPDIR by getenv, fail SCR01",
     {"planted.py": 'import os\na = os.environ["TEMP"]\nb = os.getenv("TMPDIR")\n'},
     {"SCR01"}),
    ("PSC11", "a membership test of another scratch name on environ fails SCR01",
     {"planted.py": 'from os import environ\nhave = "MY_SCRATCH_ROOT" in environ\n'},
     {"SCR01"}),
    ("PSC12", "a scratch name bound in another file and read as MODULE.NAME fails SCR01",
     {"_planted_names.py": 'OTHER = "CURRICULUM_V3_SCRATCH"\n',
      "planted.py": 'import os\nimport _planted_names as pn\nroot = os.environ.get(pn.OTHER, "")\n'},
     {"SCR01"}),
    ("PSC13", "the clean twin: every start and presence test through the module, record fields named pdftotext, "
              "messages, and the allowed scratch name pass",
     {"planted.py": ('import os\nimport subprocess\nimport _pdf_programs as pdf_programs\n'
                     'text = subprocess.run([pdf_programs.require("pdftotext"), "-enc", "UTF-8", "a.pdf", "-"])\n'
                     'info = subprocess.run([pdf_programs.require("pdfinfo"), "a.pdf"])\n'
                     'ok = pdf_programs.available("pdftotext", "pdfinfo")\n'
                     'record = {"pdftotext": "x", "pdftotext_sha256": "y"}\n'
                     'value = record.get("pdftotext")\n'
                     'for field in ("pdflatex", "pdftotext", "pdftotext_sha256"):\n'
                     '    value = record.get(field)\n'
                     'message = "pdftotext could not read the rendered PDF"\n'
                     'renderer = "pdflatex_no_shell_escape_plus_pdftotext"\n'
                     'root = os.environ.get("CURRICULUM_AGENT_V3_SCRATCH", "")\n'
                     'have = "CURRICULUM_AGENT_V3_SCRATCH" in os.environ\n'
                     'epoch = os.environ.get("SOURCE_DATE_EPOCH")\n')},
     set()),
    ("PSC14", "the module's own file may find the programs by name (the exemption holds for _pdf_programs.py)",
     {"_pdf_programs.py": 'import shutil\nimport subprocess\nP = shutil.which("pdftotext")\n'
                          'subprocess.run(["pdfinfo", "-v"])\n'},
     set()),
    ("PSC15", "the exemption is the module's name only: the same text in another file fails PDF01 and PDF02",
     {"_pdf_programs_copy.py": 'import shutil\nimport subprocess\nP = shutil.which("pdftotext")\n'
                               'subprocess.run(["pdfinfo", "-v"])\n'},
     {"PDF01", "PDF02"}),
    ("PSC16", "the module's own file is still held to SCR01",
     {"_pdf_programs.py": 'import os\nbase = os.environ.get("CURRICULUM_V3_SCRATCH")\n'},
     {"SCR01"}),
]


def self_test():
    world = str(scratch.new_scratch_dir("v3-pdfscr-"))
    errors = 0
    print("%s --self-test (world %s, discarded through scripts/_scratch.py at the end)" % (CHECK_ID, world))
    seen = set()
    for case_id, title, files, expected in PLANTED:
        folder = os.path.join(world, case_id, "scripts")
        os.makedirs(folder)
        for name, source in files.items():
            with open(os.path.join(folder, name), "x", encoding="utf-8", newline="\n") as fh:
                fh.write(source)
        found = {c for c, _fn, _ln, _m in check_folder(folder)}
        ok = found == expected
        errors += not ok
        seen |= found if ok else set()
        print("  %-4s %s %s%s" % ("ok" if ok else "FAIL", case_id, title,
                                  "" if ok else " (expected %s, found %s)" % (sorted(expected), sorted(found))))
    missing = sorted(set(CODES) - seen)
    ok = not missing
    errors += not ok
    print("  %-4s PSC17 every rule code fails on a planted script%s" % ("ok" if ok else "FAIL",
                                                                       "" if ok else ": missing %s" % missing))
    findings = check_folder(HERE)
    ok = not findings
    errors += not ok
    print("  %-4s PSC18 the repository's scripts/ passes: no finding in %d files%s"
          % ("ok" if ok else "FAIL", len([f for f in os.listdir(HERE) if f.endswith(".py")]),
             "" if ok else ": %s" % ["%s scripts/%s:%d" % (c, fn, ln) for c, fn, ln, _m in findings[:6]]))
    gone = scratch.discard(world)
    print("  world %s: scripts/_scratch.py discard returned %s" % ("discarded" if gone else "NOT discarded", gone))
    print("RESULT: %d ERROR" % errors)
    print("self-test: %s" % ("OK" if not errors else "FAIL"))
    return 1 if errors else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=CHECK_ID)
    ap.add_argument("--self-test", action="store_true",
                    help="prove each rule on planted scripts in a discarded world, then check the repository")
    a = ap.parse_args(argv)
    return self_test() if a.self_test else check_repository()


if __name__ == "__main__":
    sys.exit(main())
