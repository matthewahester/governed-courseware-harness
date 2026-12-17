"""The content kernel's two exception classes: AssessmentDraftError, its one controlled refusal, and
NewlyRefusedSvgFeature, the SVG-subset refusals CURR-HARNESS-V1-AUDIT-FIX-001 added. Both keep __module__
"_assessment_draft_content" (decision D2), so a traceback, repr and pickle read exactly as before.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations


class AssessmentDraftError(RuntimeError):
    """A controlled Assessment Draft refusal: no partial student-visible artifact is left behind."""


# Decision D2 (CURR-HARNESS-V1-CODE-CLEANUP-001): the class keeps the module name it always had,
# so tracebacks, repr and pickling read exactly as before.
AssessmentDraftError.__module__ = "_assessment_draft_content"


class NewlyRefusedSvgFeature(AssessmentDraftError):
    """One of the refusals CURR-HARNESS-V1-AUDIT-FIX-001 added to the SVG subset: paint set on a
    <g> group, a viewBox that does not start at 0,0, or a path command outside M L H V C Z. It reads
    and is handled as every other refusal. The one difference: a RECOVERY of a draft that a recorded
    production made before that change may still rebuild the figure through
    pre_audit_fix_composition, and only when the rebuild reproduces the recorded draft exactly."""


# Decision D2 (CURR-HARNESS-V1-CODE-CLEANUP-001): the class keeps the module name it always had,
# so tracebacks, repr and pickling read exactly as before.
NewlyRefusedSvgFeature.__module__ = "_assessment_draft_content"
