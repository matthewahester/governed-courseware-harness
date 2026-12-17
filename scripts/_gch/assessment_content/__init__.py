"""The Assessment Draft content kernel's notation, renderer, grammar, wording, figure, document and toolchain
helpers, moved verbatim out of scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001).

Callers keep importing scripts/_assessment_draft_content.py, which imports every name defined here back. That
module keeps its header and its CLOSED VOCABULARIES block (decision D3), every seam a validator patches and
every function that reads one, the literals source scans assert present, the toolchain's probe, compile and
scratch seams, and everything that reads the repository location. scripts/_gch/__init__.py states the rules
every module here follows.
"""
