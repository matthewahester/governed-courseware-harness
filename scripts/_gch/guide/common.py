"""_refuse and plan_digest, which the other guide modules share.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import polish_workbench as wb

from _gch.guide.errors import WeeklyInstructorGuideError


def _refuse(msg):
    raise WeeklyInstructorGuideError(msg)


def plan_digest(plan):
    return wb.canonical_digest({k: v for k, v in plan.items() if not str(k).startswith("_")})
