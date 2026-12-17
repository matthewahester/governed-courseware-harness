"""The lock file the kernels' approval locks share: created exclusively, removed on release.

The Weekly Instructor Guide's and the Assessment Draft's _ApprovalLock and the Assessment Program's _ProgramLock
create their lock file with the same flags and remove it the same way; this is the one definition
(CURR-HARNESS-V1-CODE-CLEANUP-001, decision D4). Each lock keeps the rest of its protocol in its kernel: the
folder it creates, how it reads a contending holder's text, the payload it writes, when it closes the
descriptor, and its refusal. Only the run that created a lock file calls release; a dead run's lock stays until
a human removes it.
"""
import os


def create_exclusive(path):
    """Create `path` for writing and return its descriptor. While the file exists this raises FileExistsError,
    which each lock turns into its own refusal; any other OSError reaches the caller unchanged."""
    return os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)


def release(path):
    """Remove the lock file at `path`. An OSError while removing it, such as a file that has already vanished,
    is ignored, as each lock did."""
    try:
        os.unlink(path)
    except OSError:
        pass
