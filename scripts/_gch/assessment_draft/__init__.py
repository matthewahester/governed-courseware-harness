"""The Assessment Draft kernel's record constants and header utilities, its existing-governed-source helpers and
its governed-directory move helpers, moved verbatim out of scripts/_assessment_draft.py
(CURR-HARNESS-V1-CODE-CLEANUP-001).

Callers keep importing scripts/_assessment_draft.py, which imports every name defined here back. That module
keeps every seam a validator patches and every function that reads one, the literals and split anchors that
source scans read in its own text, everything that reads the repository location, and the transactions.
scripts/_gch/__init__.py states the rules every module here follows.
"""
