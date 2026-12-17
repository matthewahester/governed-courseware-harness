#!/usr/bin/env python3
"""curriculum-agent-v3 — the SHARED UNSYNCED SCRATCH allocator.

WHY THIS EXISTS. This repository lives on a Google Drive mirror. Drive sync opens handles on files under
the repository root, and several validators used to build their synthetic workspaces INSIDE the repository
(`tempfile.mkdtemp(dir=ROOT/"_state")`). The bounded runtimes then stage a candidate beside its target root
and finish with an ATOMIC same-filesystem rename (`os.replace`) — which loses the race against the sync
process and raises `WinError 32: The process cannot access the file because it is being used by another
process`. The observed rate was roughly one run in six, and it was recorded before this tranche in
`_state/ig_f26_week04_weekly/OUT_OF_TRANCHE_REPAIR.md` for `validate_v3_live_apply` and `validate_v3_cli`.

THE FIX IS NOT A RETRY. Retrying hides a real environmental fault one validator at a time and leaves the
suite's greenness dependent on luck; a per-validator retry patch is exactly the false-confidence pattern
the repair tranche removed. The fix is to allocate ephemeral work OUTSIDE the synced tree, once, through
one mechanism every consumer shares.

WHAT DOES **NOT** MOVE. Staging beside a target root is CORRECT where the run finishes with an atomic
rename into that target (`scripts/_authoring_runtime.py`, `_assessment_runtime.py`,
`_assessment_review_render.py`). Those sites keep staging beside their destination; what changes is that
their CALLERS now hand them a destination outside the mirror. Durable governed output — committed golden
fixtures under `examples/**/produced/`, and live resumable Polish state under `_state/polish/` — is not
ephemeral and stays in the repository.

RESOLUTION ORDER (first that yields a usable directory wins):
  1. ``$CURRICULUM_AGENT_V3_SCRATCH``      — explicit environment override (CI, or a machine with an
                                              unusual layout).
  2. ``<repo>/.scratch-root``              — a one-line local-machine override FILE naming a directory.
                                              The file is gitignored: it is per-machine configuration,
                                              never governance, and it is never committed.
  3. ``<system temp>/curriculum-agent-v3-scratch`` — the safe fallback. On this machine the system temp
                                              directory is on the unsynced local disk.

FAIL-CLOSED. A scratch root INSIDE the repository defeats the entire purpose, so it is refused rather than
silently accepted. A root inside a recognised cloud-mirror directory is refused for the same reason. A root
that cannot be created or written is refused. Every refusal names the resolved path and the reason; nothing
falls back silently to the repository.

CONCURRENCY — ONE LIFECYCLE LOCK, IN-PROCESS LINEARIZABILITY. Several consumers render, validate, or
compile on more than one thread of ONE process. Guarding only the registry LIST is not enough: the thing
that must be consistent is OWNERSHIP OF DIRECTORIES ON DISK, and registry state, marker state, and
filesystem existence must all agree at every public return boundary. So this module has exactly ONE lock,
`_LIFECYCLE_LOCK`, and every ownership transition — allocate, explicit discard, retain, the process-exit
sweep — is serialized by it. `purge()` is deliberately NOT in that list: it performs no ownership
transition at all, takes no lock, and refuses before reading anything (see below).

  * ONE LOCK, SO THERE IS NO LOCK ORDER TO GET WRONG. A single reentrant lock cannot deadlock against
    itself, and no second lock exists to invert against it. Root RESOLUTION (`scratch_root()`) is
    deliberately performed OUTSIDE it: resolution touches no ownership state, its probe is unique per
    invocation, and holding a lifecycle lock across probe I/O would serialize unrelated callers for no
    correctness gain.
  * FILESYSTEM WORK RUNS INSIDE THE LOCK, DELIBERATELY. `mkdtemp` + marker write + registration is one
    indivisible step; an explicit `discard()` is another, tree removal and registry settlement together;
    and each per-path step of the process-exit sweep is a third. That bounded serialization is REQUIRED —
    it is what makes "no two operations recursively delete one path" true rather than merely intended, and
    what gives `discard`/`retain`/sweep interleavings a decided winner instead of a race. THE COST IS REAL
    AND ACCEPTED: a slow tree removal stalls other allocations for its duration. A scratch tree is small
    and bounded; an unserialized double delete is neither.
  * WRITABILITY PROBES ARE UNIQUE PER INVOCATION. The probe used to be named for the PROCESS
    (".writable-probe-<pid>"), which two threads of one process share — each could unlink the other's
    probe and surface a spurious "scratch root is not usable". Every `_usable()` call now creates its own
    exclusively created probe through `tempfile.mkstemp` and removes exactly that file, so no caller needs
    process-wide serialization merely to ask whether the root is usable.
  * ALLOCATION IS ATOMIC FROM THE CALLER'S PERSPECTIVE. `new_scratch_dir()` either returns a directory that
    exists, carries the ownership marker, and is registered exactly once — or raises, having removed
    everything it created, or naming the exact path it retained and why. EVERY ordinary exception after
    `mkdtemp` succeeds is inside that guarantee, including a failure of registration itself, whether it
    happens before or after the entry is inserted. It never reports that nothing was allocated while a
    path remains on disk.
  * THERE IS NO DESTRUCTIVE PURGE. `purge()` REFUSES, always, without reading or touching the root, and
    the `--purge` CLI option refuses and exits nonzero. Deleting marked directories belonging to ANY
    process, while judging safety from state belonging to ONE, was never sound: the operator invocation
    that mattered most runs in a fresh process whose registry is empty by construction, so it would have
    passed its own quiescence test and deleted a live directory. No differently named destructive scan
    replaces it, and there is no "trust me, this root is isolated" bypass. See `purge()`.
  * RETENTION BEATS A SWEEP IT REACHES FIRST. `retain()` removes the registry entry under the same lock, so
    a retention that lands before the sweep reaches that path means the sweep never sees it and never
    deletes it. A `retain()` arriving after the path has been settled returns False and says plainly that
    it protected nothing.

WHAT CLEANS UP, THEN. Only a process's OWN registered work, and only through operations that act on paths
it registered: explicit `discard()`, the `scratch_dir()` context manager, and the process-exit sweep. A
removal that fails has one honest disposition in each case, never a count that hides it, and a path is
NEVER dropped from every record at once:

  * `discard()` returns False and LEAVES THE PATH REGISTERED for the exit sweep to retry;
  * the exit sweep, which has no later retry to hand it to, moves the path to `unremoved()` and excludes
    it from its swept count;
  * a failed allocation raises naming the path in `ScratchError.retained_path`;
  * and a failed allocation interrupted by a SIGNAL-class exception — where the interrupt must reach the
    caller unchanged and so can carry no `retained_path` — records the path in `unremoved()` before
    re-raising, because that is the one case where the error object itself cannot name it.

HONEST LIMIT ON CRASH RECOVERY — THREE WINDOWS, AND NO AUTOMATIC REMEDY. In-process exception cleanup is
strictly stronger than process-death recovery, and this module claims no transactional crash safety:

  1. Death between `mkdtemp()` returning and the marker being written leaves an UNMARKED directory. Nothing
     can identify it as this module's, and nothing should guess: deleting unmarked directories under the
     root could destroy someone else's data. The window is one statement wide and is minimized, not
     eliminated.
  2. Death between the marker being written and registration completing leaves a MARKED directory. It is
     IDENTIFIABLE — it carries MARKER, so an operator listing the root can see exactly what this module
     allocated — but identifying is not removing.
  3. Death at any later point leaves a marked, registered directory, likewise identifiable; the registry
     itself does not survive the process.

In none of these cases does the ordinary interface remove anything, because another process could be
active in the same root and this module cannot prove otherwise. Crash leftovers are MAINTENANCE STATE for
a human, not garbage a command collects. A real cross-process lease would change that; until one exists,
discoverability is the whole of what is offered, and it is stated as evidence rather than as a guarantee.

This module allocates directories and cleans them up. It reads no governance record, makes no decision, and
certifies nothing.
"""
from __future__ import annotations

import atexit
import os
import shutil
import stat
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_VAR = "CURRICULUM_AGENT_V3_SCRATCH"
LOCAL_OVERRIDE = ".scratch-root"
NAMESPACE = "curriculum-agent-v3-scratch"
# Written into every directory this module allocates, so a directory this module created is IDENTIFIABLE
# as such by a human listing the root. It is an identity mark, not a licence to delete: nothing in this
# module removes a directory merely because it carries the marker, precisely because a shared root may hold
# another process's live work. Ownership for removal comes from the registry, never from the marker alone.
MARKER = ".curriculum-agent-v3-scratch-dir"
MARKER_TEXT = "allocated by scripts/_scratch.py\n"
# Filename PREFIX of the throwaway file that proves a candidate root is writable. The suffix is supplied by
# `tempfile.mkstemp`, which creates the file with O_CREAT|O_EXCL — so two simultaneous invocations, in one
# process or in many, can never be handed the same probe path and can never unlink each other's file.
PROBE_PREFIX = ".writable-probe-"

# Directory-name PREFIXES that indicate a synchronising cloud mirror. A scratch root under any of these is
# refused: the whole point of this module is to get ephemeral work off a mirror, so honouring such a root
# would reintroduce the fault it exists to remove.
#
# Matched case-insensitively against each path COMPONENT: the component must EQUAL the marker or begin with
# the marker followed by a SPACE. Equality alone silently missed this machine's mirrors, which are named
# like "My Drive Work" and "My Drive Home"; a bare prefix test over-caught, flagging an ordinary directory
# called "dropbox-tools-notes". Requiring the space separator catches the real shapes — "My Drive Work",
# "Dropbox (Work)", "OneDrive - Company" — and leaves hyphenated project names alone.
MIRROR_COMPONENT_PREFIXES = (
    "my drive", "google drive", "googledrive", "onedrive", "dropbox", "icloud drive",
    "creative cloud files", "box sync", "syncthing", "pcloudrive", "mega",
)

# THE one lock. It guards every ownership transition, not merely the list: allocation (mkdtemp + marker +
# registration as one indivisible step), explicit discard, retention, and the process-exit sweep — each
# held across BOTH its filesystem work and its registry settlement. Reentrant because those operations
# legitimately nest (discard and the sweep deregister what they removed), and single because a
# second lock would introduce an ordering that could be inverted. Nothing outside this module touches
# `_ALLOCATED`; callers use `discard()`, `retain()`, or `allocated()`.
_LIFECYCLE_LOCK = threading.RLock()
_ALLOCATED = []
# Paths the process-exit sweep could not remove. They leave `_ALLOCATED` (so the sweep terminates) but are
# NAMED here rather than forgotten, because a cleanup that quietly loses a surviving directory is worse
# than one that admits it. Read through `unremoved()`.
_UNREMOVED = []


class ScratchError(RuntimeError):
    """Raised when no safe scratch directory can be allocated. Never swallowed into a repo-local default.

    `retained_path` is the EXACT directory left on disk when a failed allocation could not safely remove
    what it had already created, and None when nothing remains. A caller that must report residue reads it
    directly rather than parsing the message, and a caller that must not claim "nothing was allocated"
    checks it before saying so.
    """

    def __init__(self, message, retained_path=None):
        super().__init__(message)
        self.retained_path = None if retained_path is None else Path(retained_path)


def _mirror_component(path: Path):
    """Return the first path component that looks like a cloud-mirror root, or None."""
    for part in Path(path).parts:
        low = part.strip().lower()
        for marker in MIRROR_COMPONENT_PREFIXES:
            if low == marker or low.startswith(marker + " "):
                return part
    return None


def _is_symlink_safely(path: Path) -> bool:
    """`is_symlink()` that answers True when it cannot tell. An unanswerable question about link-backing is
    resolved the safe way — treat it as link-backed and refuse to touch it — never the destructive way."""
    try:
        return path.is_symlink()
    except OSError:
        return True


def _is_inside(child: Path, parent: Path) -> bool:
    try:
        Path(child).resolve().relative_to(Path(parent).resolve())
        return True
    except (ValueError, OSError):
        return False


def _reject_reason(candidate: Path):
    """Return a refusal reason for `candidate`, or None if it is a safe scratch root."""
    if _is_inside(candidate, ROOT):
        return ("it is inside the repository (%s) — ephemeral work inside the synced tree is the fault "
                "this mechanism exists to remove" % ROOT)
    mirror = _mirror_component(candidate)
    if mirror:
        return ("it sits inside a synchronising cloud mirror (path component %r) — sync holds file handles "
                "and races the staging rename" % mirror)
    return None


def _usable(candidate: Path):
    """Create `candidate` and prove it is writable. Return the resolved path, or raise ScratchError.

    The probe is created by `tempfile.mkstemp`, which opens it O_CREAT|O_EXCL inside the candidate root:
    creating it IS the writability proof, and the name it returns belongs to this invocation alone. Every
    invocation removes exactly the file it created and nothing else, so simultaneous threads and processes
    never share a probe path and no caller has to serialize this question process-wide.

    Removal runs whether the write succeeded or failed, and a probe that will not go away is REPORTED —
    a leftover `.writable-probe-*` is evidence that something is wrong with the root, and silently ignoring
    it would leave exactly the debris this function exists to prove cannot accumulate.
    """
    reason = _reject_reason(candidate)
    if reason:
        raise ScratchError("refusing scratch root %s: %s" % (candidate, reason))
    probe = None
    failure = None
    try:
        candidate.mkdir(parents=True, exist_ok=True)
        handle, name = tempfile.mkstemp(prefix=PROBE_PREFIX, dir=str(candidate))
        probe = Path(name)
        try:
            os.write(handle, b"ok")
        finally:
            os.close(handle)
    except OSError as exc:
        failure = exc
    residue = _remove_probe(probe)
    if failure is not None:
        raise ScratchError("scratch root %s is not usable: %s%s"
                           % (candidate, failure, "" if residue is None else " (%s)" % residue)) from failure
    if residue is not None:
        raise ScratchError("scratch root %s is not usable: %s" % (candidate, residue))
    return candidate.resolve()


def _remove_probe(probe):
    """Remove the probe THIS invocation created. Return None when it is gone, or an exact reason.

    A probe that has already vanished is a reported fault, not a convenience: this invocation created that
    exact path exclusively, so its disappearance means something else deleted a file it did not own — which
    is precisely the collision the unique naming exists to make impossible.
    """
    if probe is None:
        return None
    try:
        os.unlink(str(probe))
    except FileNotFoundError:
        return ("the writability probe %s vanished before the invocation that created it could remove it, "
                "so something else is deleting files it does not own" % probe)
    except OSError as exc:
        return "the writability probe %s could not be removed: %s" % (probe, exc)
    return None


def scratch_root():
    """Resolve the unsynced scratch root. Raises ScratchError if no safe root can be allocated.

    An EXPLICIT override (environment variable or the local override file) is never silently ignored: if it
    is present but unsafe or unusable, that is an error, not a reason to fall through to the default. Only
    the ABSENCE of an override falls through.
    """
    env = os.environ.get(ENV_VAR, "").strip()
    if env:
        return _usable(Path(env).expanduser())

    override = ROOT / LOCAL_OVERRIDE
    if override.is_file():
        declared = override.read_text(encoding="utf-8").strip().splitlines()
        declared = next((ln.strip() for ln in declared if ln.strip() and not ln.strip().startswith("#")), "")
        if not declared:
            raise ScratchError("%s exists but names no directory (expected one path, optionally with "
                               "'#' comment lines)" % override)
        return _usable(Path(declared).expanduser())

    fallback = Path(tempfile.gettempdir()) / NAMESPACE
    try:
        return _usable(fallback)
    except ScratchError as exc:
        raise ScratchError(
            "no safe scratch root is available. Set %s to a directory on unsynced local disk, or write "
            "that path into %s. Underlying problem: %s" % (ENV_VAR, override, exc)) from exc


def _register(path):
    """Record one path as an owned allocation, exactly once."""
    with _LIFECYCLE_LOCK:
        _ALLOCATED.append(Path(path))


def _deregister(path):
    """Drop one registry entry, exactly once. Returns True when THIS caller removed it.

    The boolean is the whole point: it makes deregistration a CLAIM. Exactly one caller can win it for a
    given entry, which is how the process-exit sweep and `retain()` resolve their race without either one
    working from a stale snapshot.
    """
    target = Path(path)
    with _LIFECYCLE_LOCK:
        try:
            _ALLOCATED.remove(target)
            return True
        except ValueError:
            return False


def retain(path):
    """DEREGISTER one path without deleting anything. Returns True when THIS call removed the entry.

    This is the public operation for a caller that deliberately KEEPS a directory — because it could not
    prove ownership of it, because it is link-backed, or because a human must inspect it — and needs the
    process-exit sweep to leave it alone. It only ever forgets a path; it removes no bytes, and it is the
    supported alternative to reaching into the registry from outside this module.

    ORDERING AGAINST THE SWEEP, DECIDED BY THE LOCK. The sweep holds the lifecycle lock across a path's
    WHOLE settlement — removal and registry disposition together — so the two can never interleave. A
    `retain()` that acquires the lock FIRST wins outright: the entry is gone before the sweep looks at the
    registry, so the sweep never sees that path and never deletes it. A `retain()` arriving while the
    sweep holds the lock WAITS for that settlement to finish and then finds no entry to remove, so it
    returns False — reporting truthfully that it protected nothing, rather than implying a protection it
    could not give.

    RETENTION IS NOT A DELETION VETO. It removes a path from AUTOMATIC sweeps only. An explicit
    `discard(path)` still removes the tree, by design: a caller that asks for removal in so many words is
    not overridden by an earlier bookkeeping call.
    """
    return _deregister(path)


def allocated():
    """A SNAPSHOT of the currently registered allocations, as a tuple.

    A copy, deliberately: the registry itself is not public API, and handing out the live list would let a
    caller mutate it or iterate it while another thread appends.
    """
    with _LIFECYCLE_LOCK:
        return tuple(_ALLOCATED)


def unremoved():
    """A SNAPSHOT of the paths the process-exit sweep could not remove, as a tuple.

    These are directories this process allocated and could not delete on the way out. They are named here
    instead of being dropped, so an in-process observer — a validator, a test, a caller inspecting after a
    sweep — can see exactly what survived. Nothing automatically removes them.
    """
    with _LIFECYCLE_LOCK:
        return tuple(_UNREMOVED)


def _remove_partial_allocation(made):
    """Undo an allocation that created a directory but could not complete. NEVER RAISES.

    Returns None when nothing remains on disk, or an exact reason the path had to be RETAINED.

    Cleanup that raises would be the worst outcome available: the caller would see an exception carrying no
    `retained_path`, conclude nothing was allocated, and be wrong while a directory sat on disk. So every
    failure here — including one this function did not anticipate — degrades to a RETAINED verdict, unless
    the path is observably gone. An un-provable outcome is never reported as a removal.
    """
    try:
        return _remove_partial_allocation_inner(made)
    except Exception as exc:                                    # noqa: BLE001 - see docstring
        try:
            if not made.exists():
                return None                                     # it did come off disk; say so truthfully
        except OSError:
            pass
        return "cleanup could not complete: %s: %s" % (type(exc).__name__, exc)


def _remove_partial_allocation_inner(made):
    """Remove only bytes proven to belong to this incomplete allocation: the marker, then the now-empty
    directory.

    `mkdtemp` had just created `made` fresh and empty, so anything ELSE inside it arrived from somewhere
    this allocation cannot account for — and a recursive delete of an unmarked directory is exactly the
    destructive guess this module refuses to make. Such a path is kept and named instead.
    """
    marker = made / MARKER
    if _is_symlink_safely(marker):
        return ("its ownership marker %s is a symlink, and a link-backed entry is never followed, removed, "
                "or overwritten" % marker)
    try:
        marker.unlink()
    except FileNotFoundError:
        pass
    except OSError as exc:
        return "its partial ownership marker %s could not be removed: %s" % (marker, exc)
    try:
        remaining = sorted(entry.name for entry in made.iterdir())
    except OSError as exc:
        return "its contents could not be listed to prove it is empty: %s" % exc
    if remaining:
        return ("it is not empty (%s), so removing it could destroy bytes this allocation did not create"
                % ", ".join(remaining[:5]))
    try:
        made.rmdir()
    except OSError as exc:
        return "the empty directory could not be removed: %s" % exc
    return None


def new_scratch_dir(prefix="run-"):
    """Allocate one fresh scratch directory under the resolved root. The caller owns cleanup.

    Prefer `scratch_dir()` — it cleans up on the way out even when the body raises. This variant exists for
    callers whose lifetime does not fit a `with` block; every directory it hands out is also registered for
    best-effort removal at interpreter exit so a crash cannot leak work indefinitely.

    ATOMIC FROM THE CALLER'S PERSPECTIVE. Exactly one of two things is true when this returns or raises:

      * it returned — the directory EXISTS, carries the ownership marker, and is registered exactly once;
      * it raised — and either NO directory remains, or the `ScratchError` names the exact path that does,
        in the message and in `retained_path`, together with the reason cleanup could not safely finish.

    WHY THE WHOLE STEP IS UNDER THE LIFECYCLE LOCK. `mkdtemp`, the marker write, and registration are one
    indivisible transition. Marking a directory before registering it, with no lock, left a window in which
    a concurrent marker-driven scan could see the marker, delete the directory, and let this function then
    register and return a path that no longer existed. Holding the lock across all three closes that window
    against every same-process maintenance operation; the marker-driven scan that once ran cross-process is
    itself gone (see `purge`). Root RESOLUTION happens before the lock is taken — it owns no lifecycle
    state.

    EVERY EXCEPTION AFTER `mkdtemp` IS INSIDE THE GUARANTEE, including one raised by registration itself.
    Recovery deregisters first and unconditionally, so it is correct whether the failure happened BEFORE
    the entry was inserted (the deregister is a no-op) or AFTER it (the entry is removed) — there is no
    partially registered outcome to reason about. Only then are bytes removed, and a path that cannot be
    safely removed is RETAINED, named, and deliberately left UNREGISTERED so no later best-effort sweep
    can delete something ambiguous.

    This is atomicity against exceptions, never against process death; see the module docstring for all
    three crash windows, none of which the ordinary interface removes automatically.
    """
    root = scratch_root()                       # outside the lock: resolution owns no lifecycle state
    with _LIFECYCLE_LOCK:
        try:
            made = Path(tempfile.mkdtemp(prefix=prefix, dir=str(root)))
        except OSError as exc:
            raise ScratchError(
                "could not allocate a scratch directory under %s: %s — no directory was created"
                % (root, exc)) from exc
        # From here the directory EXISTS. Nothing below may leave it unaccounted for.
        try:
            (made / MARKER).write_text(MARKER_TEXT, encoding="utf-8")
            _register(made)
            return made
        except BaseException as exc:
            # deregister FIRST and unconditionally: this is what makes a registration failure after
            # insertion indistinguishable, for recovery purposes, from one before it
            _deregister(made)
            retained = _remove_partial_allocation(made)
            if not isinstance(exc, Exception):
                # A signal-class interrupt (KeyboardInterrupt, SystemExit) is never reshaped into a
                # ScratchError — the interrupt must reach the caller unchanged, carrying no
                # `retained_path` of its own. But cleanup may have FAILED, and this path was already
                # deregistered above, so a surviving directory would otherwise be lost from every record
                # at once. Name it before letting the interrupt through: the honest disposition for a
                # path that could not be removed is to be retained AND named, never silently dropped.
                if retained is not None:
                    with _LIFECYCLE_LOCK:
                        if made not in _UNREMOVED:
                            _UNREMOVED.append(made)
                raise
            if retained is None:
                raise ScratchError(
                    "could not allocate a scratch directory under %s: %s (%s) — the partially created "
                    "directory was removed and nothing remains on disk"
                    % (root, exc, type(exc).__name__)) from exc
            raise ScratchError(
                "could not allocate a scratch directory under %s: %s (%s) — the partially created "
                "directory %s was RETAINED because %s"
                % (root, exc, type(exc).__name__, made, retained), retained_path=made) from exc


@contextmanager
def scratch_dir(prefix="run-", keep=False):
    """Allocate a scratch directory and remove it on exit, even if the body raises.

    `keep=True` leaves it in place for debugging and prints nothing — the caller is then responsible for it.
    """
    made = new_scratch_dir(prefix)
    try:
        yield made
    finally:
        if not keep:
            discard(made)


def _force_writable(func, path, _exc):
    """rmtree error hook: clear the read-only attribute and retry the failed operation once.

    Several validators deliberately mark fixture files and directories read-only to exercise refusal and
    immutability paths. On Windows a read-only entry makes `shutil.rmtree` raise `WinError 5: Access is
    denied`, and the previous `ignore_errors=True` swallowed that and left the tree on disk — which is why
    91 `validate-*` directories had accumulated under `_state/` before this mechanism existed. Clearing the
    attribute is what makes cleanup actually reliable rather than merely silent.
    """
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def _rmtree(path):
    """`shutil.rmtree` with the read-only hook, across Python versions.

    `onerror` was deprecated in 3.12 and removed in 3.14 in favour of `onexc`, so the supported keyword is
    selected at call time rather than assumed.
    """
    try:
        shutil.rmtree(path, onexc=_force_writable)          # Python >= 3.12
    except TypeError:
        shutil.rmtree(path, onerror=lambda f, p, e: _force_writable(f, p, e))


def _remove_tree(target):
    """Remove one tree, retried, never raising. Returns True when it is gone. FILESYSTEM ONLY — it touches
    no registry state, so callers that have already CLAIMED a path do not double-handle its entry."""
    for _attempt in range(3):
        if not target.exists():
            break
        try:
            _rmtree(target)
        except OSError:
            pass
    return not target.exists()


def discard(path):
    """Remove one allocated scratch directory. Never raises: a scratch directory that will not delete must
    not fail a run that otherwise succeeded, because it lives outside the repository and can affect no
    record. It is retried, though — silent abandonment is what produced the leak this replaces.

    EXPLICIT SEMANTICS, because this races with `retain()` and the exit sweep in real consumers:

      * THE WHOLE TRANSITION IS UNDER THE LIFECYCLE LOCK — the tree removal AND the registry settlement.
        Removing bytes first and taking the lock afterwards, as this used to, contradicted the one-lock
        model outright: two operations could recursively delete the same path at once, and the registry
        could settle in an order nobody had reasoned about;
      * it removes the TREE unconditionally — an explicit discard is a caller saying "delete this", and an
        earlier `retain()` (a bookkeeping call) does not veto it;
      * it drops the registry entry only AFTER the directory is actually gone. A path that survived every
        attempt STAYS REGISTERED, so the process-exit sweep retries it — that is this operation's honest
        disposition for a failure, and it is why the return value alone is never read as success;
      * it returns True iff the path is gone afterwards.

    ORDERING AGAINST `retain()`, both directions, decided by who takes the lock first:

      * retain first — the entry is gone and `retain` returns True; the tree still stands; a later explicit
        discard removes it exactly once and its deregistration is a no-op;
      * discard first — the discard settles bytes AND registry before `retain` is admitted, so `retain`
        then finds nothing to remove and returns False, reporting truthfully that it protected nothing.

    A caller that means to KEEP a directory wants `retain()` alone, and must not also call this.

    THE COST, STATED PLAINLY. A slow tree removal holds the lifecycle lock and stalls other allocations for
    its duration. That is the price of same-process correctness, and it is deliberate: a scratch tree is
    small and bounded, while an unserialized double delete is neither."""
    target = Path(path)
    with _LIFECYCLE_LOCK:
        gone = _remove_tree(target)
        if gone:
            _deregister(target)
        return gone


class ScratchPurgeUnavailableError(ScratchError):
    """Raised by `purge()`. Destructive maintenance of the shared root has no safe implementation here."""


def purge():
    """REFUSES, always, without reading or touching the scratch root. Raises `ScratchPurgeUnavailableError`.

    WHY THERE IS NO LONGER A DESTRUCTIVE PURGE. Every version of this operation deleted marked directories
    belonging to ANY process, while deciding whether that was safe using state belonging to ONE process.
    The last version asked whether THIS process held live allocations — but the operator invocation that
    matters most, `python scripts/_scratch.py --purge`, runs in a FRESH process whose registry is empty by
    construction. It would have passed its own quiescence check and deleted a live directory out from under
    a running validator. An in-process check cannot answer a cross-process question, and dressing it up as
    "fail-closed" made a cross-process hazard read like a settled guarantee.

    The alternatives were all worse than refusing. A process-age heuristic, a PID liveness test, a
    timestamp rule, or a delete-after-warning compromise each guess at ownership instead of proving it, and
    each fails exactly when a machine is busiest. A real cross-process lease or lock-file protocol would
    prove it — that is future work, deliberately not attempted here — and until it exists this module
    declines to delete what it cannot prove it owns.

    WHAT REPLACES IT: nothing, on purpose. There is no differently named destructive scan anywhere in this
    module, and no "the caller promises this root is isolated" bypass — such a flag would be the same
    unsafe operation with the proof obligation moved somewhere it cannot be checked. Cleanup of a process's
    OWN work remains exactly where it always belonged: explicit `discard()`, the `scratch_dir()` context
    manager, and the process-exit sweep, all of which act only on paths this process registered.

    HISTORICAL DEBRIS IS NOW MAINTENANCE STATE. A marked directory left by a crashed run is DISCOVERABLE —
    it carries MARKER, and an operator can list the root and see exactly which directories were allocated
    by this module — but discovering it is not removing it. Removal is a human decision made with knowledge
    of what else is running on the machine, which is precisely the knowledge this module does not have.
    """
    raise ScratchPurgeUnavailableError(
        "refusing to purge the scratch root: destructive maintenance of a SHARED root needs proof that no "
        "other process owns a directory in it, and this module has no cross-process ownership mechanism. "
        "An empty in-process registry is not that proof — an operator invocation starts with an empty one "
        "by construction. Nothing was scanned and nothing was removed. Directories allocated by this "
        "module carry %r and can be listed for human inspection; removing them is a human decision."
        % MARKER)


def repo_relative(path, base=None):
    """Return a STABLE identity for `path` suitable for a report.

    A record that names a physical scratch path is not reproducible and leaks a machine-specific location
    into governed evidence. Inside the repository the identity is the repo-relative path, exactly as before.
    Outside it — which is now the normal case for a synthetic workspace — the identity is taken relative to
    `base` (the run's own work root) and prefixed `scratch:`, so a reader can see the shape of the workspace
    without the report claiming a repository path that does not exist.
    """
    p = Path(path)
    if _is_inside(p, ROOT):
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    if base is not None and _is_inside(p, base):
        return "scratch:" + p.resolve().relative_to(Path(base).resolve()).as_posix()
    return "scratch:" + p.name


@atexit.register
def _cleanup_leftovers():
    """Best-effort process-exit sweep of everything still registered. Returns the number of paths it
    claimed and removed.

    IT CLAIMS, IT DOES NOT SNAPSHOT. A snapshot taken up front and then acted on entry by entry is exactly
    what let a sweep delete a path that `retain()` had protected in the meantime: the snapshot was already
    stale. Instead each iteration takes ONE registered path under the lifecycle lock and settles it —
    removal and registry disposition together — before releasing. A `retain()` that lands first takes the
    entry away, so the sweep never sees it and never deletes it; a `discard()` that lands first settles the
    path completely, and the sweep then simply does not find it.

    THE WHOLE PER-PATH TRANSITION IS UNDER THE LOCK, removal included. Claiming under the lock and then
    deleting outside it left a window where an explicit `discard()` of the same path could recursively
    delete it at the same moment. One lock, held across the settlement, is what makes "no two operations
    recursively delete one path" true rather than merely intended.

    A PATH THAT WILL NOT DELETE IS NAMED, NEVER SILENTLY DROPPED. There is no later sweep to hand it to, so
    it is moved to the retained-unremoved list, reported by `unremoved()`, and deliberately NOT counted in
    the return value. A cleanup count that included survivors would be the exact false-comfort this module
    keeps removing.

    This is defence in depth against a crash, not the lifecycle: every consumer is expected to have
    discarded its own work."""
    swept = 0
    while True:
        with _LIFECYCLE_LOCK:
            if not _ALLOCATED:
                return swept
            path = Path(_ALLOCATED[0])
            if _remove_tree(path):
                _deregister(path)
                swept += 1
            else:
                # off the registry so the loop terminates, onto the named list so nothing is lost
                _deregister(path)
                if path not in _UNREMOVED:
                    _UNREMOVED.append(path)


def main(argv=None):
    """`python scripts/_scratch.py [--purge]` — report the resolved root.

    Read-only by default: it prints where scratch WOULD be allocated, which is the fastest way for an
    operator to confirm their machine is configured off the mirror. `--purge` is retained ONLY so the
    refusal is discoverable by anyone who reaches for it out of habit; it removes nothing and exits 2.
    """
    import argparse
    ap = argparse.ArgumentParser(description="Resolve the unsynced scratch root.")
    ap.add_argument("--purge", action="store_true",
                    help="UNAVAILABLE: destructive maintenance of the shared root is refused, because "
                         "this command cannot prove no other process owns a directory in it")
    args = ap.parse_args(argv)
    try:
        root = scratch_root()
    except ScratchError as exc:
        print("scratch root: UNAVAILABLE")
        print("  %s" % exc)
        return 2
    source = ("environment %s" % ENV_VAR) if os.environ.get(ENV_VAR, "").strip() else (
        "local override %s" % LOCAL_OVERRIDE if (ROOT / LOCAL_OVERRIDE).is_file() else "system temp fallback")
    print("scratch root: %s" % root)
    print("  source     : %s" % source)
    print("  inside repo: no (refused by construction)")
    if args.purge:
        # THIS is the invocation the refusal exists for. A fresh operator process has an empty registry by
        # construction, so any in-process quiescence test it could run would pass while another validator
        # is mid-run — and the directory it deleted would be live. It refuses, says why, removes nothing,
        # and exits nonzero. No count is printed: a number here, even zero, reads like a completed sweep.
        try:
            purge()
        except ScratchPurgeUnavailableError as exc:
            print("  purge      : UNAVAILABLE — nothing was scanned and nothing was removed")
            print("  %s" % exc)
            return 2
        # unreachable: purge() has no success path. If it ever gains one, this must be revisited.
        print("  purge      : UNAVAILABLE — nothing was scanned and nothing was removed")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
