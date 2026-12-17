#!/usr/bin/env python3
"""curriculum-agent-v3 — DECLARED vs DISCHARGED check accounting.

THE GAP THIS CLOSES. A runbook declares a `checks:` list; the bounded resolver pins every entry against the
canonical record and the registry and writes the pinned list into `resolved_run_plan["checks"]`; both bounded
runtimes persist that plan beside their receipt. And then nothing ever compared the two. A check could be
declared by the runbook, pinned by the resolver, never invoked by the runtime, and absent from the receipt —
and the run still closed clean, because an ABSENT entry and a PASSING entry are indistinguishable to every
reader. That is the same failure the previous tranche fixed for one check (`check:executable_claims_evidence`
used to vanish whenever no mode was declared); this module fixes it as a class.

WHAT IT IS NOT. It adds no authority, no gate and no new enum. The declared set already exists on disk, so
this is a reconciliation over records the harness already writes — not a new input, not a new decision, and
not a certification. A green reconciliation means the declared checks were accounted for; it says nothing
about whether any course is correct (OPERATING_RULES.md section 9).

THE VOCABULARY IS THE EXISTING LADDER. The required accounting words map onto the canonical `gate_status`
ladder in docs/vocabulary.md; no value is invented:

    passed          -> passed_automated       the check ran and found nothing
    failed          -> blocked                the check ran and found something
    not_applicable  -> not_applicable         it does not apply to THIS artifact, and says why
    not_started     -> not_started            nothing was built for it to evaluate, and says why
    deferred        -> deferred_with_reason   deliberately postponed, and says why
    missing         -> evidence_missing       DECLARED and APPLICABLE, but no discharge record exists

`evidence_missing` is the whole point. It is the only one a runtime may never assign to itself: a run that
could write "my evidence is missing" and still close would have re-created the hole. It is produced HERE,
by reconciliation, when a declared applicable check has no record — and it fails closure.
"""
from __future__ import annotations

# The canonical ladder (docs/vocabulary.md; mirrored in scripts/check_trace_evidence_structure.py).
GATE_STATUS = {"not_applicable", "not_started", "evidence_missing", "warning", "blocked",
               "ready_for_human_review", "passed_by_human", "passed_automated", "deferred_with_reason"}

# What a RUNTIME may assign to itself. Deliberately excludes `passed_by_human` and `ready_for_human_review`
# (a runtime may not record a human verdict — OPERATING_RULES.md sections 8 and 9) and `evidence_missing`
# (only reconciliation may conclude that).
#
# `warning` ADDED 2026-07-29, with its reason. It was already on the canonical gate_status ladder
# (docs/vocabulary.md) and already accepted by scripts/check_trace_evidence_structure.py; only this set
# omitted it, and no governing record gave a reason. Its absence forced a real dishonesty on the restored
# observed-evidence checks: an ADVISORY expectation that the artifact misses — a page below its profile's
# instructional-extent target, a visual with no adjacent interpretation carrier — is neither "ran and found
# nothing" (`passed_automated`, which would be false) nor "ran and found something blocking" (`blocked`,
# which would convert a pedagogical judgment into an automated rejection and is exactly what v2's own
# standard forbade). `warning` is the ladder word for that outcome. It stays outside PASSING, so it can never
# be read as a pass, and it is added to NEEDS_REASON below, so an advisory finding must still say why.
RUNTIME_ASSIGNABLE = {"passed_automated", "not_applicable", "not_started", "deferred_with_reason", "blocked",
                      "warning"}

# Statuses that require the record to say WHY. An unexplained non-pass is indistinguishable from a pass.
NEEDS_REASON = {"not_applicable", "not_started", "deferred_with_reason", "blocked", "warning"}

# A discharge that reports no findings but is NOT a pass — used to describe outcomes in messages.
PASSING = {"passed_automated", "passed_by_human"}

# Worst-first precedence when one check discharged over several artifacts. A finding on ANY artifact
# outranks a pass on the others; an unevaluated disposition outranks a pass, because "we did not look at
# this one" is weaker evidence than "we looked and it was clean".
SEVERITY = ("evidence_missing", "blocked", "warning", "not_started", "deferred_with_reason",
            "not_applicable", "ready_for_human_review", "passed_by_human", "passed_automated")


def worst(statuses):
    """Return the most severe status present, or None."""
    ranked = [s for s in SEVERITY if s in set(statuses or ())]
    return ranked[0] if ranked else None


# =====================================================================================================
# PER-PROPERTY accounting.
#
# WHY THIS IS HERE. A restored check can cover several product properties at once: one page observation
# answers questions about anatomy, extent, worked examples, practice, and outcomes. Recording only the check's
# aggregate status would put back a smaller version of the hole this module exists to close — a page whose
# anatomy is clean and whose practice section is missing would show ONE status, and a reader could not tell
# which property was which, or whether a property was evaluated at all.
#
# So a receipt entry may carry `properties`: one row per product property, each with its own ladder status,
# its own reason, and an EVIDENCE REFERENCE saying where in the artifact the disposition came from. The rules
# below are the same ones the check-level accounting already applies, plus two that only make sense here:
#
#   * the aggregate `status` must equal worst(property statuses) — an entry may not report a passing
#     aggregate over a blocked property;
#   * a property that is not `passed_automated` must carry an evidence_ref, because "we looked and it was
#     wrong" is only useful if it says where.
#
# `not_evaluated` is deliberately NOT a ladder value. An observer says `not_evaluated`; a CHECK must convert
# that into a ladder disposition — `not_started` (nothing was built for it to evaluate) or `not_applicable`
# (it does not apply to this artifact) — each with its reason. Forcing that translation is what stops an
# unobservable property from drifting into a pass.
PROPERTY_NEEDS_EVIDENCE_REF = tuple(s for s in GATE_STATUS if s not in PASSING)


def aggregate_status(properties):
    """The check-level status implied by a set of per-property dispositions.

    `not_applicable` properties are EXCLUDED from the aggregate unless every property is not_applicable.
    Integration exposed why: a page-observation check reports six properties, and `cross_week_consistency` is
    legitimately `not_applicable` for every single-page run. Under a plain worst-of rule that one row dragged
    the whole check to `not_applicable` even when the other five had genuinely passed — reporting "this check
    did not apply" about a check that had just evaluated five properties and found them clean. That is the
    opposite of the honesty this module exists to enforce, in both directions: it understates real evidence
    exactly as an omitted entry overstates it.

    A not_applicable property is not hidden by this: every row stays individually visible in the receipt with
    its own reason. What is excluded is only its effect on the SUMMARY.
    """
    statuses = [normalise(p.get("status")) for p in (properties or []) if isinstance(p, dict)]
    if not statuses:
        return None
    considered = [s for s in statuses if s != "not_applicable"]
    return worst(considered) if considered else "not_applicable"


def property_findings(check_id, entry):
    """Validate one receipt entry's `properties` block. Returns a list of finding strings (empty = clean)."""
    rows = entry.get("properties")
    if rows is None:
        return []
    findings = []
    if not isinstance(rows, list):
        return ["check %s recorded a non-list `properties` field" % check_id]
    seen = set()
    statuses = []
    for row in rows:
        if not isinstance(row, dict):
            findings.append("check %s recorded a property entry that is not a mapping: %r" % (check_id, row))
            continue
        name = str(row.get("property") or "").strip()
        if not name:
            findings.append("check %s recorded a property entry with no `property` name" % check_id)
            continue
        if name in seen:
            findings.append("check %s recorded property %r twice — one property, one disposition"
                            % (check_id, name))
        seen.add(name)
        status = normalise(row.get("status"))
        statuses.append(status)
        reason = str(row.get("status_reason") or "").strip()
        if status not in GATE_STATUS:
            findings.append("check %s property %r recorded status %r, which is not on the gate_status ladder "
                            "(an observer's `not_evaluated` must be translated into `not_started` or "
                            "`not_applicable` WITH a reason, never carried through raw)"
                            % (check_id, name, row.get("status")))
            continue
        if status not in RUNTIME_ASSIGNABLE:
            findings.append("check %s property %r recorded status %r, which a runtime may not assign to itself"
                            % (check_id, name, status))
        if status in NEEDS_REASON and not reason:
            findings.append("check %s property %r recorded %s without a status_reason — an unexplained "
                            "non-pass reads as a pass" % (check_id, name, status))
        if status in PROPERTY_NEEDS_EVIDENCE_REF and not str(row.get("evidence_ref") or "").strip():
            findings.append("check %s property %r recorded %s with no evidence_ref — a non-passing "
                            "disposition must say WHERE in the artifact it came from"
                            % (check_id, name, status))
    if statuses:
        aggregate = normalise(entry.get("status"))
        expected = aggregate_status(rows)
        if aggregate != expected:
            findings.append(
                "check %s records aggregate status %r but its property dispositions imply %r — an entry may "
                "not report a status better than the properties it is made of (not_applicable properties are "
                "excluded from the aggregate unless every property is not_applicable)"
                % (check_id, aggregate, expected))
    return findings

# The required-vocabulary aliases, accepted on input and normalised onto the ladder, so a caller may use the
# short words without a second enum existing anywhere.
ALIASES = {"passed": "passed_automated", "failed": "blocked", "deferred": "deferred_with_reason",
           "missing": "evidence_missing"}


def normalise(status):
    """Map a required-vocabulary word onto the canonical ladder; pass a ladder value through unchanged."""
    s = str(status or "").strip()
    return ALIASES.get(s, s)


def reconcile(declared, recorded, applicability=None, run_scoped=frozenset()):
    """Reconcile a run's DECLARED checks against what it actually DISCHARGED.

    `declared`      — check ids from `resolved_run_plan["checks"]` (resolver-pinned, may carry `@version`).
    `recorded`      — the receipt's `checks` list: mappings with `check`, `status`, `errors`, `status_reason`.
    `applicability` — optional {check_id: (is_applicable, reason)} DERIVED from the run's own artifacts. A
                      check judged not applicable must still appear in the receipt, with its reason; this
                      argument only says which absences would be legitimate if they were recorded.
    `run_scoped`    — ids discharged by the run machinery itself (the resolver, the report writer) rather than
                      by a `check_*.py` named for them. They must still be RECORDED; this set only documents
                      that their discharge site is not a same-named checker.

    Returns (findings, ledger). `findings` is a list of human-readable strings — non-empty means closure must
    fail. `ledger` is the per-check disposition, suitable for a receipt or a report.
    """
    def base(cid):
        """Normalise a check reference to its bare id.

        The resolver pins each declared check as a MAPPING ({ref, resolved_version, canonical_path}), while a
        receipt entry names the check as a plain string; both forms arrive here, and a version pin may be
        carried inline as `check:x@0.1.0`.
        """
        if isinstance(cid, dict):
            cid = cid.get("ref") or cid.get("check") or ""
        return str(cid or "").split("@", 1)[0].strip()

    declared_ids, seen = [], set()
    for cid in (declared or []):
        b = base(cid)
        if b and b not in seen:
            seen.add(b)
            declared_ids.append(b)

    by_id = {}
    findings = []
    for entry in (recorded or []):
        if not isinstance(entry, dict):
            findings.append("a recorded check entry is not a mapping: %r" % (entry,))
            continue
        cid = base(entry.get("check"))
        if not cid:
            findings.append("a recorded check entry names no check id")
            continue
        # A check legitimately discharges ONCE PER ARTIFACT — check:public_boundary_scan runs over the shell,
        # the nav, the syllabus and every page — so repeats are aggregated, not rejected. The aggregate takes
        # the WORST status present, because one clean artifact may never mask a finding on another.
        by_id.setdefault(cid, []).append(entry)

    applicability = applicability or {}
    ledger = []
    for cid in declared_ids:
        entry = by_id.get(cid)
        applicable, why = applicability.get(cid, (True, ""))
        if entry is None:
            if applicable:
                # THE CENTRAL FINDING. Declared, applicable, and no discharge record: the run cannot show it
                # happened, so it may not close. An absent entry is not a pass.
                findings.append(
                    "check %s is declared by the resolved runbook and applicable to this run, but the receipt "
                    "carries NO discharge record for it (evidence_missing) — a declared check with no record "
                    "is indistinguishable from one that silently never ran" % cid)
                ledger.append({"check": cid, "status": "evidence_missing", "errors": [],
                               "status_reason": "declared and applicable, but the run recorded no discharge"})
            else:
                # Even a legitimately inapplicable check must be VISIBLE. Silence is what this module removes.
                findings.append(
                    "check %s is declared and was derived NOT APPLICABLE (%s), but the receipt omits it — a "
                    "not-applicable check must be recorded WITH its reason, never dropped" % (cid, why or "no reason given"))
                ledger.append({"check": cid, "status": "evidence_missing", "errors": [],
                               "status_reason": "derived not_applicable but omitted from the receipt"})
            continue

        statuses, all_errors, reasons = [], [], []
        for one in entry:
            status = normalise(one.get("status"))
            reason = str(one.get("status_reason") or "").strip()
            errors = one.get("errors")
            statuses.append(status)
            if reason:
                reasons.append(reason)
            if status not in GATE_STATUS:
                findings.append("check %s recorded status %r, which is not on the gate_status ladder"
                                % (cid, one.get("status")))
            elif status not in RUNTIME_ASSIGNABLE:
                findings.append("check %s recorded status %r, which a runtime may not assign to itself"
                                % (cid, status))
            if status in NEEDS_REASON and not reason:
                findings.append("check %s recorded %s without a status_reason — an unexplained non-pass "
                                "reads as a pass" % (cid, status))
            if not isinstance(errors, list):
                findings.append("check %s recorded a non-list `errors` field" % cid)
            else:
                all_errors.extend(errors)
                if errors and status in PASSING:
                    findings.append("check %s recorded findings but a passing status %r" % (cid, status))
            # A check DERIVED not applicable may not be reported as having passed: that would launder an
            # unevaluated check into evidence.
            if not applicable and status in PASSING:
                findings.append(
                    "check %s was derived NOT APPLICABLE (%s) but the receipt records %s — an unevaluated "
                    "check may not be reported as passed" % (cid, why or "no reason given", status))
            findings.extend(property_findings(cid, one))
        properties = [row for one in entry for row in (one.get("properties") or [])
                      if isinstance(row, dict)]
        row = {"check": cid, "status": worst(statuses), "errors": all_errors,
               "status_reason": "; ".join(dict.fromkeys(reasons)) or None,
               "discharges": len(entry),
               "discharged_by": "run_machinery" if cid in run_scoped else "checker"}
        if properties:
            # Carried into the ledger so the per-property dispositions stay VISIBLE to a reader of the run
            # report, not just validated in passing and then collapsed into one word.
            row["properties"] = properties
            row["property_summary"] = summary(properties)
        ledger.append(row)

    for cid in sorted(set(by_id) - set(declared_ids)):
        # Not fatal on its own — a runtime may legitimately record its own receipt checker — but it must be
        # visible, because a receipt padded with undeclared passes looks more thorough than the run was.
        rows = by_id[cid]
        ledger.append({"check": cid, "status": worst([normalise(r.get("status")) for r in rows]),
                       "errors": [e for r in rows for e in (r.get("errors") or [])],
                       "status_reason": "; ".join(dict.fromkeys(
                           str(r.get("status_reason") or "").strip() for r in rows if r.get("status_reason"))) or None,
                       "discharges": len(rows),
                       "discharged_by": "undeclared"})
    return findings, ledger


def summary(ledger):
    """Compact per-status counts for a run report."""
    out = {}
    for row in ledger or []:
        out[row.get("status")] = out.get(row.get("status"), 0) + 1
    return out


def self_test():
    """Prove the reconciliation distinguishes the six dispositions and cannot conflate them."""
    errs = []

    def case(name, declared, recorded, applicability, want_substr, want_clean=False):
        found, _ledger = reconcile(declared, recorded, applicability)
        if want_clean:
            if found:
                errs.append("%s: expected a clean reconciliation, got %s" % (name, found))
            return
        if not found:
            errs.append("%s: expected a finding, got none" % name)
        elif not any(want_substr in f for f in found):
            errs.append("%s: expected a finding containing %r, got %s" % (name, want_substr, found))

    ok = {"check": "check:a", "status": "passed_automated", "errors": []}

    case("clean", ["check:a"], [ok], None, "", want_clean=True)
    case("version-pinned declaration still matches", ["check:a@0.1.0"], [ok], None, "", want_clean=True)

    # (a) a declared applicable check with NO record — the central case
    case("declared applicable but never discharged", ["check:a", "check:b"], [ok], None,
         "carries NO discharge record")
    # (b) a derived not_applicable check that was DROPPED rather than recorded
    case("derived not_applicable but omitted", ["check:a", "check:b"], [ok],
         {"check:b": (False, "no visual plan exists for this week")}, "must be recorded WITH its reason")
    # (c) a derived not_applicable check reported as PASSED
    case("not_applicable laundered into a pass", ["check:a"],
         [{"check": "check:a", "status": "passed_automated", "errors": []}],
         {"check:a": (False, "no visual plan exists")}, "may not be reported as passed")
    # (d) a non-pass with no reason
    case("unexplained non-pass", ["check:a"],
         [{"check": "check:a", "status": "not_started", "errors": []}], None, "without a status_reason")
    # (e) off-ladder status
    case("off-ladder status", ["check:a"],
         [{"check": "check:a", "status": "failed_hard", "errors": []}], None, "not on the gate_status ladder")
    # (f) a runtime self-assigning a human verdict
    case("runtime self-assigns a human verdict", ["check:a"],
         [{"check": "check:a", "status": "passed_by_human", "errors": []}], None,
         "may not assign to itself")
    # (g) findings recorded alongside a passing status
    case("findings under a passing status", ["check:a"],
         [{"check": "check:a", "status": "passed_automated", "errors": ["boom"]}], None,
         "recorded findings but a passing status")
    # (h) one check discharged over SEVERAL artifacts: aggregated, and the worst status wins so a clean
    #     artifact cannot mask a finding on another
    found, ledger = reconcile(
        ["check:a"],
        [{"check": "check:a", "status": "passed_automated", "errors": []},
         {"check": "check:a", "status": "blocked", "errors": ["page 2 leaks a due date"],
          "status_reason": "boundary scan found a private field on a public page"}])
    if found:
        errs.append("a multi-artifact discharge should reconcile clean, got %s" % found)
    row = next((r for r in ledger if r["check"] == "check:a"), {})
    if row.get("status") != "blocked" or row.get("discharges") != 2 or row.get("errors") != ["page 2 leaks a due date"]:
        errs.append("a clean artifact must not mask a finding on another; got %s" % row)

    # the resolver pins declared checks as MAPPINGS, not strings — both forms must reconcile identically
    found, _ = reconcile([{"ref": "check:a", "resolved_version": "0.1.0",
                           "canonical_path": "checks/x/a.yml"}], [ok])
    if found:
        errs.append("a resolver-pinned mapping declaration should reconcile clean, got %s" % found)

    # a properly recorded not_applicable WITH a reason is clean, and stays VISIBLE in the ledger
    found, ledger = reconcile(["check:a"], [{"check": "check:a", "status": "not_applicable", "errors": [],
                                             "status_reason": "no visual plan exists for this week"}],
                              {"check:a": (False, "no visual plan exists for this week")})
    if found:
        errs.append("a recorded not_applicable with a reason should reconcile clean, got %s" % found)
    if not (len(ledger) == 1 and ledger[0]["status"] == "not_applicable" and ledger[0]["status_reason"]):
        errs.append("a not_applicable check must stay visible in the ledger with its reason, got %s" % ledger)

    # --- PER-PROPERTY accounting -------------------------------------------------------------------
    def prop_case(name, entry, want_substr, want_clean=False):
        found = property_findings("check:x", entry)
        if want_clean:
            if found:
                errs.append("%s: expected clean per-property accounting, got %s" % (name, found))
            return
        if not found:
            errs.append("%s: expected a per-property finding, got none" % name)
        elif not any(want_substr in f for f in found):
            errs.append("%s: expected a finding containing %r, got %s" % (name, want_substr, found))

    prop_case("clean multi-property entry",
              {"check": "check:x", "status": "passed_automated", "errors": [],
               "properties": [
                   {"property": "page_anatomy", "status": "passed_automated",
                    "evidence_ref": "notes/w1.qmd:13"},
                   {"property": "learning_outcomes", "status": "passed_automated",
                    "evidence_ref": "notes/w1.qmd:27"}]},
              "", want_clean=True)
    # a blocked property may not hide under a passing aggregate
    prop_case("passing aggregate over a blocked property",
              {"check": "check:x", "status": "passed_automated", "errors": [],
               "properties": [
                   {"property": "page_anatomy", "status": "blocked", "status_reason": "role absent",
                    "evidence_ref": "notes/w1.qmd"}]},
              "may not report a status better than the properties")
    # an observer's `not_evaluated` must be TRANSLATED, never carried through raw
    prop_case("raw not_evaluated is off the ladder",
              {"check": "check:x", "status": "passed_automated", "errors": [],
               "properties": [{"property": "source_without_output", "status": "not_evaluated"}]},
              "must be translated into `not_started` or `not_applicable`")
    # a non-pass with no evidence reference
    prop_case("non-pass with no evidence_ref",
              {"check": "check:x", "status": "not_started", "errors": [],
               "properties": [{"property": "source_without_output", "status": "not_started",
                               "status_reason": "no rendering evidence available"}]},
              "with no evidence_ref")
    # a non-pass with no reason
    prop_case("non-pass with no reason",
              {"check": "check:x", "status": "not_applicable", "errors": [],
               "properties": [{"property": "cross_week_consistency", "status": "not_applicable",
                               "evidence_ref": "one artifact observed"}]},
              "without a status_reason")
    # one property, one disposition
    prop_case("duplicate property row",
              {"check": "check:x", "status": "passed_automated", "errors": [],
               "properties": [{"property": "page_anatomy", "status": "passed_automated"},
                              {"property": "page_anatomy", "status": "passed_automated"}]},
              "twice — one property, one disposition")
    # a runtime may not self-assign a human verdict at the property level either
    prop_case("property self-assigns a human verdict",
              {"check": "check:x", "status": "passed_by_human", "errors": [],
               "properties": [{"property": "page_anatomy", "status": "passed_by_human"}]},
              "may not assign to itself")
    # a not_applicable property must NOT drag an otherwise-clean check to not_applicable...
    prop_case("clean properties beside a not_applicable one",
              {"check": "check:x", "status": "passed_automated", "errors": [],
               "properties": [
                   {"property": "page_anatomy", "status": "passed_automated", "evidence_ref": "p.qmd:1"},
                   {"property": "cross_week_consistency", "status": "not_applicable",
                    "status_reason": "only one artifact was observed", "evidence_ref": "p.qmd"}]},
              "", want_clean=True)
    # ...but a check whose every property is not_applicable IS not_applicable
    prop_case("all properties not_applicable",
              {"check": "check:x", "status": "not_applicable", "errors": [],
               "status_reason": "nothing applied",
               "properties": [
                   {"property": "a", "status": "not_applicable", "status_reason": "r", "evidence_ref": "p"},
                   {"property": "b", "status": "not_applicable", "status_reason": "r", "evidence_ref": "p"}]},
              "", want_clean=True)
    if aggregate_status([{"status": "not_applicable"}, {"status": "passed_automated"}]) != "passed_automated":
        errs.append("a not_applicable property must not lower an otherwise-passing aggregate")
    if aggregate_status([{"status": "not_applicable"}, {"status": "blocked"}]) != "blocked":
        errs.append("a blocked property must still dominate the aggregate")
    if aggregate_status([{"status": "not_applicable"}]) != "not_applicable":
        errs.append("an all-not_applicable property set must aggregate to not_applicable")
    if aggregate_status([]) is not None:
        errs.append("an empty property set must imply no aggregate")

    # ...and the per-property block survives reconciliation into the ledger, visibly
    found, ledger = reconcile(
        ["check:x"],
        [{"check": "check:x", "status": "blocked", "errors": ["anatomy role absent"],
          "status_reason": "one required role is absent",
          "properties": [
              {"property": "page_anatomy", "status": "blocked",
               "status_reason": "required role absent", "evidence_ref": "notes/w1.qmd"},
              {"property": "instructional_extent", "status": "passed_automated",
               "evidence_ref": "notes/w1.qmd prose_words=3100"},
              {"property": "cross_week_consistency", "status": "not_applicable",
               "status_reason": "only one artifact was observed; agreement needs a corpus",
               "evidence_ref": "notes/w1.qmd"}]}])
    if found:
        errs.append("a well-formed per-property entry should reconcile clean, got %s" % found)
    row = next((r for r in ledger if r["check"] == "check:x"), {})
    if len(row.get("properties") or []) != 3:
        errs.append("per-property dispositions must stay visible in the ledger, got %s" % row.get("properties"))
    if (row.get("property_summary") or {}).get("not_applicable") != 1:
        errs.append("the ledger must summarise property dispositions, got %s" % row.get("property_summary"))

    # the six required words all map onto the ladder, and none of them collapses into another
    mapped = {w: normalise(w) for w in ("passed", "failed", "not_applicable", "not_started", "deferred", "missing")}
    if len(set(mapped.values())) != 6:
        errs.append("the six required dispositions must stay distinct on the ladder, got %s" % mapped)
    if any(v not in GATE_STATUS for v in mapped.values()):
        errs.append("a required disposition maps off the canonical ladder: %s" % mapped)
    return errs


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.parse_args(argv)
    errs = self_test()
    print("check accounting (declared vs discharged)")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
