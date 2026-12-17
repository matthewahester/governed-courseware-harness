"""The Course Draft kernel's plan-input, student-wording, approval-summary and site helpers, moved verbatim out
of scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001).

Callers keep importing scripts/_course_draft.py, which imports every name defined here back. That module keeps
every public function (CD16 reads their __module__), everything that reads the repository location, every
seam a validator patches and every function that reads one, the names contracts and records cite as defined
there, and the transactions. scripts/_gch/__init__.py states the rules every module here follows.
"""
