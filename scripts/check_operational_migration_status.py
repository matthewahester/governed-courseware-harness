#!/usr/bin/env python3
"""Read-only reconciliation for the current v3 operational-migration status."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUS_PATH = ROOT / "migration" / "operational-migration-status.yml"
RUNBOOK_DIRS = ("intake", "authoring", "assessment_production", "review")
ALLOWED = {"operator_guided", "autonomous_executor"}
MATRIX_FIELDS = {"semantic_homed", "operator_guided", "executor_implemented", "tested_synthetically",
                 "tested_on_math_stats", "deferred"}


def _load(path):
    with Path(path).open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError("not a YAML mapping")
    return data


def _runbooks():
    found = {}
    for directory in RUNBOOK_DIRS:
        for path in sorted((ROOT / "runbooks" / directory).glob("*.yml")):
            data = _load(path)
            if data.get("runnable") is True and data.get("lifecycle") == "active":
                found[data.get("id")] = data
    return found


def _script_from(record):
    value = record.get("executor_script") or record.get("runtime_command")
    if not isinstance(value, str) or not value.strip():
        return None
    return value.split()[0]


def validate(path=STATUS_PATH):
    errs = []
    try:
        status = _load(path)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return ["cannot load operational status record: %s" % exc]
    if status.get("status_type") != "operational_migration_status" or status.get("current_source_of_truth") is not True:
        errs.append("status record is not marked as the current operational source of truth")
    text = str(status.get("runnable_semantics") or "").lower()
    if "resolver-selectable" not in text or "execution_classification" not in text:
        errs.append("status record does not distinguish runnable resolver selection from an executor")
    declared = {}
    for item in status.get("runbook_execution") or []:
        if not isinstance(item, dict) or not item.get("runbook"):
            errs.append("runbook_execution contains a malformed row")
            continue
        declared[item["runbook"]] = item
        if item.get("execution_classification") not in ALLOWED:
            errs.append("status row %s has invalid execution_classification" % item.get("runbook"))
    actual = _runbooks()
    for runbook_id, record in actual.items():
        classification = record.get("execution_classification")
        if classification not in ALLOWED:
            errs.append("active runbook %s lacks a valid execution_classification" % runbook_id)
            continue
        row = declared.get(runbook_id)
        if not row:
            errs.append("active runbook %s is absent from current operational status" % runbook_id)
        elif row.get("execution_classification") != classification:
            errs.append("runbook %s classification differs between runbook and status record" % runbook_id)
        if classification == "autonomous_executor":
            rel = _script_from(record)
            if not rel or not (ROOT / rel).is_file():
                errs.append("autonomous runbook %s has no existing executor command" % runbook_id)
            if row and row.get("executor_script") and not (ROOT / row["executor_script"]).is_file():
                errs.append("status row %s names a missing executor_script" % runbook_id)
    extras = sorted(set(declared) - set(actual))
    if extras:
        errs.append("operational status names non-active/nonexistent runbook(s): %s" % extras)

    matrix = status.get("capability_matrix") or []
    if not matrix:
        errs.append("status record lacks capability_matrix")
    for row in matrix:
        if not isinstance(row, dict) or not row.get("capability"):
            errs.append("capability_matrix contains a malformed row")
            continue
        missing = MATRIX_FIELDS - set(row)
        if missing:
            errs.append("capability %s lacks matrix field(s): %s" % (row.get("capability"), sorted(missing)))
    frozen = status.get("frozen_v2_ap_generator") or {}
    if frozen.get("runtime_dependency") != "never" or "ported" not in str(frozen.get("current_classification") or ""):
        errs.append("frozen v2 AP generator disposition is not explicit: v3 core ported, v2 runtime dependency never")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default=str(STATUS_PATH))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    errs = validate(args.path)
    print("check:operational_migration_status")
    for error in errs:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
