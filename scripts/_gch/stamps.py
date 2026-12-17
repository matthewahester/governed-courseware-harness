"""The record stamps the kernels share: the local date-and-time and date strings their attempt histories,
approvals and receipts carry, and the SHA-256 hex digest of bytes.

Each was an exact copy in more than one kernel; this is the one definition (CURR-HARNESS-V1-CODE-CLEANUP-001,
decision D4). The functions keep the names they had, and each kernel imports them under those names, so callers
keep reaching them through the kernel.
"""
import datetime
import hashlib


def _now(when=None):
    return when or datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _today():
    return datetime.date.today().isoformat()


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()
