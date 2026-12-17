#!/usr/bin/env python3
"""_validator_runtime — the SHARED scaffolding of the canonical v3 validators.

WHY THIS EXISTS. Every validator under `scripts/validate_*.py` grew its own copy of the same few
mechanisms: a digest of a tree taken before and after a run, a temporary synthetic world allocated and
removed per case, a positive/negative case recorder, a whole-file sha256, a UTF-8/LF text or YAML writer,
and a guarded remover for `_state/polish/` run directories. Measured on 2026-09-15: `_tree_digest` was
defined in 10 validators, `positive`/`negative` in 11, `_record` in 8, `_write` and `_sha` in 7, `rmrun`
in 6, `with_world` in 5. The copies had drifted in small, unrecorded ways (which directories a tree
digest skips, whether an unreadable file is dropped or marked, how many characters of a refusal are
shown), so a reader could no longer tell an intentional difference from an accident of copying. This
module holds each mechanism ONCE, and every difference between the copies it replaces is a NAMED
PARAMETER whose value the calling validator states at its binding line — never a silent merge.

WHAT THIS MODULE IS NOT. It is not a kernel and not a check: it reads no governance record, resolves
nothing, decides nothing, and certifies nothing (OPERATING_RULES.md §9). It is plumbing for validators,
and a validator's verdict is a function of its own cases, not of anything here. Ephemeral directories are
allocated through `scripts/_scratch.py`, the one allocator that keeps scratch off a synchronising mirror
and clears the read-only attribute a Drive-transited file carries before removal.

WHICH ORIGINAL EACH ENTRY REPRODUCES (the first-tranche fold, CURR-VALIDATOR-RUNTIME-V01-001):

  hashing    sha256_file          `_sha` — one whole-file read, hex digest (three textual variants,
                                  one behaviour)
             tree_digest          `_tree_digest` in its MAP form, {relative path -> sha256}. Two lineages:
                                  the Authoring one (authoring_preview, course_production, run_plan) skips
                                  `.git/_state/__pycache__/_site`, keys by native relative path, and DROPS
                                  an unreadable file; the Polish one (closure, curriculum_sweep,
                                  reinspection) skips `.git/_state/__pycache__/system-map` (and, since
                                  2026-12-12, a local virtual environment `.venv`/`venv`), keys by
                                  forward-slash path, and records "UNREADABLE". `skip_dirs`, `posix_keys`,
                                  and `unreadable` carry the difference; the defaults are the Authoring
                                  lineage's.
             tree_hexdigest       assessment_program's single hex digest: every file under the root in
                                  `Path.rglob` order, no directory skipped, path bytes then file bytes.
             qmd_tree_hexdigest   profile_calibration's single hex digest over the `.qmd` files of a
                                  course root, skipping any directory whose path CONTAINS `_site` or
                                  `.git` (a substring test, kept as it was).
  small IO   read_text            `_read` — UTF-8 text.
             write_text           `_write(path, text)` — parent created, UTF-8, LF line endings.
                                  Flush timing (review item F3, settled in CURR-VALIDATOR-RUNTIME-V02-002):
                                  the handle is closed, so flushed, when the `with` block ends, before
                                  this returns; the copies it replaced never closed explicitly, and
                                  CPython's reference counting closed their anonymous handle when the
                                  statement ended, also before the next statement ran. No validator in
                                  either tranche reads a file it has just written from another thread
                                  or process before `_write` returns (the weekly validator's readers —
                                  the kernel, the print engine, pdftotext — all run afterwards), so no
                                  verdict depends on flush timing; the one difference is that an error
                                  at close (disk full) now propagates into the case instead of being
                                  swallowed by `__del__`. Nothing was changed.
             write_yaml           `_write(data, path)` — `yaml.safe_dump(sort_keys=False)`, UTF-8, LF.
                                  `mkdir` (assessment_runtime's copy never created the parent) and
                                  `allow_unicode` (two copies passed it) carry the difference.
  recording  CaseRecorder         the decorator-run recorders: `positive(name)`/`negative(name)` wrap a
                                  case body into a runner that records {kind, name, problems} (a body's
                                  returned list of problems, or the exception it raised). course_production
                                  records the same row under the key "id" with `case(cid, name)`, and
                                  names the wrapper after the id; `key` and `wrapper_name` carry that.
             immediate_case_recorders  accessibility_readiness / instructor_guide: the decorator RUNS the
                                  body at definition time and appends (name, ok, detail) tuples.
             PrintingCases        assessment_guide_metadata / instructor_guide_program: `ok`/`fail` print
                                  the `ok <id> <name>` / `FAIL <id> <name>: <detail>` result lines the suite
                                  reads and count into CASES/ERRORS; `positive(case_id, name, fn)` and
                                  `negative(case_id, name, needle, fn)` test a refusal's message for a
                                  needle. `detail_excerpt` (one copy truncated the printed detail to 400
                                  characters) and `needle_excerpt` (400 vs 300 characters of the wrong
                                  refusal shown) carry the difference.
  worlds     new_world_dir        a synthetic world's directory, allocated through `_scratch` (the copies
                                  used `tempfile.mkdtemp` under the process temp directory). The world is
                                  the `world` subdirectory of the allocation, so `_scratch`'s ownership
                                  marker sits one level ABOVE it: a case that lists its own world directory
                                  sees exactly what it created (authoring_preview's AW14 does).
             remove_world_dir     its removal: the allocation holding the world, read-only attribute
                                  cleared, then `_scratch.discard` (the copies used
                                  `shutil.rmtree(..., ignore_errors=True)`, which leaves a read-only tree
                                  in place without saying so).
             with_world           `with_world(fn, **kw)` — build the validator's own World, run the body,
                                  always clean up. The World class stays in the validator; only the
                                  build-run-cleanup shape is here.
             run_in_scratch       course_production's `with_world`: a bare scratch directory handed to the
                                  body as a string, force-writable before discard.
  cleanup    force_writable       course_production's read-only clearing walk.
             rmtree_hard          closure's remover: read-only bits defeated, three attempts, never raises,
                                  returns whether the tree is gone.
             remove_polish_run    `rmrun` — the guarded remover for a run directory under `_state/polish/`:
                                  refuses any path outside it, then `rmtree_hard`. `root` joins a relative
                                  run path the way three copies did.

Each validator binds what it uses at module level (for example `_tree_digest = functools.partial(
tree_digest, skip_dirs=SKIP_DIRS, posix_keys=True, unreadable="UNREADABLE")`), so its case bodies read as
they did before the fold and the lineage it belongs to is stated in one line.

SECOND TRANCHE, PART A (CURR-VALIDATOR-RUNTIME-V02-001) adds one entry, under its own heading at the end of
the hashing section:

  hashing    tree_lines_hexdigest  the two single-digest-over-lines copies: assessment_draft's
                                  `_tree_digest` (native relative path, `:`, the lines sorted) and
                                  courseware_product_view's `tree_digest` (forward-slash path, a space,
                                  the lines in walk order). `sep`, `posix_keys`, and `walk_order` carry
                                  the difference; the defaults are assessment_draft's.

PATH DEPTH (first-tranche review item F4). A world from `new_world_dir` lives at
`<TEMP>/curriculum-agent-v3-scratch/<prefix>XXXXXXXX/world/`, 34 characters deeper than the
`<TEMP>/<prefix>XXXXXXXX/` the copies got from `tempfile.mkdtemp` (`curriculum-agent-v3-scratch/` is 28
characters, `world/` is 6). The deepest path any validator makes is reinspection's copy of the whole
repository: under the runner's per-tool TEMP (`C:/Users/<user>/AppData/Local/Temp/v3r/NN/`, a four-letter
user name) the 146-character
`examples/courseware_product_view/cases/linked-unsettled-assessment/world/.../production_receipt.yml` lands
at 249 characters (measured 2026-09-16; it was 215 before the fold). Every run so far has been on a machine
with `LongPathsEnabled=1`. On a Windows machine without it (that value absent or 0 under the registry's
CurrentControlSet Control FileSystem key and no group policy enabling it; the laptop is the case to expect)
the classic 260-character MAX_PATH applies: a copy or open deeper than that raises an OSError inside the
case, and the validator reports a FAILED case, not a finding about the repository. About ten characters of
margin is one longer user name or one deeper fixture away from that. The remedies, in order, are a shorter
temp root for the run (a short TEMP/TMP, or the runner's `--temp-root`), the `CURRICULUM_AGENT_V3_SCRATCH`
override to a short directory, or enabling long paths. Nothing here shortens the layout: the `world` child
is what keeps `_scratch`'s marker out of a World's own listing.

SECOND TRANCHE, PART B (CURR-VALIDATOR-RUNTIME-V02-002; weekly_instructor_guide and course_draft):

  small IO   read_bytes           weekly_instructor_guide's `_read_bytes` — the bytes of one file.
  cleanup    rmtree_reporting     weekly_instructor_guide's `_rmtree`: ONE removal pass with the read-only
                                  bit cleared on each refusal, RETURNING the list of paths that refused.
                                  Its own entry because the return contract differs from `rmtree_hard`
                                  (that validator's exit sweep counts and quotes the refusals) and an
                                  existing entry is never widened after the fact.

  What part B binds from the first-tranche entries: weekly_instructor_guide takes `PrintingCases(CASES,
  ERRORS, detail_excerpt=None, needle_excerpt=300)` (the whole detail printed, 300 characters of a wrong
  refusal quoted — a new combination of the two existing parameters), `sha256_file`, `read_text`, and
  `write_text`; course_draft takes `CaseRecorder(RESULTS, key="id", wrapper_name="kind")`,
  `force_writable`, and `sha256_file`. NOT folded, and why: the weekly world stays on `tempfile.mkdtemp`
  because that validator's isolation proof requires a resolved DIRECT CHILD of the system temp directory
  (a `_scratch` allocation is two levels down); course_draft's `_tree_digest` stays beside `tree_digest`
  because it RAISES on an unreadable file, which `unreadable` cannot express without widening the entry;
  course_draft's `_write_yaml` passes `width=110`, which `write_yaml` has no parameter for.

THE CLOSING WIDENING (CURR-VALIDATOR-RUNTIME-V03-001). Three existing entries each gain ONE keyword
parameter whose default reproduces the behaviour above byte for byte, two entries are added, and the
five helpers the two tranches left local (plus the buffered recorder family) fold onto them:

  hashing    tree_digest          `unreadable=RAISE` ("raise"): an unreadable file RAISES its OSError instead
                                  of being dropped (None) or marked (a string). course_draft binds it with
                                  the Authoring defaults (its `_tree_digest`); assessment_draft binds
                                  `skip_dirs=(), posix_keys=True, unreadable=RAISE` (its `_tree_bytes`, the
                                  byte-identity witness over every file of a tree).
  small IO   write_yaml           `width=None`: when given, the dumper's line width; when None the dump
                                  call is the call it was. course_draft binds `allow_unicode=True,
                                  width=110` (its `_write_yaml`).
             load_yaml            course_draft's `_load_yaml`: the YAML mapping of one UTF-8 file, or `{}`
                                  when the file is empty or holds only null.
  recording  BufferedCases        assessment_draft's and assessment_program's `log`/`ok`/`expect_refusal`,
                                  which BUFFER their result lines and print them all at once, in order,
                                  from `main` (`flush`), after every case has run; `ok(case, condition,
                                  detail)` appends `(case, bool(condition), detail)` to the validator's
                                  results and logs one line; `expect_refusal(case, fn, *needles)` passes
                                  when `fn` raises one of `refusal_errors` whose message holds every
                                  needle. The two copies differ in every text they print and in how a
                                  needle is matched: `pass_word` ("PASS" / "ok  "), `detail_sep` (": " /
                                  " — "), `detail_excerpt` (None / 220), `detail_on_pass` (True / False),
                                  `casefold` (False / True), `refused`, `lacking`, `text_excerpt` (160 /
                                  200), `accepted`, and `return_text` (True / False) carry the difference;
                                  the defaults are assessment_draft's.
  cleanup    rmtree_hard          `strict=False`: when True and the tree still exists after the attempts,
                                  the first refusal's OSError is re-raised (assessment_draft's
                                  `_clean_tree`, whose one retry let its error propagate).

  With these, no validator under `scripts/validate_*.py` carries its own copy of a mechanism this module
  holds. course_draft's `_write_yaml` is bound as a one-line lambda because its call sites pass
  `(path, data)` and the entry takes `(data, path)`.

VALIDATION-OWNED STATE (CURR-SUITE-STATE-ISOLATION-V01-001). Until 2026-09-19 fourteen tools of the suite wrote
under the REPOSITORY root while validating: run and probe directories under gitignored `_state/polish/` and
`_state/<kernel>/approval_exercises/`, a Studio bridge's job records, staging directories at the root, and in
four places the tracked tree itself (proof 1 refreshing its committed `produced/` snapshots, the projection
check's self-test round-trip file under `examples/`, a dirt file planted in a committed synthetic course, and
`git checkout-index` staging at the root). Every tree-hashing or `_state`-inventorying validator therefore
had to run with nothing beside it, which is what made those tools the parallel runner's serial tail. One
entry now holds the place such writes go:

  worlds     ValidationWorld      ONE `_scratch` allocation per tool run, off the synced tree and inside the
                                  runner's per-tool temp world, with three areas: `state(*parts)` is
                                  `<alloc>/_state/<parts...>` - the SAME relative layout the repository had,
                                  so a guard that tests for `_state/polish/` in a path (`remove_polish_run`,
                                  the operator CLI's `run` demonstration) still holds by the real substring;
                                  `scratch(*parts)` is `<alloc>/scratch/<parts...>` for anything else; and
                                  `mirror()` is `<alloc>/repo`, an independent byte copy of the checkout's
                                  working files (course_draft's mirror shape: `.git`, `_state`,
                                  `__pycache__`, `_site`, `.quarto`, `node_modules` and `*.pyc` left out,
                                  read-only bits cleared), built on first use for the tools whose kernel or
                                  transport derives its root from its own file location and takes none as
                                  an argument, or whose operation gates an input to "inside the root" or
                                  computes a relative path against it. A mirror is never a link back into
                                  the repository (asserted after the copy), and the allocation is refused
                                  inside the repository or a cloud mirror by `_scratch` itself.
                                  `modules(*names)` imports named modules FROM the mirror for an in-process
                                  operation whose imported checks derive their own ROOT from their file
                                  location (course_draft's `mirror_modules` shape, held here once for the
                                  tools this entry serves; course_draft keeps its own copy until a fold).
                                  `discard()` removes the whole allocation; the exit sweep removes what a
                                  crashed run left. What this does NOT change: the tools still READ the
                                  repository (its
                                  fixtures, records, and canonical-only durable evidence under `_state/`),
                                  and their existing before/after digests and inventories over it are kept,
                                  which is what turns them from "we cleaned up after ourselves" into a
                                  zero-write claim.
"""
import contextlib
import hashlib
import importlib
import importlib.util
import os
import py_compile
import shutil
import stat
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402
import _scratch as scratch  # noqa: E402

# The two skip sets the tree-digest copies used. Both omit `.git` (never part of the tree a validator may
# touch), `_state` (gitignored durable state the Polish validators write on purpose), and `__pycache__`.
# The Authoring lineage also omits `_site` (a Quarto render output); the Polish lineage omits `system-map`, and
# since 2026-12-12 (CURR-HARNESS-V1-VERIFY-SPEED-001) a virtual environment made inside the clone (`.venv`, `venv`:
# docs/requirements.md; gitignored), which is local tooling and no committed input, as MIRROR_IGNORES already does;
# since 2026-12-13 (CURR-HARNESS-V1-FINAL-POLISH-001) also what `pip install -e .` writes into the clone, the package's
# metadata folder and setuptools' build folder (gitignored).
AUTHORING_SKIP_DIRS = (".git", "_state", "__pycache__", "_site")
POLISH_SKIP_DIRS = frozenset({".git", "_state", "__pycache__", "system-map", ".venv", "venv",
                              "governed_courseware_harness.egg-info", "build"})

# `tree_digest(..., unreadable=RAISE)`: an unreadable file stops the digest with its OSError instead of
# being dropped or marked (the closing widening, CURR-VALIDATOR-RUNTIME-V03-001).
RAISE = "raise"


# =====================================================================================================
# hashing
# =====================================================================================================
def sha256_file(path):
    """The sha256 hex digest of one file's bytes."""
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def tree_digest(root, skip_dirs=AUTHORING_SKIP_DIRS, posix_keys=False, unreadable=None):
    """{relative path -> sha256 hex} over every file under `root`, pruning `skip_dirs` at every level.

    `posix_keys=True` keys by forward-slash path (the Polish lineage); the default keys by the platform's
    native relative path (the Authoring lineage). A file that cannot be read is DROPPED when `unreadable`
    is None, recorded under that marker string otherwise, and — with `unreadable=RAISE` — RAISES its
    OSError (course_draft's and assessment_draft's copies: a locked file under a tree stops the run rather
    than vanishing from both digests). Compared by equality, so the map's iteration order carries no
    meaning.
    """
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            if posix_keys:
                rel = rel.replace("\\", "/")
            try:
                out[rel] = sha256_file(full)
            except OSError:
                if unreadable == RAISE:
                    raise
                if unreadable is not None:
                    out[rel] = unreadable
    return out


def tree_hexdigest(root):
    """ONE hex digest of every file under `root`: sorted `Path.rglob` order, no directory skipped, each file's
    forward-slash relative path then its bytes (assessment_program's fixture-integrity digest)."""
    digest = hashlib.sha256()
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            digest.update(str(path.relative_to(root)).replace("\\", "/").encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()


def qmd_tree_hexdigest(root):
    """A stable digest of every .qmd under a course root — profile_calibration's read-only proof.

    Kept exactly as it was: a directory is skipped when its PATH contains `_site` or `.git` as a substring,
    and each file contributes its forward-slash relative path and the sha256 of its bytes.
    """
    h = hashlib.sha256()
    for base, _dirs, files in os.walk(root):
        if "_site" in base or ".git" in base:
            continue
        for name in sorted(files):
            if not name.endswith(".qmd"):
                continue
            path = os.path.join(base, name)
            h.update(os.path.relpath(path, root).replace("\\", "/").encode("utf-8"))
            with open(path, "rb") as fh:
                h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


# --- second tranche, part A ---
def tree_lines_hexdigest(root, sep=":", posix_keys=False, walk_order=False):
    """ONE hex digest over one `<relative path><sep><sha256>` line per file under `root`: no directory
    skipped, an unreadable file raising, the lines joined by newline (assessment_draft's `_tree_digest` and
    courseware_product_view's `tree_digest`).

    The defaults are assessment_draft's: the native relative path, `:` between path and digest, and the
    lines SORTED before they are joined. courseware_product_view keys by forward-slash path (`os.sep`
    replaced), separates with a space, and keeps the lines in WALK order -- directory names and file names
    each sorted at every level, a directory's own files before its subdirectories' -- which
    `walk_order=True` reproduces, because that validator's fixture overlays pin the digest this gives a
    materialized world. (`dirnames` is sorted in place either way; with `walk_order=False` the final sort
    makes the walk order irrelevant, so the default lineage's digest is unchanged by it.)
    """
    lines = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            if posix_keys:
                rel = rel.replace(os.sep, "/")
            lines.append("%s%s%s" % (rel, sep, sha256_file(full)))
    if not walk_order:
        lines.sort()
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


# =====================================================================================================
# small IO
# =====================================================================================================
def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write_text(path, text):
    """Write UTF-8 text with LF line endings, creating the parent directory."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_yaml(data, path, mkdir=True, allow_unicode=False, width=None):
    """Dump `data` as YAML (key order kept) in UTF-8 with LF line endings.

    `mkdir=False` reproduces the one copy that never created the parent directory; `allow_unicode=True`
    the two copies that wrote non-ASCII characters literally rather than escaped. `width` (the closing
    widening) is passed to the dumper ONLY when given: course_draft's copy wrapped at 110 columns, and a
    different wrap width changes the bytes of every plan and approval that validator writes and digests;
    with the default None the dump call is the call it was.
    """
    path = Path(path)
    if mkdir:
        path.parent.mkdir(parents=True, exist_ok=True)
    dumper_options = {} if width is None else {"width": width}
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=allow_unicode, **dumper_options)


# --- second tranche, part B ---
def read_bytes(path):
    """The bytes of one file (weekly_instructor_guide's `_read_bytes`)."""
    with open(path, "rb") as fh:
        return fh.read()


# --- the closing widening ---
def load_yaml(path):
    """The mapping one UTF-8 YAML file holds, or `{}` when it is empty or null (course_draft's `_load_yaml`).
    Malformed YAML raises, as it did."""
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


# =====================================================================================================
# case recording
# =====================================================================================================
class CaseRecorder:
    """Decorator-run case recording into the validator's own results list.

    `positive(name)` / `negative(name)` (or `case(kind, name)`) wrap a case body into a zero-argument
    runner. Running it records one row — `{key: kind, "name": name, "problems": [...]}` — where the
    problems are the list the body returned (nothing returned means none) or, if the body raised, the one
    line `raised <Type>: <message>`. The runner returns True when the row has no problems. A case body
    therefore reports; it does not crash the validator.

    `key` is "kind" for the positive/negative validators and "id" for course_production, which records
    the case id there; `wrapper_name` names the runner after the case's `name` (the default) or its
    `kind` (course_production names it after the id).
    """

    def __init__(self, results, key="kind", wrapper_name="name"):
        if wrapper_name not in ("name", "kind"):
            raise ValueError("wrapper_name must be 'name' or 'kind', not %r" % (wrapper_name,))
        self.results = results
        self.key = key
        self.wrapper_name = wrapper_name

    def record(self, kind, name, problems):
        self.results.append({self.key: kind, "name": name, "problems": list(problems or [])})
        return not problems

    def case(self, kind, name):
        def deco(fn):
            def run():
                try:
                    return self.record(kind, name, fn() or [])
                except Exception as e:                                    # noqa: BLE001
                    return self.record(kind, name, ["raised %s: %s" % (type(e).__name__, e)])
            run.__name__ = kind if self.wrapper_name == "kind" else name
            return run
        return deco

    def positive(self, name):
        return self.case("positive", name)

    def negative(self, name):
        """A negative passes when the guarded operation FAILS (raises, or reports the expected refusal)."""
        return self.case("negative", name)


def immediate_case_recorders(results):
    """The decorators that RUN the case body at definition time and append `(name, ok, detail)` tuples.

    A positive passes when its body returns; a negative passes when its body raises anything other than
    an AssertionError (the fail-closed refusal it wanted) and fails when it returns or asserts.
    """
    def positive(name):
        def deco(fn):
            try:
                fn()
                results.append((name, True, "ok"))
            except Exception as e:                       # noqa: BLE001 — a failing positive is a recorded failure
                results.append((name, False, "%s: %s" % (type(e).__name__, e)))
            return fn
        return deco

    def negative(name):
        def deco(fn):
            try:
                fn()
                results.append((name, False, "guarded operation did NOT fail closed"))
            except AssertionError as e:
                results.append((name, False, "assertion in negative test: %s" % e))
            except Exception:                            # noqa: BLE001 — the fail-closed we wanted
                results.append((name, True, "failed closed"))
            return fn
        return deco

    return positive, negative


class PrintingCases:
    """Case reporting that PRINTS the result lines the suite reads and counts into shared lists.

    `ok` prints `ok <id> <name>`; `fail` prints `FAIL <id> <name>: <detail>` and appends the line to
    `errors`; both count into `cases[0]`. `positive(case_id, name, fn)` passes when the body returns;
    `negative(case_id, name, needle, fn)` passes only when the body raises a non-assertion exception
    whose message contains `needle` — a refusal for the wrong reason is a failure, and so is no refusal.

    `detail_excerpt` truncates the printed failure detail (instructor_guide_program showed 400 characters;
    assessment_guide_metadata showed it whole — None); `needle_excerpt` bounds how much of a wrong refusal
    is quoted (400 and 300 respectively).
    """

    def __init__(self, cases, errors, detail_excerpt=None, needle_excerpt=400):
        self.cases = cases
        self.errors = errors
        self.detail_excerpt = detail_excerpt
        self.needle_excerpt = needle_excerpt

    def ok(self, case_id, name):
        self.cases[0] += 1
        print("ok %s %s" % (case_id, name))

    def fail(self, case_id, name, detail):
        self.cases[0] += 1
        self.errors.append("%s %s: %s" % (case_id, name, detail))
        shown = detail if self.detail_excerpt is None else str(detail)[:self.detail_excerpt]
        print("FAIL %s %s: %s" % (case_id, name, shown))

    def positive(self, case_id, name, fn):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 — a validator reports, it does not crash
            self.fail(case_id, name, "unexpected refusal/exception: %s" % e)
            return None
        self.ok(case_id, name)
        return True

    def negative(self, case_id, name, needle, fn):
        try:
            fn()
        except AssertionError as e:
            self.fail(case_id, name, "assertion inside negative: %s" % e)
            return
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if needle in msg:
                self.ok(case_id, name)
            else:
                self.fail(case_id, name, "refused for the wrong reason: wanted %r in %r"
                          % (needle, msg[:self.needle_excerpt]))
            return
        self.fail(case_id, name, "was NOT refused")


# --- the closing widening ---
class BufferedCases:
    """Case reporting that BUFFERS its result lines and prints them all at once, in order, when the
    validator's `main` calls `flush()` after every case has run (assessment_draft's and
    assessment_program's `log`/`ok`/`expect_refusal`). Nothing is printed while the cases run, so a
    case that itself prints, or a kernel it drives, cannot interleave with the result lines.

    `log(line)` buffers one line. `ok(case, condition, detail="")` appends `(case, bool(condition),
    detail)` to `results` — the tuple the validator's own summary reads — and logs
    `<pass_word or FAIL> <case>` followed, when a detail is shown, by `detail_sep` and the detail.
    `expect_refusal(case, fn, *needles)` calls `fn` and passes the case when it raises one of
    `refusal_errors` whose message contains every needle; nothing raised, or a needle missing, is a
    failure. Any other exception propagates, as it did.

    The two copies this replaces differ in every text they print and in how a needle is matched, and
    each difference is a parameter whose default is assessment_draft's value:
      `pass_word`        the word logged for a passing case: "PASS"; assessment_program logs "ok  ".
      `detail_sep`       between the case and its detail: ": "; assessment_program " — ".
      `detail_excerpt`   None shows the detail as given (a non-str detail concatenates as it always did);
                         assessment_program shows `str(detail)[:220]`.
      `detail_on_pass`   True shows a detail on a pass as well as a failure; assessment_program only on
                         a failure.
      `casefold`         False matches needles case-sensitively; assessment_program lower-cases both.
      `refused`          the detail of a refusal that holds every needle: "refused"; None means
                         "use `lacking` even then" (assessment_program records the text either way).
      `lacking`          the detail when needles are missing, formatted with `(missing, text[:text_excerpt])`:
                         "refused; message lacks %s (got: %s)"; assessment_program "refusal lacked %s in: %s".
      `text_excerpt`     how much of the refusal's message that format quotes: 160; assessment_program 200.
      `accepted`         the detail when nothing was raised: "was accepted instead of refused";
                         assessment_program "no refusal was raised".
      `return_text`      True returns the refusal's message (or "" when nothing was raised);
                         assessment_program's copy returned None.
    """

    def __init__(self, results, refusal_errors, pass_word="PASS", detail_sep=": ", detail_excerpt=None,
                 detail_on_pass=True, casefold=False, refused="refused",
                 lacking="refused; message lacks %s (got: %s)", text_excerpt=160,
                 accepted="was accepted instead of refused", return_text=True):
        self.results = results
        self.refusal_errors = tuple(refusal_errors)
        self.pass_word = pass_word
        self.detail_sep = detail_sep
        self.detail_excerpt = detail_excerpt
        self.detail_on_pass = detail_on_pass
        self.casefold = casefold
        self.refused = refused
        self.lacking = lacking
        self.text_excerpt = text_excerpt
        self.accepted = accepted
        self.return_text = return_text
        self.lines = []

    def log(self, line):
        self.lines.append(line)

    def flush(self, stream=None):
        """Write every buffered line, newline-terminated, in order, to `stream` (stdout by default)."""
        (stream or sys.stdout).write("".join(line + "\n" for line in self.lines))

    def ok(self, case, condition, detail=""):
        self.results.append((case, bool(condition), detail))
        if detail and (self.detail_on_pass or not condition):
            text = detail if self.detail_excerpt is None else str(detail)[:self.detail_excerpt]
            suffix = self.detail_sep + text
        else:
            suffix = ""
        self.log("%s %s%s" % (self.pass_word if condition else "FAIL", case, suffix))

    def expect_refusal(self, case, fn, *needles):
        try:
            fn()
        except self.refusal_errors as exc:
            text = str(exc)
            if self.casefold:
                missing = [n for n in needles if n.lower() not in text.lower()]
            else:
                missing = [n for n in needles if n not in text]
            if missing or self.refused is None:
                detail = self.lacking % (missing, text[:self.text_excerpt])
            else:
                detail = self.refused
            self.ok(case, not missing, detail)
            return text if self.return_text else None
        self.ok(case, False, self.accepted)
        return "" if self.return_text else None


# =====================================================================================================
# cleanup
# =====================================================================================================
def force_writable(root):
    """Clear the read-only attribute on the tree before removal — and on a MIRROR right after it is
    copied, because files that transit a Google Drive mirror carry ReadOnly and a mirror inheriting it
    would make a subprocess's own ledger/witness writes fail."""
    try:
        os.chmod(root, stat.S_IWRITE | stat.S_IREAD)
    except OSError:
        pass
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            try:
                os.chmod(os.path.join(dirpath, name), stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass


def rmtree_hard(path, attempts=3, strict=False):
    """Remove a scratch tree, defeating the read-only bits and the sync-mirror race. Never raises
    unless `strict`.

    `shutil.rmtree(..., ignore_errors=True)` silently LEAVES the directory when a handle is briefly held —
    which on a Drive-mirrored checkout is common enough that one validator's probe roots had accumulated
    170 times before this remover existed. A case that litters the durable-state tree every run is a slow
    leak, so a scratch tree is removed properly or the failure is at least not silent: the return value
    says whether the tree is gone.

    `strict=True` (the closing widening) turns that False into an exception: when the tree still exists
    after the attempts, the FIRST refusal's OSError is re-raised — the one assessment_draft's `_clean_tree`
    propagated when its single retry (read-only bit cleared) failed; the later refusals are that one's
    consequences (a parent directory that is not empty). With the default the attempts, the sleeps, and the
    return value are exactly what they were.
    """
    refusals = []

    def _force(func, target, _exc):
        try:
            os.chmod(target, stat.S_IWRITE)
            func(target)
        except OSError as exc:
            refusals.append(exc)

    for i in range(attempts):
        if not os.path.exists(path):
            return True
        try:
            shutil.rmtree(path, onexc=_force)
        except TypeError:                      # Python < 3.12 spells the hook differently
            shutil.rmtree(path, onerror=lambda f, t, e: _force(f, t, e))
        except OSError as exc:
            refusals.append(exc)
        if not os.path.exists(path):
            return True
        time.sleep(0.2 * (i + 1))
    gone = not os.path.exists(path)
    if strict and not gone:
        if refusals:
            raise refusals[0]
        raise OSError("could not remove %s" % (path,))
    return gone


def remove_polish_run(path, root=None):
    """Remove one Polish run directory, and ONLY one under `_state/polish/` — anything else is refused.

    `root` joins a run path given relative to the repository root, as the operator-lifecycle validators
    name their runs. The guard is an assertion on purpose: a validator that tries to delete outside the
    gitignored run area has a bug, and the honest disposition is to stop, not to skip.
    """
    target = os.path.join(root, path) if root else path
    assert "_state/polish/" in os.path.normpath(target).replace("\\", "/"), \
        "refuse to delete outside _state/polish/"
    return rmtree_hard(target)


# --- second tranche, part B ---
def rmtree_reporting(path):
    """Remove a tree and RETURN the paths that refused, so a cleanup failure is never silent
    (weekly_instructor_guide's `_rmtree`, text as it was). One pass, each refusal reported by path;
    the caller decides whether to settle and try again. Not `rmtree_hard`: that one retries and answers
    True/False, and this validator's exit sweep needs the refusals themselves."""
    refused = []

    def _force(func, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except OSError as exc:
            refused.append("%s (%s)" % (p, exc.__class__.__name__))
    if os.path.isdir(path):
        shutil.rmtree(path, onerror=_force)
    return refused


# =====================================================================================================
# synthetic worlds
# =====================================================================================================
WORLD_SUBDIR = "world"


def new_world_dir(prefix="world-"):
    """A fresh, empty directory for one synthetic world, allocated off the synced tree through `_scratch`.

    `_scratch` writes its ownership marker into every directory it allocates. A World must not see that file
    among its own entries (authoring_preview's AW14 lists its world and reports anything it did not create),
    so the world is the `world` subdirectory of the allocation and the marker stays one level above it.
    Returned as a string, which is what every World stores and joins against.
    """
    holder = scratch.new_scratch_dir(prefix)
    world = holder / WORLD_SUBDIR
    world.mkdir()
    return str(world)


def remove_world_dir(path):
    """Remove a world made by `new_world_dir`: the `_scratch` allocation holding it, read-only attribute
    cleared first, then `_scratch.discard`, which retries and never raises. Returns True when it is gone.

    Refuses (ValueError) a path that is not the `world` subdirectory of a marked `_scratch` allocation: this
    function deletes the PARENT of what it is given, so it must never be pointed at anything else.
    """
    world = Path(path)
    holder = world.parent
    if world.name != WORLD_SUBDIR or not (holder / scratch.MARKER).is_file():
        raise ValueError("not a world directory made by new_world_dir: %s" % path)
    force_writable(str(holder))
    return scratch.discard(holder)


def with_world(factory, fn, **kw):
    """Build one world with `factory(**kw)`, run `fn(world)`, and call `world.cleanup()` on every exit.
    Validators bind their own World class: `with_world = functools.partial(with_world, World)`."""
    world = factory(**kw)
    try:
        return fn(world)
    finally:
        world.cleanup()


def run_in_scratch(fn, prefix="run-"):
    """Hand `fn` a fresh scratch directory (as a string) and discard it afterwards, read-only bits cleared
    first. course_production's shape: the body builds whatever it needs inside."""
    work = scratch.new_scratch_dir(prefix)
    try:
        return fn(str(work))
    finally:
        force_writable(str(work))
        scratch.discard(work)


# =====================================================================================================
# validation-owned state (CURR-SUITE-STATE-ISOLATION-V01-001)
# =====================================================================================================
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_SUBDIR = "_state"
SCRATCH_SUBDIR = "scratch"
MIRROR_SUBDIR = "repo"
# course_draft's mirror ignores (validate_v3_course_draft.py MIRROR_IGNORES), stated here once for the mirror
# this entry builds; `_state` is left out on purpose - a mirror carries the committed inputs, never durable state.
# A virtual environment made inside the clone (`.venv`, `venv`: docs/requirements.md; ignored in .gitignore) is never
# copied either: it is local tooling, not a committed input, and it may hold links, which the mirror refuses. Nor is
# what `pip install -e .` or a package build writes into the clone (`*.egg-info`, `build`; ignored in .gitignore;
# CURR-HARNESS-V1-FINAL-POLISH-001).
MIRROR_IGNORES = (".git", "_state", "__pycache__", "_site", ".quarto", "node_modules", "*.pyc", ".venv", "venv",
                  "*.egg-info", "build")

# BYTECODE FOR A MIRROR (CURR-HARNESS-V1-VERIFY-SPEED-001, B3). The validators start their child interpreters from a
# mirror with `-B`, so none of them may write bytecode, and a mirror carries none (`__pycache__` and `*.pyc` are
# left out above): every child therefore compiled every module it imported from source, about half a second each,
# over a thousand times in one bridge run. `precompile_into_cache` compiles the mirror's `.py` files ONCE, right
# after the copy, into this interpreter's own bytecode cache folder (PYTHONPYCACHEPREFIX, which the runner points
# into each tool's temp world and every child inherits), never beside the sources: with no cache folder it writes
# nothing at all, and a cache path that would fall inside the copied tree stops it. The files are CHECKED-HASH
# .pyc files, so an interpreter uses one only when the source's bytes still hash to what was compiled; a case that
# edits a mirrored script gets that script recompiled from its new source exactly as before. The compiled bytes of
# a source are kept for this process and written again for the next mirror of the same bytes.
_PYC_BYTES = {}   # sha256 of a source file's bytes -> the checked-hash .pyc bytes compiled from them (this process)


def precompile_into_cache(tree):
    """Compile every `.py` file under `tree` into `sys.pycache_prefix` as a checked-hash .pyc file. Returns the
    number of cache files written: 0 when this interpreter has no cache folder (nothing is ever written beside a
    source). A file that cannot be read or compiled is skipped; its importer compiles it as it always did."""
    if not sys.pycache_prefix:
        return 0
    real_tree = os.path.realpath(str(tree))
    written = 0
    for dirpath, dirnames, filenames in os.walk(str(tree)):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(filenames):
            if not name.endswith(".py"):
                continue
            src = os.path.join(dirpath, name)
            try:
                cfile = importlib.util.cache_from_source(src)
                try:
                    inside = os.path.commonpath([os.path.realpath(cfile), real_tree]) == real_tree
                except ValueError:
                    inside = False
                if inside:
                    return written
                with open(src, "rb") as fh:
                    key = hashlib.sha256(fh.read()).digest()
                pyc = _PYC_BYTES.get(key)
                if pyc is None:
                    py_compile.compile(src, cfile=cfile, doraise=True,
                                       invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
                    with open(cfile, "rb") as fh:
                        _PYC_BYTES[key] = fh.read()
                else:
                    os.makedirs(os.path.dirname(cfile), exist_ok=True)
                    part = "%s.%d.part" % (cfile, os.getpid())
                    with open(part, "wb") as fh:
                        fh.write(pyc)
                    os.replace(part, cfile)
                written += 1
            except (OSError, ValueError, SyntaxError, py_compile.PyCompileError):
                continue
    return written


class ValidationWorld:
    """One tool-owned allocation off the repository for everything a validator writes while validating.

    `state(*parts)` -> `<alloc>/_state/<parts...>` (created), the repository's own layout under the tool's
    root; `scratch(*parts)` -> `<alloc>/scratch/<parts...>` (created); `mirror()` -> `<alloc>/repo`, an
    independent copy of the checkout's working files built on first use; `discard()` removes the allocation.
    Paths are returned as strings, which is what the validators join against. The allocation comes from
    `_scratch.new_scratch_dir`, so it is registered for the exit sweep and refused inside the repository.
    """

    def __init__(self, prefix="validation-", root=REPO_ROOT):
        self.root = root
        self.holder = scratch.new_scratch_dir(prefix)
        self._mirror = None

    @property
    def path(self):
        return str(self.holder)

    def _area(self, area, parts):
        p = self.holder.joinpath(area, *parts)
        p.mkdir(parents=True, exist_ok=True)
        return str(p)

    def state(self, *parts):
        return self._area(STATE_SUBDIR, parts)

    def scratch(self, *parts):
        return self._area(SCRATCH_SUBDIR, parts)

    def mirror(self):
        """An independent byte copy of the checkout's working files (MIRROR_IGNORES left out), read-only
        bits cleared so a kernel run from it can write its own state there. Built once per world. Refuses
        (RuntimeError) a copy that contains a symlink or junction, and one that is not outside the source
        root: a mirror exists so a subprocess whose ROOT is its own location writes there and not here."""
        if self._mirror is not None:
            return self._mirror
        mirror = self.holder / MIRROR_SUBDIR
        real_src, real_dst = os.path.realpath(self.root), os.path.realpath(str(mirror))
        try:
            inside = os.path.commonpath([real_dst, real_src]) == real_src
        except ValueError:
            inside = False
        if inside:
            raise RuntimeError("refusing to build a repository mirror inside the repository: %s" % mirror)
        shutil.copytree(self.root, str(mirror), ignore=shutil.ignore_patterns(*MIRROR_IGNORES))
        for dirpath, dirnames, filenames in os.walk(str(mirror)):
            for name in dirnames + filenames:
                full = os.path.join(dirpath, name)
                if os.path.islink(full) or scratch._is_symlink_safely(Path(full)):
                    raise RuntimeError("the repository mirror contains a link, which could reach back into the "
                                       "repository: %s" % full)
        force_writable(str(mirror))
        precompile_into_cache(str(mirror))
        self._mirror = str(mirror)
        return self._mirror

    @contextlib.contextmanager
    def modules(self, *names):
        """Import the named modules FROM THE MIRROR (built if needed), yielding them as a tuple, and restore
        `sys.modules`/`sys.path` afterwards: every module loaded from the repository's `scripts/` is dropped
        for the duration so the mirror's copies, whose module-level ROOT is the mirror, are what run.
        course_draft's `mirror_modules`, reproduced. The `__main__` module (the validator itself) stays."""
        mirror = self.mirror()
        saved_modules = dict(sys.modules)
        saved_path = list(sys.path)
        real_scripts = os.path.normcase(os.path.join(self.root, "scripts"))
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            folder = os.path.normcase(os.path.dirname(os.path.abspath(file))) if file else ""
            if name != "__main__" and file and (folder == real_scripts
                                                or folder.startswith(real_scripts + os.sep)):
                del sys.modules[name]
        sys.path.insert(0, os.path.join(mirror, "scripts"))
        try:
            yield tuple(importlib.import_module(n) for n in names)
        finally:
            sys.modules.clear()
            sys.modules.update(saved_modules)
            sys.path[:] = saved_path

    def discard(self):
        """Remove the whole allocation (read-only bits cleared first). Returns True when it is gone."""
        force_writable(str(self.holder))
        return scratch.discard(self.holder)
