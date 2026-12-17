"""The guide kernel's two exception classes: WeeklyInstructorGuideError, its one refusal idiom, and _Injected,
a validator-injected interruption at a named boundary. Both keep __module__ "_weekly_instructor_guide"
(decision D2), so a traceback, repr and pickle read exactly as before.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""


class WeeklyInstructorGuideError(Exception):
    """The one refusal idiom of this kernel. Controlled refusals, never silent repair."""


# Decision D2 (CURR-HARNESS-V1-CODE-CLEANUP-001): the class keeps the module name it always had,
# so tracebacks, repr and pickling read exactly as before.
WeeklyInstructorGuideError.__module__ = "_weekly_instructor_guide"


class _Injected(Exception):
    """A validator-injected interruption at a named boundary; the process 'dies' here."""


# Decision D2 (CURR-HARNESS-V1-CODE-CLEANUP-001): the class keeps the module name it always had,
# so tracebacks, repr and pickling read exactly as before.
_Injected.__module__ = "_weekly_instructor_guide"
