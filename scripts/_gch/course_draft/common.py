"""file_digest, _refuse and the identity image's alt-text bounds, which the other course-draft modules share.

Moved verbatim from scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name defined
here back, so callers keep reaching it there.
"""
from __future__ import annotations

import _authoring_runtime as art
import authoring_draft_grant as _adg


file_digest = _adg.file_digest


def _refuse(message):
    raise art.AuthoringRuntimeError(message)


IDENTITY_ALT_MIN = 12
IDENTITY_ALT_MAX = 400
