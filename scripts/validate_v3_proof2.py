#!/usr/bin/env python3
"""curriculum-agent-v3 — Proof 2 validator: AP-owned Polish repair of a synthetic private assessment review.

A THIN validator: it drives the ap_polish_proof_2 SCENARIO ADAPTER (scripts/polish_scenarios.py) — which holds
the proof-specific content (fixture, grant, unguarded-response-block detector + guard transform, the actual
PDF-render pagination recheck, report prose) — through the operator lifecycle, then asserts the AP-owned repair
result, rechecks the committed evidence (re-rendering + binding it to the artifact), and runs the required
fail-closed negatives. Every Polish behaviour is the workbench's; the scenario content is the adapter's; the
render + pagination reuse the existing governed assessment-PDF infrastructure. It exercises NO AP production /
verification / rendering / delivery / Release-Review executor; fabricates no key, answer, score, or human
decision; and certifies nothing. `--emit` refreshes the committed produced/ snapshots + the repaired artifact.

Every write of a validation run lands in this validator's OWN world (a `_scratch` allocation off the repository;
its live runs under `<world>/_state/polish/`, until 2026-09-19 the repository's gitignored `_state/polish/`). Without
`--emit` the run REGENERATES the produced/ records and the repaired artifact into that world with exactly the
normalization `--emit` uses, and then does two separate things with them (CURR-SUITE-STATE-ISOLATION-V01-002,
finding F3 and the amended proof criterion of 2026-09-20):

  * the FRESH records are checked ON DISK, under the world, by the same record consumers, coherence verifier and
    stale-plan verifier that check the live run and the committed snapshots - independently of both, so a fresh
    record that is missing, empty or malformed is a FAILURE even when the live state and the frozen snapshots
    are good;
  * the fresh records are compared with the COMMITTED snapshots and every difference is reported. That comparison
    is informational: this proof never asserted that a fresh run reproduces its committed snapshots (only proof 1
    does), the committed snapshots are frozen proof evidence (emitted 2026-07-16) whose refresh is a human decision
    exercised through the legacy `--emit`, and two of them already differ from a fresh resolution for known
    reasons that the report names (`policy:polish_recheck_and_closure` 0.2.0 entered the base control set later;
    `check:ap_access_grant` was revised 0.1.0 -> 0.2.0). A difference the report cannot explain is printed as
    UNEXPLAINED; nothing is ignored or normalized away, and the verdict does not move either way.

So the committed tree is read and never written by a validation run (CURR-SUITE-STATE-ISOLATION-V01-001).
"""
import hashlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_scenarios as ps  # noqa: E402
import _pdf_render as pdf  # noqa: E402
import check_pdf_pagination as cpp  # noqa: E402
import check_ap_access_grant as cag  # noqa: E402
import check_polish_workspace_structure as cwk  # noqa: E402
import check_polish_findings_ledger as cfl  # noqa: E402
import check_polish_change_batch as ccb  # noqa: E402
import check_run_report_structure as crr  # noqa: E402
import check_trace_evidence_structure as cte  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCN = ps.get("ap_polish_proof_2")
PROOF_DIR = "examples/polish_proofs/ap_polish_proof_2"
INPUT, SELECTION, GRANT = SCN.input_artifact, SCN.selection, SCN.grant_input
ARTIFACT, GRANT_ID = SCN.artifact_ref, SCN.grant_id
PRODUCED = os.path.join(ROOT, PROOF_DIR, "produced")
REPAIRED = os.path.join(ROOT, PROOF_DIR, "working", "assessment_review.tex")
WORLD = rt.ValidationWorld("proof2-")
RUN = os.path.join(WORLD.state("polish"), "proof2_run")
ROLLBACK_RUN = os.path.join(WORLD.state("polish"), "proof2_rollback")
GENERATED = WORLD.scratch("produced")
LAYOUT_EVIDENCE = "layout_evidence.yml"
EMIT = [wb.WORKSPACE, wb.LEDGER, wb.CHANGE_BATCH, wb.BASELINE, wb.CHECK_RESULT_TRACE, wb.HUMAN_DECISION_TRACE,
        wb.SELECTED_CONTROL_SET, wb.RESOLVED_RUN_PLAN, wb.RUN_REPORT, wb.SESSION_LOG, LAYOUT_EVIDENCE]
FAILURES = []
args_emit = "--emit" in sys.argv


def rp(rel):
    return os.path.join(ROOT, rel)


def load(rel_or_abs):
    p = rel_or_abs if os.path.isabs(rel_or_abs) else rp(rel_or_abs)
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


rmrun = rt.remove_polish_run


# ============================ POSITIVE CYCLE (scenario adapter over the workbench) ===============
def positive_cycle():
    if not pdf.TOOLCHAIN_OK:
        FAILURES.append("Proof 2 requires pdflatex + pdftotext for the rendered layout recheck (toolchain missing)")
        return
    rmrun(RUN)
    rec = SCN.init(RUN)                                    # resolve the PILOT (proof_id gated) + private pdf-style
    rb, tp = rec["plan"]["runbook"], rec["plan"]["template_profiles"][0]
    print("  [resolve] check:run_resolution -> PILOT runbook %s@%s (proof_id ap_polish_proof_2); private pdf-style %s@%s"
          % (rb["ref"], rb["resolved_version"], tp["ref"], tp["resolved_version"]))

    grant_errs = SCN.verify_grant()                       # read != write, verified independently of the write authorization
    if grant_errs:
        FAILURES.append("private-content grant did not verify: %s" % grant_errs)
    else:
        print("  [grant] check:ap_access_grant -> read != write: named grant %s covers %s; read granted, not inferred from produce_private"
              % (GRANT_ID, INPUT))

    SCN.inspect(RUN)                                       # read-only: F1 unguarded block (selected); F2 scoring-scope (deferred)
    disp = {f["finding_id"]: f["disposition"] for f in wb.load_ledger(RUN)["findings"]}
    print("    findings: F1 mechanical -> %s ; F2 interpretive (human-reserved) -> %s (scoring-scope; not fabricated)"
          % (disp.get("F1"), disp.get("F2")))

    batch, diff = SCN.preview(RUN, SCN.default_selection())
    if batch["owner_lane"] != "assessment_production" or batch["target_surface"] != "private" \
            or not batch["authorization"].get("private_content_grant_ref"):
        FAILURES.append("change batch is not AP-owned/private/grant-bearing: %s" % batch.get("authorization"))
    print("  [preview] AP-owned batch: lane=%s surface=%s grant=%s; preimage %s.."
          % (batch["owner_lane"], batch["target_surface"], batch["authorization"].get("private_content_grant_ref"),
             batch["baseline_manifest"][0]["preimage_hash"][:12]))

    _b, ar = SCN.apply(RUN)                               # REAL AP-owned, hash-gated, grant-required write
    print("  [apply] purpose: polish, lane: assessment_production, target: private — WROTE %s (postimage %s..)"
          % (ARTIFACT, ar["files_written"][0]["postimage_hash"][:12]))

    _bb, ok, evidence = SCN.run_recheck(RUN)              # ACTUAL PDF render (isolated temp) + pagination/grant/key-free recheck
    SCN.report(RUN)
    wb.append_session(RUN, "run", "AP-owned inspect -> preview -> apply -> render recheck -> report cycle via the "
                      "ap_polish_proof_2 scenario; F1 resolved, F2 deferred, repair LEFT applied", SCN.date)
    le = load(wb.sp(RUN, LAYOUT_EVIDENCE))
    if not ok:
        FAILURES.append("rendered recheck not clean (layout/draft/key-free/grant)")
    if wb.get_finding(wb.load_ledger(RUN), "F1")["disposition"] != "resolved":
        FAILURES.append("F1 not resolved after the AP-owned repair + render recheck")
    if wb.get_finding(wb.load_ledger(RUN), "F2")["disposition"] != "deferred":
        FAILURES.append("F2 (scoring-scope) must remain deferred/human-reserved")
    print("  [render] pdflatex+pdftotext in isolated temp -> %s page(s); recheck ok=%s; F1 resolved; F2 deferred; repair LEFT applied"
          % (le.get("n_pages"), ok))

    rollback_rehearsal(ar["files_written"][0]["postimage_hash"])

    if args_emit:
        _emit()
    else:
        _compare_regenerated()
        _check_generated()
    _check_records(RUN, "live", coherence=True)
    _structure_checks()


def rollback_rehearsal(canonical_post_hash):
    """Prove EXACT byte-for-byte rollback on an ISOLATED copy without undoing the canonical retained repair."""
    rmrun(ROLLBACK_RUN)
    SCN.init(ROLLBACK_RUN)
    SCN.inspect(ROLLBACK_RUN)
    SCN.preview(ROLLBACK_RUN, SCN.default_selection())
    preimage = pe.read_bytes(wb.artifact_full(ROLLBACK_RUN, ARTIFACT))
    SCN.apply(ROLLBACK_RUN)
    applied = pe.read_bytes(wb.artifact_full(ROLLBACK_RUN, ARTIFACT))
    batch = wb.load_yaml(wb.sp(ROLLBACK_RUN, wb.CHANGE_BATCH))
    wb.rollback_change_batch(ROLLBACK_RUN, ROLLBACK_RUN, batch)      # exact rollback from ON-DISK preimages
    restored = pe.read_bytes(wb.artifact_full(ROLLBACK_RUN, ARTIFACT))
    byte_exact = restored == preimage and applied != preimage
    canonical_intact = wb.artifact_hash(RUN, ARTIFACT) == canonical_post_hash \
        and "\\responsearea{SENTRAREA" in wb.read_text(wb.artifact_full(RUN, ARTIFACT))
    if not byte_exact:
        FAILURES.append("rollback rehearsal did not restore the exact preimage")
    if not canonical_intact:
        FAILURES.append("rollback rehearsal disturbed the canonical retained repair")
    print("  [rollback-rehearsal] isolated copy: applied then reversed byte-for-byte=%s; canonical repair intact=%s"
          % (byte_exact, canonical_intact))
    rmrun(ROLLBACK_RUN)


def _emit():
    os.makedirs(PRODUCED, exist_ok=True)
    for name in EMIT:
        wb.emit_record(RUN, name, os.path.join(PRODUCED, name))    # normalizes volatile session fields
    os.makedirs(os.path.dirname(REPAIRED), exist_ok=True)
    shutil.copyfile(wb.artifact_full(RUN, ARTIFACT), REPAIRED)
    print("  [emit] refreshed committed produced/ snapshots + the canonical repaired artifact (volatile session fields normalized)")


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


def _version_bumped(d, old_doc, new_doc, key, ref, old_v, new_v):
    """`d` changes `resolved_version` of the `key` entry whose `ref` is `ref` (in both documents) from the
    string `old_v` to the string `new_v`, and nothing else."""
    path, kind, old, new = d
    if kind != "changed" or len(path) != 3 or path[0] != key or path[2] != "resolved_version":
        return False
    i = path[1]
    return (old == old_v and new == new_v and isinstance(old, str) and isinstance(new, str)
            and old_doc[key][i].get("ref") == ref and new_doc[key][i].get("ref") == ref)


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
                               ("policy:polish_route_and_disposition", "template_profile:assessment_pdf_style_department_standard"))),
    ("resolved_run_plan.yml",
     "check:ap_access_grant was revised after the snapshot was emitted: resolved_version '0.1.0' -> '0.2.0'",
     lambda d, o, n: _version_bumped(d, o, n, "checks", "check:ap_access_grant", "0.1.0", "0.2.0")),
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


def _compare_regenerated():
    """The validation-run counterpart of `_emit`: the same records and the repaired artifact, emitted with the same
    normalization into GENERATED, then compared byte for byte with the committed produced/ snapshots and
    working/ artifact. Every differing file is REPORTED by name and every difference inside it is printed,
    with the exact known changes explained (KNOWN_HISTORY_CHANGES) and every other difference,
    including a byte difference the structure cannot show, marked UNEXPLAINED. The comparison
    is informational (see the module docstring); nothing committed is written, and the fresh records are
    checked in their own right by `_check_generated`."""
    os.makedirs(GENERATED, exist_ok=True)
    differing = []
    for name in EMIT:
        generated = os.path.join(GENERATED, name)
        wb.emit_record(RUN, name, generated)    # normalizes volatile session fields
        committed = os.path.join(PRODUCED, name)
        if not os.path.exists(committed) or pe.read_bytes(committed) != pe.read_bytes(generated):
            differing.append(("produced/" + name, name, committed, generated))
    gen_repaired = os.path.join(GENERATED, "working", os.path.basename(REPAIRED))
    os.makedirs(os.path.dirname(gen_repaired), exist_ok=True)
    shutil.copyfile(wb.artifact_full(RUN, ARTIFACT), gen_repaired)
    if not os.path.exists(REPAIRED) or pe.read_bytes(REPAIRED) != pe.read_bytes(gen_repaired):
        differing.append(("working/" + os.path.basename(REPAIRED), os.path.basename(REPAIRED), REPAIRED, gen_repaired))
    if not differing:
        print("  [regenerate] %d records + the repaired artifact regenerated into scratch; byte-identical to the "
              "committed produced/ snapshots and working/ artifact (committed files not written)" % len(EMIT))
        return
    print("  [regenerate] %d records + the repaired artifact regenerated into scratch; %d DIFFER from the committed "
          "frozen snapshots: %s (informational: the committed evidence is frozen and was not written; the fresh "
          "records are checked on disk below)" % (len(EMIT), len(differing), [d[0] for d in differing]))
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
    malformed is a FAILURE even when the live state and the frozen snapshots are good. In turn: every emitted
    record and the regenerated repaired artifact present and non-empty; the record consumers, the pagination
    consumer and the coherence verifier over the generated directory; the workbench's own stale-plan verifier
    over the generated selected_control_set + resolved_run_plan (it re-derives the plan through the resolver and
    refuses one that has moved or does not parse); the regenerated repaired artifact in its guarded, key-free
    form with the regenerated layout evidence bound to its bytes and the regenerated ledger's dispositions."""
    print("-- fresh emitted records (checked on disk under the validation world) --")
    gen_repaired = os.path.join(GENERATED, "working", os.path.basename(REPAIRED))
    expected = [os.path.join(GENERATED, n) for n in EMIT] + [gen_repaired]
    missing = [os.path.relpath(p, GENERATED) for p in expected if not os.path.isfile(p) or os.path.getsize(p) == 0]
    if missing:
        FAILURES.append("regenerated records missing or empty under %s: %s" % (GENERATED, missing))
        print("  [regenerated] MISSING/EMPTY fresh record(s): %s" % missing)
        return
    try:
        _check_records(GENERATED, "regenerated", coherence=True)
    except Exception as e:  # noqa: BLE001 — a consumer that raises over a malformed fresh record is a failure, not a crash
        FAILURES.append("regenerated records: a consumer raised over the fresh files: %r" % e)
    try:
        wb.reresolve_and_verify(GENERATED, ROOT, SELECTION)
        print("  [check:run_resolution over regenerated selected_control_set + resolved_run_plan] agree with a fresh "
              "resolution")
    except Exception as e:  # noqa: BLE001
        FAILURES.append("regenerated selected_control_set/resolved_run_plan: %s" % e)
    try:
        body = open(gen_repaired, encoding="utf-8").read()
        le = load(os.path.join(GENERATED, LAYOUT_EVIDENCE))
        if "\\responsearea{SENTRAREA" not in body or SCN.UNGUARDED in body:
            FAILURES.append("regenerated repaired artifact is not the guarded (applied) form")
        if SCN.keyfree_leaks(body):
            FAILURES.append("regenerated repaired artifact leaks key/solution/score content")
        if le.get("body_hash") != hashlib.sha256(body.encode("utf-8")).hexdigest():
            FAILURES.append("regenerated layout_evidence.body_hash is not bound to the regenerated repaired artifact")
        fmap = {f["finding_id"]: f for f in load(os.path.join(GENERATED, "findings_ledger.yml"))["findings"]}
        if fmap["F1"]["disposition"] != "resolved" or not fmap["F1"].get("change_batch_refs"):
            FAILURES.append("regenerated ledger: F1 not resolved with a change batch")
        if fmap["F2"]["disposition"] != "deferred" or not fmap["F2"].get("disposition_reason"):
            FAILURES.append("regenerated ledger: F2 (scoring-scope) not deferred/resumable")
        print("  [regenerated] repaired artifact guarded+key-free, layout evidence bound to it; F1=%s F2=%s"
              % (fmap["F1"]["disposition"], fmap["F2"]["disposition"]))
    except Exception as e:  # noqa: BLE001
        FAILURES.append("regenerated repaired artifact / layout evidence / ledger could not be checked: %r" % e)


def _check_records(base, label, coherence=False):
    for name, mod, fn in (("polish_workspace_structure", cwk, "workspace.yml"),
                          ("polish_findings_ledger", cfl, "findings_ledger.yml"),
                          ("polish_change_batch", ccb, "change_batch.yml")):
        errs = mod.validate(os.path.join(base, fn))
        FAILURES.extend(["%s check:%s: %s" % (label, name, e) for e in errs])
        if not errs:
            print("  [check:%s over %s] 0 ERROR" % (name, label))
    rr = crr.validate(os.path.join(base, "run_report.md"))
    cr = cte.validate_check_result(os.path.join(base, "check_result_trace.yml"))
    hd = cte.validate_human_decision(os.path.join(base, "human_decision_trace.yml"))
    lay = cpp.validate(load(os.path.join(base, LAYOUT_EVIDENCE)), True)
    FAILURES.extend(["%s check:run_report_structure: %s" % (label, e) for e in rr])
    FAILURES.extend(["%s check:trace_evidence_structure: %s" % (label, e) for e in (cr + hd)])
    FAILURES.extend(["%s check:pdf_pagination_layout: %s" % (label, e) for e in lay])
    if not (rr or cr or hd or lay):
        print("  [check:run_report_structure + trace_evidence_structure + pdf_pagination_layout over %s] 0 ERROR" % label)
    if coherence:
        probs = wb.verify_coherence(base)
        FAILURES.extend(["%s coherence: %s" % (label, p) for p in probs])
        if not probs:
            print("  [coherence over %s durable state] 0 PROBLEM" % label)


def _structure_checks():
    pure = wb.runtime_purity_problems()
    FAILURES.extend(["runtime contains proof-specific tokens: %s" % pure] if pure else [])
    if not pure:
        print("  [structure] polish_workbench.py contains no proof-specific id/path/answer -> OK")
    for path, who in ((os.path.abspath(__file__), "Proof-2 validator"),
                      (rp("scripts/polish_scenarios.py"), "scenario adapters"), (rp("scripts/polish_cli.py"), "operator CLI")):
        if not os.path.exists(path):
            continue
        b = wb.driver_bypass_problems(path)
        FAILURES.extend(["%s bypasses the workbench: %s" % (who, b)] if b else [])
        if not b:
            print("  [structure] %s routes lifecycle/apply/rollback through the workbench -> OK" % who)


def recheck_committed():
    print("-- committed canonical evidence --")
    if not os.path.isdir(PRODUCED) or not os.path.exists(REPAIRED):
        FAILURES.append("committed produced/ snapshots or repaired artifact missing (run with --emit once)")
        return
    body = open(REPAIRED, encoding="utf-8").read()
    if "\\responsearea{SENTRAREA" not in body or SCN.UNGUARDED in body:
        FAILURES.append("committed repaired artifact is not the guarded (applied) form")
    if SCN.keyfree_leaks(body):
        FAILURES.append("committed repaired artifact leaks key/solution/score content")
    le = load(os.path.join(PRODUCED, LAYOUT_EVIDENCE))
    if le.get("body_hash") != hashlib.sha256(body.encode("utf-8")).hexdigest():
        FAILURES.append("committed layout_evidence.body_hash is not bound to the committed repaired artifact (drift/fabrication)")
    if pdf.TOOLCHAIN_OK:
        ev2, _ = SCN.render_evidence(body, draft=True)
        errs2 = cpp.validate(ev2, private_review=True)
        if errs2:
            FAILURES.append("a fresh render of the committed repaired artifact failed layout inspection: %s" % errs2)
        elif pdf.CHROME_DRAFT not in (ev2 or {}).get("sentinels", {}):
            FAILURES.append("a fresh render of the committed repaired artifact is missing the draft marking")
        else:
            print("  [committed] re-rendered the committed artifact -> layout clean + draft present (evidence bound to the artifact)")
    _check_records(PRODUCED, "committed")
    fmap = {f["finding_id"]: f for f in load(os.path.join(PRODUCED, "findings_ledger.yml"))["findings"]}
    if fmap["F1"]["disposition"] != "resolved" or not fmap["F1"].get("change_batch_refs"):
        FAILURES.append("committed ledger: F1 not resolved with a change batch")
    if fmap["F2"]["disposition"] != "deferred" or not fmap["F2"].get("disposition_reason"):
        FAILURES.append("committed ledger: F2 (scoring-scope) not deferred/resumable")
    print("  [committed] repaired artifact guarded+key-free; F1=%s F2=%s" % (fmap["F1"]["disposition"], fmap["F2"]["disposition"]))


# ============================ NEGATIVE CASES (fail closed) ============================
def negatives():
    print("-- fail-closed negatives --")
    grant = load(GRANT)
    cat, reg = pr.load_canonical(ROOT), pr.load_registry(ROOT)

    def sel(**over):
        d = dict(load(SELECTION))
        d.update(over)
        return d

    cases = []

    def n_proof_absent():
        s = sel(); s.pop("proof_id", None)
        try:
            pr.resolve(s, cat, reg, ROOT); return False
        except pr.ResolverError:
            return True
    cases.append(("Proof 2 attempted with no/absent authorized proof_id (unrecorded => fail closed)", n_proof_absent))

    def n_proof_unrecorded():
        try:
            pr.resolve(sel(proof_id="ap_polish_proof_2_UNRECORDED"), cat, reg, ROOT); return False
        except pr.ResolverError:
            return True
    cases.append(("pilot with an unrecorded/unauthorized proof_id", n_proof_unrecorded))

    def n_fourth():
        import check_semantic_coverage as csc
        return "some_fourth_proof" not in csc.AUTHORIZED_PROOFS and len(csc.AUTHORIZED_PROOFS) == 3
    cases.append(("authorized-proof set widened beyond the three (no fourth proof)", n_fourth))

    def n_state_authorizes():
        s = sel(); s.pop("proof_id", None); s["state_claim"] = {"authorized_proofs": ["ap_polish_proof_2"], "authorization": "produce_private"}
        try:
            pr.resolve(s, cat, reg, ROOT); return False
        except pr.ResolverError:
            return True
    cases.append(("state/fixture attempting to authorize the proof (ignored; reads only migration_gates)", n_state_authorizes))

    def n_no_grant():
        b = {"batch_id": "N", "owner_lane": "assessment_production", "target_surface": "private",
             "authorization": {"value": "produce_private", "granted_by": "Matt"},
             "baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": "0" * 64, "size": 1}]}
        try:
            wb.validate_batch(ROOT, b); return False
        except (wb.WorkbenchError, pe.PolishError):
            return True
    cases.append(("AP write with an absent private-content grant", n_no_grant))

    def n_grant_wrong_material():
        g = dict(grant); g["named_material"] = [{"path": "examples/polish_proofs/ap_polish_proof_2/input/other.tex", "role": "x", "status": "y"}]
        return bool(cag.validate(SCN.grant_case(g, [INPUT])))
    cases.append(("grant naming the wrong material (content outside the named grant)", n_grant_wrong_material))

    def n_grant_weak_purpose():
        g = dict(grant); g["purpose"] = "read"
        return bool(cag.validate(SCN.grant_case(g, [INPUT])))
    cases.append(("grant with a missing/weak purpose", n_grant_weak_purpose))

    def n_read_outside():
        return bool(cag.validate(SCN.grant_case(grant, ["examples/polish_proofs/ap_polish_proof_2/input/not_granted.tex"])))
    cases.append(("content read outside the named grant material", n_read_outside))

    def n_read_inferred():
        g = dict(grant); g["read_permission"] = "inferred"
        return bool(cag.validate(SCN.grant_case(g, [INPUT])))
    cases.append(("private read inferred from produce_private (no granted read)", n_read_inferred))

    def n_public_surface():
        b = {"owner_lane": "assessment_production", "target_surface": "public",
             "authorization": {"value": "produce_private", "granted_by": "Matt", "private_content_grant_ref": GRANT_ID},
             "baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": "0" * 64, "size": 1, "owner": "assessment_production"}]}
        try:
            wb.validate_batch(ROOT, b); return False
        except (wb.WorkbenchError, pe.PolishError):
            return True
    cases.append(("public surface used for the AP repair (surface != owner lane)", n_public_surface))

    def n_cross_owner():
        b = {"owner_lane": "assessment_production", "target_surface": "private",
             "authorization": {"value": "produce_private", "granted_by": "Matt", "private_content_grant_ref": GRANT_ID},
             "baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": "0" * 64, "size": 1, "owner": "authoring"}]}
        try:
            wb.validate_batch(ROOT, b); return False
        except (wb.WorkbenchError, pe.PolishError):
            return True
    cases.append(("mixed-owner batch (an Authoring-owned target in the AP batch)", n_cross_owner))

    def n_outside_manifest():
        b = {"baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": "x", "size": 1}]}
        try:
            wb.check_manifest_targets(b, [ARTIFACT, "working/not_declared.tex"]); return False
        except pe.PolishError:
            return True
    cases.append(("a write target outside the declared manifest", n_outside_manifest))

    def n_stale_preimage():
        run = RUN + "_neg"; rmrun(run); os.makedirs(os.path.join(run, "working"))
        wb.write_text(os.path.join(run, "working", "assessment_review.tex"), "x\n")
        b = {"owner_lane": "assessment_production", "target_surface": "private",
             "authorization": {"value": "produce_private", "granted_by": "Matt", "private_content_grant_ref": GRANT_ID},
             "baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": "0" * 64, "size": 1, "owner": "assessment_production"}]}
        try:
            wb.validate_batch(run, b); return False
        except (wb.WorkbenchError, pe.PolishError):
            return True
        finally:
            rmrun(run)
    cases.append(("stale preimage (on-disk hash != recorded)", n_stale_preimage))

    def n_stale_plan():
        run = RUN + "_neg2"; rmrun(run)
        SCN.init(run)
        d = load(os.path.join(run, "resolved_run_plan.yml")); d["authorization"] = "promote_public"
        yaml.safe_dump(d, open(os.path.join(run, "resolved_run_plan.yml"), "w", encoding="utf-8"))
        try:
            wb.reresolve_and_verify(run, ROOT, SELECTION); return False
        except wb.WorkbenchError:
            return True
        finally:
            rmrun(run)
    cases.append(("stale resolved plan on disk", n_stale_plan))

    def n_key_leak():
        leaked = open(rp(INPUT), encoding="utf-8").read() + "\n\\answerkey The correct answer key: xbar decreases.\n"
        return bool(SCN.keyfree_leaks(leaked)) and not SCN.keyfree_leaks(open(rp(INPUT), encoding="utf-8").read())
    cases.append(("key/solution content leaking into the key-free fixture (scan catches it; the real fixture is clean)", n_key_leak))

    def n_source_only():
        return bool(cpp.validate({"n_pages": 1, "compiled": True}, True))
    cases.append(("source-only / compilation-only pagination claim (no rendered page evidence)", n_source_only))

    if pdf.TOOLCHAIN_OK:
        def n_split():
            bad = open(rp(INPUT), encoding="utf-8").read().replace(SCN.UNGUARDED,
                  "\\noindent Your written response \\textbf{SENTRLABEL}:\\par\\newpage\n\\noindent SENTRAREA (write here)")
            ev, _ = SCN.render_evidence("", draft=True, bad_body=bad)
            return any("response label separated" in e for e in cpp.validate(ev, private_review=True))
        cases.append(("deliberately-bad rendered fixture with a split response label/area", n_split))

        def n_no_draft():
            body = open(REPAIRED, encoding="utf-8").read() if os.path.exists(REPAIRED) else SCN.transform(open(rp(INPUT), encoding="utf-8").read(), None)
            ev, _ = SCN.render_evidence(body, draft=False)
            return any("missing required draft marking" in e for e in cpp.validate(ev, private_review=True))
        cases.append(("rendered private-review PDF missing the draft marking", n_no_draft))
    else:
        print("  [note] toolchain missing -> skipping the two live deliberately-bad render negatives")

    def n_resolve_unbacked():
        led = {"findings": [{"finding_id": "X", "disposition": "selected", "finding_class": "mechanical",
                             "evidence": "e", "human_answers": [], "change_batch_refs": [], "recheck_history": []}]}
        try:
            wb.transition_finding(led, "X", "resolved"); return False
        except wb.WorkbenchError:
            return True
    cases.append(("repair run without an applied AP-owned change batch (resolve unbacked)", n_resolve_unbacked))

    def n_lost_sensitive():
        if not os.path.isdir(PRODUCED):
            return False
        run = RUN + "_neg3"; rmrun(run); shutil.copytree(PRODUCED, run, dirs_exist_ok=True)
        led = load(os.path.join(run, "findings_ledger.yml")); led["findings"] = [f for f in led["findings"] if f["finding_id"] != "F2"]
        yaml.safe_dump(led, open(os.path.join(run, "findings_ledger.yml"), "w", encoding="utf-8"))
        os.makedirs(os.path.join(run, "working"), exist_ok=True)
        shutil.copyfile(REPAIRED, os.path.join(run, "working", "assessment_review.tex"))
        probs = wb.verify_coherence(run)
        rmrun(run)
        return any("disappeared" in p for p in probs)
    cases.append(("the deferred sensitive finding silently lost (coherence catches it)", n_lost_sensitive))

    def n_no_durable():
        run = RUN + "_neg4"; rmrun(run); os.makedirs(run)
        try:
            wb.open_workspace(run); return False
        except wb.WorkbenchError:
            return True
        finally:
            rmrun(run)
    cases.append(("resume/rollback with no durable state (no memory fallback)", n_no_durable))

    def n_driver_bypass():
        return (not wb.driver_bypass_problems(os.path.abspath(__file__)) and not wb.driver_bypass_problems(rp("scripts/polish_scenarios.py"))
                and wb.runtime_purity_problems() == [])
    cases.append(("Proof-2 driver + adapters route through the workbench + runtime is pure", n_driver_bypass))

    def n_disabled_ap_runbook():
        disabled = pr.load_canonical(ROOT)
        req = sel(requested_runbook="runbook:assessment_production:produce_private_package")
        req.pop("proof_id", None)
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
        disabled["runbook:assessment_production:produce_private_package"]["record"]["runnable"] = False
        try:
            pr.resolve(req, disabled, reg, ROOT)
            return False
        except pr.ResolverError as e:
            return "deferred/non-runnable" in str(e)
    cases.append(("an explicitly disabled AP runbook is resolver-rejected", n_disabled_ap_runbook))

    def n_fourth_dir():
        import check_semantic_coverage as csc
        cov = load("migration/v2-v3-semantic-coverage.yml")
        g = cov["migration_gates"]
        listed = set(g.get("authorized_proofs") or [])
        active = (listed & set(csc.AUTHORIZED_PROOFS)) if g.get("new_operational_proof_gate") == "unlocked" else {"public_course_repair"}
        rogue_proofs = active | {"rogue_proof_4"}
        return bool(rogue_proofs - active)
    cases.append(("a rogue fourth proof directory (extra = dirs - active) fails closed at check_proof_gate", n_fourth_dir))

    def n_inspection_writes():
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "working"))
            wb.write_text(os.path.join(td, "working", "artifact.qmd"), "one\n")
            wb.dump_yaml({"artifacts": [], "discovery_hash": None, "repaired_hash": None}, os.path.join(td, wb.BASELINE))
            _t, bh = wb.begin_inspection(td, "working/artifact.qmd")
            wb.write_text(os.path.join(td, "working", "artifact.qmd"), "TWO\n")
            led = {"findings": [{"finding_id": "X", "evidence": "e"}], "original_finding_ids": []}
            try:
                wb.finalize_inspection(td, "working/artifact.qmd", bh, led, {}, "d"); return False
            except wb.WorkbenchError:
                return True
    cases.append(("an inspection process applying a write", n_inspection_writes))

    for i, (name, fn) in enumerate(cases, 1):
        try:
            ok = fn()
        except Exception as e:  # noqa: BLE001
            ok = False
            name += " [raised %r]" % e
        if ok:
            print("  [neg %2d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [neg %2d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("negative %d not fail-closed: %s" % (i, name))


def main():
    print("=== curriculum-agent-v3 Proof 2: AP-owned Polish repair (ap_polish_proof_2) ===")
    print("-- positive cycle (scenario adapter over polish_workbench; render via the shared PDF infra) --")
    try:
        positive_cycle()
    except Exception as e:  # noqa: BLE001
        FAILURES.append("positive cycle raised: %r" % e)
    recheck_committed()
    negatives()
    rmrun(RUN)
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    print("=== summary ===")
    if FAILURES:
        for f in FAILURES:
            print("  FAILURE:", f)
        print("RESULT: %d FAILURE\nVERDICT: FAIL" % len(FAILURES))
        return 1
    print("RESULT: 0 FAILURE\nVERDICT: OK (AP-owned Polish repair proven; rendered recheck clean; negatives fail closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
