#!/usr/bin/env python3
"""curriculum-agent-v3 — the SHARED release-gate vocabulary for the Release Review seam (Tranche 5D). ONE source
of truth so the three release checks (qa_report_structure, release_checklist_structure,
release_gate_status_consistency) canonicalize gate names + test human-reserved membership IDENTICALLY and cannot
drift. Not a check itself (no record); imported by the three checkers.

Gate names are CANONICALIZED before any human-reserved test so a natural short form (accessibility, source,
security, ...) can never evade the "human-reserved gate is never passed_automated / never fabricated" guards.
"""
import re

import _name_screen  # the shared name matcher every name screen applies

# canonical human-reserved gates — a clean automated suite may move these only to ready_for_human_review
HUMAN_RESERVED_GATES = {"release", "accessibility_conformance", "correctness", "source_legality", "pedagogy",
                        "assessment_security", "sealing"}

# alias -> canonical (matched after lower + hyphen->underscore); a gate that maps to a human-reserved canonical
# is treated as human-reserved.
GATE_ALIASES = {
    "accessibility": "accessibility_conformance", "a11y": "accessibility_conformance",
    "accessibility_gate": "accessibility_conformance", "accessibility_review": "accessibility_conformance",
    "wcag": "accessibility_conformance",
    "source": "source_legality", "source_license": "source_legality", "source_provenance": "source_legality",
    "legality": "source_legality", "ip": "source_legality", "license": "source_legality",
    "public_use": "source_legality",
    "security": "assessment_security", "assessment_sec": "assessment_security", "exam_security": "assessment_security",
    "secure": "assessment_security",
    "correctness_review": "correctness", "math_correctness": "correctness", "stat_correctness": "correctness",
    "mathematical_correctness": "correctness",
    "pedagogy_review": "pedagogy", "pedagogical": "pedagogy", "pedagogical_acceptance": "pedagogy",
    "seal": "sealing", "sealing_decision": "sealing",
    "release_decision": "release", "final_release": "release", "final_release_decision": "release",
    "publish": "release", "deploy": "release", "promotion": "release",
}

PASSED = {"passed_automated", "passed_by_human"}

# tokens that mark a setter / decision_maker as NON-human (automation, state, a report, a prior output, ...)
AUTOMATION_SETTERS = {"automation", "automated", "run", "check", "checker", "script", "passed_automated",
                      "state", "report", "profile", "delivery", "prior_output", "prior_outputs", "system",
                      "engine", "resolver", "runbook", "bot", "agent", "auto", "generated", "harness"}

# a SYNTHETIC passed_by_human decision must carry one of these unmistakable non-production markers
NON_PRODUCTION_MARKERS = ("synthetic", "non-production", "nonproduction", "non_production", "fixture", "test",
                          "example", "not for production", "not for release")


def canonical_gate(name):
    return GATE_ALIASES.get(str(name or "").strip().lower().replace("-", "_"), str(name or "").strip().lower().replace("-", "_"))


def is_human_reserved(name):
    return canonical_gate(name) in HUMAN_RESERVED_GATES


def is_automation_setter(who):
    """True if `who` is (or contains as a whole word) an automation/non-human setter token. Word-split so a human
    name that merely contains a token substring (e.g. 'Runciman' -> 'run') is NOT flagged. The word-set test is
    also required to agree with scripts/_name_screen.py, the shared name matcher every name screen applies; the
    whole-value test is unchanged."""
    words = {w for w in re.split(r"\W+", str(who or "").strip().lower()) if w}
    return (bool(words & AUTOMATION_SETTERS) and _name_screen.matches(who, AUTOMATION_SETTERS)) \
        or str(who or "").strip().lower() in AUTOMATION_SETTERS


def has_non_production_marker(text):
    t = str(text or "").strip().lower()
    return bool(t) and any(m in t for m in NON_PRODUCTION_MARKERS)
