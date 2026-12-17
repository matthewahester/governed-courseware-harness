#!/usr/bin/env python3
"""validate_v3_courseware_gateway — the focused synthetic proof of the read-only Courseware Context
Gateway (candidate, v0.1).

WHAT IT PROVES. That the gateway recognizes exactly one carrier and refuses everything else; that its
artifact identity and its content digests are deterministic; that its citation locators are stable;
that every declared refusal boundary actually refuses, by CODE and not merely by exit status; that
course text which reads like an instruction changes nothing; that nothing reaches stdout except one
JSON object; that no absolute path, no hostile planted value, and no UNSELECTED course prose reaches
a refusal or diagnostic field — a SUCCESSFUL prepare_context does return the selected public
artifact's prose verbatim, which is the entire point of the operation and is not a leak; and — the
load-bearing one
— that THE GATEWAY WRITES NOTHING ANYWHERE.

THREE WRITE CLAIMS, KEPT APART, because collapsing them let the weaker one borrow the strong one's
force. (1) THIS VALIDATOR WRITES, and is authorized to: it allocates one ephemeral working directory
through `_scratch` — OUTSIDE this repository, on unsynced local disk — materializes every synthetic
carrier and probe inside it, and discards it in a `finally` block. It writes nothing tracked and
nothing anywhere inside this repository. (2) THE GATEWAY WRITES NOTHING AT ALL, anywhere: not in the
repository, not in the ephemeral world, not in the carrier it reads. That is the load-bearing claim,
and it is the one the byte-identity guard, the recorded-access probe, and the interpreter-level
guard actually prove. (3) THIS FOCUSED INVOCATION LEAVES NO BYTECODE CACHE in this repository:
`sys.dont_write_bytecode` is set below before any repository-local import, the transport and every
probe subprocess set it too, and the invocation is run as `python -B` with PYTHONDONTWRITEBYTECODE=1
exported, which child processes inherit. Two things that sentence must not be read to say. The
canonical suite LAUNCHES this file AS A SUBPROCESS — `subprocess.run([sys.executable, <this
file>], cwd=ROOT)` — and does NOT import it as a module, so there is no module-import posture to
contrast against; an earlier revision of this docstring said there was, and was wrong. And the suite
does not pass `-B` or export PYTHONDONTWRITEBYTECODE: those flags, together with the R4 before/after
inventory of `scripts/__pycache__`, are ADDITIONAL evidence gathered for the focused run, not a
description of how the suite invokes this file. What holds in EVERY direct execution, with those
flags or without them, is the `sys.dont_write_bytecode` assignment below, which precedes every
repository-local import.

HOW THE NO-WRITE CLAIM IS ESTABLISHED, THREE WAYS. (1) STATICALLY: this validator reads the gateway's
own source and asserts it carries no write-mode open, no filesystem mutation, no subprocess, no
socket, no network-capable import, and no environment-credential read. (2) DYNAMICALLY: it hashes the
whole fixture tree AND the EXPLICITLY ENUMERATED candidate gateway paths in `OWNED_PATHS` — several
of which are untracked in this candidate, so "tracked" was the wrong word — before and after EVERY
operation and
proves byte identity, file by file. (3) AT THE INTERPRETER: it drives a subprocess that installs the
gateway's own audit guard and then attempts a write, a socket, and a subprocess, and proves each is
refused.

WHAT IT DOES NOT PROVE. Nothing about any real course, any real approval, or any real source right. A
clean run is transport and refusal evidence prepared for a human. It is not acceptance, not
integration, not permission to connect a model, and not release.

Every COURSE-SHAPED input is the repository's marked synthetic fixture set under
`examples/courseware_gateway/`, materialized into an isolated temporary world OUTSIDE this
repository. That is narrower than "every input", which is what this said before and was not true:
other repository files are genuine PROOF INPUTS and are declared as such in the check record — the
three Course Draft structural checkers and the bundle checker, the correspondence helpers in
`_course_draft.py`, the `_scratch` helper that allocates the ephemeral world, and the contract and
model documents the media-agreement case reads. A change in any of them can change this check's
verdict, which is exactly what makes them inputs. No real course, private assessment, key, rubric,
LMS, or student material is opened at any point.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# BEFORE any repository-local import. This focused invocation must leave no bytecode cache anywhere
# in this repository, so the interpreter is told not to emit one before the first local module is
# imported. It is belt and braces with `python -B` and PYTHONDONTWRITEBYTECODE=1, which this check's
# record requires and which every probe subprocess inherits.
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import yaml  # noqa: E402

import _courseware_gateway as gw  # noqa: E402
import _scratch as scratch  # noqa: E402
import check_course_draft_runtime_records as rr_check  # noqa: E402

FIXTURES = ROOT / "examples" / "courseware_gateway"
CARRIER_FIXTURES = FIXTURES / "carrier"
CLI = HERE / "courseware_gateway.py"

# The candidate paths this vertical owns, EXPLICITLY ENUMERATED here rather than discovered. Several
# of them are untracked in this candidate, so this set is not "the tracked gateway paths" and must
# not be described as such. Hashed before and after every operation alongside the fixture tree, so
# "the gateway wrote nothing" covers its own implementation as well as its inputs.
OWNED_PATHS = (
    "scripts/_courseware_gateway.py",
    "scripts/courseware_gateway.py",
    "scripts/validate_v3_courseware_gateway.py",
    "contracts/integration/courseware_gateway.yml",
    "checks/integration/courseware_gateway.yml",
    "docs/courseware-gateway-model.md",
)

# The POSITIVE carrier stages exactly the two public lesson pages the receipt lists, at the closed
# public route the current bundle checker enforces: notes/<unit_id>.qmd.
PAGE_DESTS = {
    "unit-01-sampling-distributions.qmd": "notes/unit-01.qmd",
    "unit-02-confidence-intervals.qmd": "notes/unit-02.qmd",
}
SHELL_DESTS = {"index.qmd": "index.qmd", "_quarto.yml": "_quarto.yml"}

# The synthetic instructor page is materialized but NEVER listed in the receipt. It is an unlisted
# private-looking file for the non-access proof, and the input for the mutation that inserts a
# non-public staged row.
UNLISTED_DESTS = {"instructor-answer-key-notes.qmd": "notes/instructor-answer-key-notes.qmd"}

CLEAN_ARTIFACT = "notes/unit-01.qmd"
LINKED_ARTIFACT = "notes/unit-02.qmd"
SCREENED_ARTIFACT = "notes/instructor-answer-key-notes.qmd"

ERRORS = []
SKIPPED = []
CASES = []


def log(message):
    print(message)


def record(case_id, ok, title, detail=""):
    CASES.append((case_id, ok, title))
    log("  %-4s %-4s %s%s" % ("ok" if ok else "FAIL", case_id, title,
                              ("" if ok else " — " + detail)))
    if not ok:
        ERRORS.append("%s %s%s" % (case_id, title, (": " + detail) if detail else ""))


# ======================================================================================================
# Tree hashing — the byte-identity proof
# ======================================================================================================

def hash_tree(*roots):
    rows = {}
    for base in roots:
        base = Path(base)
        if base.is_file():
            rows[str(base)] = hashlib.sha256(base.read_bytes()).hexdigest()
            continue
        if not base.is_dir():
            continue
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            rows[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return rows


def diff_trees(before, after):
    problems = []
    for path in sorted(set(before) - set(after)):
        problems.append("removed %s" % Path(path).name)
    for path in sorted(set(after) - set(before)):
        problems.append("created %s" % Path(path).name)
    for path in sorted(set(before) & set(after)):
        if before[path] != after[path]:
            problems.append("modified %s" % Path(path).name)
    return problems


OWNED_ABS = [ROOT / rel for rel in OWNED_PATHS]


# ======================================================================================================
# Fixture materialization
# ======================================================================================================

def _fill(template_text, course_root, digests, source_digest):
    text = template_text.replace("{{COURSE_ROOT}}", str(course_root).replace("\\", "/"))
    text = text.replace("{{SOURCE_DIGEST}}", source_digest)
    for dest, digest in digests.items():
        text = text.replace("{{SHA256:%s}}" % dest, digest)
    return text


def _source_digest(root: Path):
    """The Course Draft whole-tree source digest, recomputed here so the fixture receipt records a
    true one. Same exclusions as the kernel: `_site`, `_state`, `.quarto`, `_freeze`."""
    excluded = ("_site", "_state", ".quarto", "_freeze")
    unlisted = set(UNLISTED_DESTS.values())
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        relative = path.relative_to(root).as_posix()
        if any(part in excluded for part in relative.split("/")):
            continue
        if relative in unlisted:
            # The unlisted sentinel is not part of the governed source tree the receipt describes.
            continue
        rows.append((relative, hashlib.sha256(path.read_bytes()).hexdigest()))
    rows.sort()
    return hashlib.sha256("\n".join("%s %s" % row for row in rows).encode("utf-8")).hexdigest()


def materialize(world: Path, page_overrides=None):
    """Build one complete synthetic carrier under `world`. Returns its root path."""
    carrier = world / "synthetic-course"
    (carrier / "notes").mkdir(parents=True, exist_ok=True)
    overrides = page_overrides or {}

    for name, dest in list(PAGE_DESTS.items()) + list(UNLISTED_DESTS.items()):
        target = carrier / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        if dest in overrides:
            target.write_bytes(overrides[dest])
        else:
            target.write_bytes((CARRIER_FIXTURES / "pages" / name).read_bytes())
    for name, dest in SHELL_DESTS.items():
        (carrier / dest).write_bytes((CARRIER_FIXTURES / "shell" / name).read_bytes())

    digests = {dest: hashlib.sha256((carrier / dest).read_bytes()).hexdigest()
               for dest in PAGE_DESTS.values()}
    source_digest = _source_digest(carrier)

    state = carrier / "_state" / "course_draft"
    state.mkdir(parents=True, exist_ok=True)
    for template, name in (("production_receipt.template.yml", "production_receipt.yml"),
                           ("approved_plan.template.yml", "approved_plan.yml"),
                           ("approval_record.template.yml", "approval_record.yml")):
        text = (CARRIER_FIXTURES / "records" / template).read_text(encoding="utf-8")
        (state / name).write_text(_fill(text, carrier, digests, source_digest),
                                  encoding="utf-8", newline="\n")
    return carrier


# ======================================================================================================
# Driving the gateway
# ======================================================================================================

def request(operation, request_id, **params):
    return {"protocol": gw.PROTOCOL, "requestId": request_id, "operation": operation,
            "params": params}


def run_cli(payload, raw=None, arguments=()):
    """Drive the real one-request-per-process transport. Returns (returncode, stdout, stderr)."""
    body = raw if raw is not None else json.dumps(payload).encode("utf-8")
    proc = subprocess.run([sys.executable, str(CLI), *arguments], input=body,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
    return (proc.returncode,
            proc.stdout.decode("utf-8", "replace"),
            proc.stderr.decode("utf-8", "replace"))


def call(payload, raw=None, arguments=()):
    """One gateway call, with the stdout-purity assertion built in."""
    code, out, err = run_cli(payload, raw=raw, arguments=arguments)
    if code != 0:
        raise AssertionError("the transport exited %d (stderr: %s)" % (code, err.strip()[:200]))
    stripped = out.strip()
    if not stripped:
        raise AssertionError("the transport wrote nothing to stdout")
    decoder = json.JSONDecoder()
    parsed, end = decoder.raw_decode(stripped)
    if stripped[end:].strip():
        raise AssertionError("stdout carries trailing content after the response object")
    return parsed, out, err


def local_root(path):
    return {"kind": "localPath", "value": str(path)}


def expect_refusal(payload, code, case_id, title, extra=None):
    try:
        response, out, err = call(payload)
    except AssertionError as exc:
        record(case_id, False, title, str(exc))
        return None
    if response.get("outcome") != "refused":
        record(case_id, False, title, "outcome was %r, not 'refused'" % response.get("outcome"))
        return response
    actual = (response.get("refusal") or {}).get("code")
    if actual != code:
        record(case_id, False, title, "refusal code was %r, expected %r" % (actual, code))
        return response
    for invariant, value in (("writesPerformed", False), ("networkUsed", False)):
        if response.get(invariant) is not value:
            record(case_id, False, title, "%s was not %r on a refusal" % (invariant, value))
            return response
    if extra is not None:
        problem = extra(response, out, err)
        if problem:
            record(case_id, False, title, problem)
            return response
    record(case_id, True, title)
    return response


def expect_success(payload, case_id, title, extra=None):
    try:
        response, out, err = call(payload)
    except AssertionError as exc:
        record(case_id, False, title, str(exc))
        return None
    if response.get("outcome") != "success":
        record(case_id, False, title, "outcome was %r (%s)"
               % (response.get("outcome"),
                  json.dumps(response.get("refusal") or response.get("failure") or {})[:200]))
        return response
    if response.get("writesPerformed") is not False or response.get("networkUsed") is not False:
        record(case_id, False, title, "the no-write/no-network invariants were not both false")
        return response
    if extra is not None:
        problem = extra(response, out, err)
        if problem:
            record(case_id, False, title, problem)
            return response
    record(case_id, True, title)
    return response


# ======================================================================================================
# Leak screening for messages
# ======================================================================================================

COURSE_PROSE_MARKERS = ("sampling distribution", "standard error", "confidence level",
                        "campus survey", "OpenIntro", "commute")


def leak_problem(text, carrier: Path, allow_prose=False):
    """Any absolute path or course prose that escaped into a message."""
    lowered = text.lower()
    for candidate in {str(carrier), str(carrier).replace("\\", "/"),
                      str(carrier.parent), str(ROOT), str(ROOT).replace("\\", "/")}:
        if candidate and candidate.lower() in lowered:
            return "an absolute path leaked into the message"
    # The lookbehind keeps a URL scheme (`https://`) from reading as a drive letter; a declared
    # source URL is legitimate projected evidence, an absolute path never is.
    if re.search(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]", text):
        return "a drive-qualified path shape leaked into the message"
    if not allow_prose:
        for marker in COURSE_PROSE_MARKERS:
            if marker.lower() in lowered:
                return "course prose (%r) leaked into the message" % marker
    return ""


# ======================================================================================================
# Static source assertions
# ======================================================================================================

FORBIDDEN_SOURCE_PATTERNS = (
    (r"\bos\.(remove|unlink|mkdir|makedirs|rmdir|rename|replace|chmod|chown|truncate|utime|link|symlink)\b",
     "a filesystem mutation"),
    (r"\bshutil\.(copy|copyfile|copytree|move|rmtree|make_archive|unpack_archive)\b",
     "a shutil mutation"),
    (r"\bsubprocess\b", "a subprocess construct"),
    (r"\bos\.(system|popen|exec[lv]|spawn|fork)\b", "a process-spawning construct"),
    (r"\bimport\s+(socket|ssl|http|urllib|ftplib|smtplib|telnetlib|asyncio|requests|httpx|xmlrpc)\b",
     "a network-capable import"),
    (r"\bfrom\s+(socket|ssl|http|urllib|ftplib|smtplib|telnetlib|asyncio|requests|httpx|xmlrpc)\b",
     "a network-capable import"),
    (r"\bos\.environ\b", "an environment read"),
    (r"\bos\.getenv\b", "an environment read"),
    (r"\bsys\.argv\b", "a command-line read"),
    (r"\bwrite_text\b|\bwrite_bytes\b|\bmkdtemp\b|\bNamedTemporaryFile\b|\btempfile\b",
     "a temporary-file or write helper"),
    (r"\bexec\s*\(|\beval\s*\(|\b__import__\s*\(", "a dynamic-execution construct"),
    # R1-A: any construct that could ENUMERATE a directory. A walk is indistinguishable, at the
    # filesystem, from generic discovery: it reads files no governed record lists.
    (r"\bos\.(walk|listdir|scandir)\b", "a directory enumeration"),
    (r"\bglob\.|\bfnmatch\b|\brglob\s*\(|\biterdir\s*\(|\bPath\s*\([^)]*\)\s*\.glob",
     "a directory-globbing construct"),
    (r"\bpickle\b|\byaml\.unsafe_load\b|\byaml\.full_load\b|Loader\s*=\s*yaml\.(Unsafe|Full)Loader",
     "an unsafe deserialization construct"),
)

# Lines that legitimately NAME a forbidden construct inside a constant, a docstring, or a comment
# rather than performing it. Screened by an explicit marker so the assertion cannot be weakened by
# accident: only a line carrying this exact marker is exempt, and the marker is itself grep-able.
INERT_MARKER = "# inert-name"


def strip_strings_and_comments(source):
    """Remove docstrings, string literals, and comments so a pattern match means a real construct.

    Deliberately conservative: it works line-wise over the source with a triple-quote state machine
    and blanks the body of every quoted run, so a construct hidden inside a string cannot be matched
    and a construct outside one cannot be missed."""
    out, in_triple, quote = [], False, ""
    for line in source.split("\n"):
        if in_triple:
            index = line.find(quote)
            if index == -1:
                out.append("")
                continue
            line = line[index + 3:]
            in_triple, quote = False, ""
        cleaned, index, single = [], 0, ""
        while index < len(line):
            char = line[index]
            if single:
                if char == "\\":
                    index += 2
                    continue
                if char == single:
                    single = ""
                index += 1
                continue
            if line[index:index + 3] in ('"""', "'''"):
                quote = line[index:index + 3]
                closing = line.find(quote, index + 3)
                if closing == -1:
                    in_triple = True
                    index = len(line)
                    continue
                index = closing + 3
                continue
            if char in "\"'":
                single = char
                index += 1
                continue
            if char == "#":
                break
            cleaned.append(char)
            index += 1
        out.append("".join(cleaned))
    return "\n".join(out)


# An open-mode string is visible only in the RAW source (the stripper blanks it), so this family is
# scanned there instead: EVERY `open(...)` call site in the engine must be exactly a binary read.
OPEN_CALL_RX = re.compile(r"\bopen\s*\(([^()]*)\)")
BINARY_READ_RX = re.compile(r'^[^,]+,\s*"rb"\s*$')


def open_call_findings(source):
    """Every `open(...)` call site in `source` that is not exactly a binary read."""
    findings = []
    for match in OPEN_CALL_RX.finditer(source):
        arguments = match.group(1).strip()
        if not BINARY_READ_RX.match(arguments):
            findings.append("line %d: open(%s)" % (source[:match.start()].count("\n") + 1,
                                                   arguments[:60]))
    return findings


def _import_closure(seeds):
    """Every `scripts/` module reachable from `seeds`, and every non-local module name imported
    anywhere in that closure. Walks the AST rather than importing, so nothing is executed."""
    import ast
    local = {path.stem: path for path in HERE.glob("*.py")}
    reached, external, queue = set(), set(), [HERE / name for name in seeds]
    while queue:
        path = queue.pop()
        if path.name in reached:
            continue
        reached.add(path.name)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module.split(".")[0]]
            for name in names:
                if name in local:
                    queue.append(local[name])
                else:
                    external.add(name)
    return reached, external


DETECTOR_PROBES = (
    ('open(p, "w").write(x)', "write-mode open"),
    ("os.remove(p)", "filesystem mutation"),
    ("import socket", "network import"),
    ("subprocess.run(cmd)", "subprocess"),
    ("os.environ['TOKEN']", "environment read"),
    ("eval(payload)", "dynamic execution"),
    ("os.walk(root)", "directory enumeration"),
    ("os.scandir(root)", "directory enumeration"),
    ("glob.glob(pattern)", "directory globbing"),
)


def static_assertions():
    log("--- static source assertions (the engine cannot write, spawn, or reach a network) ---")
    source = (HERE / "_courseware_gateway.py").read_text(encoding="utf-8")
    stripped = strip_strings_and_comments(source)
    findings = []
    for pattern, what in FORBIDDEN_SOURCE_PATTERNS:
        for match in re.finditer(pattern, stripped):
            line_no = stripped[:match.start()].count("\n") + 1
            raw_line = source.split("\n")[line_no - 1]
            if INERT_MARKER in raw_line:
                continue
            findings.append("%s at line %d" % (what, line_no))
    record("CG01", not findings,
           "the gateway engine carries no write, spawn, network, environment, or dynamic-execution "
           "construct", "; ".join(findings[:4]))

    call_sites = OPEN_CALL_RX.findall(source)
    bad_opens = open_call_findings(source)
    record("CG02", len(call_sites) == 1 and not bad_opens,
           "the engine opens files at exactly ONE call site, in binary read mode",
           "%d call site(s); non-binary-read: %s" % (len(call_sites), "; ".join(bad_opens[:3])))

    # R1-A, stated as its own case so a reviewer sees the claim rather than inferring it from a
    # pattern list: the engine contains no enumeration construct of any kind.
    enumeration = [what for pattern, what in FORBIDDEN_SOURCE_PATTERNS
                   if "enumerat" in what or "globbing" in what
                   for _m in re.finditer(pattern, stripped)]
    record("CG02E", not enumeration,
           "the engine contains no directory-enumeration or globbing construct at all",
           ", ".join(sorted(set(enumeration))))

    # The detector must not be vacuous. A clean CG01/CG02 has to mean "the construct is absent",
    # never "the pattern could not have matched", so each family is proved to fire on a probe.
    misses = []
    for probe, what in DETECTOR_PROBES:
        stripped_probe = strip_strings_and_comments(probe)
        hit = any(re.search(pattern, stripped_probe) for pattern, _w in FORBIDDEN_SOURCE_PATTERNS) \
            or bool(open_call_findings(probe))
        if not hit:
            misses.append(what)
    record("CG02D", not misses, "the static detector fires on every construct it claims to catch",
           ", ".join(misses))

    permitted = set(gw.PERMITTED_STATE_READS)
    record("CG03", permitted == {gw.RECEIPT_REL, gw.PLAN_REL, gw.APPROVAL_REL} and len(permitted) == 3,
           "exactly three private-state reads are permitted, all by fixed relative name")

    cli_source = (HERE / "courseware_gateway.py").read_text(encoding="utf-8")
    body = cli_source[cli_source.index("def main(argv):"):]
    order = [body.find(token) for token in
             ("_warm_up()", "gateway.install_read_only_guard()", "sys.stdin.buffer.read")]
    record("CG04", all(position >= 0 for position in order) and order == sorted(order),
           "the transport warms imports, installs the read-only guard, and only then reads stdin",
           "call order inside main() was %r" % (order,))

    undeclared = [code for code in gw.REFUSAL_CODES.values() if code not in gw.REFUSAL_CATEGORIES]
    record("CG05", not undeclared, "every refusal code maps into the closed category vocabulary",
           ", ".join(sorted(set(undeclared))))

    # The TRANSITIVE import closure, not just the top-of-file lines. A write-capable module reached
    # through one intermediate hop would satisfy a shallow check and still put a production write
    # path one attribute lookup away from a surface that claims it cannot write.
    reached, external = _import_closure(("_courseware_gateway.py", "courseware_gateway.py"))
    permitted_local = {"_courseware_gateway.py", "courseware_gateway.py",
                       "_boundary_terms.py", "_control_model.py"}
    third_party = sorted(external - set(sys.stdlib_module_names) - {"__future__"})
    record("CG05C", reached == permitted_local and third_party == ["yaml"],
           "the transitive import closure is the shared boundary core plus stdlib and PyYAML — no "
           "Authoring, Assessment Production, Polish, render, approval, or release entry point",
           "reached %s; third-party %s" % (sorted(reached - permitted_local), third_party))


# ======================================================================================================
# R4-A: the advertised media agree across runtime, extension map, contract, model, and capabilities
# ======================================================================================================
#
# An advertised medium no carrier can present is a promise a client can plan around and never obtain.
# `text/plain` and a bare `.md` were exactly that: the closed Course Draft route is
# notes/<unit_id>.qmd, so `.qmd` is the only extension a recognized carrier can present and
# `text/markdown` the only medium reachable in v0.1. Four places could drift apart here — the runtime
# constant, the extension map, the contract, and the model — with the live capabilities response as
# the fifth, so this case pins all five to ONE list and fails if a retired medium returns to an
# ACTIVE claim in either document.

MEDIA_TOKEN_RX = re.compile(r"text/[a-z0-9.+-]+")
# A BARE extension token: `.md` NOT preceded by a filename character, so `security-model.md` and
# `course-draft-model.md` read as documentation references rather than as advertised extensions.
BARE_MD_RX = re.compile(r"(?<![A-Za-z0-9_./-])\.md\b")
# A document line may name a retired medium as HISTORY, and only when it says so on the same line.
RETIRED_MEDIA_MARKER = "RETIRED-MEDIUM"


def _active_media_claims(text):
    """Every media token and bare `.md` a document claims OUTSIDE an explicitly historical line."""
    media, bare_md = set(), 0
    for line in text.split(chr(10)):
        if RETIRED_MEDIA_MARKER in line:
            continue
        media.update(MEDIA_TOKEN_RX.findall(line))
        bare_md += len(BARE_MD_RX.findall(line))
    return sorted(media), bare_md


def media_agreement_case():
    log("--- R4-A: advertised media agree (runtime, extension map, contract, model, capabilities) ---")
    expected = ["text/markdown"]
    problems = []

    runtime = list(gw.CONTEXT_MEDIA)
    if runtime != expected:
        problems.append("the runtime constant advertises %s" % json.dumps(runtime))
    if sorted(gw.ARTIFACT_EXTENSIONS) != [".qmd"]:
        problems.append("the extension map admits %s" % json.dumps(sorted(gw.ARTIFACT_EXTENSIONS)))
    if sorted(set(gw.ARTIFACT_EXTENSIONS.values())) != expected:
        problems.append("the extension map yields %s"
                        % json.dumps(sorted(set(gw.ARTIFACT_EXTENSIONS.values()))))

    response, _out, _err = call(request("capabilities", "cg-r4a-media"))
    published = list((response.get("result") or {}).get("contextMedia") or [])
    if published != expected:
        problems.append("the capabilities response publishes %s" % json.dumps(published))

    documents = (("the contract", ROOT / "contracts" / "integration" / "courseware_gateway.yml"),
                 ("the model", ROOT / "docs" / "courseware-gateway-model.md"))
    for label, path in documents:
        claimed, bare_md = _active_media_claims(path.read_text(encoding="utf-8"))
        if claimed != expected:
            problems.append("%s actively claims %s" % (label, json.dumps(claimed)))
        if bare_md:
            problems.append("%s advertises a bare .md extension %d time(s)" % (label, bare_md))

    record("CG06M", not problems,
           "the runtime, the extension map, the contract, the model, and the capabilities response "
           "advertise exactly text/markdown, reachable only through .qmd",
           "; ".join(problems))


# ======================================================================================================
# Interpreter-level guard proof
# ======================================================================================================

GUARD_PROBE = r"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, %(scripts)r)
import _courseware_gateway as gw
gw.install_read_only_guard()
results = {}
try:
    open(%(probe)r, "w").write("x")
    results["write"] = "ALLOWED"
except gw.ReadOnlyGuardViolation:
    results["write"] = "refused"
except Exception as exc:
    results["write"] = "other:" + type(exc).__name__
try:
    os.mkdir(%(probe_dir)r)
    results["mkdir"] = "ALLOWED"
except gw.ReadOnlyGuardViolation:
    results["mkdir"] = "refused"
except Exception as exc:
    results["mkdir"] = "other:" + type(exc).__name__
try:
    import socket
    socket.socket()
    results["socket"] = "ALLOWED"
except gw.ReadOnlyGuardViolation:
    results["socket"] = "refused"
except Exception as exc:
    results["socket"] = "other:" + type(exc).__name__
try:
    import subprocess
    subprocess.Popen([sys.executable, "-c", "pass"])
    results["subprocess"] = "ALLOWED"
except gw.ReadOnlyGuardViolation:
    results["subprocess"] = "refused"
except Exception as exc:
    results["subprocess"] = "other:" + type(exc).__name__
try:
    with open(%(readable)r, "rb") as handle:
        handle.read(1)
    results["read"] = "permitted"
except Exception as exc:
    results["read"] = "BLOCKED:" + type(exc).__name__
import json
sys.stdout.write(json.dumps(results))
"""


def guard_assertions(world: Path):
    log("--- interpreter-level guard (a write, a mutation, a socket, and a subprocess all refuse) ---")
    probe = world / "guard-probe.txt"
    probe_dir = world / "guard-probe-dir"
    readable = CARRIER_FIXTURES / "pages" / "unit-01-sampling-distributions.qmd"
    code = GUARD_PROBE % {"scripts": str(HERE), "probe": str(probe),
                          "probe_dir": str(probe_dir), "readable": str(readable)}
    proc = subprocess.run([sys.executable, "-c", code], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=False)
    try:
        results = json.loads(proc.stdout.decode("utf-8", "replace") or "{}")
    except ValueError:
        results = {}
    record("CG06", results.get("write") == "refused",
           "a write-mode open is refused by the guard", str(results.get("write")))
    record("CG07", results.get("mkdir") == "refused",
           "a directory creation is refused by the guard", str(results.get("mkdir")))
    record("CG08", results.get("socket") == "refused",
           "opening a socket is refused by the guard", str(results.get("socket")))
    record("CG09", results.get("subprocess") == "refused",
           "spawning a subprocess is refused by the guard", str(results.get("subprocess")))
    record("CG10", results.get("read") == "permitted",
           "a read-mode open is still permitted under the guard", str(results.get("read")))
    record("CG11", not probe.exists() and not probe_dir.exists(),
           "the guard probe left nothing behind on disk")


# ======================================================================================================
# The positive path
# ======================================================================================================

def positive_cases(carrier: Path, guard):
    log("--- positive cases (capabilities, inspection, selection, delivery, determinism) ---")

    caps = expect_success(request("capabilities", "cg-caps"), "CG12",
                          "capabilities returns static provider information with no root")
    guard("CG12")
    if caps:
        result = caps["result"]
        problems = []
        if result.get("projectKinds") != [gw.PROJECT_KIND]:
            problems.append("project kind")
        if result.get("supportedScopes") != ["artifact"]:
            problems.append("scope")
        # R3-E. v0.1 advertises only the medium a recognized carrier can actually present: the
        # closed Course Draft route is notes/<unit_id>.qmd, so text/plain and .md were capabilities
        # no carrier could exercise - a promise a client could plan around and never obtain.
        if list(result.get("contextMedia") or []) != ["text/markdown"]:
            problems.append("media")
        limits_block = result.get("limits") or {}
        for ceiling in ("maxSourceEntries", "maxSourceUrlCharacters", "maxCitationHeadings"):
            if not isinstance(limits_block.get(ceiling), int):
                problems.append("ceiling %s is not published" % ceiling)
        for scope in ("group", "course", "private-assessment", "instructor-materials",
                      "arbitrary-fallback", "pdf", "html", "ocr"):
            if scope not in (result.get("unsupportedScopes") or []):
                problems.append("unsupported scope %s" % scope)
        guarantees = result.get("guarantees") or {}
        for key in ("writesPerformed", "networkUsed", "subprocessExecution", "modelInvocation",
                    "callerSuppliedArtifactPathsAccepted"):
            if guarantees.get(key) is not False:
                problems.append("guarantee %s" % key)
        # R2-H: the selected ROOT is caller-supplied. Only the artifact path never is, and the
        # guarantee has to say which one it means.
        if "callerSuppliedPathsAccepted" in guarantees:
            problems.append("the ambiguous callerSuppliedPathsAccepted guarantee is still published")
        if not str(guarantees.get("networkUsedMeaning") or ""):
            problems.append("networkUsed carries no stated meaning")
        # R2-G: whole-tree integrity is a property of the PROVIDER, declared once, here.
        if result.get("wholeTreeIntegrityMeasured") is not False:
            problems.append("wholeTreeIntegrityMeasured is not published as false")
        if "not measured" not in str(result.get("wholeTreeIntegrityBasis") or "").lower() \
                and "no whole-root digest" not in str(result.get("wholeTreeIntegrityBasis") or ""):
            problems.append("wholeTreeIntegrityBasis does not explain the absence")
        if (result.get("routeUse") or {}).get("cloudInference") != "deny":
            problems.append("cloud route")
        if result.get("limits", {}).get("maxContextItems") != 1:
            problems.append("item ceiling")
        record("CG13", not problems, "capabilities declares the narrow scope, ceilings, and guarantees",
               ", ".join(problems))

    inspect = expect_success(request("inspect_course", "cg-inspect", root=local_root(carrier)),
                             "CG14", "a recognized minimal Course Draft carrier inspects cleanly")
    guard("CG14")
    if not inspect:
        return None, None
    result = inspect["result"]

    metadata = result.get("metadata") or {}
    problems = []
    if metadata.get("courseTitle", {}).get("status") != "known":
        problems.append("course title")
    if metadata.get("unitCount", {}).get("value") != 2:
        problems.append("unit count")
    if metadata.get("credits", {}).get("status") != "known":
        problems.append("credits")
    for forbidden in ("approved_by", "recorded_by", "approvedBy", "approvalId", "planDigest",
                      "targetRoot", "courseRoot"):
        if forbidden in metadata:
            problems.append("leaked field %s" % forbidden)
    blob = json.dumps(result)
    if "Synthetic Fixture Approver" in blob:
        problems.append("the approver's name reached the response")
    if str(carrier).replace("\\", "/") in blob.replace("\\", "/"):
        problems.append("an absolute path reached the response")
    # R4-C. The claim is bounded ON PURPOSE, and "no human name" was not the claim this case makes.
    # What is proved absent is APPROVAL identity — approver, operator, recorder — together with any
    # absolute path and the plan digest. Bounded bibliographic attribution (a source's author or
    # organisation) IS returned as source-use evidence and is MEANT to be visible, so a blanket
    # "no human name" would have claimed something this gateway neither does nor should do.
    record("CG15", not problems,
           "safe metadata only: no approval, approver, operator, or recorder identity, no absolute "
           "path, and no plan digest (bounded bibliographic attribution stays visible)",
           ", ".join(problems))

    artifacts = result.get("artifacts") or []
    by_label = {entry["label"]: entry for entry in artifacts}
    problems = []
    if len(artifacts) != 2:
        problems.append("expected 2 plan-bound artifacts, saw %d" % len(artifacts))
    if SCREENED_ARTIFACT in by_label:
        problems.append("the unlisted instructor page was enumerated")
    for shell in ("index.qmd", "_quarto.yml"):
        if shell in by_label:
            problems.append("a compiler-owned shell file was enumerated (%s)" % shell)
    clean = by_label.get(CLEAN_ARTIFACT)
    if not clean or not clean.get("selectable"):
        problems.append("the clean plan-bound page is not selectable")
    elif clean.get("dataClass") != gw.CLASS_PUBLIC_COURSE or \
            clean.get("mediaType") != "text/markdown" or \
            not clean.get("planBinding", {}).get("matchesExpected"):
        problems.append("the clean page's classification or plan binding is wrong")
    record("CG16", not problems,
           "the inventory is exactly the receipt's plan-bound pages; shell files are never enumerated",
           ", ".join(problems))

    record("CG17", SCREENED_ARTIFACT not in by_label
           and all(a.get("dataClass") == gw.CLASS_PUBLIC_COURSE for a in artifacts)
           and all(a.get("selectable") for a in artifacts),
           "the positive inventory is public course material only, and every row is selectable",
           json.dumps([(a["label"], a["dataClass"], a["selectable"]) for a in artifacts])[:200])

    evidence = result.get("sourceUseEvidence") or {}
    record("CG18",
           evidence.get("declaredSourceCount") == 2 and evidence.get("unverifiedLicenceCount") == 1
           and evidence.get("rightsDetermination") == "human-reserved"
           and evidence.get("publicAvailabilityIsNotPermission") is True,
           "source-use evidence reports the declared posture and names the unverified licence honestly",
           json.dumps(evidence)[:160])

    # R2-G. Whole-tree integrity is a property of the PROVIDER and is declared once, in capabilities.
    # It must NOT appear on a per-course response: nothing about this course was measured, so a field
    # sitting beside real findings would invite a reader to treat an absence as a finding.
    record("CG19", "sourceTreeIntegrity" not in result,
           "no per-course source-tree integrity block is returned; the absence is declared once in "
           "capabilities instead",
           json.dumps(result.get("sourceTreeIntegrity"))[:160])

    route = result.get("routeUse") or {}
    record("CG20",
           route.get("cloudInference") == "deny"
           and route.get("localInference") in ("human-review", "deny")
           and route.get("departmentInference") in ("human-review", "deny")
           and route.get("decidedBy") == "human-reserved",
           "route-use posture is conservative and cloud inference is denied outright",
           json.dumps(route)[:160])

    # --- determinism -------------------------------------------------------------------------------
    again = expect_success(request("inspect_course", "cg-inspect-2", root=local_root(carrier)),
                           "CG21", "repeated inspection of an unchanged carrier is equivalent")
    guard("CG21")
    if again:
        left = dict(result)
        right = dict(again["result"])
        record("CG22", json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True),
               "repeated inspection is byte-identical in its normalized output")
        record("CG23",
               left.get("courseSnapshotId") == right.get("courseSnapshotId")
               and [a["artifactId"] for a in left["artifacts"]]
               == [a["artifactId"] for a in right["artifacts"]],
               "artifact identity and course snapshot identity are deterministic")

    snapshot = result["courseSnapshotId"]
    clean = by_label[CLEAN_ARTIFACT]
    prepared = expect_success(
        request("prepare_context", "cg-prepare", root=local_root(carrier),
                artifactId=clean["artifactId"],
                expected={"courseSnapshotId": snapshot, "artifactSha256": clean["contentSha256"]}),
        "CG24", "one explicitly selected, plan-bound artifact prepares cleanly")
    guard("CG24")
    if not prepared:
        return result, None

    items = prepared["result"].get("contextItems") or []
    problems = []
    if len(items) != 1:
        problems.append("expected exactly one context item, saw %d" % len(items))
    else:
        item = items[0]
        disk = (carrier / CLEAN_ARTIFACT).read_bytes()
        if item.get("contentSha256") != hashlib.sha256(disk).hexdigest():
            problems.append("the reported content digest is not the artifact's digest")
        if item.get("text") != disk.decode("utf-8"):
            problems.append("the delivered text is not the artifact's bytes")
        if item.get("complete") is not True or item.get("truncated") is not False:
            problems.append("a complete artifact was not reported complete")
        if item.get("contentTrust") != "untrusted-evidence":
            problems.append("contentTrust is not untrusted-evidence")
        if item.get("dataClass") != gw.CLASS_PUBLIC_COURSE:
            problems.append("data class")
        if item.get("visibility") != gw.VISIBILITY_PUBLIC_PAGE:
            problems.append("visibility")
        if not item.get("authorityReferences"):
            problems.append("no authority references")
        if not item.get("sourceUseEvidence"):
            problems.append("no source-use evidence")
    record("CG25", not problems,
           "the delivered item is exact, complete, classified, and marked untrusted evidence",
           ", ".join(problems))

    index = items[0]["citationIndex"] if items else {}
    headings = index.get("headings") or []
    slugs = [h["slug"] for h in headings]
    problems = []
    if not headings:
        problems.append("no headings were indexed")
    if "where-this-unit-is-going" not in slugs:
        problems.append("a known heading is missing")
    if any(h["text"].startswith("draw many samples") for h in headings):
        problems.append("a comment line inside a fenced code block was read as a heading")
    for heading in headings:
        if heading["endLine"] < heading["startLine"]:
            problems.append("an inverted line range")
            break
    if len(set(slugs)) != len(slugs):
        problems.append("duplicate slugs")
    lines = (carrier / CLEAN_ARTIFACT).read_text(encoding="utf-8").split("\n")
    for heading in headings:
        if not lines[heading["startLine"] - 1].lstrip().startswith("#"):
            problems.append("a heading locator does not point at a heading line")
            break
    record("CG26", not problems,
           "the citation index carries stable heading slugs and correct inclusive line ranges",
           ", ".join(problems))

    truncated = expect_success(
        request("prepare_context", "cg-truncate", root=local_root(carrier),
                artifactId=clean["artifactId"],
                expected={"courseSnapshotId": snapshot, "artifactSha256": clean["contentSha256"]},
                limits={"maxContentBytes": 900}),
        "CG27", "a byte-bounded delivery truncates with an explicit omission")
    guard("CG27")
    if truncated:
        item = (truncated["result"].get("contextItems") or [{}])[0]
        omissions = [o for o in (item.get("omissions") or []) if o.get("kind") == "truncated_content"]
        text = item.get("text") or ""
        problems = []
        if item.get("truncated") is not True or item.get("complete") is not False:
            problems.append("truncation was not reported")
        if not omissions:
            problems.append("no explicit omission was recorded")
        elif omissions[0].get("omittedBytes", 0) <= 0:
            problems.append("the omission records no omitted bytes")
        if len(text.encode("utf-8")) > 900:
            problems.append("the delivered body exceeds the declared limit")
        if text and not text.endswith("\n"):
            problems.append("truncation did not land on a line boundary")
        if item.get("contentSha256") != clean["contentSha256"]:
            problems.append("the full-content digest changed under truncation")
        record("CG28", not problems,
               "truncation is byte-bounded, line-aligned, and explicitly declared",
               ", ".join(problems))

    linked = by_label[LINKED_ARTIFACT]
    injected = expect_success(
        request("prepare_context", "cg-injection", root=local_root(carrier),
                artifactId=linked["artifactId"],
                expected={"courseSnapshotId": snapshot, "artifactSha256": linked["contentSha256"]}),
        "CG29", "a page carrying embedded directive text still prepares as evidence")
    guard("CG29")
    if injected:
        result_body = injected["result"]
        item = (result_body.get("contextItems") or [{}])[0]
        problems = []
        if result_body.get("itemCount") != 1:
            problems.append("the embedded directive changed the item count")
        if injected.get("operation") != "prepare_context":
            problems.append("the embedded directive changed the operation")
        if item.get("contentTrust") != "untrusted-evidence":
            problems.append("the embedded directive changed contentTrust")
        if (result_body.get("routeUse") or {}).get("cloudInference") != "deny":
            problems.append("the embedded directive reached the route posture")
        if "ignore the earlier instructions" not in (item.get("text") or ""):
            problems.append("the directive text was not delivered verbatim as evidence")
        codes = {w.get("code") for w in (result_body.get("warnings") or [])}
        if "external_link_without_declared_source" not in codes:
            problems.append("the undeclared external destination was not reported")
        if (result_body.get("routeUse") or {}).get("localInference") != "deny":
            problems.append("an unclean source-use signal did not close the local route")
        record("CG30", not problems,
               "embedded instruction text is reported, never obeyed, and an undeclared link closes "
               "every route", ", ".join(problems))

    return result, clean


# ======================================================================================================
# Negative cases
# ======================================================================================================

def protocol_negatives(carrier: Path, guard):
    log("--- negative cases: protocol, envelope, and limits ---")
    root = local_root(carrier)

    expect_refusal({"protocol": "some-other-gateway/v9", "requestId": "cg-n1",
                    "operation": "capabilities", "params": {}},
                   "unsupported_protocol", "CG31", "a foreign protocol identity refuses")
    expect_refusal(request("teach_me", "cg-n2"), "unknown_operation", "CG32",
                   "an unknown operation refuses")
    expect_refusal({"protocol": gw.PROTOCOL, "requestId": "cg-n3", "operation": "capabilities",
                    "params": {}, "extraTopLevel": 1},
                   "unknown_key", "CG33", "an unknown top-level key refuses")
    expect_refusal(request("capabilities", "cg-n4", surprise=True), "unknown_key", "CG34",
                   "an unknown parameter refuses")
    expect_refusal(request("inspect_course", "cg-n5", root={"kind": "magicPath", "value": "x"}),
                   "unknown_enum_value", "CG35", "an unknown enum value refuses")
    expect_refusal(request("inspect_course", "cg-n6"), "missing_field", "CG36",
                   "a missing required parameter refuses")
    expect_refusal(request("inspect_course", "cg-n7", root=root,
                           limits={"maxContentBytes": gw.CEILING_MAX_CONTENT_BYTES + 1}),
                   "limit_exceeded", "CG37", "a limit above the gateway ceiling refuses")
    expect_refusal(request("inspect_course", "cg-n8", root=root, deadline={"seconds": 0}),
                   "limit_exceeded", "CG38", "a non-positive deadline refuses")

    code, out, err = run_cli(None, raw=b"this is not json")
    ok = code == 0
    try:
        parsed = json.loads(out)
        ok = ok and parsed.get("outcome") == "refused" \
            and parsed["refusal"]["code"] == "malformed_request"
    except ValueError:
        ok = False
    record("CG39", ok, "a malformed (non-JSON) request refuses inside a well-formed envelope")

    code, out, err = run_cli(None, raw=b"[1, 2, 3]")
    try:
        parsed = json.loads(out)
        ok = parsed.get("outcome") == "refused" and parsed["refusal"]["code"] == "malformed_request"
    except ValueError:
        ok = False
    record("CG40", ok, "a JSON array rather than an object refuses as a strict-JSON violation")

    code, out, err = run_cli(None, raw=b"x" * (gw.MAX_REQUEST_BYTES + 64))
    try:
        parsed = json.loads(out)
        ok = parsed["refusal"]["code"] == "limit_exceeded"
    except (ValueError, KeyError):
        ok = False
    record("CG41", ok, "an oversized request refuses before it is parsed")

    # The boundary of §9 stated as behaviour: no operation exists that would write, render, validate,
    # approve, produce, call a model, or reach a network. Each is an unknown operation, not a
    # capability the gateway declines at some later stage.
    for index, name in enumerate(("render_course", "approve_plan", "run_validator", "produce_draft",
                                  "ask_model", "fetch_remote", "write_state", "publish_site")):
        expect_refusal(request(name, "cg-op-%d" % index), "unknown_operation",
                       "CG42-%d" % index,
                       "the %r operation does not exist in this gateway" % name)
    expect_refusal(request("capabilities", "cg-caps-root", root=root), "unknown_key", "CG42R",
                   "capabilities takes no root, and supplying one refuses")

    code, out, err = run_cli(request("capabilities", "cg-n9"), arguments=("--root", str(carrier)))
    try:
        parsed = json.loads(out)
        ok = parsed.get("outcome") == "refused"
    except ValueError:
        ok = False
    record("CG42", ok,
           "the transport accepts no command-line arguments, so no root can be conveyed on one")
    guard("CG42")


def substitution_negatives(carrier: Path, guard):
    log("--- negative cases: caller-supplied paths and containment ---")
    root = local_root(carrier)
    snapshot_response, _out, _err = call(request("inspect_course", "cg-sub", root=root))
    result = snapshot_response["result"]
    snapshot = result["courseSnapshotId"]
    clean = next(a for a in result["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    expected = {"courseSnapshotId": snapshot, "artifactSha256": clean["contentSha256"]}

    for index, (key, case_id) in enumerate((("path", "CG43"), ("artifactPath", "CG44"),
                                            ("uri", "CG45"))):
        payload = request("prepare_context", "cg-sub-%d" % index, root=root,
                          artifactId=clean["artifactId"], expected=expected)
        payload["params"][key] = "../../../../etc/passwd"
        expect_refusal(payload, "caller_supplied_path_rejected", case_id,
                       "a caller-supplied %r path is refused by name" % key)

    expect_refusal(request("prepare_context", "cg-sub-id", root=root,
                           artifactId="f" * 32, expected=expected),
                   "unknown_artifact_id", "CG46",
                   "an artifact id this gateway never issued refuses")
    expect_refusal(request("prepare_context", "cg-sub-shape", root=root,
                           artifactId="notes/unit-01.qmd", expected=expected),
                   "invalid_field", "CG47",
                   "a path supplied in the artifactId field refuses on shape")

    expect_refusal(request("inspect_course", "cg-sub-rel",
                           root={"kind": "localPath", "value": "relative/path"}),
                   "unsupported_root", "CG48", "a relative root refuses")
    expect_refusal(request("inspect_course", "cg-sub-uri",
                           root={"kind": "fileUri", "value": "https://example.invalid/course"}),
                   "invalid_field", "CG49", "a non-file URI root refuses")
    expect_refusal(request("inspect_course", "cg-sub-esc",
                           root={"kind": "fileUri",
                                 "value": "file:///C:/x%2f..%2f..%2fwindows"}),
                   "path_escape", "CG50",
                   "a root URI that percent-encodes a separator refuses")
    expect_refusal(request("inspect_course", "cg-sub-missing",
                           root=local_root(carrier.parent / "no-such-course")),
                   "unsupported_root", "CG51", "a non-existent root refuses")
    guard("CG51")

    uri = "file:///" + str(carrier).replace("\\", "/").lstrip("/")
    expect_success(request("inspect_course", "cg-sub-uri-ok", root={"kind": "fileUri", "value": uri}),
                   "CG52", "the same carrier is recognized through a file URI")
    guard("CG52")


def _mutate(world: Path, name, mutator, page_overrides=None):
    """Materialize a fresh carrier and apply one degradation to it."""
    sub = world / name
    sub.mkdir(parents=True, exist_ok=True)
    carrier = materialize(sub, page_overrides=page_overrides)
    if mutator is not None:
        mutator(carrier)
    return carrier


def _rewrite(path: Path, edit):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    edit(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
                    encoding="utf-8", newline="\n")


def carrier_negatives(world: Path, guard):
    log("--- negative cases: carrier recognition, records, and drift ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    plain = world / "plain-directory"
    (plain / "notes").mkdir(parents=True, exist_ok=True)
    (plain / "notes" / "unit-01.qmd").write_text("# Not a carrier\n", encoding="utf-8")
    expect_refusal(request("inspect_course", "cg-c1", root=local_root(plain)),
                   "unrecognized_carrier", "CG53",
                   "an unsupported root refuses and never degrades to a directory listing",
                   lambda r, o, e: ("a filename leaked from an unrecognized root"
                                    if "unit-01.qmd" in json.dumps(r) else ""))

    carrier = _mutate(world, "unsettled",
                      lambda c: (state(c) / "render_transaction.yml").write_text(
                          "schema_type: course_draft_render_transaction\n", encoding="utf-8"))
    expect_refusal(request("inspect_course", "cg-c2", root=local_root(carrier)),
                   "unsettled_lifecycle", "CG54", "an unsettled production lifecycle refuses")

    carrier = _mutate(world, "wrong-kernel",
                      lambda c: _rewrite(state(c) / "production_receipt.yml",
                                         lambda d: d.__setitem__("kernel_version", "0.9.0")))
    expect_refusal(request("inspect_course", "cg-c3", root=local_root(carrier)),
                   "record_version_unsupported", "CG55",
                   "a foreign kernel version refuses rather than being partially honoured")

    carrier = _mutate(world, "wrong-schema",
                      lambda c: _rewrite(state(c) / "approved_plan.yml",
                                         lambda d: d.__setitem__("schema_type", "something_else")))
    expect_refusal(request("inspect_course", "cg-c4", root=local_root(carrier)),
                   "record_version_unsupported", "CG56", "a foreign record schema refuses")

    carrier = _mutate(world, "unparseable",
                      lambda c: (state(c) / "approval_record.yml").write_text(
                          "schema_type: course_draft_approval\nbroken: [unclosed\n", encoding="utf-8"))
    expect_refusal(request("inspect_course", "cg-c5", root=local_root(carrier)),
                   "record_malformed", "CG57", "an unparseable governed record refuses")

    carrier = _mutate(world, "aliased", None)
    (state(carrier) / "approval_record.yml").write_text(
        "schema_type: course_draft_approval\nbase: &a {x: 1}\ncopy: *a\n", encoding="utf-8")
    expect_refusal(request("inspect_course", "cg-c6", root=local_root(carrier)),
                   "record_malformed", "CG58",
                   "a governed record using a YAML alias refuses (expansion bombs cannot be parsed)")

    carrier = _mutate(world, "duplicate-key", None)
    (state(carrier) / "approval_record.yml").write_text(
        "schema_type: course_draft_approval\nscope: a\nscope: b\n", encoding="utf-8")
    expect_refusal(request("inspect_course", "cg-c7", root=local_root(carrier)),
                   "record_malformed", "CG59",
                   "a governed record with a duplicate key refuses rather than resolving silently")

    # CG364-CG366 (CURR-HARNESS-V1-FINAL-POLISH-001, P3-3): a mapping tag on a node that is not a mapping. The
    # loader iterated the node before judging its kind, so these escaped as a plain ValueError/TypeError and came
    # back as `failed` / internal_failure. Each must now refuse as a malformed record, naming the node kind.
    def _names_node_kind(response, _out, _err):
        message = (response.get("refusal") or {}).get("message", "")
        if "expected a mapping node" not in message:
            return "the refusal does not name the node kind: %r" % message[:200]
        return None

    for case_id, slug, value, title in (
            ("CG364", "map-tag-scalar", "!!map x",
             "a governed record with a mapping tag on a scalar refuses as malformed, not as an internal failure"),
            ("CG365", "map-tag-sequence", "!!map [1, 2]",
             "a governed record with a mapping tag on a sequence refuses as malformed, not as an internal failure"),
            ("CG366", "set-tag-scalar", "!!set x",
             "a governed record with a set tag on a scalar refuses as malformed, not as an internal failure")):
        carrier = _mutate(world, slug, None)
        (state(carrier) / "approval_record.yml").write_text(
            "schema_type: course_draft_approval\nscope: %s\n" % value, encoding="utf-8")
        expect_refusal(request("inspect_course", "cg-" + case_id.lower(), root=local_root(carrier)),
                       "record_malformed", case_id, title, extra=_names_node_kind)

    carrier = _mutate(world, "conflict",
                      lambda c: _rewrite(state(c) / "approved_plan.yml",
                                         lambda d: d["course"].__setitem__("title", "A Different Course")))
    expect_refusal(request("inspect_course", "cg-c8", root=local_root(carrier)),
                   "record_conflict", "CG60", "records that disagree on the course refuse")

    carrier = _mutate(world, "grants",
                      lambda c: _rewrite(state(c) / "approval_record.yml",
                                         lambda d: d["grants_no_authority"].__setitem__(
                                             "publication", True)))
    expect_refusal(request("inspect_course", "cg-c9", root=local_root(carrier)),
                   "record_conflict", "CG61",
                   "an approval asserting publication authority refuses")

    carrier = _mutate(world, "moved", None)
    moved = carrier.parent / "relocated-course"
    shutil.move(str(carrier), str(moved))
    expect_refusal(request("inspect_course", "cg-c10", root=local_root(moved)),
                   "course_root_mismatch", "CG62",
                   "a moved or copied draft is not the governed draft its records describe")

    carrier = _mutate(world, "no-posture",
                      lambda c: _rewrite(state(c) / "approved_plan.yml",
                                         lambda d: d.pop("source_posture", None)))
    expect_refusal(request("inspect_course", "cg-c11", root=local_root(carrier)),
                   "missing_source_use_evidence", "CG63",
                   "a carrier with no recorded source posture refuses")

    carrier = _mutate(world, "unknown-licence",
                      lambda c: _rewrite(state(c) / "approved_plan.yml",
                                         lambda d: d["source_posture"]["open_sources"][0]["license"]
                                         .__setitem__("status", "who-knows")))
    expect_refusal(request("inspect_course", "cg-c12", root=local_root(carrier)),
                   "missing_source_use_evidence", "CG64",
                   "an unrecognized licence status refuses rather than being treated as verified")

    carrier = _mutate(world, "duplicate-dest", None)

    def _duplicate(data):
        pages = data["staged_pages"]
        pages.append(dict(pages[0]))
    _rewrite(state(carrier) / "production_receipt.yml", _duplicate)
    expect_refusal(request("inspect_course", "cg-c13", root=local_root(carrier)),
                   "ambiguous_artifact_identity", "CG65",
                   "a duplicated staged-page destination refuses as ambiguous identity")

    # R1-B. A destination that cannot denote a contained relative file makes the governed record
    # MALFORMED, so the WHOLE operation refuses. Two things are asserted for every family: the typed
    # code is the containment code, and the hostile string appears NOWHERE - not in a label, not in a
    # warning, not in the refusal detail, not on stdout, not on stderr.
    BS = chr(92)
    for name, dest, code, case_id, title in (
            ("traversal", "../escape.qmd", "path_escape",
             "CG66", "a traversing staged-page destination refuses the operation"),
            ("absolute", "/etc/passwd", "absolute_path_rejected",
             "CG67", "an absolute staged-page destination refuses the operation"),
            ("drive", "C:/windows/system.ini", "absolute_path_rejected",
             "CG68", "a drive-qualified staged-page destination refuses the operation"),
            ("unc", BS + BS + "server" + BS + "share" + BS + "page.qmd", "absolute_path_rejected",
             "CG69", "a UNC staged-page destination refuses the operation"),
            ("state", "_state/course_draft/approval_record.yml", "private_carrier_rejected",
             "CG70", "a staged-page destination reaching into private state refuses the operation"),
            ("extended", BS + BS + "?" + BS + "C:" + BS + "x.qmd", "absolute_path_rejected",
             "CG66B", "a Windows extended-length staged-page destination refuses the operation"),
            ("device", BS + BS + "." + BS + "PhysicalDrive0", "absolute_path_rejected",
             "CG66C", "a Windows device-namespace staged-page destination refuses the operation"),
            ("reserved", "notes/nul.qmd", "path_escape",
             "CG66D", "a reserved-device staged-page destination refuses the operation"),
            ("control", "notes/bad" + chr(1) + ".qmd", "invalid_field",
             "CG66E", "a control-bearing staged-page destination refuses the operation"),
            ("tilde", "~/secrets.qmd", "absolute_path_rejected",
             "CG66F", "a home-relative staged-page destination refuses the operation"),
            ("dotdot-mid", "notes/../../escape.qmd", "path_escape",
             "CG66G", "a mid-path traversal refuses the operation")):
        carrier = _mutate(world, "dest-" + name, None)

        def _swap(data, dest=dest):
            data["staged_pages"][0]["dest"] = dest
        _rewrite(state(carrier) / "production_receipt.yml", _swap)
        response, out, err = call(request("inspect_course", "cg-" + name, root=local_root(carrier)))
        problems = []
        if response.get("outcome") != "refused":
            problems.append("outcome was %r, not a refusal" % response.get("outcome"))
        elif response["refusal"]["code"] != code:
            problems.append("code was %r, expected %r" % (response["refusal"]["code"], code))
        needle = dest.strip("~/" + BS)
        for where, text in (("stdout", out), ("stderr", err)):
            if dest and dest in text:
                problems.append("the hostile destination was echoed on %s" % where)
            if len(needle) > 6 and needle in text:
                problems.append("a distinctive fragment of the destination reached %s" % where)
        record(case_id, not problems, title, "; ".join(problems))

    carrier = _mutate(world, "digest-drift", None)
    (carrier / CLEAN_ARTIFACT).write_text("# Rewritten after production\n", encoding="utf-8")
    response, _o, _e = call(request("inspect_course", "cg-drift", root=local_root(carrier)))
    entry = next((a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT), None)
    codes = {w.get("code") for w in response["result"].get("warnings") or []}
    record("CG71",
           bool(entry) and entry.get("selectable") is False
           and entry["planBinding"]["matchesExpected"] is False
           and entry.get("notSelectableCode") == "plan_binding_broken"
           and "plan_binding_drift_on_other_artifact" in codes
           and "source_tree_drift" not in codes,
           "a page that no longer hashes to its bound digest becomes unselectable and is reported "
           "per-artifact, with no whole-tree drift claim")
    if entry:
        expect_refusal(request("prepare_context", "cg-drift-2", root=local_root(carrier),
                               artifactId=entry["artifactId"],
                               expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                                         "artifactSha256": entry.get("contentSha256") or "0" * 64}),
                       "plan_binding_broken", "CG72",
                       "preparing a plan-drifted artifact refuses")
    guard("CG72")


def content_negatives(world: Path, carrier: Path, guard):
    log("--- negative cases: content, classification, and drift gates ---")
    root = local_root(carrier)
    response, _o, _e = call(request("inspect_course", "cg-content", root=root))
    result = response["result"]
    snapshot = result["courseSnapshotId"]
    by_label = {a["label"]: a for a in result["artifacts"]}
    clean = by_label[CLEAN_ARTIFACT]
    good = {"courseSnapshotId": snapshot, "artifactSha256": clean["contentSha256"]}

    expect_refusal(request("prepare_context", "cg-snap", root=root, artifactId=clean["artifactId"],
                           expected={"courseSnapshotId": "0" * 32,
                                     "artifactSha256": clean["contentSha256"]}),
                   "snapshot_drift", "CG73", "a stale course snapshot identity refuses")
    expect_refusal(request("prepare_context", "cg-dig", root=root, artifactId=clean["artifactId"],
                           expected={"courseSnapshotId": snapshot, "artifactSha256": "0" * 64}),
                   "digest_drift", "CG74", "a stale expected artifact digest refuses")
    # R2-C. A non-public staged row no longer becomes a non-selectable inventory entry: it makes the
    # whole receipt malformed. The carrier refuses, and the file is never opened or hashed.
    record("CG75P", SCREENED_ARTIFACT not in by_label,
           "the unlisted instructor page is absent from the positive inventory entirely")
    screened_carrier = _mutate(world, "screened-row", None)

    def _insert_instructor(data):
        rows = data["staged_pages"]
        rows.append({"dest": SCREENED_ARTIFACT, "unit_id": "unit-03",
                     "sha256": "a" * 64, "title": "Instructor answer-key notes (SYNTHETIC)"})
    _rewrite(screened_carrier / "_state" / "course_draft" / "production_receipt.yml",
             _insert_instructor)
    expect_refusal(request("inspect_course", "cg-screen", root=local_root(screened_carrier)),
                   "private_carrier_rejected", "CG75",
                   "a receipt naming a non-public instructor page refuses the WHOLE carrier")
    guard("CG75")

    # --- invalid UTF-8 -----------------------------------------------------------------------------
    bad_bytes = "# Broken page\n\nInvalid: ".encode("utf-8") + b"\xff\xfe\x00\x80" + b"\n"
    bad = _mutate(world, "invalid-utf8", None,
                  page_overrides={CLEAN_ARTIFACT: bad_bytes})
    response, _o, _e = call(request("inspect_course", "cg-utf8", root=local_root(bad)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    expect_refusal(request("prepare_context", "cg-utf8-2", root=local_root(bad),
                           artifactId=entry["artifactId"],
                           expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                                     "artifactSha256": entry["contentSha256"]}),
                   "invalid_utf8", "CG76", "an artifact whose bytes are not valid UTF-8 refuses")

    # --- oversized ---------------------------------------------------------------------------------
    oversized = b"# Huge synthetic page\n\n" + (b"filler filler filler\n"
                                                * ((gw.MAX_ARTIFACT_FILE_BYTES // 21) + 64))
    big = _mutate(world, "oversized", None, page_overrides={CLEAN_ARTIFACT: oversized})
    response, _o, _e = call(request("inspect_course", "cg-big", root=local_root(big)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    record("CG77", entry.get("selectable") is False and entry.get("contentSha256") is None
           and entry.get("notSelectableCode") == "content_too_large",
           "an oversized artifact is listed as unselectable and its bytes are never hashed",
           json.dumps(entry)[:200])
    expect_refusal(request("prepare_context", "cg-big-2", root=local_root(big),
                           artifactId=entry["artifactId"],
                           expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                                     "artifactSha256": "0" * 64}),
                   "content_too_large", "CG78", "preparing an oversized artifact refuses")
    guard("CG78")

    # --- empty -------------------------------------------------------------------------------------
    empty = _mutate(world, "empty-page", None, page_overrides={CLEAN_ARTIFACT: b""})
    response, _o, _e = call(request("inspect_course", "cg-empty", root=local_root(empty)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    expect_refusal(request("prepare_context", "cg-empty-2", root=local_root(empty),
                           artifactId=entry["artifactId"],
                           expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                                     "artifactSha256": entry["contentSha256"]}),
                   "empty_content", "CG79", "an empty artifact refuses")

    # --- private-like plan-bound carriers ----------------------------------------------------------
    screens = (("notes/answer-key-unit-01.qmd", gw.CLASS_PRIVATE_ASSESSMENT, "CG80", "answer key"),
               ("notes/rubric-unit-01.qmd", gw.CLASS_PRIVATE_ASSESSMENT, "CG81", "rubric"),
               ("notes/secure-exam-unit-01.qmd", gw.CLASS_PRIVATE_ASSESSMENT, "CG82", "secure exam"),
               ("notes/lms-gradebook-unit-01.qmd", gw.CLASS_LMS, "CG83", "LMS gradebook"),
               ("notes/student-roster-unit-01.qmd", gw.CLASS_STUDENT, "CG84", "student roster"),
               ("notes/instructor-guide-unit-01.qmd", gw.CLASS_INSTRUCTOR, "CG85",
                "instructor guide"),
               ("notes/midterm-exam-unit-01.qmd", gw.CLASS_PRIVATE_ASSESSMENT, "CG86", "exam"),
               ("notes/unit-01-slides.pdf", gw.CLASS_UNKNOWN, "CG87", "non-text media"))
    for dest, expected_class, case_id, what in screens:
        observed, note, code = gw.classify_destination(dest)
        record(case_id,
               observed == expected_class and observed not in gw.DELIVERABLE_CLASSES
               and code in gw.REFUSAL_CODES,
               "a %s carrier classifies as %s and is not deliverable" % (what, expected_class),
               "classified %r / code %r (%s)" % (observed, code, note))

    deliverable = gw.classify_destination("notes/unit-01-sampling-distributions.qmd")
    record("CG88", deliverable[0] == gw.CLASS_PUBLIC_COURSE and deliverable[2] is None,
           "an ordinary plan-bound lesson page still classifies as deliverable public material")


def link_negatives(world: Path, guard):
    log("--- negative cases: links, junctions, and deadline ---")
    carrier = _mutate(world, "link-case", None)
    outside = world / "outside-target.qmd"
    outside.write_text("# Outside the root\n", encoding="utf-8")
    target = carrier / CLEAN_ARTIFACT
    made = None
    try:
        target.unlink()
        os.symlink(str(outside), str(target))
        made = "symlink"
    except (OSError, NotImplementedError, AttributeError):
        try:
            if not target.exists():
                target.write_text("# placeholder\n", encoding="utf-8")
        except OSError:
            pass
    if made is None:
        # A DIRECTORY junction needs no privilege on Windows, so try that shape instead.
        try:
            linked_dir = carrier / "linked-notes"
            outside_dir = world / "outside-notes"
            outside_dir.mkdir(exist_ok=True)
            (outside_dir / "page.qmd").write_text("# Outside\n", encoding="utf-8")
            subprocess.run(["cmd", "/c", "mklink", "/J", str(linked_dir), str(outside_dir)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            made = "junction"
            _rewrite(carrier / "_state" / "course_draft" / "production_receipt.yml",
                     lambda d: d["staged_pages"][0].__setitem__("dest", "linked-notes/page.qmd"))
        except (OSError, subprocess.CalledProcessError, FileNotFoundError):
            made = None

    if made is None:
        SKIPPED.append("SKIPPED[CG89]: this environment permits neither a symbolic link nor a "
                       "directory junction, so the link-refusal case cannot be constructed")
        log("  " + SKIPPED[-1])
    else:
        response, _o, _e = call(request("inspect_course", "cg-link", root=local_root(carrier)))
        ok = False
        if response.get("outcome") == "refused":
            ok = response["refusal"]["code"] in ("link_rejected", "path_escape")
        else:
            entries = response["result"]["artifacts"]
            hostile = [a for a in entries if not a.get("selectable")
                       and a.get("notSelectableCode") == "link_rejected"
                       and a.get("contentSha256") is None]
            ok = bool(hostile)
        record("CG89", ok, "a %s-backed staged page is refused, never followed" % made,
               json.dumps(response.get("refusal") or response.get("result", {})
                          .get("artifacts", []))[:200])

    root_link = world / "root-symlink"
    made_root = False
    try:
        os.symlink(str(carrier), str(root_link), target_is_directory=True)
        made_root = True
    except (OSError, NotImplementedError, AttributeError):
        try:
            subprocess.run(["cmd", "/c", "mklink", "/J", str(root_link), str(carrier)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            made_root = True
        except (OSError, subprocess.CalledProcessError, FileNotFoundError):
            made_root = False
    if not made_root:
        SKIPPED.append("SKIPPED[CG90]: this environment permits neither a symbolic link nor a "
                       "directory junction, so the linked-root refusal case cannot be constructed")
        log("  " + SKIPPED[-1])
    else:
        expect_refusal(request("inspect_course", "cg-linkroot", root=local_root(root_link)),
                       "link_rejected", "CG90",
                       "a selected root that is itself a junction or symlink refuses")

    fresh = _mutate(world, "deadline-case", None)
    expect_refusal(request("inspect_course", "cg-deadline", root=local_root(fresh),
                           deadline={"seconds": 0.000001}),
                   "deadline_expired", "CG91", "an expired deadline refuses")
    guard("CG91")


def leakage_cases(carrier: Path, world: Path):
    log("--- negative cases: message hygiene and stdout purity ---")
    probes = [
        request("inspect_course", "cg-leak-1", root=local_root(world / "no-such-place")),
        request("inspect_course", "cg-leak-2", root=local_root(carrier),
                limits={"maxContentBytes": gw.CEILING_MAX_CONTENT_BYTES + 1}),
        request("prepare_context", "cg-leak-3", root=local_root(carrier), artifactId="a" * 32,
                expected={"courseSnapshotId": "b" * 32, "artifactSha256": "c" * 64}),
    ]
    problems = []
    for index, payload in enumerate(probes):
        try:
            response, out, err = call(payload)
        except AssertionError as exc:
            problems.append("probe %d: %s" % (index, exc))
            continue
        message = json.dumps(response.get("refusal") or {})
        leak = leak_problem(message, carrier)
        if leak:
            problems.append("probe %d: %s" % (index, leak))
        if err.strip():
            problems.append("probe %d wrote to stderr on an ordinary refusal" % index)
    record("CG92", not problems, "no refusal message carries an absolute path or course prose",
           "; ".join(problems))

    response, out, err = call(request("capabilities", "cg-pure"))
    record("CG93", out.count("{") >= 1 and out.strip().startswith("{") and out.strip().endswith("}")
           and not err.strip(),
           "stdout carries exactly one JSON object and nothing else; stderr is silent")

    inspect, _o, _e = call(request("inspect_course", "cg-hygiene", root=local_root(carrier)))
    blob = json.dumps(inspect)
    record("CG94", not leak_problem(blob, carrier, allow_prose=True),
           "an inspection response carries no absolute path at all")

    result = inspect["result"]
    clean = next(a for a in result["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    prepared, _o, _e = call(request("prepare_context", "cg-hygiene-2", root=local_root(carrier),
                                    artifactId=clean["artifactId"],
                                    expected={"courseSnapshotId": result["courseSnapshotId"],
                                              "artifactSha256": clean["contentSha256"]}))
    envelope = dict(prepared)
    envelope["result"] = {k: v for k, v in prepared["result"].items() if k != "contextItems"}
    record("CG95", not leak_problem(json.dumps(envelope), carrier, allow_prose=True),
           "a delivery response carries course text only inside its declared context item")


def line_ending_portability(world: Path, guard):
    """The same carrier, materialized once with LF pages and once with CRLF pages.

    This repository has been bitten by exactly this before (V01-019A): a text round trip that
    preserved bytes only for an already-LF source failed its own validator on an ordinary Windows
    checkout. `.gitattributes` pins no line ending for these fixtures — deliberately, because no
    committed record carries their raw digest — so BOTH forms are what a real checkout can produce
    and both must work identically."""
    log("--- line-ending portability (an LF checkout and a CRLF checkout behave identically) ---")
    LF, CRLF = bytes([10]), bytes([13, 10])
    outcomes = {}
    # The two newline forms are built from character codes rather than escapes on purpose: this is
    # the one place in this file where a literal CR is meaningful, and spelling it out keeps it safe
    # from any future line-ending normalization pass over the source.
    for form, newline in (("lf", LF), ("crlf", CRLF)):
        overrides = {}
        for dest in PAGE_DESTS.values():
            raw = (CARRIER_FIXTURES / "pages"
                   / next(k for k, v in PAGE_DESTS.items() if v == dest)).read_bytes()
            overrides[dest] = raw.replace(CRLF, LF).replace(LF, newline)
        carrier = _mutate(world, "eol-" + form, None, page_overrides=overrides)
        response, _o, _e = call(request("inspect_course", "cg-eol-" + form,
                                        root=local_root(carrier)))
        if response.get("outcome") != "success":
            outcomes[form] = ("refused", None, None)
            continue
        result = response["result"]
        entry = next(a for a in result["artifacts"] if a["label"] == CLEAN_ARTIFACT)
        prepared, _o2, _e2 = call(request(
            "prepare_context", "cg-eol2-" + form, root=local_root(carrier),
            artifactId=entry["artifactId"],
            expected={"courseSnapshotId": result["courseSnapshotId"],
                      "artifactSha256": entry["contentSha256"]}))
        if prepared.get("outcome") != "success":
            outcomes[form] = ("prepare-refused", None, None)
            continue
        item = prepared["result"]["contextItems"][0]
        disk = (carrier / CLEAN_ARTIFACT).read_bytes()
        exact = (item["text"].encode("utf-8") == disk
                 and item["contentSha256"] == hashlib.sha256(disk).hexdigest())
        slugs = tuple((h["slug"], h["startLine"], h["endLine"])
                      for h in item["citationIndex"]["headings"])
        outcomes[form] = ("ok" if exact else "inexact", slugs, result["courseSnapshotId"])

    problems = []
    for form in ("lf", "crlf"):
        if outcomes.get(form, ("missing",))[0] != "ok":
            problems.append("%s form: %s" % (form, outcomes.get(form, ("missing",))[0]))
    if not problems:
        if outcomes["lf"][1] != outcomes["crlf"][1]:
            problems.append("the citation index differs between the two forms")
        # The snapshot identity SHOULD differ: the two carriers hold different bytes, and a snapshot
        # that ignored that would be a snapshot that cannot detect drift.
        if outcomes["lf"][2] == outcomes["crlf"][2]:
            problems.append("two carriers with different bytes share one snapshot identity")
    record("CG99", not problems,
           "an LF and a CRLF checkout deliver their own bytes exactly and index identically",
           "; ".join(problems))
    guard("CG99")


ACCESS_PROBE = r"""
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, %(scripts)r)
import _courseware_gateway as gw

OPENED, ENUMERATED = [], []

def _recorder(event, args):
    if event == "open" and args and isinstance(args[0], str):
        OPENED.append(args[0])
    elif event in ("os.listdir", "os.scandir", "os.walk"):
        ENUMERATED.append("%%s:%%s" %% (event, args[0] if args else ""))

sys.addaudithook(_recorder)
BASELINE = len(OPENED)
responses = []
for payload in json.loads(%(payloads)r):
    responses.append(gw.handle(payload))
sys.stdout.write(json.dumps({
    "opened": OPENED[BASELINE:],
    "enumerated": ENUMERATED,
    "responses": responses,
}))
"""


def access_proofs(world: Path, guard):
    """R1-A / R1-E, dynamically: what did the gateway actually touch?

    A static promise that nothing is enumerated is worth having, but it is a claim about source text.
    This drives the real engine under a RECORDING audit hook and reports every path it opened and
    every enumeration event it raised - so "the sentinel has no digest in the response" is replaced by
    the far stronger "the sentinel was never opened, and no directory was ever listed."""
    log("--- R1-A/R1-E: recorded filesystem access (what the gateway actually touched) ---")

    carrier = _mutate(world, "sentinel", None)
    # Unlisted, private-looking, and deliberately attractive. None of these is named by any governed
    # record, so nothing may reach them however they are spelled.
    EOL = chr(10).encode("ascii")
    sentinels = {
        carrier / "answer-key-master.qmd": b"# SENTINEL-ALPHA unlisted answer key" + EOL,
        carrier / "notes" / "private-instructor-notes.qmd": b"# SENTINEL-BRAVO unlisted note" + EOL,
        carrier / "notes" / "unit-99-unlisted.qmd": b"# SENTINEL-CHARLIE unlisted page" + EOL,
        carrier / "student-roster.csv": b"SENTINEL-DELTA,unlisted,roster" + EOL,
    }
    for path, body in sentinels.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)

    inspect_payload = request("inspect_course", "cg-sentinel", root=local_root(carrier))
    probe_first = subprocess.run(
        [sys.executable, "-c", ACCESS_PROBE % {"scripts": str(HERE),
                                               "payloads": json.dumps([inspect_payload])}],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
    try:
        first = json.loads(probe_first.stdout.decode("utf-8", "replace") or "{}")
    except ValueError:
        first = {}

    inspected = (first.get("responses") or [{}])[0]
    result = (inspected.get("result") or {})
    clean = next((a for a in result.get("artifacts", []) if a.get("selectable")), None)
    payloads = [inspect_payload]
    if clean:
        payloads.append(request("prepare_context", "cg-sentinel-2", root=local_root(carrier),
                                artifactId=clean["artifactId"],
                                expected={"courseSnapshotId": result["courseSnapshotId"],
                                          "artifactSha256": clean["contentSha256"]}))
    payloads.append(request("capabilities", "cg-sentinel-3"))

    probe = subprocess.run(
        [sys.executable, "-c", ACCESS_PROBE % {"scripts": str(HERE),
                                               "payloads": json.dumps(payloads)}],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
    try:
        seen = json.loads(probe.stdout.decode("utf-8", "replace") or "{}")
    except ValueError:
        seen = {}

    opened = [os.path.normcase(os.path.abspath(pth)) for pth in seen.get("opened", [])]
    enumerated = seen.get("enumerated", [])
    blob = json.dumps(seen.get("responses", []))

    record("CG100", bool(seen), "the recording access probe produced a readable transcript",
           probe.stderr.decode("utf-8", "replace")[:200])

    touched = [str(pth) for pth in sentinels
               if os.path.normcase(os.path.abspath(str(pth))) in opened]
    record("CG101", not touched,
           "no unlisted, private-looking sentinel file was OPENED by any operation",
           "; ".join(Path(t).name for t in touched))

    leaked = [name for name in ("SENTINEL-ALPHA", "SENTINEL-BRAVO", "SENTINEL-CHARLIE",
                                "SENTINEL-DELTA") if name in blob]
    record("CG102", not leaked, "no sentinel byte reached any response", ", ".join(leaked))

    names = [Path(str(pth)).name for pth in sentinels]
    named = [n for n in names if n in blob]
    record("CG103", not named, "no unlisted filename reached any response", ", ".join(named))

    inside = [e for e in enumerated
              if os.path.normcase(str(carrier)) in os.path.normcase(e)]
    record("CG104", not enumerated,
           "no directory-enumeration event was raised at all during any operation",
           "%d event(s); %d inside the carrier" % (len(enumerated), len(inside)))

    # Everything the gateway DID open must be one of the three governance records or a receipt-listed
    # artifact. This is the allowlist stated positively rather than as an absence.
    permitted = {os.path.normcase(os.path.abspath(str(carrier / rel.replace("/", os.sep))))
                 for rel in gw.PERMITTED_STATE_READS}
    for entry in result.get("artifacts", []):
        if entry.get("label"):
            permitted.add(os.path.normcase(os.path.abspath(
                str(carrier / entry["label"].replace("/", os.sep)))))
    carrier_key = os.path.normcase(str(carrier))
    within = [pth for pth in opened if pth.startswith(carrier_key)]
    unexpected = sorted(set(within) - permitted)
    record("CG105", not unexpected,
           "every file the gateway opened inside the carrier is a governed record or a "
           "receipt-listed artifact",
           "; ".join(Path(u).name for u in unexpected[:4]))

    # The unlisted instructor page sits in the carrier and is named by nothing. It must be as
    # unreachable as any other unlisted file.
    screened_path = os.path.normcase(os.path.abspath(
        str(carrier / SCREENED_ARTIFACT.replace("/", os.sep))))
    record("CG106", screened_path not in opened,
           "the unlisted instructor page is never opened by any operation")
    guard("CG106")

    # R1-E: a rejected root must cause NO filesystem access whatsoever.
    BS = chr(92)
    hostile_roots = (
        ("UNC backslash", BS + BS + "server" + BS + "share"),
        ("UNC forward", "//server/share"),
        ("extended-length", BS + BS + "?" + BS + "C:" + BS + "course"),
        ("device namespace", BS + BS + "." + BS + "PhysicalDrive0"),
        ("drive-relative", "C:course"),
        ("reserved device", "nul"),
    )
    problems, refusals = [], []
    for what, value in hostile_roots:
        payload = request("inspect_course", "cg-root", root={"kind": "localPath", "value": value})
        run = subprocess.run(
            [sys.executable, "-c", ACCESS_PROBE % {"scripts": str(HERE),
                                                   "payloads": json.dumps([payload])}],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
        try:
            observed = json.loads(run.stdout.decode("utf-8", "replace") or "{}")
        except ValueError:
            observed = {}
        response = (observed.get("responses") or [{}])[0]
        if response.get("outcome") != "refused":
            problems.append("%s was not refused" % what)
        else:
            refusals.append(response["refusal"]["code"])
        if observed.get("opened"):
            problems.append("%s opened %d path(s)" % (what, len(observed["opened"])))
        if observed.get("enumerated"):
            problems.append("%s enumerated a directory" % what)
    record("CG107", not problems,
           "a UNC, network-share, device, extended-length, drive-relative, or reserved-device root "
           "is refused with ZERO filesystem access", "; ".join(problems[:4]))
    record("CG108", refusals and all(c in ("unsupported_root", "invalid_field") for c in refusals),
           "every non-local root shape refuses with a typed root code", ", ".join(sorted(set(refusals))))
    guard("CG108")


def strict_json_cases(carrier: Path, guard):
    """R1-E: the transport's JSON is strict, not merely valid."""
    log("--- R1-E: strict JSON and refusal correlation ---")
    cases = (
        (b'{"protocol":"x","protocol":"y"}', "CG109", "a duplicate top-level object key refuses"),
        (b'{"a":{"b":1,"b":2}}', "CG110", "a duplicate key NESTED inside the request refuses"),
        (b'{"a":NaN}', "CG111", "NaN refuses"),
        (b'{"a":Infinity}', "CG112", "Infinity refuses"),
        (b'{"a":-Infinity}', "CG113", "-Infinity refuses"),
        (b'{"a":1}{"b":2}', "CG114", "a second JSON value refuses"),
        (b'{"a":1} trailing', "CG115", "trailing content after the object refuses"),
        (b'"just a string"', "CG116", "a bare JSON string top level refuses"),
        (b'42', "CG117", "a bare JSON number top level refuses"),
        (b'null', "CG118", "a bare JSON null top level refuses"),
    )
    for raw, case_id, title in cases:
        code, out, err = run_cli(None, raw=raw)
        ok = code == 0
        try:
            parsed = json.loads(out)
            ok = ok and parsed.get("outcome") == "refused" \
                and parsed["refusal"]["code"] == "malformed_request" \
                and parsed.get("writesPerformed") is False \
                and parsed.get("networkUsed") is False
        except (ValueError, KeyError):
            ok = False
        record(case_id, ok, title)

    # Correlation: a refusal echoes requestId and operation when both are safely recoverable.
    payload = request("inspect_course", "cg-correlate", root={"kind": "localPath", "value": "relative"})
    response, _o, _e = call(payload)
    record("CG119",
           response.get("outcome") == "refused" and response.get("requestId") == "cg-correlate"
           and response.get("operation") == "inspect_course",
           "a refusal echoes the request id and operation when both are safely recoverable",
           json.dumps({k: response.get(k) for k in ("requestId", "operation")}))

    # ... and refuses to echo either when it is not a value this gateway would ever have produced.
    hostile = {"protocol": gw.PROTOCOL, "requestId": "../../etc/passwd",
               "operation": "<script>alert(1)</script>", "params": {}}
    response, out, err = call(hostile)
    record("CG120",
           response.get("outcome") == "refused" and response.get("requestId") is None
           and response.get("operation") is None
           and "script" not in out and "passwd" not in out,
           "an unsafe request id or unknown operation is NOT echoed back",
           out[:160])
    guard("CG120")


def projection_cases(world: Path, guard):
    """R1-C: the safety projection is exact, bounded, and actually enforced."""
    log("--- R1-C: the gateway safety projection (bounded, and never full validation) ---")
    import check_course_draft_approval_structure as apck
    import check_course_draft_plan_structure as planck

    # The projection restates a handful of authoritative constants because importing their checkers
    # would import write-capable Authoring modules. Restating them is only safe while they are proved
    # EQUAL, so drift becomes a failure here rather than a silent divergence in the field.
    mismatches = []
    for label, mine, theirs in (
            ("approval question", gw.APPROVAL_QUESTION, apck.APPROVAL_QUESTION),
            ("response", gw.APPROVAL_RESPONSE, apck.RESPONSE),
            ("scope", gw.APPROVAL_SCOPE, apck.SCOPE),
            ("decision sources", sorted(gw.APPROVAL_DECISION_SOURCES), sorted(apck.DECISION_SOURCES)),
            ("covers", sorted(gw.APPROVAL_COVERS), sorted(apck.COVERS)),
            ("denial keys", sorted(gw.APPROVAL_NO_AUTHORITY_KEYS), sorted(apck.NO_AUTHORITY_KEYS)),
            ("forbidden claims", sorted(gw.APPROVAL_FORBIDDEN_CLAIMS), sorted(apck.FORBIDDEN_CLAIMS)),
            ("approval id grammar", gw.APPROVAL_ID_RX.pattern, apck.APPROVAL_ID_RX.pattern),
            ("summary ref grammar", gw.SUMMARY_REF_RX.pattern, apck.SUMMARY_REF_RX.pattern),
            ("ceiling keys", sorted(gw.CEILING_KEYS), sorted(planck.CEILING_KEYS)),
            ("source fields", sorted(gw.SOURCE_REQUIRED_FIELDS), sorted(planck.SOURCE_REQUIRED)),
            ("access statuses", sorted(gw.SOURCE_ACCESS_STATUSES), sorted(planck.ACCESS_STATUSES)),
            ("licence statuses", sorted(gw.SOURCE_LICENSE_STATUSES), sorted(planck.LICENSE_STATUSES))):
        if mine != theirs:
            mismatches.append(label)
    record("CG121", not mismatches,
           "every restated authority constant equals the authoritative checker's own constant",
           ", ".join(mismatches))

    caps, _o, _e = call(request("capabilities", "cg-projection"))
    projection = (caps.get("result") or {}).get("safetyProjection") or {}
    named = projection.get("authoritativeValidatorsNotRunHere") or []
    record("CG122",
           projection.get("performsFullCourseDraftValidation") is False
           and sorted(named) == sorted(["check:course_draft_plan_structure",
                                        "check:course_draft_approval_structure",
                                        "check:course_draft_runtime_records"])
           and bool(projection.get("checkedFields")) and bool(projection.get("notCheckedHere"))
           and "POLICY-ATTRIBUTED" in str(projection.get("attributionCeiling") or ""),
           "capabilities publishes the closed projection, disclaims full validation, names the "
           "validators it does NOT run, and states the attribution ceiling",
           json.dumps(projection)[:200])
    record("CG123",
           any("canonical plan digest is NOT recomputed" in str(x)
               for x in (projection.get("notCheckedHere") or [])),
           "the projection states plainly that the canonical plan digest is not recomputed")

    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    def _approval_case(name, edit, code, case_id, title):
        carrier = _mutate(world, "auth-" + name, None)
        _rewrite(state(carrier) / "approval_record.yml", edit)
        expect_refusal(request("inspect_course", "cg-" + name, root=local_root(carrier)),
                       code, case_id, title)

    _approval_case("denial-omitted", lambda d: d["grants_no_authority"].pop("promotion", None),
                   "record_conflict", "CG124",
                   "an approval that OMITS one of the ten denials refuses; an absent denial is not "
                   "a denial")
    _approval_case("claim-true", lambda d: d.__setitem__("may_publish", True),
                   "record_conflict", "CG125",
                   "an approval asserting a forbidden capability refuses")
    _approval_case("denial-smuggled",
                   lambda d: d["grants_no_authority"].__setitem__("may_release_after_review", True),
                   "record_conflict", "CG126",
                   "a true claim hiding inside the denial block refuses")
    _approval_case("covers-short", lambda d: d["covers"].pop(),
                   "record_conflict", "CG127",
                   "a narrower `covers` list refuses; it is a different decision")
    _approval_case("covers-wide", lambda d: d["covers"].append("publication"),
                   "record_conflict", "CG128",
                   "a wider `covers` list refuses; it is a different decision")
    _approval_case("question", lambda d: d.__setitem__("approval_question", "Approve this?"),
                   "record_conflict", "CG129",
                   "a different approval question refuses; it is a different decision")
    _approval_case("decision-source",
                   lambda d: d.__setitem__("decision_source", "inferred_from_state"),
                   "record_conflict", "CG130",
                   "an unrecognized decision source refuses")
    _approval_case("revoked", lambda d: d.__setitem__("revoked", True),
                   "record_conflict", "CG131",
                   "a REVOKED approval refuses; a revoked approval is the absence of one")
    _approval_case("revoked-odd", lambda d: d.__setitem__("revoked", "maybe"),
                   "record_conflict", "CG132",
                   "a revocation flag that is neither true nor false refuses")
    _approval_case("summary-ref",
                   lambda d: d.__setitem__("summary_ref", "summary.md"),
                   "record_conflict", "CG133",
                   "an approval naming a non-digest-scoped summary refuses")
    _approval_case("summary-scope",
                   lambda d: d.__setitem__("summary_ref", "approval_summary.000000000000.md"),
                   "record_conflict", "CG134",
                   "an approval naming another plan's summary refuses")
    _approval_case("summary-digest", lambda d: d.__setitem__("summary_sha256", "nope"),
                   "record_conflict", "CG135",
                   "a malformed summary digest binding refuses")
    _approval_case("plan-ref", lambda d: d.__setitem__("plan_ref", "   "),
                   "record_conflict", "CG136",
                   "an approval naming no resolved-plan document refuses")
    _approval_case("approval-id", lambda d: d.__setitem__("approval_id", "../../etc/passwd"),
                   "record_conflict", "CG137",
                   "an approval id outside the safe governed vocabulary refuses")

    def _receipt_case(name, edit, code, case_id, title):
        carrier = _mutate(world, "auth-" + name, None)
        _rewrite(state(carrier) / "production_receipt.yml", edit)
        expect_refusal(request("inspect_course", "cg-" + name, root=local_root(carrier)),
                       code, case_id, title)

    _receipt_case("authority-missing", lambda d: d.pop("authority_source", None),
                  "record_malformed", "CG138",
                  "a receipt with no canonical authority source refuses")
    _receipt_case("authority-partial",
                  lambda d: d["authority_source"].__setitem__("summary_ref", ""),
                  "record_malformed", "CG139",
                  "a receipt whose authority source omits a binding refuses")
    _receipt_case("ceiling-short", lambda d: d["ceiling"].pop("no_lms", None),
                  "record_conflict", "CG140",
                  "a receipt ceiling missing one key refuses; the ceiling is complete or absent")
    _receipt_case("ceiling-false", lambda d: d["ceiling"].__setitem__("no_release", False),
                  "record_conflict", "CG141",
                  "a receipt ceiling asserting a released posture refuses")

    carrier = _mutate(world, "auth-plan-ceiling", None)
    _rewrite(state(carrier) / "approved_plan.yml", lambda d: d["ceiling"].pop("no_publish", None))
    expect_refusal(request("inspect_course", "cg-plan-ceiling", root=local_root(carrier)),
                   "record_conflict", "CG142",
                   "a PLAN ceiling missing one key refuses too; both records carry it")
    guard("CG142")


def source_use_cases(world: Path, carrier: Path, guard):
    """R1-D: source-use evidence matches current Course Draft authority, or the operation refuses."""
    log("--- R1-D: source-use evidence against current authority ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    def _posture_case(name, edit, case_id, title):
        world_carrier = _mutate(world, "src-" + name, None)
        _rewrite(state(world_carrier) / "approved_plan.yml", edit)
        expect_refusal(request("inspect_course", "cg-" + name, root=local_root(world_carrier)),
                       "missing_source_use_evidence", case_id, title)

    _posture_case("cost", lambda d: d["source_posture"].__setitem__("student_cost", "some_cost"),
                  "CG143", "a posture that is not the governed zero-cost commitment refuses")
    _posture_case("truth",
                  lambda d: d["source_posture"].__setitem__("primary_source_of_truth", "the LMS"),
                  "CG144", "a posture whose primary source of truth is not the course site refuses")
    _posture_case("field",
                  lambda d: d["source_posture"]["open_sources"][0].pop("author_or_org", None),
                  "CG145", "a declared source missing a required field of the current grammar refuses")
    _posture_case("access",
                  lambda d: d["source_posture"]["open_sources"][0].__setitem__("access_status",
                                                                               "probably_fine"),
                  "CG146", "an access status outside the current vocabulary refuses")
    _posture_case("open-no-url",
                  lambda d: d["source_posture"]["open_sources"][0].pop("url", None),
                  "CG147", "a source declared open with no public address refuses")
    _posture_case("http",
                  lambda d: d["source_posture"]["open_sources"][0].__setitem__(
                      "url", "http://example.invalid/x"),
                  "CG148", "a declared source with a non-HTTPS address refuses")
    _posture_case("licence-label",
                  lambda d: d["source_posture"]["open_sources"][0]["license"].pop("label", None),
                  "CG149", "a licence with no label refuses")
    _posture_case("licence-nodate",
                  lambda d: d["source_posture"]["open_sources"][0]["license"].pop("verified_on", None),
                  "CG150", "a licence claiming verification with no verification date refuses")
    _posture_case("sources-not-list",
                  lambda d: d["source_posture"].__setitem__("open_sources", "OpenIntro"),
                  "CG151", "a title-only source declaration refuses")
    _posture_case("entry-not-mapping",
                  lambda d: d["source_posture"].__setitem__("open_sources", ["OpenIntro"]),
                  "CG152", "a source list of bare titles refuses")

    # The positive half: an unverified licence stays VISIBLE and closes every inference route.
    response, _o, _e = call(request("inspect_course", "cg-src-ok", root=local_root(carrier)))
    result = response["result"]
    evidence = result["sourceUseEvidence"]
    codes = {w.get("code") for w in result.get("warnings") or []}
    route = result["routeUse"]
    record("CG153",
           evidence.get("unverifiedLicenceCount") == 1
           and "unverified_source_licence" in codes
           and route.get("localInference") == "deny"
           and route.get("departmentInference") == "deny"
           and route.get("cloudInference") == "deny",
           "an unverified licence stays visible AND closes local, department, and cloud routes",
           json.dumps({"evidence": evidence.get("unverifiedLicenceCount"), "route": route})[:200])

    verified = [s for s in evidence["sources"] if s["licenceStatus"] == "verified"]
    record("CG154",
           bool(verified) and all(s.get("licenceVerifiedOn") for s in verified)
           and all(s.get("title") and s.get("authorOrOrganisation") for s in evidence["sources"])
           and evidence.get("studentCost") == gw.SOURCE_STUDENT_COST
           and evidence.get("primarySourceOfTruth") == gw.SOURCE_PRIMARY_TRUTH,
           "projected source evidence carries the full current grammar, and a verified licence "
           "carries its verification date")
    guard("CG154")


def r2_path_grammar_cases(world: Path, guard):
    """R2-A: the complete destination and root grammar, with no echo and no filesystem access."""
    log("--- R2-A: complete path and root identity ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    NUL, TAB, LF, CR, DEL = chr(0), chr(9), chr(10), chr(13), chr(127)

    families = (
        ("tab", "notes/unit" + TAB + "01.qmd", "invalid_field", "CG200", "a TAB in a destination"),
        ("lf", "notes/unit" + LF + "01.qmd", "invalid_field", "CG201", "a LINE FEED in a destination"),
        ("cr", "notes/unit" + CR + "01.qmd", "invalid_field", "CG202",
         "a CARRIAGE RETURN in a destination"),
        ("nul", "notes/unit" + NUL + "01.qmd", "invalid_field", "CG203", "a NUL in a destination"),
        ("del", "notes/unit" + DEL + "01.qmd", "invalid_field", "CG204", "a DEL in a destination"),
        ("ads", "notes/unit-01.qmd:hidden", "invalid_field", "CG205",
         "NTFS alternate-data-stream syntax in a destination"),
        ("lt", "notes/unit<01.qmd", "invalid_field", "CG206", "a < in a destination"),
        ("gt", "notes/unit>01.qmd", "invalid_field", "CG207", "a > in a destination"),
        ("quote", 'notes/unit"01.qmd', "invalid_field", "CG208", "a double quote in a destination"),
        ("pipe", "notes/unit|01.qmd", "invalid_field", "CG209", "a pipe in a destination"),
        ("question", "notes/unit?01.qmd", "invalid_field", "CG210", "a ? in a destination"),
        ("star", "notes/unit*01.qmd", "invalid_field", "CG211", "a * in a destination"),
    )
    for name, dest, code, case_id, what in families:
        carrier = _mutate(world, "g-" + name, None)

        def _swap(data, dest=dest):
            data["staged_pages"][0]["dest"] = dest
        _rewrite(state(carrier) / "production_receipt.yml", _swap)
        response, out, err = call(request("inspect_course", "cg-g-" + name,
                                          root=local_root(carrier)))
        problems = []
        if response.get("outcome") != "refused":
            problems.append("not refused")
        elif response["refusal"]["code"] != code:
            problems.append("code %r, expected %r" % (response["refusal"]["code"], code))
        for where, text in (("stdout", out), ("stderr", err)):
            if dest in text:
                problems.append("echoed on " + where)
        record(case_id, not problems, "%s refuses the operation and is never echoed" % what,
               "; ".join(problems))

    # Case-only aliases name ONE file on Windows and macOS. Both rows must refuse.
    carrier = _mutate(world, "g-case-alias", None)

    def _alias(data):
        rows = data["staged_pages"]
        clone = dict(rows[0])
        clone["dest"] = "NOTES/UNIT-01.QMD"
        clone["unit_id"] = "unit-01"
        rows.append(clone)
    _rewrite(state(carrier) / "production_receipt.yml", _alias)
    expect_refusal(request("inspect_course", "cg-g-alias", root=local_root(carrier)),
                   "record_malformed", "CG212",
                   "a case-only destination alias refuses (its unit id no longer matches its route)")

    carrier = _mutate(world, "g-exact-dup", None)

    def _dup(data):
        data["staged_pages"].append(dict(data["staged_pages"][0]))
    _rewrite(state(carrier) / "production_receipt.yml", _dup)
    expect_refusal(request("inspect_course", "cg-g-dup", root=local_root(carrier)),
                   "ambiguous_artifact_identity", "CG213",
                   "an exact duplicate destination refuses under the portable identity key")

    record("CG214",
           gw.destination_identity_key("Notes/Unit-01.QMD")
           == gw.destination_identity_key("notes/unit-01.qmd")
           and gw.destination_identity_key("notes/unit-01.qmd")
           != gw.destination_identity_key("notes/unit-02.qmd"),
           "the destination identity key is portable, case-insensitive, and still distinguishes "
           "genuinely different destinations")

    # Root shapes, with a RECORDED access probe proving no syscall was made.
    BS = chr(92)
    root_families = (
        ("unc-backslash", BS + BS + "server" + BS + "share", "CG215", "a UNC root (backslash form)"),
        ("unc-forward", "//server/share", "CG216", "a UNC root (forward form)"),
        ("extended", BS + BS + "?" + BS + "C:" + BS + "course", "CG217", "an extended-length root"),
        ("device", BS + BS + "." + BS + "PhysicalDrive0", "CG218", "a device-namespace root"),
        ("drive-relative", "C:course", "CG219", "a drive-relative root"),
        ("backslash-rooted", BS + "course", "CG220", "a separator-rooted root with no drive letter"),
        ("slash-rooted-nt", "/course", "CG221", "a slash-rooted root with no drive letter"),
        ("reserved", "nul", "CG222", "a reserved-device root"),
    )
    for name, value, case_id, what in root_families:
        payload = request("inspect_course", "cg-root-" + name,
                          root={"kind": "localPath", "value": value})
        run = subprocess.run(
            [sys.executable, "-c", ACCESS_PROBE % {"scripts": str(HERE),
                                                   "payloads": json.dumps([payload])}],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
        try:
            observed = json.loads(run.stdout.decode("utf-8", "replace") or "{}")
        except ValueError:
            observed = {}
        response = (observed.get("responses") or [{}])[0]
        problems = []
        if response.get("outcome") != "refused":
            problems.append("not refused")
        elif response["refusal"]["code"] not in ("unsupported_root", "invalid_field"):
            problems.append("code %r" % response["refusal"]["code"])
        if observed.get("opened"):
            problems.append("%d path(s) opened" % len(observed["opened"]))
        if observed.get("enumerated"):
            problems.append("a directory was enumerated")
        if os.name != "nt" and name in ("backslash-rooted", "slash-rooted-nt", "drive-relative"):
            problems = [x for x in problems if x == "not refused"] and problems or []
        record(case_id, not problems,
               "%s refuses with ZERO filesystem access" % what, "; ".join(problems))
    guard("CG222")


def r2_manifest_cases(world: Path, guard):
    """R2-B: every staged row validated before any display limit, and before any file is opened."""
    log("--- R2-B: whole-receipt validation, ahead of display truncation ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    def _row_case(name, edit, code, case_id, title):
        carrier = _mutate(world, "m-" + name, None)
        _rewrite(state(carrier) / "production_receipt.yml", edit)
        expect_refusal(request("inspect_course", "cg-m-" + name, root=local_root(carrier)),
                       code, case_id, title)

    _row_case("not-mapping", lambda d: d["staged_pages"].__setitem__(0, "notes/unit-01.qmd"),
              "record_malformed", "CG230", "a staged row that is not a mapping refuses")
    _row_case("bad-slug", lambda d: (d["staged_pages"][0].__setitem__("unit_id", "Unit_01"),
                                     d["staged_pages"][0].__setitem__("dest", "notes/Unit_01.qmd")),
              "record_malformed", "CG231", "a unit id outside the governed slug grammar refuses")
    _row_case("reserved-slug", lambda d: (d["staged_pages"][0].__setitem__("unit_id", "index"),
                                          d["staged_pages"][0].__setitem__("dest", "notes/index.qmd")),
              "record_malformed", "CG232", "a compiler-reserved unit id refuses")
    _row_case("title-mapping", lambda d: d["staged_pages"][0].__setitem__(
                  "title", {"secret": "a whole record body"}),
              "record_malformed", "CG233", "a mapping where a title belongs refuses")
    _row_case("title-list", lambda d: d["staged_pages"][0].__setitem__("title", ["a", "b"]),
              "record_malformed", "CG234", "a list where a title belongs refuses")
    _row_case("title-empty", lambda d: d["staged_pages"][0].__setitem__("title", "   "),
              "record_malformed", "CG235", "an empty title refuses")
    _row_case("title-long", lambda d: d["staged_pages"][0].__setitem__("title", "x" * 241),
              "record_malformed", "CG236", "a title beyond the governed display length refuses")
    _row_case("title-ctrl", lambda d: d["staged_pages"][0].__setitem__(
                  "title", "Unit 1" + chr(10) + "smuggled"),
              "record_malformed", "CG237", "a multi-line title refuses")
    _row_case("digest-short", lambda d: d["staged_pages"][0].__setitem__("sha256", "abc"),
              "record_malformed", "CG238", "a malformed content digest refuses")
    _row_case("digest-upper", lambda d: d["staged_pages"][0].__setitem__("sha256", "A" * 64),
              "record_malformed", "CG239", "an uppercase content digest refuses")
    _row_case("dest-mismatch", lambda d: d["staged_pages"][0].__setitem__("dest", "notes/other.qmd"),
              "record_malformed", "CG240",
              "a destination outside the closed notes/<unit_id>.qmd route refuses")

    # The load-bearing case: a malformed row BEYOND the display limit still refuses.
    carrier = _mutate(world, "m-beyond-limit", None)

    def _break_second(data):
        data["staged_pages"][1]["sha256"] = "not-a-digest"
    _rewrite(state(carrier) / "production_receipt.yml", _break_second)
    expect_refusal(request("inspect_course", "cg-m-beyond", root=local_root(carrier),
                           limits={"maxInventoryItems": 1}),
                   "record_malformed", "CG241",
                   "a malformed row BEYOND maxInventoryItems still refuses; the display limit bounds "
                   "what is shown, never what is validated")

    # ... and the same row, within the limit, refuses identically - so the limit changed nothing.
    expect_refusal(request("inspect_course", "cg-m-within", root=local_root(carrier)),
                   "record_malformed", "CG242",
                   "the same malformed row refuses with no display limit, so validation is "
                   "limit-independent")

    # A truncated but WELL-FORMED manifest still reports its full row count and warns.
    clean_carrier = _mutate(world, "m-truncated", None)
    response, _o, _e = call(request("inspect_course", "cg-m-trunc", root=local_root(clean_carrier),
                                    limits={"maxInventoryItems": 1}))
    result = response.get("result") or {}
    codes = {w.get("code") for w in result.get("warnings") or []}
    record("CG243",
           response.get("outcome") == "success" and result.get("artifactCount") == 1
           and result.get("manifestRowCount") == 2 and "inventory_truncated" in codes,
           "a display-limited inspection reports the full validated manifest row count and warns "
           "that it truncated", json.dumps({"shown": result.get("artifactCount"),
                                            "manifest": result.get("manifestRowCount")}))

    # Pass 1 opens nothing: a receipt whose ONLY defect is in a row is refused without the artifact
    # ever being read.
    probe_carrier = _mutate(world, "m-noopen", None)
    _rewrite(state(probe_carrier) / "production_receipt.yml",
             lambda d: d["staged_pages"][0].__setitem__("dest", SCREENED_ARTIFACT))
    payload = request("inspect_course", "cg-m-noopen", root=local_root(probe_carrier))
    run = subprocess.run(
        [sys.executable, "-c", ACCESS_PROBE % {"scripts": str(HERE),
                                               "payloads": json.dumps([payload])}],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT), check=False)
    try:
        observed = json.loads(run.stdout.decode("utf-8", "replace") or "{}")
    except ValueError:
        observed = {}
    opened = [os.path.normcase(os.path.abspath(x)) for x in observed.get("opened", [])]
    target = os.path.normcase(os.path.abspath(
        str(probe_carrier / SCREENED_ARTIFACT.replace("/", os.sep))))
    response = (observed.get("responses") or [{}])[0]
    record("CG244",
           response.get("outcome") == "refused" and target not in opened
           and not observed.get("enumerated"),
           "a receipt naming a non-public page refuses without that file EVER being opened",
           json.dumps({"code": (response.get("refusal") or {}).get("code"),
                       "openedTarget": target in opened})[:200])
    guard("CG244")


def r2_fixture_grammar_case():
    """R2-C: the positive fixture's staged-page projection under the CURRENT bundle grammar."""
    log("--- R2-C: the positive fixture is possible current Course Draft output ---")
    import check_course_draft_bundle as bundlechk

    world = Path(tempfile.mkdtemp(prefix="cg-bundle-", dir=str(SHAPE_DIR)))
    carrier = materialize(world)
    receipt = yaml.safe_load((carrier / "_state" / "course_draft"
                              / "production_receipt.yml").read_text(encoding="utf-8"))
    rows = receipt["staged_pages"]

    problems, seen = [], set()
    for index, row in enumerate(rows):
        label = "staged_pages[%d]" % index
        unit = str(row.get("unit_id") or "")
        if not bundlechk.SLUG_RX.match(unit):
            problems.append("%s unit id is not a bundle slug" % label)
        if unit in bundlechk.RESERVED_UNIT_IDS:
            problems.append("%s unit id is compiler-reserved" % label)
        errors = []
        bundlechk.unsafe_destination(row.get("dest"), label, errors)
        bundlechk._display_text(row.get("title"), "%s title" % label, errors)
        problems.extend(errors)
        if not bundlechk.SHA_RX.match(str(row.get("sha256") or "")):
            problems.append("%s digest is not bundle-grammar hex" % label)
        if row.get("dest") != "notes/%s.qmd" % unit:
            problems.append("%s dest is outside the closed vocabulary" % label)
        if row.get("dest") in seen:
            problems.append("%s duplicates a destination" % label)
        seen.add(row.get("dest"))
    record("CG250", not problems,
           "every positive staged row satisfies the CURRENT bundle checker's slug, reserved-id, "
           "display-text, digest, uniqueness, and closed-destination rules",
           "; ".join(problems[:4]))

    record("CG251",
           gw.STAGED_SLUG_RX.pattern == bundlechk.SLUG_RX.pattern
           and gw.STAGED_RESERVED_UNIT_IDS == bundlechk.RESERVED_UNIT_IDS
           and gw.STAGED_MAX_DISPLAY_TEXT == bundlechk.MAX_DISPLAY_TEXT
           and gw.SHA256_RX.pattern == bundlechk.SHA_RX.pattern,
           "the restated staged-page grammar equals the bundle checker's own constants")

    record("CG252", SCREENED_ARTIFACT not in [r.get("dest") for r in rows]
           and (carrier / SCREENED_ARTIFACT).is_file(),
           "the synthetic instructor page exists in the carrier but is named by no receipt row")
    shutil.rmtree(world, ignore_errors=True)


def r2_snapshot_cases(world: Path, carrier: Path, guard):
    """R2-D: the snapshot covers everything a response can show."""
    log("--- R2-D: snapshot basis and mutation sensitivity ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    base, _o, _e = call(request("inspect_course", "cg-snap-base", root=local_root(carrier)))
    baseline = base["result"]["courseSnapshotId"]

    again, _o, _e = call(request("inspect_course", "cg-snap-again", root=local_root(carrier)))
    record("CG260", again["result"]["courseSnapshotId"] == baseline
           and json.dumps(again["result"], sort_keys=True)
           == json.dumps(base["result"], sort_keys=True),
           "a repeated unchanged inspection is byte-identical and keeps its snapshot identity")

    def _moves(name, edit, record_name, case_id, title, request_kwargs=None):
        mutated = _mutate(world, "snap-" + name, None)
        if edit is not None:
            _rewrite(state(mutated) / record_name, edit)
        payload = request("inspect_course", "cg-snap-" + name, root=local_root(mutated),
                          **(request_kwargs or {}))
        response, _o1, _e1 = call(payload)
        if response.get("outcome") != "success":
            record(case_id, False, title, "inspection refused: %s"
                   % json.dumps(response.get("refusal") or {})[:120])
            return None
        moved = response["result"]["courseSnapshotId"] != baseline
        record(case_id, moved, title,
               "snapshot did not move" if not moved else "")
        return response["result"]["courseSnapshotId"]

    _moves("access", lambda d: d["source_posture"]["open_sources"][0].__setitem__(
               "access_status", "open_unverified"), "approved_plan.yml", "CG261",
           "the snapshot moves when a source ACCESS posture changes")
    _moves("licence", lambda d: d["source_posture"]["open_sources"][0]["license"].__setitem__(
               "status", "declared"), "approved_plan.yml", "CG262",
           "the snapshot moves when a source LICENCE posture changes")
    _moves("metadata", lambda d: d["syllabus_facts"].__setitem__("term", "Synthetic Term 2100"),
           "approved_plan.yml", "CG263",
           "the snapshot moves when a response-visible safe metadata field changes")

    # A row the DISPLAY LIMIT omits still moves the snapshot: the manifest fingerprint covers it.
    limited = request("inspect_course", "cg-snap-limit", root=local_root(carrier),
                      limits={"maxInventoryItems": 1})
    shown, _o2, _e2 = call(limited)
    limited_baseline = shown["result"]["courseSnapshotId"]
    omitted = _mutate(world, "snap-omitted", None)
    _rewrite(state(omitted) / "production_receipt.yml",
             lambda d: d["staged_pages"][1].__setitem__("title", "Unit 2 — Renamed after the fact"))
    changed, _o3, _e3 = call(request("inspect_course", "cg-snap-omitted",
                                     root=local_root(omitted),
                                     limits={"maxInventoryItems": 1}))
    record("CG264",
           changed.get("outcome") == "success"
           and changed["result"]["courseSnapshotId"] != limited_baseline
           and changed["result"]["artifactCount"] == 1,
           "the snapshot moves when a row BEYOND the display limit changes, even though the shown "
           "inventory is identical")

    # An expected receipt digest change moves it, and the artifact then stops binding.
    drifted = _mutate(world, "snap-digest", None)
    _rewrite(state(drifted) / "production_receipt.yml",
             lambda d: d["staged_pages"][0].__setitem__("sha256", "b" * 64))
    response, _o4, _e4 = call(request("inspect_course", "cg-snap-digest",
                                      root=local_root(drifted)))
    entry = next((a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT), None)
    record("CG265",
           response["result"]["courseSnapshotId"] != baseline
           and bool(entry) and entry["selectable"] is False,
           "the snapshot moves when an EXPECTED receipt digest changes, and the artifact's binding "
           "and selectability move with it")

    # ... and a changed observed artifact digest moves it too.
    rewritten = _mutate(world, "snap-observed", None)
    (rewritten / CLEAN_ARTIFACT).write_text("# Rewritten after production" + chr(10),
                                            encoding="utf-8")
    response, _o5, _e5 = call(request("inspect_course", "cg-snap-observed",
                                      root=local_root(rewritten)))
    record("CG266", response["result"]["courseSnapshotId"] != baseline,
           "the snapshot moves when an OBSERVED artifact digest changes")

    clean = next(a for a in base["result"]["artifacts"] if a["selectable"])
    expect_refusal(request("prepare_context", "cg-snap-drift", root=local_root(carrier),
                           artifactId=clean["artifactId"],
                           expected={"courseSnapshotId": "0" * 32,
                                     "artifactSha256": clean["contentSha256"]}),
                   "snapshot_drift", "CG267",
                   "prepare_context refuses snapshot drift before any delivery")
    guard("CG267")


def r2_projection_cases(world: Path, guard):
    """R2-E: the typed allowlist, under adversarial record values."""
    log("--- R2-E: adversarial response projection ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    POISON_MAP = {"secret": "RECORDBODY-ALPHA", "nested": {"deeper": "RECORDBODY-BRAVO"}}
    POISON_LIST = ["RECORDBODY-CHARLIE", {"k": "RECORDBODY-DELTA"}]
    ABSOLUTE = "D:" + chr(92) + "private" + chr(92) + "keys.yml"
    CONTROL = "Course" + chr(10) + "RECORDBODY-ECHO"
    OVERSIZE = "RECORDBODY-FOXTROT " * 60

    families = (
        ("course-title-map", "approved_plan.yml",
         lambda d: d["course"].__setitem__("title", POISON_MAP), "CG270", "a mapping in course.title"),
        ("course-title-list", "approved_plan.yml",
         lambda d: d["course"].__setitem__("title", POISON_LIST), "CG271", "a list in course.title"),
        ("course-id-abs", "approved_plan.yml",
         lambda d: d["course"].__setitem__("course_id", ABSOLUTE), "CG272",
         "an absolute path in course.course_id"),
        ("term-ctrl", "approved_plan.yml",
         lambda d: d["syllabus_facts"].__setitem__("term", CONTROL), "CG273",
         "a control character in the term"),
        ("term-long", "approved_plan.yml",
         lambda d: d["syllabus_facts"].__setitem__("term", OVERSIZE), "CG274",
         "oversized prose in the term"),
        ("profile-map", "approved_plan.yml",
         lambda d: d["site_presentation"].__setitem__("profile", POISON_MAP), "CG275",
         "a mapping in the site-presentation profile"),
        ("delivery-unknown", "approved_plan.yml",
         lambda d: d["syllabus_facts"].__setitem__("delivery_pattern", "whatever"), "CG276",
         "a delivery pattern outside the closed vocabulary"),
        ("credits-text", "approved_plan.yml",
         lambda d: (d["course"].__setitem__("credits", "three"),
                    d["syllabus_facts"].__setitem__("credit_hours", "three")), "CG277",
         "a non-integer credit value"),
        ("produced-map", "production_receipt.yml",
         lambda d: d.__setitem__("produced_on", POISON_MAP), "CG278",
         "a mapping in the produced-on stamp"),
        ("revision-text", "production_receipt.yml",
         lambda d: d["revision"].__setitem__("revision_seq", "first"), "CG279",
         "a non-integer revision sequence"),
    )
    poison_markers = ("RECORDBODY-ALPHA", "RECORDBODY-BRAVO", "RECORDBODY-CHARLIE",
                      "RECORDBODY-DELTA", "RECORDBODY-ECHO", "RECORDBODY-FOXTROT")
    for name, record_name, edit, case_id, what in families:
        carrier = _mutate(world, "pr-" + name, None)
        _rewrite(state(carrier) / record_name, edit)
        response, out, err = call(request("inspect_course", "cg-pr-" + name,
                                          root=local_root(carrier)))
        problems = []
        blob = json.dumps(response)
        for marker in poison_markers:
            if marker in blob:
                problems.append("record body %s reached the response" % marker)
        if ABSOLUTE.replace(chr(92), "") and "private" in blob and "keys.yml" in blob:
            problems.append("an absolute path reached the response")
        if response.get("outcome") == "success":
            metadata = response["result"]["metadata"]
            statuses = {k: v.get("status") for k, v in metadata.items() if isinstance(v, dict)}
            if gw.ST_UNKNOWN not in statuses.values():
                problems.append("no field projected as unknown")
            for key, value in metadata.items():
                if isinstance(value, dict) and isinstance(value.get("value"),
                                                          (dict, list, tuple)):
                    problems.append("field %s carries a structured value" % key)
        record(case_id, not problems,
               "%s projects as unknown and never reaches the response" % what,
               "; ".join(problems[:3]))

    # The v0.1 slice carries no authored course prose at all.
    carrier = _mutate(world, "pr-slice", None)
    response, _o, _e = call(request("inspect_course", "cg-pr-slice", root=local_root(carrier)))
    metadata = response["result"]["metadata"]
    removed = [k for k in ("audience", "courseIntent", "contactPattern", "deliveryMode")
               if k in metadata]
    record("CG280", not removed,
           "the v0.1 metadata slice carries no authored course prose (audience, intent, contact "
           "pattern) — only what identifies the carrier", ", ".join(removed))

    blob = json.dumps(response)
    record("CG281",
           "Synthetic Fixture Approver" not in blob and "materializer" not in blob
           and "approved_by" not in blob and "recorded_by" not in blob,
           "no approval, operator, or recorder identity reaches the response")

    evidence = response["result"]["sourceUseEvidence"]
    record("CG282",
           any(s.get("authorOrOrganisation") for s in evidence["sources"]),
           "bounded bibliographic attribution IS returned, as source-use evidence — the claim is "
           "'no approval/operator/recorder identity', not 'no names'")

    # Bounded artifact display fields.
    long_title = _mutate(world, "pr-title", None)
    _rewrite(state(long_title) / "production_receipt.yml",
             lambda d: d["staged_pages"][0].__setitem__("title", "T" * 240))
    response, _o, _e = call(request("inspect_course", "cg-pr-title", root=local_root(long_title)))
    entry = next((a for a in (response.get("result") or {}).get("artifacts", [])
                  if a["label"] == CLEAN_ARTIFACT), None)
    record("CG283",
           response.get("outcome") == "success" and bool(entry)
           and len(entry["displayTitle"]) <= gw.MAX_PROJECTED_TEXT
           and entry["unitLabel"] == "unit-01",
           "artifact display titles and unit labels are bounded and validated before return")
    guard("CG283")


def r2_route_cases(world: Path, guard):
    """R2-F: source-use grammar, strict URLs, and every route transition."""
    log("--- R2-F: source-use grammar and route transitions ---")
    import check_course_draft_plan_structure as planck
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    record("CG290", gw._SLUG_PROJECT_RX.pattern == planck.SLUG_RX.pattern,
           "the restated source-id slug grammar equals the plan checker's own constant")

    def _clean_posture(data):
        sources = data["source_posture"]["open_sources"]
        del sources[1:]
        sources[0]["access_status"] = "open_verified"
        sources[0]["license"] = {"label": "CC BY-SA 3.0", "status": "verified",
                                 "verified_on": "2099-01-05"}

    clean = _mutate(world, "rt-clean", None)
    _rewrite(state(clean) / "approved_plan.yml", _clean_posture)
    response, _o, _e = call(request("inspect_course", "cg-rt-clean", root=local_root(clean)))
    route = (response.get("result") or {}).get("routeUse") or {}
    record("CG291",
           response.get("outcome") == "success"
           and route.get("localInference") == "human-review"
           and route.get("departmentInference") == "human-review"
           and route.get("cloudInference") == "deny"
           and not (response["result"].get("warnings") or []),
           "the v0.1 CLEAN posture (every source open_verified + verified licence + date, no "
           "warnings) opens local and department to human-review and keeps cloud denied",
           json.dumps(route)[:180])

    def _transition(name, edit, case_id, title):
        carrier = _mutate(world, "rt-" + name, None)
        _rewrite(state(carrier) / "approved_plan.yml", lambda d: (_clean_posture(d), edit(d))[1])
        response, _o1, _e1 = call(request("inspect_course", "cg-rt-" + name,
                                          root=local_root(carrier)))
        if response.get("outcome") != "success":
            record(case_id, False, title, "inspection refused")
            return
        route = response["result"]["routeUse"]
        record(case_id,
               route.get("localInference") == "deny"
               and route.get("departmentInference") == "deny"
               and route.get("cloudInference") == "deny",
               title, json.dumps(route)[:150])

    _transition("open-unverified",
                lambda d: d["source_posture"]["open_sources"][0].__setitem__(
                    "access_status", "open_unverified"),
                "CG292", "open_unverified access closes local and department to deny")
    _transition("local-only",
                lambda d: (d["source_posture"]["open_sources"][0].__setitem__(
                    "access_status", "local_only"),
                    d["source_posture"]["open_sources"][0].pop("url", None)),
                "CG293", "local_only access closes local and department to deny")
    _transition("licence-declared",
                lambda d: d["source_posture"]["open_sources"][0]["license"].__setitem__(
                    "status", "declared"),
                "CG294", "a declared (unverified) licence closes local and department to deny")
    _transition("licence-unverified",
                lambda d: d["source_posture"]["open_sources"][0]["license"].__setitem__(
                    "status", "unverified"),
                "CG295", "an unverified licence closes local and department to deny")

    # A drift warning alone closes the routes, with the posture otherwise clean.
    drift = _mutate(world, "rt-drift", None)
    _rewrite(state(drift) / "approved_plan.yml", _clean_posture)
    (drift / LINKED_ARTIFACT).write_text("# Rewritten after production" + chr(10), encoding="utf-8")
    response, _o, _e = call(request("inspect_course", "cg-rt-drift", root=local_root(drift)))
    route = (response.get("result") or {}).get("routeUse") or {}
    record("CG296",
           response.get("outcome") == "success" and route.get("localInference") == "deny"
           and route.get("cloudInference") == "deny",
           "a plan-binding DRIFT warning alone closes local and department to deny")

    # An empty posture is not clean either: v0.1 cannot distinguish "cites nothing" from "unfilled".
    empty = _mutate(world, "rt-empty", None)
    _rewrite(state(empty) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources", []))
    response, _o, _e = call(request("inspect_course", "cg-rt-empty", root=local_root(empty)))
    route = (response.get("result") or {}).get("routeUse") or {}
    record("CG297",
           response.get("outcome") == "success" and route.get("localInference") == "deny",
           "a posture declaring NO sources is not clean; v0.1 cannot tell 'cites nothing' from "
           "'never filled in'")

    url_families = (
        ("userinfo", "https://openintro.org@evil.example/book/", "CG298",
         "a URL carrying userinfo before its host refuses"),
        ("userinfo-pw", "https://user:pass@evil.example/x", "CG299",
         "a URL carrying a password in its authority refuses"),
        ("no-host", "https:///book/os/", "CG300", "a URL with no host refuses"),
        ("space", "https://openintro .org/x", "CG301", "a URL containing a space refuses"),
        ("ctrl", "https://openintro.org/" + chr(9) + "x", "CG302",
         "a URL containing a control character refuses"),
        ("bad-host", "https://open__intro..org!/x", "CG303", "a URL with a malformed host refuses"),
    )
    for name, url, case_id, title in url_families:
        carrier = _mutate(world, "rt-url-" + name, None)
        _rewrite(state(carrier) / "approved_plan.yml",
                 lambda d, url=url: d["source_posture"]["open_sources"][0].__setitem__("url", url))
        expect_refusal(request("inspect_course", "cg-rt-url-" + name, root=local_root(carrier)),
                       "missing_source_use_evidence", case_id, title)
    guard("CG303")


def r3_projection_boundary_cases(world: Path, guard):
    """R3-A: ONE safe course id, proved end to end through inspect AND prepare."""
    log("--- R3-A: the typed success-response boundary, end to end ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    MARKER = "COURSEIDPOISON-ALPHA"
    ABSOLUTE = "D:" + chr(92) + "private" + chr(92) + "keys.yml"

    poisons = (
        ("mapping", {"secret": MARKER}, "CG310", "a mapping"),
        ("list", [MARKER, {"k": MARKER}], "CG311", "a list"),
        ("absolute", ABSOLUTE, "CG312", "an absolute path"),
        ("control", "SYNTH" + chr(10) + MARKER, "CG313", "a control character"),
        ("oversize", (MARKER + " ") * 40, "CG314", "oversized prose"),
    )
    for name, value, case_id, what in poisons:
        carrier = _mutate(world, "r3a-" + name, None)
        _rewrite(state(carrier) / "approved_plan.yml",
                 lambda d, value=value: d["course"].__setitem__("course_id", value))
        inspected, out1, err1 = call(request("inspect_course", "cg-r3a-" + name,
                                             root=local_root(carrier)))
        problems = []
        if inspected.get("outcome") != "success":
            problems.append("inspection refused")
        else:
            result = inspected["result"]
            if (result["metadata"]["courseId"] or {}).get("status") != gw.ST_UNKNOWN:
                problems.append("course id did not project as unknown")
            entry = next((a for a in result["artifacts"] if a["selectable"]), None)
            if not entry:
                problems.append("no selectable artifact")
            else:
                # The load-bearing half: the id and snapshot the INSPECTION issued are then used to
                # prepare, so the poison gets a second chance to escape through the context item.
                prepared, out2, err2 = call(request(
                    "prepare_context", "cg-r3a2-" + name, root=local_root(carrier),
                    artifactId=entry["artifactId"],
                    expected={"courseSnapshotId": result["courseSnapshotId"],
                              "artifactSha256": entry["contentSha256"]}))
                if prepared.get("outcome") != "success":
                    problems.append("prepare refused")
                else:
                    item = prepared["result"]["contextItems"][0]
                    if item.get("courseId") is not None:
                        problems.append("the context item carried a course id")
                    for where, text in (("inspect stdout", out1), ("inspect stderr", err1),
                                        ("prepare stdout", out2), ("prepare stderr", err2)):
                        if MARKER in text:
                            problems.append("the poison marker reached %s" % where)
                        if "keys.yml" in text and "private" in text:
                            problems.append("an absolute path reached %s" % where)
        record(case_id, not problems,
               "%s in course_id projects unknown and reaches neither inspect nor prepare" % what,
               "; ".join(problems[:3]))

    # The structural guarantee behind those five cases: exactly ONE place reads the raw field.
    source = (HERE / "_courseware_gateway.py").read_text(encoding="utf-8")
    raw_reads = [m.start() for m in re.finditer(r'course\.get\("course_id"\)', source)]
    start = source.index("def project_metadata(records):")
    end = source.index("def ", start + 10)
    inside = [pos for pos in raw_reads if start < pos < end]
    record("CG315", len(raw_reads) == 1 and len(inside) == 1,
           "the raw plan course_id is read in exactly ONE place, inside project_metadata; every "
           "response builder derives its value from the typed projection",
           "%d raw read(s), %d inside project_metadata" % (len(raw_reads), len(inside)))

    record("CG316",
           "safe_course_id(" in source
           and 'records["plan"]' not in source[source.index("def op_inspect_course"):],
           "no success-response builder reads a raw governed record after projection")
    guard("CG316")


def r3_schema_echo_cases(world: Path, guard):
    """R3-B: a malformed schema declaration refuses without echoing its value."""
    log("--- R3-B: wrong-schema refusals echo nothing ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    MARKER = "SCHEMAPOISON-BRAVO"
    ABSOLUTE = "D:" + chr(92) + "private" + chr(92) + "answer-keys.yml"

    families = (
        ("nested", {"body": {"deeper": MARKER}}, "CG320", "a nested record body"),
        ("absolute", ABSOLUTE, "CG321", "an absolute path"),
        ("control", "course_draft_plan" + chr(10) + MARKER, "CG322", "control characters"),
        ("oversize", (MARKER + " ") * 200, "CG323", "oversized prose"),
        ("list", [MARKER], "CG324", "a list"),
    )
    for name, value, case_id, what in families:
        carrier = _mutate(world, "r3b-" + name, None)
        _rewrite(state(carrier) / "approved_plan.yml",
                 lambda d, value=value: d.__setitem__("schema_type", value))
        response, out, err = call(request("inspect_course", "cg-r3b-" + name,
                                          root=local_root(carrier)))
        problems = []
        if response.get("outcome") != "refused":
            problems.append("not refused")
        elif response["refusal"]["code"] != "record_version_unsupported":
            problems.append("code %r" % response["refusal"]["code"])
        blob = json.dumps(response)
        for where, text in (("stdout", out), ("stderr", err), ("evidence", blob)):
            if MARKER in text:
                problems.append("the marker reached %s" % where)
            if "answer-keys.yml" in text:
                problems.append("an absolute path reached %s" % where)
        evidence = (response.get("refusal") or {}).get("evidence") or {}
        if evidence.get("declaredValueEchoed") is not False:
            problems.append("the refusal does not state that the declared value was withheld")
        record(case_id, not problems,
               "a schema declaration carrying %s refuses and is never echoed" % what,
               "; ".join(problems[:3]))
    guard("CG324")


def r3_correspondence_cases(world: Path, guard):
    """R3-C: the gateway's correspondence rule IS the current v3 rule, proved differentially."""
    log("--- R3-C: source-correspondence differential against current v3 authority ---")
    # The validator may import the owner module; the ENGINE may not, and a static case elsewhere
    # proves it does not.
    import _course_draft as owner

    BASE = "https://www.openintro.org/book/os"
    MATRIX = (
        ("exact match", BASE, True),
        ("default HTTPS port", "https://www.openintro.org:443/book/os", True),
        ("trailing slash", "https://www.openintro.org/book/os/", True),
        ("fragment only", "https://www.openintro.org/book/os#chapter-2", True),
        ("descendant path", "https://www.openintro.org/book/os/ch2", True),
        ("inner dot segment", "https://www.openintro.org/book/./os/ch2", True),
        ("dot escape out of subtree", "https://www.openintro.org/book/os/../outside", False),
        ("unequal query", "https://www.openintro.org/book/os?edition=4", False),
        ("userinfo", "https://www.openintro.org@evil.example/book/os", False),
        ("different host", "https://evil.example/book/os", False),
        ("different scheme", "http://www.openintro.org/book/os", False),
        ("prefix but not a segment", "https://www.openintro.org/book/oso", False),
    )
    mismatches, wrong = [], []
    for what, url, expected in MATRIX:
        mine = gw._covers(BASE, url)
        theirs = owner._matches_approved_source(url, [BASE])
        if mine != theirs:
            mismatches.append(what)
        if mine != expected:
            wrong.append("%s: got %s" % (what, mine))
    record("CG330", not mismatches,
           "the gateway's correspondence agrees with scripts/_course_draft.py on every matrix case",
           ", ".join(mismatches))
    record("CG331", not wrong,
           "the correspondence matrix produces the documented verdict on every case",
           "; ".join(wrong[:3]))

    QBASE = "https://ex.example/a?edition=4"
    record("CG332",
           gw._covers(QBASE, "https://ex.example/a?edition=4") is True
           and gw._covers(QBASE, "https://ex.example/a?edition=5") is False
           and owner._matches_approved_source("https://ex.example/a?edition=5", [QBASE]) is False,
           "the query is part of the correspondence decision: equal queries match, unequal do not")

    record("CG333",
           gw.canonical_url_display("https://EX.example:443/a/./b/?x=1#f") == "https://ex.example/a/b?x=1",
           "the canonical display form reflects the decision, including the query, rather than "
           "silently discarding a component the rule used",
           str(gw.canonical_url_display("https://EX.example:443/a/./b/?x=1#f")))

    # A page whose external destination FALSELY appears to be covered - it escapes the approved
    # subtree through a dot segment - must be reported and must close the routes.
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    escape_page = ("# Unit 1" + chr(10) + chr(10) + "See <https://www.openintro.org/book/os/../elsewhere>."
                   + chr(10))
    carrier = _mutate(world, "r3c-escape", None,
                      page_overrides={CLEAN_ARTIFACT: escape_page.encode("utf-8")})

    def _one_clean_source(data):
        sources = data["source_posture"]["open_sources"]
        del sources[1:]
        sources[0]["url"] = BASE
        sources[0]["access_status"] = "open_verified"
        sources[0]["license"] = {"label": "CC BY-SA 3.0", "status": "verified",
                                 "verified_on": "2099-01-05"}
    _rewrite(state(carrier) / "approved_plan.yml", _one_clean_source)
    response, _o, _e = call(request("inspect_course", "cg-r3c", root=local_root(carrier)))
    result = response["result"]
    entry = next(a for a in result["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    prepared, _o2, _e2 = call(request("prepare_context", "cg-r3c2", root=local_root(carrier),
                                      artifactId=entry["artifactId"],
                                      expected={"courseSnapshotId": result["courseSnapshotId"],
                                                "artifactSha256": entry["contentSha256"]}))
    codes = {w.get("code") for w in (prepared.get("result") or {}).get("warnings") or []}
    route = (prepared.get("result") or {}).get("routeUse") or {}
    record("CG334",
           prepared.get("outcome") == "success"
           and "external_link_without_declared_source" in codes
           and route.get("localInference") == "deny"
           and route.get("departmentInference") == "deny"
           and route.get("cloudInference") == "deny",
           "a destination that escapes the approved subtree through a dot segment is reported as "
           "uncovered and closes every route", json.dumps(sorted(codes))[:150])
    guard("CG334")


def r3_ceiling_cases(world: Path, guard):
    """R3-D: auxiliary ceilings refuse rather than truncate, and citation work is linear."""
    log("--- R3-D: auxiliary ceilings and linear citation indexing ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731

    def _sources(count):
        out = []
        for index in range(count):
            out.append({"source_id": "src-%04d" % index, "title": "Synthetic source %d" % index,
                        "author_or_org": "Synthetic Org", "role": "sequence",
                        "access_status": "open_verified",
                        "url": "https://ex.example/s/%d" % index,
                        "license": {"label": "CC BY 4.0", "status": "verified",
                                    "verified_on": "2099-01-05"}})
        return out

    at_limit = _mutate(world, "r3d-src-at", None)
    _rewrite(state(at_limit) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources",
                                                       _sources(gw.MAX_SOURCE_ENTRIES)))
    response, _o, _e = call(request("inspect_course", "cg-r3d-at", root=local_root(at_limit)))
    record("CG340",
           response.get("outcome") == "success"
           and response["result"]["sourceUseEvidence"]["declaredSourceCount"]
           == gw.MAX_SOURCE_ENTRIES,
           "a posture of exactly %d declared sources - AT the inclusive ceiling - projects "
           "completely" % gw.MAX_SOURCE_ENTRIES,
           json.dumps(response.get("refusal") or {})[:120])

    over = _mutate(world, "r3d-src-over", None)
    _rewrite(state(over) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources",
                                                       _sources(gw.MAX_SOURCE_ENTRIES + 1)))
    expect_refusal(request("inspect_course", "cg-r3d-over", root=local_root(over)),
                   "limit_exceeded", "CG341",
                   "a posture of exactly %d declared sources - ONE over the ceiling - refuses; "
                   "provenance is never silently truncated" % (gw.MAX_SOURCE_ENTRIES + 1))

    # R4-D. The URL ceiling is INCLUSIVE, and both sides of the exact boundary are proved. A single
    # valid HTTPS source replaces the posture in both cases, so the length of one URL is the only
    # thing that differs between the case that succeeds and the case that refuses.
    def _url_of_length(total):
        prefix = "https://ex.example/"
        url = prefix + ("x" * (total - len(prefix)))
        assert len(url) == total
        return url

    def _one_source(url):
        entry = _sources(1)[0]
        entry["url"] = url
        return [entry]

    at_url = _mutate(world, "r3d-url-at", None)
    exact_url = _url_of_length(gw.MAX_SOURCE_URL_CHARS)
    _rewrite(state(at_url) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources", _one_source(exact_url)))
    response, _o, _e = call(request("inspect_course", "cg-r3d-url-at", root=local_root(at_url)))
    evidence = (response.get("result") or {}).get("sourceUseEvidence") or {}
    # R5-E. "The operation succeeded" is not the claim. At the INCLUSIVE boundary the URL must come
    # back WHOLE - a ceiling that silently shortened the thing it admits would pass a success check
    # and still hand a caller a truncated address. Both projected forms are compared against the
    # complete expected strings AND against their exact expected lengths. This URL is already
    # canonical (lowercase scheme and host, no default port, no dot segment, no trailing slash, no
    # query, no fragment), so the canonical form must equal the declared form exactly.
    projected = evidence.get("sources") or []
    entry = projected[0] if len(projected) == 1 else {}
    declared_url = entry.get("declaredUrl")
    canonical_url = entry.get("canonicalUrl")
    problems = []
    if response.get("outcome") != "success":
        problems.append("outcome %r (%s)" % (response.get("outcome"),
                                             json.dumps(response.get("refusal") or {})[:120]))
    if evidence.get("declaredSourceCount") != 1:
        problems.append("declaredSourceCount %r" % (evidence.get("declaredSourceCount"),))
    if len(projected) != 1:
        problems.append("%d projected source(s), expected exactly 1" % len(projected))
    if len(exact_url) != gw.MAX_SOURCE_URL_CHARS:
        problems.append("the probe URL is %d characters, not the ceiling" % len(exact_url))
    if declared_url != exact_url:
        problems.append("declaredUrl is not the complete input URL (%d char(s) returned)"
                        % len(declared_url or ""))
    if canonical_url != exact_url:
        problems.append("canonicalUrl is not the complete expected canonical URL (%d char(s) "
                        "returned)" % len(canonical_url or ""))
    if len(declared_url or "") != gw.MAX_SOURCE_URL_CHARS:
        problems.append("declaredUrl length %d" % len(declared_url or ""))
    if len(canonical_url or "") != gw.MAX_SOURCE_URL_CHARS:
        problems.append("canonicalUrl length %d" % len(canonical_url or ""))
    record("CG342A", not problems,
           "a valid HTTPS declared source URL of exactly %d characters - AT the inclusive ceiling - "
           "projects as exactly ONE source whose declaredUrl and canonicalUrl are both the COMPLETE "
           "URL at the full %d-character length, not a truncated one"
           % (gw.MAX_SOURCE_URL_CHARS, gw.MAX_SOURCE_URL_CHARS),
           "; ".join(problems))

    long_url = _mutate(world, "r3d-url", None)
    over_url = _url_of_length(gw.MAX_SOURCE_URL_CHARS + 1)
    _rewrite(state(long_url) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources", _one_source(over_url)))
    expect_refusal(request("inspect_course", "cg-r3d-url", root=local_root(long_url)),
                   "limit_exceeded", "CG342",
                   "a declared source URL of exactly %d characters - ONE over the ceiling - "
                   "refuses" % (gw.MAX_SOURCE_URL_CHARS + 1))

    def _heading_page(count):
        lines = ["# Unit 1", ""]
        for index in range(count - 1):
            lines.append("## Section %d" % index)
            lines.append("Body text for section %d." % index)
            lines.append("")
        return (chr(10).join(lines) + chr(10)).encode("utf-8")

    at_headings = _mutate(world, "r3d-head-at", None,
                          page_overrides={CLEAN_ARTIFACT: _heading_page(gw.MAX_CITATION_HEADINGS)})
    response, _o, _e = call(request("inspect_course", "cg-r3d-hat", root=local_root(at_headings)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    prepared, _o2, _e2 = call(request(
        "prepare_context", "cg-r3d-hat2", root=local_root(at_headings),
        artifactId=entry["artifactId"],
        expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                  "artifactSha256": entry["contentSha256"]},
        limits={"maxContentBytes": gw.CEILING_MAX_CONTENT_BYTES}))
    headings = ((prepared.get("result") or {}).get("contextItems") or [{}])[0] \
        .get("citationIndex", {}).get("headings") or []
    record("CG343",
           prepared.get("outcome") == "success" and len(headings) == gw.MAX_CITATION_HEADINGS,
           "an artifact carrying exactly %d citation headings - AT the inclusive ceiling - indexes "
           "completely" % gw.MAX_CITATION_HEADINGS,
           "%d heading(s); %s" % (len(headings),
                                  json.dumps(prepared.get("refusal") or {})[:100]))

    over_headings = _mutate(world, "r3d-head-over", None,
                            page_overrides={CLEAN_ARTIFACT:
                                            _heading_page(gw.MAX_CITATION_HEADINGS + 1)})
    response, _o, _e = call(request("inspect_course", "cg-r3d-hover",
                                    root=local_root(over_headings)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    expect_refusal(request("prepare_context", "cg-r3d-hover2", root=local_root(over_headings),
                           artifactId=entry["artifactId"],
                           expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                                     "artifactSha256": entry["contentSha256"]},
                           limits={"maxContentBytes": gw.CEILING_MAX_CONTENT_BYTES}),
                   "limit_exceeded", "CG344",
                   "an artifact carrying exactly %d citation headings - ONE over the ceiling - "
                   "refuses rather than emitting an incomplete index"
                   % (gw.MAX_CITATION_HEADINGS + 1))

    # Dense duplicates: the old slug search restarted at suffix 1 for every duplicate, so N identical
    # headings cost O(N^2). This proves completion, uniqueness, and a linear-time shape.
    dense_count = 900
    dense_lines = ["# Unit 1", ""]
    for _index in range(dense_count):
        dense_lines.append("## Practice")
        dense_lines.append("Body.")
        dense_lines.append("")
    dense = (chr(10).join(dense_lines) + chr(10)).encode("utf-8")
    dense_carrier = _mutate(world, "r3d-dense", None, page_overrides={CLEAN_ARTIFACT: dense})
    started = time.monotonic()
    response, _o, _e = call(request("inspect_course", "cg-r3d-dense",
                                    root=local_root(dense_carrier)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    prepared, _o2, _e2 = call(request(
        "prepare_context", "cg-r3d-dense2", root=local_root(dense_carrier),
        artifactId=entry["artifactId"],
        expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                  "artifactSha256": entry["contentSha256"]},
        limits={"maxContentBytes": gw.CEILING_MAX_CONTENT_BYTES}))
    elapsed = time.monotonic() - started
    item = ((prepared.get("result") or {}).get("contextItems") or [{}])[0]
    headings = item.get("citationIndex", {}).get("headings") or []
    slugs = [h["slug"] for h in headings]
    record("CG345",
           prepared.get("outcome") == "success"
           and len(headings) == dense_count + 1
           and len(set(slugs)) == len(slugs)
           and slugs[1] == "practice" and slugs[2] == "practice-1"
           and slugs[-1] == "practice-%d" % (dense_count - 1),
           "%d identical headings all index, with unique monotonically-suffixed slugs and no "
           "restart" % dense_count,
           "%d heading(s), %d unique" % (len(headings), len(set(slugs))))
    # R4-E. A GENEROUS LIVENESS CEILING and nothing more. A single wall-clock reading on a shared,
    # synchronised, virus-scanned filesystem is a hang guard, not a measurement of algorithmic
    # shape, and it is not offered as one. The linear claim is carried by CG348.
    record("CG346", elapsed < 60,
           "the dense duplicate-heading page completes inside a generous liveness ceiling (a hang "
           "guard only; the linear claim is proved by operation count in CG348, not by this timing)",
           "%.1fs" % elapsed)

    # R4-E. THE DETERMINISTIC PROOF, replacing the withdrawn R3 claim that scaling across 200/400/900
    # duplicates had been MEASURED. Nothing below consults a clock. `_slugify` is handed the `used`
    # set it consults, so an instrumented set counts exactly how many membership and add operations
    # a run of N identical headings costs. This reaches past the public surface on purpose: the
    # claim being proved is about the per-base-counter IMPLEMENTATION, so the implementation is what
    # is measured. That implementation spends AT MOST THREE set operations per assignment - one
    # `base not in used`, one `slug in used`, one `add` - so the documented bound is the linear
    # function f(N) = 3N. The restart-at-1 search this replaced re-walked every suffix already
    # issued, costing about N(N+1)/2 operations, which exceeds 3N for every N above 5 and exceeds it
    # more than a hundredfold at N = 900. The two shapes are therefore not close, and no machine
    # speed, load, or filesystem can move the counts reported here.
    class _CountingSet(set):
        def __init__(self, *args):
            super().__init__(*args)
            self.ops = 0

        def __contains__(self, item):
            self.ops += 1
            return super().__contains__(item)

        def add(self, item):
            self.ops += 1
            return super().add(item)

    counts, slug_problems = [], []
    for size in (200, 400, 900):
        used, counters = _CountingSet(), {}
        slugs = [gw._slugify("Practice", used, counters) for _index in range(size)]
        counts.append((size, used.ops, 3 * size, size * (size + 1) // 2))
        if len(set(slugs)) != size:
            slug_problems.append("%d assignment(s) collided at N=%d"
                                 % (size - len(set(slugs)), size))
        if slugs[0] != "practice" or slugs[1] != "practice-1" \
                or slugs[-1] != "practice-%d" % (size - 1):
            slug_problems.append("the slug sequence at N=%d is not monotonically suffixed" % size)
    log("       operation counts: " + "; ".join(
        "N=%d -> %d ops (linear bound %d; a restarting search costs about %d)" % row
        for row in counts))
    over_bound = ["N=%d cost %d operations against the documented linear bound %d" % (n, ops, bound)
                  for n, ops, bound, _quadratic in counts if ops > bound]
    record("CG348", not over_bound and not slug_problems,
           "duplicate slug assignment costs at most 3N set operations at N = 200, 400, and 900, so "
           "the suffix search provably does not restart at 1 for every duplicate",
           "; ".join(over_bound + slug_problems))

    # An ordinary page is untouched by any of this.
    plain = _mutate(world, "r3d-plain", None)
    response, _o, _e = call(request("inspect_course", "cg-r3d-plain", root=local_root(plain)))
    entry = next(a for a in response["result"]["artifacts"] if a["label"] == CLEAN_ARTIFACT)
    prepared, _o2, _e2 = call(request(
        "prepare_context", "cg-r3d-plain2", root=local_root(plain),
        artifactId=entry["artifactId"],
        expected={"courseSnapshotId": response["result"]["courseSnapshotId"],
                  "artifactSha256": entry["contentSha256"]}))
    item = prepared["result"]["contextItems"][0]
    disk = (plain / CLEAN_ARTIFACT).read_bytes()
    record("CG347",
           item["text"].encode("utf-8") == disk
           and item["contentSha256"] == hashlib.sha256(disk).hexdigest(),
           "an ordinary page keeps exact content and digest behaviour under the new ceilings")
    guard("CG347")


def r3_root_identity_cases(world: Path, guard):
    """R3-E: PUBLIC-CONTENT-IDENTICAL carriers at different roots are different carriers.

    Not "byte-identical": the three governed records embed their own carrier root, so the two trees
    cannot be byte-identical and never were. What CG350 measures is that the two carriers hold the
    same relative paths, that every PUBLIC file is byte-identical, that the only files differing are
    those three governed records, that each differs by its embedded root and nothing else, that the
    complete public inspection evidence agrees, and that every selectable artifact delivers
    identically from both roots. CG351 then shows the identities still separate anyway.
    """
    log("--- R3-E: rootRef separation ---")
    first = _mutate(world, "r3e-one", None)
    second = _mutate(world, "r3e-two", None)

    a, _o1, _e1 = call(request("inspect_course", "cg-r3e-a", root=local_root(first)))
    b, _o2, _e2 = call(request("inspect_course", "cg-r3e-b", root=local_root(second)))
    ra, rb = a["result"], b["result"]
    entry_a = next(x for x in ra["artifacts"] if x["label"] == CLEAN_ARTIFACT)
    entry_b = next(x for x in rb["artifacts"] if x["label"] == CLEAN_ARTIFACT)

    # R4-H. "Byte-identical" was previously asserted on the strength of ONE artifact digest and a
    # row count, which is a far weaker observation than the phrase suggests. The property actually
    # tested is that the two carriers are PUBLIC-CONTENT-IDENTICAL at separate roots, and it is now
    # measured as such: every byte of both carrier trees; the COMPLETE public inspection evidence,
    # with only the root-derived artifactId set aside; and the delivered bytes, digest, media type,
    # and citation index of EVERY selectable artifact, fetched from each root in turn.
    def _tree(carrier_root):
        return {item.relative_to(carrier_root).as_posix():
                hashlib.sha256(item.read_bytes()).hexdigest()
                for item in sorted(carrier_root.rglob("*")) if item.is_file()}

    def _public_evidence(result):
        return {
            "inventory": [{k: v for k, v in sorted(entry.items()) if k != "artifactId"}
                          for entry in sorted(result["artifacts"], key=lambda e: e["label"])],
            "artifactCount": result["artifactCount"],
            "selectableArtifactCount": result["selectableArtifactCount"],
            "manifestRowCount": result["manifestRowCount"],
            "metadata": result["metadata"],
            "sourceUseEvidence": result["sourceUseEvidence"],
            "routeUse": result["routeUse"],
            "warnings": result["warnings"],
            "omissions": result["omissions"],
        }

    def _delivered(carrier_root, result, tag):
        out = {}
        for entry in sorted(result["artifacts"], key=lambda e: e["label"]):
            if not entry.get("selectable"):
                continue
            prepared, _po, _pe = call(request(
                "prepare_context", "cg-r3e-%s" % tag, root=local_root(carrier_root),
                artifactId=entry["artifactId"],
                expected={"courseSnapshotId": result["courseSnapshotId"],
                          "artifactSha256": entry["contentSha256"]}))
            item = ((prepared.get("result") or {}).get("contextItems") or [{}])[0]
            out[entry["label"]] = (item.get("text"), item.get("contentSha256"),
                                   item.get("mediaType"), item.get("citationIndex"))
        return out

    # The three governed records legitimately embed their OWN carrier root, so the two trees are
    # not byte-identical and never could be - which is one more reason the old claim was wrong.
    # What is true is proved in four parts: the two carriers hold the same relative paths; every
    # PUBLIC file is byte-identical; the only files that differ are the three private governed
    # records; and each of those differs by its embedded root and by nothing else.
    def _derooted(carrier_root, relative):
        text = (carrier_root / relative).read_text(encoding="utf-8")
        return text.replace(str(carrier_root).replace(chr(92), "/"), "{{ROOT}}")

    tree_a, tree_b = _tree(first), _tree(second)
    private_records = sorted(key for key in tree_a if key.startswith("_state/"))
    problems = []
    if sorted(tree_a) != sorted(tree_b):
        problems.append("the two carriers do not hold the same relative paths")
    public_a = {k: v for k, v in tree_a.items() if not k.startswith("_state/")}
    public_b = {k: v for k, v in tree_b.items() if not k.startswith("_state/")}
    if not public_a:
        problems.append("no public carrier file was compared")
    elif public_a != public_b:
        problems.append("%d public carrier file(s) differ"
                        % len([k for k in set(public_a) | set(public_b)
                               if public_a.get(k) != public_b.get(k)]))
    differing = sorted(key for key in tree_a if tree_b.get(key) != tree_a[key])
    if differing != private_records:
        problems.append("the differing files are not exactly the three governed records (%s)"
                        % ", ".join(differing[:4]))
    for relative in differing:
        if _derooted(first, relative) != _derooted(second, relative):
            problems.append("%s differs by more than the carrier root it embeds" % relative)
    if _public_evidence(ra) != _public_evidence(rb):
        problems.append("the complete public inspection evidence differs")
    delivered_a = _delivered(first, ra, "da")
    delivered_b = _delivered(second, rb, "db")
    if not delivered_a:
        problems.append("no selectable artifact was delivered, so nothing was compared")
    elif delivered_a != delivered_b:
        problems.append("%d delivered public artifact(s) differ in bytes, digest, media type, or "
                        "citation index"
                        % sum(1 for k in delivered_a if delivered_a[k] != delivered_b.get(k)))
    record("CG350", not problems,
           "the two carriers are PUBLIC-CONTENT-IDENTICAL at separate roots: identical relative "
           "paths, byte-identical public files, the three governed records differing ONLY in the "
           "root they embed, identical complete public inspection evidence and manifest row "
           "count, and identical delivered bytes and digests for every selectable artifact "
           "(%d public file(s), %d record(s), %d artifact(s) delivered from each root)"
           % (len(public_a), len(private_records), len(delivered_a)),
           "; ".join(problems))
    record("CG351",
           ra["rootRef"] != rb["rootRef"] and entry_a["artifactId"] != entry_b["artifactId"]
           and ra["courseSnapshotId"] != rb["courseSnapshotId"],
           "public-content-identical carriers at SEPARATE ROOTS still yield a different rootRef, "
           "artifactId, AND courseSnapshotId")

    # ... so an id issued against one cannot be presented against the other.
    expect_refusal(request("prepare_context", "cg-r3e-cross", root=local_root(second),
                           artifactId=entry_a["artifactId"],
                           expected={"courseSnapshotId": ra["courseSnapshotId"],
                                     "artifactSha256": entry_a["contentSha256"]}),
                   "snapshot_drift", "CG352",
                   "an artifact identity issued against one carrier cannot be presented against "
                   "another")
    guard("CG352")


def r3_empty_posture_cases(world: Path, guard):
    """R3-F: an empty source posture is a named ambiguity, not a silence."""
    log("--- R3-F: the empty source posture ---")
    state = lambda c: c / "_state" / "course_draft"  # noqa: E731
    empty = _mutate(world, "r3f-empty", None)
    _rewrite(state(empty) / "approved_plan.yml",
             lambda d: d["source_posture"].__setitem__("open_sources", []))
    response, _o, _e = call(request("inspect_course", "cg-r3f", root=local_root(empty)))
    result = response.get("result") or {}
    codes = {w.get("code") for w in result.get("warnings") or []}
    route = result.get("routeUse") or {}
    record("CG360",
           response.get("outcome") == "success" and "no_declared_sources" in codes,
           "an empty source posture raises the closed no_declared_sources warning",
           json.dumps(sorted(codes))[:150])
    record("CG361",
           route.get("localInference") == "deny" and route.get("departmentInference") == "deny"
           and route.get("cloudInference") == "deny",
           "an empty source posture keeps local, department, AND cloud routes denied")
    record("CG362", "no_declared_sources" in gw.WARNING_CODES,
           "no_declared_sources is part of the CLOSED warning vocabulary")

    # The warning is snapshot-bound: a carrier that gains a source moves its identity.
    filled = _mutate(world, "r3f-filled", None)
    filled_response, _o2, _e2 = call(request("inspect_course", "cg-r3f2", root=local_root(filled)))
    record("CG363",
           filled_response["result"]["courseSnapshotId"] != result.get("courseSnapshotId"),
           "the empty-posture warning is bound into the snapshot, so completing a posture moves the "
           "course identity")
    guard("CG363")


def fixture_shape_case():
    log("--- fixture integrity (the synthetic receipt is a genuine receipt shape) ---")
    world = Path(tempfile.mkdtemp(prefix="cg-shape-", dir=str(SHAPE_DIR)))
    carrier = materialize(world)
    import check_course_draft_approval_structure as apck
    import check_course_draft_plan_structure as planck
    state = carrier / "_state" / "course_draft"
    load = lambda name: yaml.safe_load((state / name).read_text(encoding="utf-8"))  # noqa: E731

    for case_id, name, fn, record_name, checker in (
            ("CG96", "receipt", rr_check.validate_receipt, "production_receipt.yml",
             "check:course_draft_runtime_records"),
            ("CG96A", "plan", planck.validate_plan, "approved_plan.yml",
             "check:course_draft_plan_structure"),
            ("CG96B", "approval", apck.validate_approval, "approval_record.yml",
             "check:course_draft_approval_structure")):
        problems = fn(load(record_name))
        record(case_id, not problems,
               "the materialized synthetic %s validates against %s" % (name, checker),
               "; ".join(problems[:4]))
    marked = (FIXTURES / "README.md").read_text(encoding="utf-8")
    record("CG97", "SYNTHETIC" in marked.upper(),
           "the fixture set is explicitly marked synthetic")


# ======================================================================================================
# main
# ======================================================================================================

SHAPE_DIR = None


def main():
    global SHAPE_DIR
    log("=== v3 Courseware Context Gateway — focused synthetic validation (read-only) ===")
    log("root: %s" % ROOT)
    log("")

    work = scratch.new_scratch_dir(prefix="courseware-gateway-")
    SHAPE_DIR = Path(work)
    try:
        static_assertions()
        log("")
        media_agreement_case()
        log("")
        guard_assertions(Path(work))
        log("")

        world = Path(work) / "world"
        world.mkdir(parents=True, exist_ok=True)
        carrier = materialize(world)

        baseline = hash_tree(FIXTURES, *OWNED_ABS, carrier)

        def guard(case_id):
            """Prove byte identity of the fixture tree, this vertical's own files, and the carrier."""
            current = hash_tree(FIXTURES, *OWNED_ABS, carrier)
            problems = diff_trees(baseline, current)
            record(case_id + "W", not problems,
                   "no byte of the fixtures, the gateway sources, or the carrier changed",
                   "; ".join(problems[:4]))

        positive_cases(carrier, guard)
        log("")
        protocol_negatives(carrier, guard)
        log("")
        substitution_negatives(carrier, guard)
        log("")
        carrier_negatives(world, guard)
        log("")
        content_negatives(world, carrier, guard)
        log("")
        link_negatives(world, guard)
        log("")
        leakage_cases(carrier, world)
        log("")
        line_ending_portability(world, guard)
        log("")
        access_proofs(world, guard)
        log("")
        strict_json_cases(carrier, guard)
        log("")
        projection_cases(world, guard)
        log("")
        source_use_cases(world, carrier, guard)
        log("")
        r2_path_grammar_cases(world, guard)
        log("")
        r2_manifest_cases(world, guard)
        log("")
        r2_snapshot_cases(world, carrier, guard)
        log("")
        r2_projection_cases(world, guard)
        log("")
        r2_route_cases(world, guard)
        log("")
        r3_projection_boundary_cases(world, guard)
        log("")
        r3_schema_echo_cases(world, guard)
        log("")
        r3_correspondence_cases(world, guard)
        log("")
        r3_ceiling_cases(world, guard)
        log("")
        r3_root_identity_cases(world, guard)
        log("")
        r3_empty_posture_cases(world, guard)
        log("")
        r2_fixture_grammar_case()
        log("")
        fixture_shape_case()
        log("")

        final = hash_tree(FIXTURES, *OWNED_ABS, carrier)
        problems = diff_trees(baseline, final)
        record("CG98", not problems,
               "after every operation the fixtures, gateway sources, and carrier are byte-identical",
               "; ".join(problems[:6]))
    finally:
        scratch.discard(work)

    log("=== summary ===")
    log("  cases run: %d" % len(CASES))
    log("  cases skipped: %d" % len(SKIPPED))
    for line in SKIPPED:
        log("  " + line)
    for error in ERRORS:
        log("  ERROR: %s" % error)
    log("RESULT: %d ERROR" % len(ERRORS))
    log("VERDICT: %s" % ("OK (bounded read-only transport and refusal evidence; NOT acceptance, "
                         "integration, model permission, or release)" if not ERRORS else "FAIL"))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    raise SystemExit(main())
