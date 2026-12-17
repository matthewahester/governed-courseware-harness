"""_refuse and _SHA256_RX, which the other content modules share.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import re

from _gch.assessment_content.errors import AssessmentDraftError


def _refuse(message):
    raise AssessmentDraftError(message)


_SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
