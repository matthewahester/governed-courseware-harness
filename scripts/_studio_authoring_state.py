"""Bounded coordination for the Studio Authoring Bridge's own job state.

WHY THIS EXISTS. R1 read a job record, changed it in memory, and wrote it back, with nothing
between the read and the write. Two operations that overlap on one job therefore lost a charge:
both read `generationsReserved = 1`, both wrote `2`, and one generation was spent without being
counted. A long production made it worse, because it held its in-memory copy across a kernel call
that may run for minutes and then saved that stale copy over whatever had happened meanwhile.

WHAT THIS IS. A small, explicit, per-job mutual exclusion built on the one filesystem primitive
that is atomic on every platform this runs on: `os.open` with `O_CREAT | O_EXCL`. A holder writes
its own identity into the lock file, so a lock that is contended can say who is holding it.

WHAT THIS DELIBERATELY IS NOT.

- It does NOT break a lock it did not take. A lock held by an unknown holder is waited for and
  then reported as contention; it is never removed on the theory that its owner has gone away.
- It does NOT infer that a process died from a timeout. A timeout means this caller waited long
  enough and stopped waiting; it means nothing at all about the other holder.
- It is NOT a distributed lock, and it makes no claim about network filesystems.
- It does NOT make a multi-step transaction atomic by itself. Atomicity of one JSON replacement
  is not atomicity of a transaction, which is why the callers here also fence their settlements by
  transaction identity and re-read current state before applying a late result.

A caller that cannot acquire within its bounded wait gets `LockUnavailable` and turns it into an
ordinary typed refusal. Nothing is forced.
"""
from __future__ import annotations

import errno
import io
import json
import os
import time
import uuid

# How long a caller waits for a contended job lock before giving up and refusing. Bounded and
# short: a metadata operation that cannot get in quickly should say so rather than queue.
DEFAULT_LOCK_TIMEOUT_SECONDS = 20.0
# How long a caller waits when it is settling a completed kernel transaction. Longer, because
# abandoning a settlement would leave the job describing work that actually happened.
SETTLEMENT_LOCK_TIMEOUT_SECONDS = 90.0
_POLL_SECONDS = 0.02
# Windows opens text-mode by default and would translate the bytes written into the lock file.
# Absent elsewhere, hence the guarded lookup rather than a platform test.
_O_BINARY = getattr(os, "O_BINARY", 0)


class LockUnavailable(RuntimeError):
    """The bounded wait elapsed. Says nothing about the other holder's liveness."""

    def __init__(self, path, holder):
        super().__init__("the job lock was held for the whole bounded wait")
        self.path = path
        self.holder = holder


def _lock_path(record_path):
    return record_path + ".lock"


def _read_holder(path):
    """Whatever the current holder wrote about itself, or None. Never used to decide to break."""
    try:
        with io.open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


class JobLock(object):
    """One held lock. Released exactly once, and only by the holder that took it."""

    def __init__(self, path, token, holder):
        self.path = path
        self.token = token
        self.holder = holder
        self._released = False

    def release(self):
        if self._released:
            return
        self._released = True
        # Only remove a lock file this object actually owns: read the token back first, so a
        # release can never remove somebody else's lock that replaced ours.
        current = _read_holder(self.path)
        if current is not None and current.get("token") != self.token:
            return
        try:
            os.remove(self.path)
        except OSError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.release()
        return False


def acquire(record_path, *, purpose, timeout=DEFAULT_LOCK_TIMEOUT_SECONDS, now=None):
    """Take the job lock, or raise `LockUnavailable` after a bounded wait."""
    path = _lock_path(record_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    token = uuid.uuid4().hex
    holder = {"token": token, "pid": os.getpid(), "purpose": str(purpose)[:120],
              "takenAt": (now or time.time())}
    payload = json.dumps(holder, sort_keys=True).encode("utf-8")
    deadline = time.monotonic() + float(timeout)
    while True:
        try:
            handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | _O_BINARY)
        except OSError as error:
            if error.errno != errno.EEXIST:
                raise
            if time.monotonic() >= deadline:
                raise LockUnavailable(path, _read_holder(path))
            time.sleep(_POLL_SECONDS)
            continue
        try:
            os.write(handle, payload)
        finally:
            os.close(handle)
        return JobLock(path, token, holder)


def atomic_write_json(path, payload):
    """Replace ONE JSON file atomically, through a temporary name this write owns outright.

    R1 used a single fixed `<path>.tmp`, so two writers shared one temporary file and could
    replace a half-written one. The name here is unique per write, so concurrent writers cannot
    meet in the temporary; the final `os.replace` is what makes each one all-or-nothing.

    This is atomicity of a FILE. It is not atomicity of a transaction, and no caller should read
    it as such.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = "%s.%s.tmp" % (path, uuid.uuid4().hex)
    try:
        with io.open(temp, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True))
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    except BaseException:
        try:
            os.remove(temp)
        except OSError:
            pass
        raise
