"""Helpers of the existing-governed-source successor (V01-002): the source-diff problems and the origin facts
with their strict date and receipt-stamp readings. _StrictMappingLoader, _SUCCESSOR_PLAN_DIFFERENCES and
_verify_plan_material_equality stay in the kernel, whose own text source scans read.

Moved verbatim from scripts/_assessment_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name
defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import datetime
import re

from _gch.assessment_draft.records import _refuse


# =====================================================================================================
# THE EXISTING-GOVERNED-SOURCE SUCCESSOR — proposed, dormant, activation-gated (V01-002)
#
# A plan that carries `content_origin` carries the content of an EXISTING governed draft forward under
# a NEW plan. The order below is the whole point and is fixed: proposal and activation corroborate
# (inside resolve_plan) → the human grant FILE is loaded without following links, digest-bound,
# strictly validated, and unrevoked → the run-supplied prior root reconciles with the grant's identity
# and canonical fingerprint → every intended prior record is inside named_material → ONLY THEN are the
# prior records opened and hashed, the lineage reconciled, the plan material compared, and the source
# judged against the closed permitted vocabulary. The plan carries identities and digests; the grant
# carries the authority; the absolute prior root is a run-local observation.
# =====================================================================================================


def existing_source_diff_problems(new_source, prior_source, permitted_changes):
    """Canonical semantic comparison of a carried-over source against the prior frozen source.
    Returns (problems, changes_observed). Only the closed permitted changes are admissible:
    plan_binding (plan_ref and plan_digest), document_language (added or changed on the document),
    and figure_alt_text (added or changed on a figure block). Everything else — every prompt, part,
    table, list, formula, callout, figure source, digest, description, width, stimulus id, directions
    paragraph, source_id, and figures_root — must be equal, and no block may be added, removed, or
    reordered. A difference outside the vocabulary refuses by path; a permitted kind the plan did
    not permit refuses by name."""
    permitted = {str(change) for change in (permitted_changes or [])}
    problems, observed = [], set()

    def describe(path):
        return "/".join(str(part) for part in path) or "<root>"

    def classify(path, kind, parent):
        if path in (("plan_ref",), ("plan_digest",)) and kind == "changed":
            return "plan_binding"
        if path == ("document", "document_language") and kind in ("added", "changed"):
            return "document_language"
        if path and path[-1] == "alt_text" and kind in ("added", "changed") \
                and isinstance(parent, dict) and parent.get("kind") == "figure":
            return "figure_alt_text"
        return None

    def note(path, kind, parent, detail):
        change = classify(path, kind, parent)
        if change is None:
            problems.append("%s %s (%s); not an admissible change" % (describe(path), kind, detail))
        elif change not in permitted:
            problems.append("%s %s (%s); the plan does not permit %s"
                            % (describe(path), kind, detail, change))
        else:
            observed.add(change)

    def walk(new, old, path, parent):
        if isinstance(new, dict) and isinstance(old, dict):
            for key in sorted(set(new) | set(old), key=str):
                if key not in old:
                    note(path + (key,), "added", new, "new field")
                elif key not in new:
                    note(path + (key,), "removed", old, "field removed")
                else:
                    walk(new[key], old[key], path + (key,), new)
            return
        if isinstance(new, list) and isinstance(old, list):
            if len(new) != len(old):
                note(path, "changed", parent, "%d entries instead of %d" % (len(new), len(old)))
                return
            for index, (item_new, item_old) in enumerate(zip(new, old)):
                walk(item_new, item_old, path + (index,), parent)
            return
        if type(new) is not type(old) or new != old:
            note(path, "changed", parent, "value differs")

    walk(new_source, prior_source, (), None)
    return problems, sorted(observed)


# THE ORIGIN FACTS the approval summary states about a carried-over draft — a CLOSED, EPHEMERAL
# mapping built only AFTER the fixed-order authority and lineage verification has completed, and
# only from the validated live grant, the validated prior frozen plan, and the validated prior
# production receipt. Never inferred, defaulted, searched for, or copied from the plan's
# content_origin block (V01-004 Correction A).
#
# WHERE THE FACTS LAND, STATED EXACTLY (V01-006 Correction A). The mapping itself is handed to the
# summary composer and to nothing else: no new authority-bearing block carrying it is serialized
# into the plan, the plan digest, the approval template, or the source. That is NOT a claim that
# the underlying values reach no record. The plan binds the grant file and the prior records by
# SHA-256, so every fact is already pinned transitively; the summary's SHA-256, which the approval
# pins, binds the WORDING the human read; the production receipt's access_grant block records
# granted_by and granted_on; the frozen byte-preserved grant copy carries the whole grant —
# grantor, date, recorder, and purpose — and joins the governed digest; and the prior title is an
# ordinary plan field the new plan already carries. Those retained records are evidence of what a
# production honored, never newly created authority: the live external grant stays the only
# authority and is re-read and revalidated before every governed operation that depends on it —
# planning, production, revision, recovery, and rerender; recording an approval (record_approval)
# depends on no grant and re-reads none (V01-008).
ORIGIN_FACT_KEYS = ("grantor", "granted_on", "recorder", "purpose", "prior_title",
                    "prior_produced_on")
_STRICT_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_RECEIPT_STAMP_RX = re.compile(r"^(\d{4}-\d{2}-\d{2})T\d{2}:\d{2}:\d{2}$")


def _strict_date_text(value):
    """A real YYYY-MM-DD calendar date as text, or None (a non-string is never coerced)."""
    if not isinstance(value, str) or not _STRICT_DATE_RX.fullmatch(value):
        return None
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return None
    return value


def _origin_facts(grant, lineage):
    """Exactly the six human-facing facts the approval summary states, each sourced from the ONE
    validated record that owns it: grantor, grant date, separate recorder, and verbatim purpose
    (surrounding whitespace removed) from the live grant; the prior assessment title from the
    prior frozen plan; the prior production date from the prior production receipt's produced_on
    stamp. That stamp is written by _receipt_record at initial production, revision, and recovery
    alike, so the date is that of the prior draft's LATEST governed production — not an
    original-creation timestamp — and the summary says "produced on", never "created on"
    (V01-006 Correction B). A missing or malformed fact is a controlled refusal, never a default:
    a prior package whose receipt carries no usable produced_on stamp cannot be carried over, at
    planning (prepare_plan) or at production, revision, and recovery (_verify_world, reached by
    produce and revise_draft), because every one of those seams runs _verify_content_origin."""
    def text(record, key, what):
        value = record.get(key) if isinstance(record, dict) else None
        if not isinstance(value, str) or not value.strip():
            _refuse("%s carries no usable %s; the approval summary states that fact from the "
                    "record itself, and nothing here infers, defaults, or copies it from the plan"
                    % (what, key))
        return value.strip()
    grantor = text(grant, "granted_by", "the access grant")
    granted_on = _strict_date_text(text(grant, "granted_on", "the access grant"))
    if granted_on is None:
        _refuse("the access grant's granted_on is not a strict YYYY-MM-DD date")
    recorder = text(grant, "recorded_by", "the access grant")
    purpose = text(grant, "purpose", "the access grant")
    prior_title = text(lineage["prior_plan"].get("assessment"), "title",
                       "the prior frozen plan's assessment block")
    stamp = lineage["prior_receipt"].get("produced_on")
    match = _RECEIPT_STAMP_RX.fullmatch(stamp) if isinstance(stamp, str) else None
    prior_produced_on = _strict_date_text(match.group(1)) if match else None
    if prior_produced_on is None:
        _refuse("the prior production receipt carries no well-formed produced_on stamp (%r); the "
                "approval summary states when the earlier draft was produced (its receipt's "
                "stamp, written at initial production, revision, or recovery), and a receipt that "
                "cannot say so is not carried over from" % (stamp,))
    return {"grantor": grantor, "granted_on": granted_on, "recorder": recorder,
            "purpose": purpose, "prior_title": prior_title,
            "prior_produced_on": prior_produced_on}
