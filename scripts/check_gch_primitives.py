#!/usr/bin/env python3
"""check:gch_primitives: scripts/_gch/ keeps the rules that let it hold kernel code safely.

scripts/_gch/ holds code the kernels share and the parts of the large kernels that moved out of them
(CURR-HARNESS-V1-CODE-CLEANUP-001). scripts/_gch/__init__.py states its rules; this check reads them back from the
files. The check imports nothing: every file is parsed with ast and symtable.

WHAT IT CHECKS, over every .py file under scripts/_gch/:
  GCH01  every folder is a regular package: it holds an __init__.py. The validators' in-process purges find a
         module by its file, and a namespace package has none.
  GCH02  no location state: no module reads __file__ (its own or another module's), ROOT, HERE, EXECUTION_ROOT,
         REPO_ROOT, SCRIPTS or SCRIPTS_DIR at module level.
  GCH03  imports are absolute; no module imports the top-level module its package moved out of; the imports
         between _gch modules have no cycle.
  GCH04  no unused import: every name a module imports is read somewhere in it.
  GCH05  every package is registered below with the module it moved out of (its facade), and every name a package
         module defines at its top level is imported back by that facade (`from _gch.<package>.<module> import
         ...`), so every name keeps its old home.
  GCH06  the absence scans that read a kernel's own file, repeated over the modules moved out of it (top-level
         _gch modules get every scan). Each finding names the validator case it repeats:
           WT233  a chmod that sets the write bit alone (validate_v3_weekly_teaching_guide.py, WT233)
           WT234  a text-mode subprocess.run without encoding="utf-8" and errors="replace" (same file, WT234)
           WG06   an import of the legacy section-neutral lexicon (validate_v3_weekly_instructor_guide.py, WG06;
                  WG92 reads the successor family's top-level files for it, which no longer hold the
                  modules moved out of the guide)
           CL13   the lab fixtures' authority source (validate_v3_course_draft_labs.py, CL13)
           SP01   the route fixtures' authority source (validate_v3_course_draft_offering_route.py, SP01)
           CD16   a deciding-shaped callable name (validate_v3_course_draft.py, CD16)
           AD21   an assignment into os.environ (validate_v3_assessment_draft.py, AD21)
           AD28   the weaker symlink-only test (same file, AD28)
           AD41   a local scratch lock or a reach into the scratch registry (same file, AD35 and AD41)
           AD50   a hard-coded course label or term in the title block (same file, AD50)
           AD48   the reproducibility verdict read as a plain bool (same file, AD48)
           AD55   the attempt history's diagnostic field names (same file, AD55)
           AD35G  a mutation of the scratch registry; this scan reads every module, as AD35-G does
  GCH07  check:pdf_programs_and_scratch over each scripts/_gch folder (decision D7), through its own check_folder.
         Its module names resolve within one folder, so a call from here into scripts/_pdf_programs.py with a
         program's name would be reported, never missed.
  GCH08  no file of scripts/, at any depth, names a libyaml loader or libyaml's own module: YAML is read with
         pure-Python SafeLoader refusal semantics only (the B2 ruling).

WHAT IT CANNOT SEE: a name built at run time (getattr with a computed name, importlib with a variable); text a
scan would match only after formatting; and anything outside scripts/.

MODES. With no argument it checks the repository's scripts/_gch/ (and scripts/ for GCH08) and prints each finding
with its file and line. --self-test plants small scripts/ trees in a world of its own, allocated through
scripts/_scratch.py: each rule fails on its planted tree and the clean tree passes; then the repository is checked;
then the two shared primitives are imported from scripts/_gch and held to their contracts there (GCS28 the lock
file, GCS29 the record stamps); the world is discarded through scripts/_scratch.py at the end, and what that
discard returned is printed. It writes nothing but the self-test's world. Exit 0 = clean. Evidence, not
certification.
"""
import argparse
import ast
import os
import re
import symtable
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import _scratch as scratch  # noqa: E402
import check_pdf_programs_and_scratch as pdfscr  # noqa: E402

CHECK_ID = "check:gch_primitives"
GCH = "_gch"
CODES = {
    "GCH01": "a folder of scripts/_gch is not a regular package",
    "GCH02": "location state in a _gch module",
    "GCH03": "an import that is relative, reaches back to the module's own facade, or closes a cycle",
    "GCH04": "an unused import",
    "GCH05": "a package without a facade, or a name its facade does not import back",
    "GCH06": "a pattern a kernel's own absence scan forbids",
    "GCH07": "a finding of check:pdf_programs_and_scratch",
    "GCH08": "a libyaml loader named in scripts/",
}
# package folder under scripts/_gch -> (the top-level module it moved out of, the absence scans that module's own
# file is held to)
PACKAGES = {
    "guide": ("_weekly_instructor_guide", ("WT233", "WT234", "WG06")),
    "course_draft": ("_course_draft", ("CL13", "SP01", "CD16")),
    "assessment_content": ("_assessment_draft_content", ("AD21", "AD28", "AD41", "AD50")),
    "assessment_draft": ("_assessment_draft", ("AD48", "AD55")),
}
LOCATION_NAMES = {"__file__", "ROOT", "HERE", "EXECUTION_ROOT", "REPO_ROOT", "SCRIPTS", "SCRIPTS_DIR"}
# Needles are SPELLED in parts where a validator reads every module of scripts/ for them (AD35-G), so this file
# never matches its own scan.
NEEDLES = {
    "WG06": ("import _ig_" + "week",),
    "CL13": ("course_draft_lab_fixtures/" + "authority", "SYNTHETIC_" + "AUTHORITY_SOURCE"),
    "SP01": ("route/" + "authority",),
    "AD21": ("os.environ" + "[",),
    "AD28": ("Path.is_" + "symlink()",),
    "AD41": ("_SCRATCH_" + "SEAM_LOCK", "import " + "threading", "_ALLO" + "CATED"),
    "AD50": ("MATH " + "21003", "Fall " + "2026"),
    "AD48": ('bool(result["pdf_' + 'reproducible"])',),
    "AD55": ("displaced_root_" + "readonly_cleared", "rollback_" + "unresolved"),
    "AD35G": ("_ALLO" + "CATED.append", "_ALLO" + "CATED.remove"),
}
EVERY_MODULE_SCANS = ("AD35G",)
ALL_SCANS = ("WT233", "WT234", "WG06", "CL13", "SP01", "CD16", "AD21", "AD28", "AD41", "AD50", "AD48", "AD55")
WT233_RX = re.compile(r"^[ \t]*os\.chmod\([\w.]+,\s*stat\.S_IWRITE\)", re.M)
CD16_RX = re.compile(r"^(issue|mint|forge|sign|self_issue|authorize|approve|decide|grant|adjudicate)", re.I)
# libyaml's loader classes and module, written so that this pattern does not match its own text
LIBYAML_RX = re.compile(r"\bC(?:Safe|Base|Full|Unsafe)?Load" r"er\b|\byaml\.c" r"yaml\b|__with_lib" r"yaml__")


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _gch_files(scripts_dir):
    """(folders, files): every folder under scripts/_gch and every .py file in them, as paths relative to scripts/,
    sorted, __pycache__ left out."""
    folders, files = [], []
    base = os.path.join(scripts_dir, GCH)
    if not os.path.isdir(base):
        return folders, files
    for folder, dirs, fns in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        rel = os.path.relpath(folder, scripts_dir).replace(os.sep, "/")
        folders.append(rel)
        files.extend(rel + "/" + fn for fn in sorted(fns) if fn.endswith(".py"))
    return folders, files


def _module_name(rel):
    """`_gch/guide/common.py` -> `_gch.guide.common`; `_gch/guide/__init__.py` -> `_gch.guide`."""
    name = rel[:-3].replace("/", ".")
    return name[:-len(".__init__")] if name.endswith(".__init__") else name


def _package_of(rel):
    """The package folder a file sits in (`guide`), or None for a top-level _gch module."""
    parts = rel.split("/")
    return parts[1] if len(parts) > 2 else None


def _globals_read(source, name):
    """Every name some scope of `source` resolves at module level, and the names its module scope imports but no
    scope reads."""
    top = symtable.symtable(source, name, "exec")
    used = {s.get_name() for s in top.get_symbols() if s.is_referenced()}

    def walk(t):
        for child in t.get_children():
            for s in child.get_symbols():
                if not s.is_free() and ((s.is_global() and s.is_referenced())
                                        or (child.get_type() == "class" and s.is_referenced() and not s.is_local())):
                    used.add(s.get_name())
            walk(child)
    walk(top)
    imported = {s.get_name() for s in top.get_symbols() if s.is_imported()}
    return used, imported - used


def _top_level_names(tree):
    names = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            names.extend(n.id for t in targets if isinstance(t, (ast.Name, ast.Tuple, ast.List))
                         for n in ast.walk(t) if isinstance(n, ast.Name))
    return names


def _scan(case, text, tree):
    """[(line, message)] for one absence scan over one module."""
    out = []
    if case == "WT233":
        for m in WT233_RX.finditer(text):
            out.append((text.count("\n", 0, m.start()) + 1, "a chmod that sets the write bit alone"))
    elif case == "WT234":
        for m in re.finditer(r"subprocess\.run\(", text):
            call = text[m.start():text.find(")\n", m.start()) + 1]
            if "text=True" in call and not ('encoding="utf-8"' in call and 'errors="replace"' in call):
                out.append((text.count("\n", 0, m.start()) + 1,
                            'a text-mode subprocess.run without encoding="utf-8" and errors="replace"'))
    elif case == "CD16":
        for node in tree.body:
            for name in _top_level_names(ast.Module(body=[node], type_ignores=[])):
                if CD16_RX.match(name) and not isinstance(node, ast.ClassDef):
                    out.append((node.lineno, "a deciding-shaped callable name: %s" % name))
    else:
        for needle in NEEDLES[case]:
            at = text.find(needle)
            if at >= 0:
                out.append((text.count("\n", 0, at) + 1, "%r" % needle))
    return [(line, "%s: %s" % (case, msg)) for line, msg in out]


def check_tree(scripts_dir, packages=None):
    """Every finding over one scripts/ folder: [(code, path relative to scripts/, line, message)], sorted."""
    packages = PACKAGES if packages is None else packages
    findings = []
    folders, files = _gch_files(scripts_dir)
    # GCH01
    for folder in folders:
        if not os.path.isfile(os.path.join(scripts_dir, folder, "__init__.py")):
            findings.append(("GCH01", folder, 0, "no __init__.py"))
    parsed = {}
    for rel in files:
        text = _read(os.path.join(scripts_dir, rel))
        try:
            parsed[rel] = (text, ast.parse(text, filename=rel))
        except SyntaxError as exc:
            findings.append(("GCH03", rel, exc.lineno or 0, "does not parse: %s" % exc.msg))
    modules = {_module_name(rel): rel for rel in parsed}
    graph = {}
    for rel, (text, tree) in parsed.items():
        pkg = _package_of(rel)
        facade = packages.get(pkg, (None, ()))[0] if pkg else None
        used, unused = _globals_read(text, rel)
        # GCH02
        for name in sorted(used & LOCATION_NAMES):
            findings.append(("GCH02", rel, 0, "reads %s" % name))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "__file__":
                findings.append(("GCH02", rel, node.lineno, "reads a module's __file__"))
        # GCH03, and the edges between _gch modules
        deps = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                findings.append(("GCH03", rel, node.lineno, "a relative import"))
                continue
            targets = []
            if isinstance(node, ast.Import):
                targets = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                targets = [node.module] + ["%s.%s" % (node.module, a.name) for a in node.names]
            for t in targets:
                if facade and t.split(".")[0] == facade:
                    findings.append(("GCH03", rel, node.lineno,
                                     "imports %s, the module its package moved out of" % facade))
                parts = t.split(".")
                reached = [".".join(parts[:i]) for i in range(len(parts), 0, -1) if ".".join(parts[:i]) in modules]
                if reached:
                    deps.add(reached[0])          # the module itself; the packages on the way hold docstrings only
        graph[_module_name(rel)] = deps - {_module_name(rel)}
        # GCH04
        for name in sorted(unused - {"annotations"}):
            findings.append(("GCH04", rel, 0, "imports %s and never reads it" % name))
        # GCH06
        scans = packages[pkg][1] if pkg in packages else (() if pkg else ALL_SCANS)
        for case in tuple(scans) + EVERY_MODULE_SCANS:
            findings.extend(("GCH06", rel, line, msg) for line, msg in _scan(case, text, tree))
    # GCH03: cycles among the _gch modules
    state = {}

    def visit(node, path):
        state[node] = 1
        for dep in sorted(graph.get(node, ())):
            if state.get(dep) == 1:
                cycle = path[path.index(dep):] + [dep] if dep in path else [node, dep]
                findings.append(("GCH03", modules[node], 0, "import cycle: %s" % " -> ".join(cycle)))
            elif dep not in state:
                visit(dep, path + [dep])
        state[node] = 2
    for node in sorted(graph):
        if node not in state:
            visit(node, [node])
    # GCH05
    for folder in folders:
        parts = folder.split("/")
        if len(parts) == 2 and parts[1] not in packages:
            findings.append(("GCH05", folder, 0, "a package not registered with the module it moved out of"))
    imported_back = {}
    for pkg, (facade, _scans) in packages.items():
        path = os.path.join(scripts_dir, facade + ".py")
        if not os.path.isfile(path):
            continue
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("%s.%s." % (GCH, pkg)):
                imported_back.setdefault(node.module, set()).update(a.name for a in node.names if not a.asname)
    for rel, (text, tree) in parsed.items():
        pkg = _package_of(rel)
        if pkg not in packages or rel.endswith("/__init__.py"):
            continue
        missing = [n for n in _top_level_names(tree) if n not in imported_back.get(_module_name(rel), set())]
        if missing:
            findings.append(("GCH05", rel, 0, "scripts/%s.py does not import back %s"
                             % (packages[pkg][0], missing[:8])))
    # GCH07
    for folder in folders:
        for code, fn, line, message in pdfscr.check_folder(os.path.join(scripts_dir, folder)):
            findings.append(("GCH07", folder + "/" + fn, line, "%s %s" % (code, message)))
    # GCH08
    for folder, dirs, fns in os.walk(scripts_dir):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for fn in sorted(fns):
            if fn.endswith(".py"):
                text = _read(os.path.join(folder, fn))
                for m in LIBYAML_RX.finditer(text):
                    rel = os.path.relpath(os.path.join(folder, fn), scripts_dir).replace(os.sep, "/")
                    findings.append(("GCH08", rel, text.count("\n", 0, m.start()) + 1, "names %s" % m.group(0)))
    return sorted(set(findings), key=lambda x: (x[1], x[2], x[0], x[3]))


def check_repository():
    folders, files = _gch_files(HERE)
    findings = check_tree(HERE)
    print("%s: scripts/_gch of %s (%d files in %d folders)" % (CHECK_ID, ROOT, len(files), len(folders)))
    for code, rel, line, message in findings:
        print("  FINDING %s scripts/%s:%d: %s (%s)" % (code, rel, line, message, CODES[code]))
    print("RESULT: %d ERROR" % len(findings))
    print("VERDICT: %s" % ("OK (scripts/_gch keeps its rules: regular packages, no location state, absolute and "
                           "acyclic imports, every name imported back by its facade, the kernels' absence scans "
                           "and check:pdf_programs_and_scratch clean, no libyaml loader in scripts/; evidence, "
                           "not certification)" if not findings else "FAIL"))
    return 1 if findings else 0


# =====================================================================================================
# the self-test: planted scripts/ trees, each in a folder of its own inside one world
# =====================================================================================================
DEMO = {"demo": ("_demo_kernel", ("WT233", "WT234", "WG06", "CL13", "SP01", "CD16", "AD21", "AD28", "AD41",
                                  "AD50", "AD48", "AD55"))}
CLEAN = {
    "_demo_kernel.py": "import sys\nfrom _gch.demo.parts import helper  # noqa: E402\n\n\ndef run():\n"
                       "    return helper(sys.argv)\n",
    "_gch/__init__.py": '"""planted"""\n',
    "_gch/demo/__init__.py": '"""planted"""\n',
    "_gch/demo/parts.py": '"""planted"""\nimport os\n\n\ndef helper(args):\n    return os.sep.join(args)\n',
}


def _with(changes):
    tree = dict(CLEAN)
    tree.update(changes)
    return {k: v for k, v in tree.items() if v is not None}


def _parts(body):
    return {"_gch/demo/parts.py": '"""planted"""\nimport os\nimport stat\nimport subprocess\n\n\n'
                                  "def helper(args):\n    return os.sep.join(args), stat, subprocess\n\n\n" + body}


# (case id, title, files, the exact set of codes expected, the GCH06 case the finding must name or None)
PLANTED = [
    ("GCS01", "the clean tree passes", CLEAN, set(), None),
    ("GCS02", "a folder without __init__.py", _with({"_gch/demo/sub/x.py": '"""planted"""\n'}), {"GCH01"}, None),
    ("GCS03", "a module that reads __file__", _with({"_gch/demo/parts.py": '"""planted"""\nimport os\n\n\n'
                                                     'def helper(args):\n    return os.path.dirname(__file__)\n'}),
     {"GCH02"}, None),
    ("GCS04", "a module that reads another module's __file__",
     _with({"_gch/demo/parts.py": '"""planted"""\nimport os\n\n\ndef helper(args):\n    return os.__file__\n'}),
     {"GCH02"}, None),
    ("GCS05", "a relative import", _with({"_gch/demo/parts.py": '"""planted"""\nfrom . import other\n\n\n'
                                                               'def helper(args):\n    return other\n',
                                         "_gch/demo/other.py": '"""planted"""\n'}), {"GCH03"}, None),
    ("GCS06", "an import of the module the package moved out of",
     _with({"_gch/demo/parts.py": '"""planted"""\nimport _demo_kernel\n\n\ndef helper(args):\n'
                                  '    return _demo_kernel.run\n'}), {"GCH03"}, None),
    ("GCS07", "an import cycle between two modules",
     _with({"_demo_kernel.py": "from _gch.demo.parts import helper  # noqa: E402\n"
                               "from _gch.demo.other import back  # noqa: E402\n",
            "_gch/demo/parts.py": '"""planted"""\nfrom _gch.demo.other import back\n\n\ndef helper(args):\n'
                                  '    return back\n',
            "_gch/demo/other.py": '"""planted"""\nfrom _gch.demo.parts import helper\n\n\ndef back():\n'
                                  '    return helper\n'}), {"GCH03"}, None),
    ("GCS08", "an unused import", _with({"_gch/demo/parts.py": '"""planted"""\nimport os\nimport re\n\n\n'
                                                              'def helper(args):\n    return os.sep.join(args)\n'}),
     {"GCH04"}, None),
    ("GCS09", "a name the facade does not import back",
     _with({"_gch/demo/parts.py": CLEAN["_gch/demo/parts.py"] + "\n\nLIMIT = 3\n"}), {"GCH05"}, None),
    ("GCS10", "a package registered with no facade",
     _with({"_gch/stray/__init__.py": '"""planted"""\n', "_gch/stray/m.py": '"""planted"""\nX = 1\n'}),
     {"GCH05"}, None),
    ("GCS11", "WT233 repeated", _with(_parts("def bare(p):\n    os.chmod(p, stat.S_IWRITE)\n")), {"GCH05", "GCH06"},
     "WT233"),
    ("GCS12", "WT234 repeated", _with(_parts("def child(argv):\n    return subprocess.run(argv, capture_output=True, "
                                             "text=True)\n")), {"GCH05", "GCH06"}, "WT234"),
    ("GCS13", "CD16 repeated", _with(_parts("def approve_plan(args):\n    return args\n")), {"GCH05", "GCH06"},
     "CD16"),
] + [
    ("GCS%02d" % (14 + i), "%s repeated" % case, _with(_parts("NOTE = %r\n" % NEEDLES[case][0])), {"GCH05", "GCH06"},
     case)
    for i, case in enumerate(("WG06", "CL13", "SP01", "AD21", "AD28", "AD41", "AD50", "AD48", "AD55", "AD35G"))
] + [
    ("GCS24", "check:pdf_programs_and_scratch repeated over a _gch folder",
     _with({"_gch/demo/parts.py": '"""planted"""\nimport subprocess\n\n\ndef helper(args):\n'
                                  '    return subprocess.run(["pdfinfo", "-v"])\n'}), {"GCH07"}, None),
    ("GCS25", "a libyaml loader named anywhere in scripts/",
     _with({"x_reader.py": "import yaml\n\n\ndef read(t):\n    return yaml.load(t, Loader=yaml.C" + "SafeLoader)\n"}),
     {"GCH08"}, None),
]


def self_test():
    world = str(scratch.new_scratch_dir("v3-gch-"))
    errors = 0
    print("%s --self-test (world %s, discarded through scripts/_scratch.py at the end)" % (CHECK_ID, world))
    seen = set()
    for case_id, title, files, expected, scan in PLANTED:
        folder = os.path.join(world, case_id, "scripts")
        for name, source in files.items():
            path = os.path.join(folder, *name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "x", encoding="utf-8", newline="\n") as fh:
                fh.write(source)
        found = check_tree(folder, DEMO)
        codes = {c for c, _rel, _ln, _m in found}
        ok = codes == expected and (scan is None or any(m.startswith(scan + ":") for c, _r, _l, m in found
                                                        if c == "GCH06"))
        errors += not ok
        seen |= codes if ok else set()
        print("  %-4s %s %s%s" % ("ok" if ok else "FAIL", case_id, title,
                                  "" if ok else " (expected %s, found %s)" % (sorted(expected),
                                                                              [(c, m) for c, _r, _l, m in found][:4])))
    missing = sorted(set(CODES) - seen)
    ok = not missing
    errors += not ok
    print("  %-4s GCS26 every rule code fails on a planted tree%s" % ("ok" if ok else "FAIL",
                                                                     "" if ok else ": missing %s" % missing))
    findings = check_tree(HERE)
    ok = not findings
    errors += not ok
    print("  %-4s GCS27 the repository's scripts/_gch passes: no finding in %d files%s"
          % ("ok" if ok else "FAIL", len(_gch_files(HERE)[1]),
             "" if ok else ": %s" % ["%s scripts/%s:%d" % (c, rel, ln) for c, rel, ln, _m in findings[:6]]))
    # GCS28-29: the two shared primitives (decision D4), imported from the repository, held to their contracts
    from _gch import locks, stamps
    lock = os.path.join(world, "GCS28", "approval.lock")
    steps = {}
    try:
        os.makedirs(os.path.dirname(lock))
        fd = locks.create_exclusive(lock)
        steps["created"] = isinstance(fd, int) and os.path.isfile(lock)
        try:
            locks.create_exclusive(lock)
            steps["second creation refused"] = False
        except FileExistsError:
            steps["second creation refused"] = True
        os.close(fd)
        locks.release(lock)
        steps["removed"] = not os.path.exists(lock)
        locks.release(lock)
        steps["vanished file released"] = True
    except OSError as exc:
        steps["error"] = "%s: %s" % (type(exc).__name__, exc)
    ok = bool(steps) and all(v is True for v in steps.values())
    errors += not ok
    print("  %-4s GCS28 the lock file: created exclusively, a second creation refused with FileExistsError, "
          "removed on release, a vanished file released quietly%s" % ("ok" if ok else "FAIL",
                                                                 "" if ok else ": %s" % steps))
    ok = (stamps._now("2026-01-02T03:04:05") == "2026-01-02T03:04:05"
          and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", stamps._now()) is not None
          and re.fullmatch(r"\d{4}-\d\d-\d\d", stamps._today()) is not None
          and stamps._sha256_bytes(b"abc")
          == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    errors += not ok
    print("  %-4s GCS29 the record stamps: a given time kept, the clock's and the date's shapes, the SHA-256 "
          "of b\"abc\"" % ("ok" if ok else "FAIL"))
    gone = scratch.discard(world)
    print("  world %s: scripts/_scratch.py discard returned %s" % ("discarded" if gone else "NOT discarded", gone))
    print("RESULT: %d ERROR" % errors)
    print("self-test: %s" % ("OK" if not errors else "FAIL"))
    return 1 if errors else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=CHECK_ID)
    ap.add_argument("--self-test", action="store_true",
                    help="prove each rule on planted scripts/ trees in a discarded world, then check the repository")
    a = ap.parse_args(argv)
    return self_test() if a.self_test else check_repository()


if __name__ == "__main__":
    sys.exit(main())
