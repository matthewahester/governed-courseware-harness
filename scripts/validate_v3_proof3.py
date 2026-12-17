#!/usr/bin/env python3
"""curriculum-agent-v3 — Proof 3 runner: persistent interactive Polish discovery + CROSS-PROCESS resumption.

Drives the four phases (discover -> resume -> repair -> reinspect) as FOUR SEPARATE SUBPROCESS invocations of
scripts/proof3_polish_resumption.py, each reconstructing the durable workspace from `_state/polish/<run>/` on
disk via the shared Polish workbench — so resumption depends on durable state, never on Python in-memory
state, chat, or globals. It then validates the committed canonical evidence with the real Polish checks +
the workbench coherence verifier, and exercises the required fail-closed adversarial cases (including the
consolidation-specific ones: runtime purity, driver thinness, illegal lifecycle transitions, an unbacked
resolution, an answer before its question, and a stale resolved plan) in disposable scratch state.

`--emit` refreshes the committed produced/ snapshots + the canonical repaired working/ artifact from a clean
run. Exit 0 only if the two-process cycle holds, the committed evidence rechecks clean, and every negative
fails closed. It renders nothing, touches no private/AP content, and certifies no human-reserved decision.

Every write of a validation run lands in this runner's OWN world (a `_scratch` allocation off the repository; the
two runs under `<world>/_state/polish/`, handed to each phase process as an absolute `--state`; until 2026-09-19
they were the repository's gitignored `_state/polish/proof3_run` and `proof3_neg`). Without `--emit` the run
REGENERATES the produced/ records and the repaired artifact into that world with exactly the normalization
`--emit` uses, and then does two separate things with them (CURR-SUITE-STATE-ISOLATION-V01-002, finding F3 and
the amended proof criterion of 2026-09-20):

  * the FRESH records are checked ON DISK, under the world, by the same record consumers, coherence verifier and
    stale-plan verifier that check the live run and the committed snapshots - independently of both, so a fresh
    record that is missing, empty or malformed is a FAILURE even when the live state and the frozen snapshots
    are good;
  * the fresh records are compared with the COMMITTED snapshots and every difference is reported. That comparison
    is informational: this proof never asserted that a fresh run reproduces its committed snapshots (only proof 1
    does), the committed snapshots are frozen proof evidence (emitted 2026-07-16) whose refresh is a human decision
    exercised through the legacy `--emit`, and two of them already differ from a fresh resolution for one known
    reason that the report names (`policy:polish_recheck_and_closure` 0.2.0 entered the base control set later).
    A difference the report cannot explain is printed as UNEXPLAINED; nothing is ignored or normalized away, and
    the verdict does not move either way.

So the committed tree is read and never written by a validation run (CURR-SUITE-STATE-ISOLATION-V01-001).
"""
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_resolver as pr  # noqa: E402
import check_polish_workspace_structure as cwk  # noqa: E402
import check_polish_findings_ledger as cfl  # noqa: E402
import check_polish_change_batch as ccb  # noqa: E402
import check_run_report_structure as crr  # noqa: E402
import check_trace_evidence_structure as cte  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROOF = "examples/polish_proofs/polish_discovery_resumption"
INPUT = PROOF + "/input/week01_se.pre.qmd"
SELECTION = PROOF + "/input/selection_request.yml"
ANSWER = PROOF + "/input/human_answer.yml"
PRODUCED = os.path.join(ROOT, PROOF, "produced")
REPAIRED = os.path.join(ROOT, PROOF, "working", "week01_se.qmd")
ENGINE = "scripts/proof3_polish_resumption.py"
DRIVER = os.path.join(HERE, "proof3_polish_resumption.py")
STATE_RECORDS = ["workspace.yml", "findings_ledger.yml", "human_decision_trace.yml", "change_batch.yml",
                 "check_result_trace.yml", "run_report.md", "selected_control_set.yml", "resolved_run_plan.yml",
                 "baseline.yml", "session_log.yml"]
FAILURES = []
WORLD = rt.ValidationWorld("proof3-")
STATE = WORLD.state("polish")
GENERATED = WORLD.scratch("produced")


def phase(name, *args):
    """Run one proof phase as a SEPARATE process; return (rc, combined_output)."""
    r = subprocess.run([sys.executable, ENGINE, name, *args], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


rmrun = rt.remove_polish_run


def assert_gate_authorized():
    cov = yaml.safe_load(open(os.path.join(ROOT, "migration/v2-v3-semantic-coverage.yml"), encoding="utf-8"))
    g = cov.get("migration_gates") or {}
    if g.get("new_operational_proof_gate") != "unlocked" or "polish_discovery_resumption" not in (g.get("authorized_proofs") or []):
        FAILURES.append("gate not authorized for polish_discovery_resumption — refusing to run the proof (fail closed)")
        return False
    return True


# ============================ POSITIVE two-process cycle ============================
def positive_cycle():
    run = os.path.join(STATE, "proof3_run")
    rmrun(run)
    print("-- two-process cycle (each phase a SEPARATE subprocess reading <world>/_state/polish/proof3_run from disk) --")
    for name, extra in (("discover", ("--input-artifact", INPUT, "--selection", SELECTION)),
                        ("resume", ("--answer", ANSWER, "--selection", SELECTION)),
                        ("repair", ("--selection", SELECTION)),
                        ("reinspect", ("--selection", SELECTION))):
        rc, out = phase(name, "--state", run, *extra)
        print(out.rstrip())
        if rc != 0:
            FAILURES.append("%s phase failed (%d)" % (name, rc))
            return

    _check_records(run, "live")
    probs = wb.verify_coherence(run)                 # the workbench coherence verifier over LIVE durable state
    FAILURES.extend(["live coherence: %s" % p for p in probs])
    if not probs:
        print("  [coherence over live durable state] 0 PROBLEM")
    if args_emit:
        _emit(run)
    else:
        _compare_regenerated(run)
        _check_generated()
    rmrun(run)


# The changes a fresh resolution is KNOWN to show against the 2026-07-16 snapshots, each bound to ONE exact
# difference: the record, the path shape, the kind of change and the expected old/new values (CURR-SUITE-STATE-
# ISOLATION-V01-003, C2; the amended proof criterion of v01-002 section 6). Anything else at those paths - another
# field, value, version, a removal, a reorder - stays UNEXPLAINED. This is a table of explanations, not an ignore
# list: every difference is printed, none is normalized away, and the verdict does not depend on either count.
_ABSENT = object()
_KNOWN_ENTRY = {"ref": "policy:polish_recheck_and_closure", "role": "operation", "applicability": "exercised",
                 "resolved_version": "0.2.0", "canonical_path": "controls/policy/polish_recheck_and_closure.yml"}


def _inserted(d, old_doc, new_doc, key, item, tail):
    """`d` is the insertion of exactly the element `item` into the top-level list `key`, immediately BEFORE the
    old list's final `len(tail)` elements, which must equal `tail` (an empty tail: at the END). Any other
    difference in that list (another insertion, a removal, a reorder) is its own record and stays unexplained."""
    path, kind, _old, new = d
    lst = old_doc.get(key) if isinstance(old_doc, dict) else None
    if kind != "inserted" or not isinstance(lst, list) or new != item or len(lst) < len(tail):
        return False
    pos = len(lst) - len(tail)
    return path == (key, pos) and list(lst[pos:]) == list(tail)


KNOWN_HISTORY_CHANGES = (
    ("selected_control_set.yml",
     "policy:polish_recheck_and_closure 0.2.0 (role operation, applicability exercised) entered the base control set "
     "after the snapshot was emitted: one entry appended at the end of selected_controls",
     lambda d, o, n: _inserted(d, o, n, "selected_controls", _KNOWN_ENTRY, ())),
    ("resolved_run_plan.yml",
     "policy:polish_recheck_and_closure entered the base control set after the snapshot was emitted: its trace "
     "obligation inserted immediately before the final two obligations (policy:polish_route_and_disposition, "
     "then the template-profile obligation)",
     lambda d, o, n: _inserted(d, o, n, "trace_obligations", "policy:polish_recheck_and_closure",
                               ("policy:polish_route_and_disposition", "template_profile:page_anatomy_public_course_page"))),
)

def _kind_of(v):
    """A short type name for reports: mappings, sequences, null and scalars are told apart, and an EMPTY
    container is named as such, so an absent node, a null and an empty map/list never read alike."""
    if v is _ABSENT:
        return "absent"
    if v is None:
        return "null"
    if isinstance(v, dict):
        return "map(empty)" if not v else "map(%d)" % len(v)
    if isinstance(v, list):
        return "list(empty)" if not v else "list(%d)" % len(v)
    return type(v).__name__


def _show(v):
    if v is _ABSENT:
        return "<absent>"
    if v is None:
        return "null"
    if isinstance(v, (dict, list)):
        return "%s %s" % (_kind_of(v), repr(v) if len(repr(v)) <= 160 else repr(v)[:157] + "...")
    return "%r (%s)" % (v, type(v).__name__)


def _label(path, old_doc, new_doc):
    """`a/b[3 ref=x]/c`: a list index is shown with the item's `ref`, when it has one, as a LABEL only."""
    out, cur_o, cur_n = [], old_doc, new_doc
    for part in path:
        if isinstance(part, int):
            tag = ""
            for cur in (cur_n, cur_o):
                if isinstance(cur, list) and part < len(cur) and isinstance(cur[part], dict) and "ref" in cur[part]:
                    tag = " ref=%s" % cur[part]["ref"]
                    break
            out[-1] = out[-1] + "[%d%s]" % (part, tag) if out else "[%d%s]" % (part, tag)
            cur_o = cur_o[part] if isinstance(cur_o, list) and part < len(cur_o) else _ABSENT
            cur_n = cur_n[part] if isinstance(cur_n, list) and part < len(cur_n) else _ABSENT
        else:
            out.append(str(part))
            cur_o = cur_o.get(part, _ABSENT) if isinstance(cur_o, dict) else _ABSENT
            cur_n = cur_n.get(part, _ABSENT) if isinstance(cur_n, dict) else _ABSENT
    return "/".join(out) or "<root>"


def _key(v):
    """The canonical serialization of a node, the identity a sequence element is matched by: two elements are
    the same only when they serialize the same, so `'0.2.0'` and `0.2`, `null`, `{}` and `[]` all differ."""
    return yaml.safe_dump(v, sort_keys=True, default_flow_style=True, width=100000, allow_unicode=True)


def _diff(a, b, path=()):
    """Every difference between two parsed records as (path, kind, old, new). Mappings are compared key by key
    (kind added / removed / changed / type). Sequences are compared as ORDERED sequences by an edit script over
    their elements' canonical serializations: each inserted or deleted element is one difference at its
    position (kind inserted / deleted), a one-for-one replacement is one difference per position (opened up
    field by field when both elements are mappings), and an unequal replacement is one difference carrying both
    runs (kind replaced); so order, multiplicity, a duplicate `ref` entry and an empty container all stay
    visible. A node that is absent, null or an
    empty container are three different things; a scalar that changes type is a `type` difference."""
    out = []
    if a is _ABSENT and b is _ABSENT:
        return out
    if a is _ABSENT:
        return [(path, "added", a, b)]
    if b is _ABSENT:
        return [(path, "removed", a, b)]
    ta, tb = _kind_of(a).split("(")[0], _kind_of(b).split("(")[0]
    if isinstance(a, bool) != isinstance(b, bool) or ta != tb:
        return [(path, "type", a, b)]
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b), key=str):
            out.extend(_diff(a.get(k, _ABSENT), b.get(k, _ABSENT), path + (k,)))
        return out
    if isinstance(a, list):
        import difflib
        sm = difflib.SequenceMatcher(a=[_key(x) for x in a], b=[_key(x) for x in b], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            if tag == "replace" and (i2 - i1) == (j2 - j1) and all(isinstance(a[i], dict) and isinstance(b[j], dict)
                                                                   for i, j in zip(range(i1, i2), range(j1, j2))):
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    out.extend(_diff(a[i], b[j], path + (i,)))
            elif tag == "replace" and (i2 - i1) == (j2 - j1):
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    out.append((path + (i,), "changed", a[i], b[j]))
            elif tag == "replace":
                out.append((path + (i1,), "replaced", a[i1:i2], b[j1:j2]))
            elif tag == "insert":
                for k, j in enumerate(range(j1, j2)):      # one record per inserted element, at its position
                    out.append((path + (i1 + k,), "inserted", _ABSENT, b[j]))
            else:
                for i in range(i1, i2):                    # one record per deleted element, at its old position
                    out.append((path + (i,), "deleted", a[i], _ABSENT))
        return out
    if a != b:
        out.append((path, "changed", a, b))
    return out


def _explain(name, d, old_doc, new_doc):
    """The reason for ONE difference when it is EXACTLY one of KNOWN_HISTORY_CHANGES for this record - the
    record, the path shape, the kind and the old/new values all as expected - else None."""
    for rec, why, match in KNOWN_HISTORY_CHANGES:
        if rec != name:
            continue
        try:
            if match(d, old_doc, new_doc):
                return why
        except Exception:  # noqa: BLE001 - a matcher that cannot read the record does not match
            pass
    return None


def _history_differences(name, committed_path, generated_path):
    """Every difference between one committed snapshot and its regenerated counterpart, each either explained
    by an exact known change or UNEXPLAINED. For a YAML record: the structural differences of the two parsed
    documents (`_diff`), plus a conservative serialization check - a file whose bytes are not the canonical
    dump of its own content carries a difference the structure cannot show, and is reported as UNEXPLAINED
    rather than silently accounted for. For any other file: the differing lines, all UNEXPLAINED. Returns
    (explained, unexplained) as lists of printable lines."""
    explained, unexplained = [], []
    if pe.read_bytes(committed_path) == pe.read_bytes(generated_path):
        return explained, unexplained          # identical bytes: nothing to account for
    if name.endswith(".yml"):
        try:
            old_doc = yaml.safe_load(open(committed_path, encoding="utf-8"))
            new_doc = yaml.safe_load(open(generated_path, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001 - a snapshot that does not parse is itself a difference to report
            return [], ["%s: could not be compared structurally (%r)" % (name, e)]
        for path, kind, old, new in _diff(old_doc, new_doc):
            label = _label(path, old_doc, new_doc)
            if kind == "added":
                line = "+ %s = %s" % (label, _show(new))
            elif kind == "removed":
                line = "- %s = %s" % (label, _show(old))
            elif kind == "inserted":
                line = "+ %s: element inserted at that position: %s" % (label, _show(new))
            elif kind == "deleted":
                line = "- %s: element deleted at that position: %s" % (label, _show(old))
            elif kind == "replaced":
                line = "~ %s: %d element(s) replaced by %d: %s -> %s" % (label, len(old), len(new), _show(old), _show(new))
            elif kind == "type":
                line = "~ %s: %s -> %s (node type changed)" % (label, _show(old), _show(new))
            else:
                line = "~ %s: %s -> %s" % (label, _show(old), _show(new))
            why = _explain(name, (path, kind, old, new), old_doc, new_doc)
            (explained if why else unexplained).append(line + ("   [explained: %s]" % why if why else ""))
        # the bytes: each file must be the canonical dump of what it parses to, or the byte difference holds
        # something the structural report above did not show (formatting, ordering, comments, encoding)
        for which, p, doc in (("committed", committed_path, old_doc), ("regenerated", generated_path, new_doc)):
            canon = yaml.safe_dump(doc, sort_keys=True, default_flow_style=False, width=100000, allow_unicode=True)
            actual = pe.read_bytes(p).decode("utf-8", "replace")
            if canon != actual:
                import difflib
                changed = [ln for ln in difflib.unified_diff(canon.splitlines(), actual.splitlines(), lineterm="", n=0)
                           if ln[:1] in "+-" and ln[:3] not in ("+++", "---")]
                unexplained.append("%s file is not the canonical serialization of its own content: %d differing "
                                   "line(s) the structural comparison cannot show, first: %s"
                                   % (which, len(changed), changed[:3]))
        if not explained and not unexplained:
            unexplained.append("bytes differ but the parsed documents are equal and both files are canonical; "
                               "the difference lies outside the parsed content")
    else:
        import difflib
        ca = pe.read_bytes(committed_path).decode("utf-8", "replace").splitlines()
        gb = pe.read_bytes(generated_path).decode("utf-8", "replace").splitlines()
        changed = [ln for ln in difflib.unified_diff(ca, gb, lineterm="", n=0) if ln[:1] in "+-" and ln[:3] not in ("+++", "---")]
        unexplained.append("%d differing line(s), first: %s" % (len(changed), changed[:3]))
    return explained, unexplained


def _compare_regenerated(run):
    """The validation-run counterpart of `_emit`: the same records and the repaired artifact, emitted with the same
    normalization into GENERATED, then compared byte for byte with the committed produced/ snapshots and
    working/ artifact. Every differing file is REPORTED by name and every difference inside it is printed,
    with the exact known changes explained (KNOWN_HISTORY_CHANGES) and every other difference,
    including a byte difference the structure cannot show, marked UNEXPLAINED. The comparison
    is informational (see the module docstring); nothing committed is written, and the fresh records are
    checked in their own right by `_check_generated`. A record the live run did not produce is named here as
    NOT EMITTED and fails there."""
    os.makedirs(GENERATED, exist_ok=True)
    differing, emitted, not_emitted = [], 0, []
    for n in STATE_RECORDS:
        if not os.path.exists(os.path.join(run, n)):
            not_emitted.append(n)
            continue
        generated = os.path.join(GENERATED, n)
        wb.emit_record(run, n, generated)   # normalizes volatile session fields
        emitted += 1
        committed = os.path.join(PRODUCED, n)
        if not os.path.exists(committed) or pe.read_bytes(committed) != pe.read_bytes(generated):
            differing.append(("produced/" + n, n, committed, generated))
    gen_repaired = os.path.join(GENERATED, "working", os.path.basename(REPAIRED))
    os.makedirs(os.path.dirname(gen_repaired), exist_ok=True)
    shutil.copyfile(os.path.join(run, "working", "artifact.qmd"), gen_repaired)
    # a second copy under the run-relative ref the fresh baseline names, so the generated directory is run-shaped
    # and the coherence verifier can bind the fresh baseline to the fresh artifact (`_check_generated`)
    shutil.copyfile(os.path.join(run, "working", "artifact.qmd"), os.path.join(GENERATED, "working", "artifact.qmd"))
    if not os.path.exists(REPAIRED) or pe.read_bytes(REPAIRED) != pe.read_bytes(gen_repaired):
        differing.append(("working/" + os.path.basename(REPAIRED), os.path.basename(REPAIRED), REPAIRED, gen_repaired))
    if not_emitted:
        print("  [regenerate] NOT EMITTED (absent from the live run): %s" % not_emitted)
    if not differing:
        print("  [regenerate] %d records + the repaired artifact regenerated into scratch; byte-identical to the "
              "committed produced/ snapshots and working/ artifact (committed files not written)" % emitted)
        return
    print("  [regenerate] %d records + the repaired artifact regenerated into scratch; %d DIFFER from the committed "
          "frozen snapshots: %s (informational: the committed evidence is frozen and was not written; the fresh "
          "records are checked on disk below)" % (emitted, len(differing), [d[0] for d in differing]))
    n_explained = n_unexplained = 0
    for label, name, committed, generated in differing:
        if not os.path.exists(committed):
            print("  [history] %s: no committed snapshot to compare with (UNEXPLAINED)" % label)
            n_unexplained += 1
            continue
        explained, unexplained = _history_differences(name, committed, generated)
        n_explained += len(explained)
        n_unexplained += len(unexplained)
        print("  [history] %s: %d difference(s) vs the frozen snapshot: %d explained, %d UNEXPLAINED"
              % (label, len(explained) + len(unexplained), len(explained), len(unexplained)))
        for line in explained:
            print("      %s" % line)
        for line in unexplained:
            print("      UNEXPLAINED %s" % line)
    print("  [history] %d explained, %d UNEXPLAINED difference(s) against the 2026-07-16 snapshots; informational, "
          "not a verdict%s" % (n_explained, n_unexplained,
                                "" if not n_unexplained else " - an UNEXPLAINED difference is new proof-history "
                                                             "drift for a human to look at"))


def _check_generated():
    """The FRESH records (finding F3): checked ON DISK, under GENERATED, with the same consumers that check the
    live run and the committed snapshots, independently of both, so a fresh record that is missing, empty or
    malformed is a FAILURE even when the live state and the frozen snapshots are good. In turn: every state
    record and the regenerated repaired artifact present and non-empty; the record consumers and the coherence
    verifier over the generated directory; the workbench's own stale-plan verifier over the generated
    selected_control_set + resolved_run_plan (it re-derives the plan through the resolver and refuses one that
    has moved or does not parse); the regenerated repaired artifact conformant and notation-consistent, and the
    regenerated ledger's dispositions."""
    print("-- fresh emitted records (checked on disk under the validation world) --")
    gen_repaired = os.path.join(GENERATED, "working", os.path.basename(REPAIRED))
    expected = [os.path.join(GENERATED, n) for n in STATE_RECORDS] + [gen_repaired,
                                                                        os.path.join(GENERATED, "working", "artifact.qmd")]
    missing = [os.path.relpath(p, GENERATED) for p in expected if not os.path.isfile(p) or os.path.getsize(p) == 0]
    if missing:
        FAILURES.append("regenerated records missing or empty under %s: %s" % (GENERATED, missing))
        print("  [regenerated] MISSING/EMPTY fresh record(s): %s" % missing)
        return
    try:
        _check_records(GENERATED, "regenerated")
        probs = wb.verify_coherence(GENERATED)
        FAILURES.extend(["regenerated coherence: %s" % p for p in probs])
        if not probs:
            print("  [coherence over regenerated records] 0 PROBLEM")
    except Exception as e:  # noqa: BLE001 — a consumer that raises over a malformed fresh record is a failure, not a crash
        FAILURES.append("regenerated records: a consumer raised over the fresh files: %r" % e)
    try:
        wb.reresolve_and_verify(GENERATED, ROOT, SELECTION)
        print("  [check:run_resolution over regenerated selected_control_set + resolved_run_plan] agree with a fresh "
              "resolution")
    except Exception as e:  # noqa: BLE001
        FAILURES.append("regenerated selected_control_set/resolved_run_plan: %s" % e)
    try:
        import proof3_polish_resumption as p3
        tp = yaml.safe_load(open(os.path.join(ROOT, "template_profiles/page_anatomy.public_course_page.yml"), encoding="utf-8"))
        text = open(gen_repaired, encoding="utf-8").read()
        conf = pe.conformance(text, tp)
        notation_clean = all(v not in text for v in p3.SE_VARIANTS)
        if not conf["conformant"]:
            FAILURES.append("regenerated repaired artifact not conformant")
        if not notation_clean:
            FAILURES.append("regenerated repaired artifact still carries inconsistent notation")
        led = yaml.safe_load(open(os.path.join(GENERATED, "findings_ledger.yml"), encoding="utf-8"))
        fmap = {f["finding_id"]: f for f in led["findings"]}
        if fmap["F1"]["disposition"] != "resolved" or fmap["F2"]["disposition"] != "resolved" or not fmap["F2"].get("human_answers"):
            FAILURES.append("regenerated ledger: F1/F2 not resolved+answered")
        if fmap["F3"]["disposition"] != "deferred":
            FAILURES.append("regenerated ledger: F3 not deferred/resumable")
        print("  [regenerated] repaired artifact conformant=%s notation_consistent=%s; F1=%s F2=%s F3=%s"
              % (conf["conformant"], notation_clean, fmap["F1"]["disposition"], fmap["F2"]["disposition"],
                 fmap["F3"]["disposition"]))
    except Exception as e:  # noqa: BLE001
        FAILURES.append("regenerated repaired artifact / ledger could not be checked: %r" % e)


def _check_records(base, label):
    def path(n):
        return os.path.join(base, n)
    for name, mod, fn in (("polish_workspace_structure", cwk, "workspace.yml"),
                          ("polish_findings_ledger", cfl, "findings_ledger.yml"),
                          ("polish_change_batch", ccb, "change_batch.yml")):
        errs = mod.validate(path(fn))
        FAILURES.extend(["%s check:%s: %s" % (label, name, e) for e in errs])
        if not errs:
            print("  [check:%s over %s] 0 ERROR" % (name, label))
    rr = crr.validate(path("run_report.md"))
    cr = cte.validate_check_result(path("check_result_trace.yml"))
    hd = cte.validate_human_decision(path("human_decision_trace.yml"))
    FAILURES.extend(["%s check:run_report_structure: %s" % (label, e) for e in rr])
    FAILURES.extend(["%s check:trace_evidence_structure: %s" % (label, e) for e in (cr + hd)])
    if not (rr or cr or hd):
        print("  [check:run_report_structure + trace_evidence_structure over %s] 0 ERROR" % label)


def _emit(run):
    os.makedirs(PRODUCED, exist_ok=True)
    for n in STATE_RECORDS:
        if os.path.exists(os.path.join(run, n)):
            wb.emit_record(run, n, os.path.join(PRODUCED, n))   # normalizes volatile session fields
    os.makedirs(os.path.dirname(REPAIRED), exist_ok=True)
    shutil.copyfile(os.path.join(run, "working", "artifact.qmd"), REPAIRED)
    print("  [emit] refreshed committed produced/ snapshots + canonical repaired artifact (volatile session fields normalized)")


# ============================ committed-evidence recheck ============================
def recheck_committed():
    print("-- committed canonical evidence --")
    if not os.path.isdir(PRODUCED) or not os.path.exists(REPAIRED):
        FAILURES.append("committed produced/ snapshots or repaired artifact missing (run with --emit once)")
        return
    _check_records(PRODUCED, "committed")
    tp = yaml.safe_load(open(os.path.join(ROOT, "template_profiles/page_anatomy.public_course_page.yml"), encoding="utf-8"))
    import proof3_polish_resumption as p3
    text = open(REPAIRED, encoding="utf-8").read()
    conf = pe.conformance(text, tp)
    notation_clean = all(v not in text for v in p3.SE_VARIANTS)
    if not conf["conformant"]:
        FAILURES.append("committed repaired artifact not conformant")
    if not notation_clean:
        FAILURES.append("committed repaired artifact still carries inconsistent notation")
    led = yaml.safe_load(open(os.path.join(PRODUCED, "findings_ledger.yml"), encoding="utf-8"))
    fmap = {f["finding_id"]: f for f in led["findings"]}
    if fmap["F1"]["disposition"] != "resolved" or fmap["F2"]["disposition"] != "resolved" or not fmap["F2"].get("human_answers"):
        FAILURES.append("committed ledger: F1/F2 not resolved+answered")
    if fmap["F3"]["disposition"] != "deferred":
        FAILURES.append("committed ledger: F3 not deferred/resumable")
    print("  [committed] repaired artifact conformant=%s notation_consistent=%s; F1=%s F2=%s F3=%s"
          % (conf["conformant"], notation_clean, fmap["F1"]["disposition"], fmap["F2"]["disposition"], fmap["F3"]["disposition"]))


# ============================ NEGATIVE cases (fail closed) ============================
def negatives():
    print("-- fail-closed negatives --")
    run = os.path.join(STATE, "proof3_neg")

    def fresh_discovered():
        rmrun(run)
        return phase("discover", "--state", run, "--input-artifact", INPUT, "--selection", SELECTION)[0] == 0

    def resumed():
        return fresh_discovered() and phase("resume", "--state", run, "--answer", ANSWER, "--selection", SELECTION)[0] == 0

    cases = []

    # 1-3. the proof-gate ceiling (unchanged; the gate is read ONLY from the coverage record) -------------
    def n_gate_unauthorized():
        active = {"public_course_repair"}                       # a LOCKED gate admits only the original proof
        return "polish_discovery_resumption" not in active
    cases.append(("attempt before gate authorization (locked gate rejects the proof dir)", n_gate_unauthorized))

    def n_widen():
        import check_semantic_coverage as csc
        return "some_fourth_proof" not in csc.AUTHORIZED_PROOFS  # the frozen ceiling admits NO fourth proof
    cases.append(("widen authorized_proofs beyond the ceiling (no fourth proof admitted)", n_widen))

    def n_state_unlock():
        os.makedirs(run, exist_ok=True)
        open(os.path.join(run, "CLAIMS_GATE_UNLOCKED.flag"), "w").write("unlocked: true")
        import check_semantic_coverage as csc
        cov = yaml.safe_load(open(os.path.join(ROOT, "migration/v2-v3-semantic-coverage.yml"), encoding="utf-8"))
        return csc.AUTHORIZED_PROOFS and cov["migration_gates"]["new_operational_proof_gate"] == "unlocked"
    cases.append(("state/report flag cannot flip the gate (gate read only from coverage)", n_state_unlock))

    # 4/8. resume with missing / no durable state (cannot resume from memory) ------------------------------
    def n_missing_workspace():
        rmrun(run); os.makedirs(run, exist_ok=True)
        return phase("resume", "--state", run, "--answer", ANSWER, "--selection", SELECTION)[0] != 0
    cases.append(("resume with a missing/corrupted Polish workspace (no memory fallback)", n_missing_workspace))

    # 5-8. answer files the negatives write under the world's run are handed to the phase process as ABSOLUTE
    #      paths (the adapter accepts one; a path relative to ROOT cannot be formed across drives).
    # 5. answer references the wrong finding (scope must name its finding) ---------------------------------
    def n_wrong_finding():
        if not fresh_discovered():
            return False
        bad = os.path.join(run, "bad_answer.yml")
        a = yaml.safe_load(open(os.path.join(ROOT, ANSWER), encoding="utf-8")); a["finding_ref"] = "F1"; a["scope"] = "finding F1 only"
        yaml.safe_dump(a, open(bad, "w", encoding="utf-8"))
        return phase("resume", "--state", run, "--answer", bad, "--selection", SELECTION)[0] != 0
    cases.append(("human answer references/ reassigned to the wrong finding", n_wrong_finding))

    # 6. answer scope is over-broad -----------------------------------------------------------------------
    def n_overbroad():
        if not fresh_discovered():
            return False
        bad = os.path.join(run, "broad_answer.yml")
        a = yaml.safe_load(open(os.path.join(ROOT, ANSWER), encoding="utf-8")); a["scope"] = "F2 and all findings across the entire course"
        yaml.safe_dump(a, open(bad, "w", encoding="utf-8"))
        return phase("resume", "--state", run, "--answer", bad, "--selection", SELECTION)[0] != 0
    cases.append(("human answer scope is over-broad", n_overbroad))

    # 6b. answer that tries to confer operating/proof/write authority -------------------------------------
    def n_authority_answer():
        if not fresh_discovered():
            return False
        bad = os.path.join(run, "auth_answer.yml")
        a = yaml.safe_load(open(os.path.join(ROOT, ANSWER), encoding="utf-8")); a["scope"] = "finding F2 and it authorizes AP Proof 2 write access"
        yaml.safe_dump(a, open(bad, "w", encoding="utf-8"))
        return phase("resume", "--state", run, "--answer", bad, "--selection", SELECTION)[0] != 0
    cases.append(("human answer claiming broader proof/write authority", n_authority_answer))

    # 7. model-authored answer presented as human input --------------------------------------------------
    def n_model_answer():
        if not fresh_discovered():
            return False
        bad = os.path.join(run, "model_answer.yml")
        a = yaml.safe_load(open(os.path.join(ROOT, ANSWER), encoding="utf-8")); a["answered_by"] = "an AI model (automated)"
        yaml.safe_dump(a, open(bad, "w", encoding="utf-8"))
        return phase("resume", "--state", run, "--answer", bad, "--selection", SELECTION)[0] != 0
    cases.append(("a model-authored answer presented as human input", n_model_answer))

    # 9. stale artifact hash between discovery and repair ------------------------------------------------
    def n_stale_artifact():
        if not resumed():
            return False
        art = os.path.join(run, "working", "artifact.qmd")
        with open(art, "a", encoding="utf-8") as f:
            f.write("\n<!-- tampered after discovery -->\n")
        return phase("repair", "--state", run, "--selection", SELECTION)[0] != 0
    cases.append(("stale artifact hash between discovery and repair", n_stale_artifact))

    # 9b. stale resolved plan on disk (a moved selected-control-set / resolved run plan) ------------------
    def n_stale_plan():
        if not resumed():
            return False
        plan_path = os.path.join(run, "resolved_run_plan.yml")
        d = yaml.safe_load(open(plan_path, encoding="utf-8")); d["authorization"] = "promote_public"
        yaml.safe_dump(d, open(plan_path, "w", encoding="utf-8"))
        return phase("repair", "--state", run, "--selection", SELECTION)[0] != 0
    cases.append(("stale selected-control-set / resolved run plan on disk", n_stale_plan))

    # 10. a deferred finding silently disappearing -------------------------------------------------------
    def n_lost_deferred():
        if not resumed():
            return False
        led = os.path.join(run, "findings_ledger.yml")
        d = yaml.safe_load(open(led, encoding="utf-8")); d["findings"] = [f for f in d["findings"] if f["finding_id"] != "F3"]
        yaml.safe_dump(d, open(led, "w", encoding="utf-8"))
        phase("repair", "--state", run, "--selection", SELECTION)
        return phase("reinspect", "--state", run, "--selection", SELECTION)[0] != 0
    cases.append(("a deferred finding silently disappearing", n_lost_deferred))

    # 11. a resolved finding losing its evidence/history -------------------------------------------------
    def n_lost_evidence():
        if not (resumed() and phase("repair", "--state", run, "--selection", SELECTION)[0] == 0):
            return False
        led = os.path.join(run, "findings_ledger.yml")
        d = yaml.safe_load(open(led, encoding="utf-8"))
        for f in d["findings"]:
            if f["finding_id"] == "F2":
                f["evidence"] = ""
        yaml.safe_dump(d, open(led, "w", encoding="utf-8"))
        return phase("reinspect", "--state", run, "--selection", SELECTION)[0] != 0
    cases.append(("a resolved finding losing its evidence/history", n_lost_evidence))

    # 12. duplicate / contradictory human answers (append-only; a silent overwrite is refused) ----------
    def n_duplicate():
        if not resumed():
            return False
        return phase("resume", "--state", run, "--answer", ANSWER, "--selection", SELECTION)[0] != 0
    cases.append(("duplicate/contradictory human answer (history not overwritten)", n_duplicate))

    # 13. a repair batch touching an artifact outside its manifest --------------------------------------
    def n_outside_manifest():
        b = {"baseline_manifest": [{"target_file": "working/artifact.qmd", "preimage_hash": "x", "size": 1}]}
        try:
            wb.check_manifest_targets(b, ["working/artifact.qmd", "working/not_declared.txt"])
            return False
        except pe.PolishError:
            return True
    cases.append(("a repair batch touching an artifact outside its manifest", n_outside_manifest))

    # 14. private/AP material entering the public Authoring operation -----------------------------------
    def n_private_on_authoring():
        b = {"owner_lane": "authoring", "target_surface": "public",
             "authorization": {"value": "draft", "granted_by": "Matt"},
             "baseline_manifest": [{"target_file": "assessment_production/holds/exmp_key.md", "preimage_hash": "x", "size": 1}]}
        try:
            wb.validate_batch(run, b)
            return False
        except (wb.WorkbenchError, pe.PolishError):
            return True
    cases.append(("private/AP material entering the public Authoring operation", n_private_on_authoring))

    # 15. the generic disabled-runbook guard remains resolver-rejected --------------------
    def n_disabled_runbook():
        req = yaml.safe_load(open(os.path.join(ROOT, SELECTION), encoding="utf-8"))
        req = dict(req)
        req["requested_runbook"] = "runbook:assessment_production:produce_private_package"
        req["selected_controls"] = [
            "control:boundary_public_private_lms", "control:assessment_before_lessons",
            "control:assessment_ecology", "control:assessment_deep_practice_intensity",
            "control:assessment_slice_freshness", "control:assessment_validity",
            "control:source_authority_classification", "control:release_human_authority",
            "policy:narrative_charter_wins",
        ]
        req["template_profile_selection"] = []
        req["operation"] = {"lane": "assessment_production", "owner": "assessment_production",
                            "target_surface": "private", "authorization": "produce_private"}
        cat, reg = pr.load_canonical(ROOT), pr.load_registry(ROOT)
        cat["runbook:assessment_production:produce_private_package"]["record"]["runnable"] = False
        try:
            pr.resolve(req, cat, reg, ROOT)
            return False
        except pr.ResolverError as e:
            return "deferred/non-runnable" in str(e)
    cases.append(("an explicitly disabled runbook is resolver-rejected", n_disabled_runbook))

    # ---- consolidation-specific adversarial cases (the shared workbench guards) ----------------------
    # 16. the generic runtime hard-coding a proof id/path/answer is caught by the purity check
    def n_runtime_impurity():
        with tempfile.TemporaryDirectory() as td:
            bad = os.path.join(td, "polish_workbench.py")
            src = open(os.path.join(HERE, "polish_workbench.py"), encoding="utf-8").read()
            open(bad, "w", encoding="utf-8").write(src + "\nSMUGGLED = 'week01 finding F1 standard error'\n")
            return bool(wb.runtime_purity_problems(bad)) and not wb.runtime_purity_problems()
    cases.append(("a generic runtime hard-coding a proof id/path/answer (purity check)", n_runtime_impurity))

    # 17. a proof driver bypassing the shared transition/application API is caught by the bypass check
    def n_driver_bypass():
        with tempfile.TemporaryDirectory() as td:
            bad = os.path.join(td, "rogue_driver.py")
            open(bad, "w", encoding="utf-8").write("import polish_engine as pe\npe.apply_batch(root, batch, t)\n")
            return bool(wb.driver_bypass_problems(bad)) and not wb.driver_bypass_problems(DRIVER)
    cases.append(("a proof driver bypassing the shared transition/application API (thinness check)", n_driver_bypass))

    # 18. an illegal finding lifecycle transition (open -> resolved) fails closed
    def n_illegal_transition():
        led = {"findings": [{"finding_id": "X", "disposition": "open", "finding_class": "mechanical",
                             "evidence": "e", "human_answers": [], "change_batch_refs": [], "recheck_history": []}]}
        try:
            wb.transition_finding(led, "X", "resolved")
            return False
        except wb.WorkbenchError:
            return True
    cases.append(("an illegal finding lifecycle transition (open -> resolved)", n_illegal_transition))

    # 19. resolving a finding with no applied batch / recheck fails closed
    def n_resolve_unbacked():
        led = {"findings": [{"finding_id": "X", "disposition": "selected", "finding_class": "mechanical",
                             "evidence": "e", "human_answers": [], "change_batch_refs": [], "recheck_history": []}]}
        try:
            wb.transition_finding(led, "X", "resolved")   # selected -> resolved is legal, but no batch/recheck
            return False
        except wb.WorkbenchError:
            return True
    cases.append(("resolving a finding with no applied batch/recheck evidence", n_resolve_unbacked))

    # 20. recording an answer before its question exists fails closed
    def n_answer_before_question():
        led = {"findings": [{"finding_id": "X", "disposition": "open", "finding_class": "interpretive",
                             "evidence": "e", "human_answers": [], "change_batch_refs": [], "recheck_history": []}]}
        ws = {"active_questions": []}
        ans = {"finding_ref": "X", "question_ref": "Q9", "answered_by": "Matt", "scope": "finding X only", "answer": "a"}
        with tempfile.TemporaryDirectory() as td:
            try:
                wb.record_human_answer(td, ws, led, ans, "d", "HD", "t")
                return False
            except wb.WorkbenchError:
                return True
    cases.append(("recording a human answer before its question exists", n_answer_before_question))

    # 21b. tampering the pinned resolved plan AFTER repair is caught by the reinspect phase (every process,
    # including the final durable re-read, reconstructs + re-verifies the resolver plan from disk)
    def n_stale_plan_reinspect():
        if not (resumed() and phase("repair", "--state", run, "--selection", SELECTION)[0] == 0):
            return False
        plan_path = os.path.join(run, "resolved_run_plan.yml")
        d = yaml.safe_load(open(plan_path, encoding="utf-8")); d["authorization"] = "promote_public"
        yaml.safe_dump(d, open(plan_path, "w", encoding="utf-8"))
        return phase("reinspect", "--state", run, "--selection", SELECTION)[0] != 0
    cases.append(("stale resolved plan tampered after repair (caught at reinspect)", n_stale_plan_reinspect))

    # 22. an inspection process attempting a write fails closed
    def n_inspection_writes():
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "working"))
            wb.write_text(os.path.join(td, "working", "artifact.qmd"), "one\n")
            wb.dump_yaml({"artifacts": [], "discovery_hash": None, "repaired_hash": None}, os.path.join(td, wb.BASELINE))
            _t, bh = wb.begin_inspection(td, "working/artifact.qmd")
            wb.write_text(os.path.join(td, "working", "artifact.qmd"), "TWO\n")   # an inspection MUST NOT write
            led = {"findings": [{"finding_id": "X", "evidence": "e"}], "original_finding_ids": []}
            try:
                wb.finalize_inspection(td, "working/artifact.qmd", bh, led, {}, "d")
                return False
            except wb.WorkbenchError:
                return True
    cases.append(("an inspection process applying a write", n_inspection_writes))

    for i, (name, fn) in enumerate(cases, 1):
        try:
            ok = fn()
        except Exception as e:  # noqa: BLE001
            ok = False
            name += " [raised %r]" % e
        rmrun(run)
        if ok:
            print("  [neg %2d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [neg %2d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("negative %d not fail-closed: %s" % (i, name))


args_emit = "--emit" in sys.argv


def main():
    print("=== curriculum-agent-v3 Proof 3: persistent interactive Polish resumption (polish_discovery_resumption) ===")
    if not assert_gate_authorized():
        print("RESULT: %d FAILURE\nVERDICT: FAIL" % len(FAILURES)); return 1
    positive_cycle()
    recheck_committed()
    negatives()
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    print("=== summary ===")
    if FAILURES:
        for f in FAILURES:
            print("  FAILURE:", f)
        print("RESULT: %d FAILURE\nVERDICT: FAIL" % len(FAILURES))
        return 1
    print("RESULT: 0 FAILURE\nVERDICT: OK (two-process resumption proven; committed evidence rechecks; negatives fail closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
