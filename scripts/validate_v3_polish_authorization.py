#!/usr/bin/env python3
"""curriculum-agent-v3 — focused validator for the preview-bound Polish change-set authorization layer.

Exercises the NEW tranche only (the rest of the Polish lifecycle is covered by validate_v3_cli.py): the
plain-language `approve` path that materializes a preview-DIGEST-bound write authorization; the exact-preview
binding (a digest mismatch / altered preview fails closed); the split of a substantive human ANSWER from write
PERMISSION into two linked typed events; the normal/detailed/audit disclosure views; the explicit line-ending /
byte-identity model (LF / CRLF / final-newline present-absent / BOM / mixed-fail-closed) and the canonical
working-copy guard that hardens the Integral Transforms pilot gotcha; the batch-coherence rule; and the
sandbox-vs-live boundary. Drives the operator CLI as separate processes and unit-tests polish_lineends /
change_batch_coherent directly. Writes only under _state/polish/. Exit 0 only if every positive holds and every
negative fails closed. It authorizes no real course write, opens no private content, and adds no proof.
"""
import functools
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_workbench as wb  # noqa: E402
import polish_lineends as le  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = "scripts/polish_cli.py"
SW = "examples/polish_external/synthetic_write"
# WHERE THIS VALIDATOR WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). This validator drives polish_cli.py as a
# SUBPROCESS and hands it root-relative `--state`, spec, answer-file and artifact_root paths; the CLI resolves
# every one of them against ITS OWN repository root (the directory its file lives in, or its working
# directory). An earlier attempt moved only `--state` off the repository and was reverted, because one run's
# outputs were then split across two roots. What moves now is the ROOT THE CLI RUNS FROM: `MROOT` is an
# independent byte copy of the checkout's working files (the code and the committed synthetic inputs; no
# `.git`, no `_state`) inside this validator's own `_scratch` allocation, the CLI is invoked from it, and every
# run is `<MROOT>/_state/polish/<run>` - the same relative layout, so every path the cases hand the CLI is
# unchanged in form. Until 2026-09-19 the runs were the repository's gitignored `_state/polish/`, which is
# why this validator had to run alone in the suite. Committed fixtures are still READ from ROOT.
WORLD = rt.ValidationWorld("polish-authz-")
MROOT = WORLD.mirror()
STATE = os.path.join("_state", "polish")
FAILURES = []


def cli(*args):
    r = subprocess.run([sys.executable, CLI, *args], cwd=MROOT, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


rmrun = functools.partial(rt.remove_polish_run, root=MROOT)


def _load(f):
    return yaml.safe_load(open(os.path.join(ROOT, SW, f), encoding="utf-8"))


def _deep(dst, over):
    for k, v in (over or {}).items():
        if v == "__DELETE__":
            dst.pop(k, None)
        elif isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep(dst[k], v)
        else:
            dst[k] = v
    return dst


COMMITTED_SOURCE = os.path.join(ROOT, SW, "..", "synthetic", "course", "page.qmd")


_sha = rt.sha256_file


def _setup_live_course(run, source_bytes=None):
    """Create a gitignored SYNTHETIC live course root under the run's _state dir (NEVER the committed fixture).
    Default seed is the committed source normalized to LF (deterministic across checkouts); an explicit
    source_bytes is written verbatim (for CRLF / no-newline / mixed byte-identity fixtures)."""
    croot = os.path.join(MROOT, run, "course_root")
    os.makedirs(croot, exist_ok=True)
    if source_bytes is not None:
        with open(os.path.join(croot, "page.qmd"), "wb") as f:
            f.write(source_bytes)
    else:
        with open(os.path.join(croot, "page.qmd"), "w", encoding="utf-8", newline="\n") as f:
            f.write(open(COMMITTED_SOURCE, encoding="utf-8").read())
    return os.path.relpath(croot, MROOT).replace(os.sep, "/")


def live_course(run):
    return os.path.join(MROOT, run, "course_root", "page.qmd")


def stage(run, spec_over=None, repair_over=None, seed=None, source_bytes=None):
    """Stage the write op WITHOUT a grant (the `approve` interface materializes it), pointing artifact_root at a
    SYNTHETIC _state course so live Apply never touches a committed fixture. `seed` fully replaces the findings."""
    rmrun(run)
    d = os.path.join(MROOT, run)
    os.makedirs(d, exist_ok=True)
    aroot = _setup_live_course(run, source_bytes)
    spec = _deep(_load("external_operation.yml"), spec_over)
    spec.setdefault("artifact_root", aroot)
    if not spec_over or "artifact_root" not in spec_over:
        spec["artifact_root"] = aroot                    # override the committed default -> the _state live course
    files = {"external_operation.yml": spec,
             "selection_request.yml": _load("selection_request.yml"),
             "repair_record.yml": _deep(_load("repair_record.yml"), repair_over),
             "findings_seed.yml": _load("findings_seed.yml")}
    if seed is not None:
        files["findings_seed.yml"]["findings"] = seed
    for name, data in files.items():
        yaml.safe_dump(data, open(os.path.join(d, name), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
    return os.path.join(run, "external_operation.yml").replace("\\", "/")


def _course_hash():
    """The COMMITTED source fixture hash (must NEVER change — live Apply writes the _state copy only)."""
    return _sha(COMMITTED_SOURCE)


def ledger_disp(run):
    return {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}


def grant_path(run):
    return os.path.join(MROOT, run, "write_authorization.yml")


def tamper_grant(run, over):
    g = yaml.safe_load(open(grant_path(run), encoding="utf-8"))
    _deep(g, over)
    yaml.safe_dump(g, open(grant_path(run), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)


# ============================ line-ending unit coverage (bounded fixtures, generated) ============
def lineending_units():
    print("-- line-ending / byte-identity model (bounded fixtures; generated to avoid git autocrlf corruption) --")
    cases = {
        "lf_final_newline":       b"alpha\nbeta\n",
        "lf_no_final_newline":    b"alpha\nbeta",
        "crlf_final_newline":     b"alpha\r\nbeta\r\n",
        "crlf_no_final_newline":  b"alpha\r\nbeta",
        "single_line_none":       b"one line no terminator",
        "bom_lf":                 le.BOM + b"alpha\nbeta\n",
    }
    expect = {"lf_final_newline": "lf", "lf_no_final_newline": "lf", "crlf_final_newline": "crlf",
              "crlf_no_final_newline": "crlf", "single_line_none": "none", "bom_lf": "lf"}
    for name, raw in cases.items():
        try:
            got = le.classify(raw)
        except le.LineEndingError as e:
            FAILURES.append("lineend classify %s raised unexpectedly: %s" % (name, e)); continue
        if got != expect[name]:
            FAILURES.append("lineend classify %s -> %r (expected %r)" % (name, got, expect[name]))
        else:
            print("  [le] %-24s classify=%s bom=%s canonical=%s" % (name, got, le.has_bom(raw), le.is_canonical(raw)))
    # BOM + CRLF working copies are NOT canonical LF (the guard that catches a copyfile-staged CRLF working copy)
    if le.is_canonical(cases["crlf_final_newline"]) or le.is_canonical(cases["bom_lf"]):
        FAILURES.append("a CRLF/BOM buffer was wrongly reported canonical LF")
    else:
        print("  [le] CRLF and BOM buffers correctly reported NON-canonical (staging-guard basis)")
    # mixed line endings + bare CR + non-UTF-8 are UNSUPPORTED -> fail closed
    for name, raw in (("mixed_crlf_lf", b"a\r\nb\nc\r\n"), ("bare_cr", b"a\rb\r"), ("non_utf8", b"\xff\xfe\x00bad")):
        try:
            le.classify(raw)
            FAILURES.append("lineend %s did NOT fail closed (ambiguous/unsupported should raise)" % name)
        except le.LineEndingError:
            print("  [le] %-24s -> fail-closed OK (unsupported/ambiguous)" % name)
    # PROMOTE materialization re-applies source endings; the canonical postimage stays LF
    canon = "alpha\nbeta\n"
    if le.materialize(canon, "preserve_source", "crlf", False) != b"alpha\r\nbeta\r\n":
        FAILURES.append("materialize(preserve_source, crlf) did not produce CRLF bytes")
    elif le.materialize(canon, "preserve_source", "lf", True) != le.BOM + b"alpha\nbeta\n":
        FAILURES.append("materialize(preserve_source, lf, bom) did not re-apply the BOM")
    elif le.materialize(canon, "canonical_lf", "crlf", True) != b"alpha\nbeta\n":
        FAILURES.append("materialize(canonical_lf) did not force canonical LF (no BOM, LF)")
    else:
        print("  [le] materialize: preserve_source re-applies source endings/BOM; canonical_lf forces LF (no BOM)")


# ============================ batch-coherence unit coverage =======================================
def coherence_units():
    print("-- batch coherence (one approval covers one coherent batch; else split) --")
    base = {"owner_lane": "authoring", "target_surface": "public", "authorization_ceiling": "draft",
            "private_content_posture": "public", "commit_boundary": "apply_only_no_promote", "risk_category": "bounded_mechanical"}
    ok, _ = wb.change_batch_coherent([dict(base), dict(base)])
    if not ok:
        FAILURES.append("two compatible descriptors were NOT judged coherent")
    else:
        print("  [coh] two compatible public/authoring changes -> ONE coherent authorization OK")
    for axis, bad in (("target_surface", "private"), ("owner_lane", "assessment_production"),
                      ("authorization_ceiling", "produce_private"), ("commit_boundary", "includes_promote")):
        ok, why = wb.change_batch_coherent([dict(base), _deep(dict(base), {axis: bad})])
        if ok:
            FAILURES.append("a batch crossing %s was wrongly judged coherent" % axis)
        else:
            print("  [coh] batch crossing %-22s -> split (not coherent): OK" % axis)
    ok, _ = wb.change_batch_coherent([])
    if ok:
        FAILURES.append("an empty batch was judged coherent")


# ============================ POSITIVE: plain-language approve -> apply -> recheck -> rollback =====
def positive_approve():
    print("-- POSITIVE: plain-language approve materializes a preview-bound authorization --")
    run = os.path.join(STATE, "authz_pos")
    spec = stage(run)
    before = _course_hash()
    for st in (("open", "--spec", spec, "--state", run), ("preview", "--state", run)):
        if cli(*st)[0] != 0:
            FAILURES.append("positive %s failed" % st[0]); rmrun(run); return
    # no approval yet: apply fails closed (the grant the spec references has not been materialized)
    rc, _o, err = cli("apply", "--state", run)
    if not (rc != 0 and ("grant not found" in err or "read-only" in err)):
        FAILURES.append("apply before approval did not fail closed: %s" % err.strip()[:120])
    # plain-language approval: no YAML, no ids/lanes/ceilings/hashes — just who + the human's own literal answer
    # (--response is required since CURR-HARNESS-V1-AUDIT-FIX-001; there is no implicit yes)
    rc, out, err = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes", "--json")
    if rc != 0:
        FAILURES.append("approve failed: %s" % (err or out).strip()[:160]); rmrun(run); return
    apid = json.loads(out)["authorized_preview_id"]
    g = yaml.safe_load(open(grant_path(run), encoding="utf-8"))
    if not (g.get("authorized_preview_id") == apid and g.get("decision_source") == "direct_human_approval"
            and g.get("recorded_by") == "polish_operator_interface" and g.get("authorized_by") == "Matt Hester"):
        FAILURES.append("materialized grant provenance wrong: %s" % {k: g.get(k) for k in ("authorized_preview_id", "decision_source", "recorded_by", "authorized_by")})
    else:
        print("  [pos] approve materialized a digest-bound grant (decision_maker=Matt, recorded_by=interface, preview %s..)" % apid[:12])
    live_before = _sha(live_course(run))
    if cli("apply", "--state", run)[0] != 0:
        FAILURES.append("apply after approval failed"); rmrun(run); return
    if _sha(live_course(run)) == live_before:
        FAILURES.append("apply did not modify the LIVE artifact-root working tree")
    if cli("recheck", "--state", run)[0] != 0:
        FAILURES.append("recheck failed"); rmrun(run); return
    disp = ledger_disp(run)
    if disp.get("EXT-WF1") != "resolved" or disp.get("EXT-WF2") != "deferred":
        FAILURES.append("post-recheck dispositions wrong: %s" % disp)
    # the COMMITTED source fixture must be byte-unchanged (live Apply writes the _state course copy only)
    if _course_hash() != before:
        FAILURES.append("approve/apply MODIFIED the committed source fixture (must write the _state course only)")
    disc = wb.load_baseline(os.path.join(MROOT, run))["discovery_hash"]
    if cli("rollback", "--state", run)[0] != 0:
        FAILURES.append("rollback failed")
    elif _sha(live_course(run)) != live_before:
        FAILURES.append("rollback did not restore the EXACT live preimage bytes")
    elif wb.artifact_hash(os.path.join(MROOT, run), "working/page.qmd") != disc:
        FAILURES.append("rollback did not restore the EXACT canonical sandbox preimage")
    elif ledger_disp(run).get("EXT-WF1") != "deferred":
        FAILURES.append("rollback did not reconcile EXT-WF1 to deferred")
    elif wb.verify_coherence(os.path.join(MROOT, run)):
        FAILURES.append("incoherent after rollback: %s" % wb.verify_coherence(os.path.join(MROOT, run)))
    else:
        print("  [pos] approve -> apply(LIVE working-tree write) -> recheck(EXT-WF1 resolved, EXT-WF2 deferred) -> "
              "rollback(exact live+sandbox bytes); committed fixture unchanged; coherent")
    rmrun(run)


# ============================ POSITIVE: substantive answer + write approval = two linked events ====
def positive_linked_answer():
    print("-- POSITIVE: a substantive ANSWER and write PERMISSION recorded as two linked events --")
    run = os.path.join(STATE, "authz_linked")
    seed = [{"finding_id": "EXT-WF1", "tool_family": "T_external_operation", "finding_class": "interpretive",
             "evidence": "prose names W(alpha, beta); the definition writes W(beta, alpha) — intended order is a human call",
             "decision_authority": "reviewer", "priority": "medium",
             "question": {"id": "Q-WF1", "text": "Which argument order is intended — W(beta, alpha)?"}},
            {"finding_id": "EXT-WF2", "tool_family": "T_external_operation", "finding_class": "interpretive",
             "evidence": "a second worked example could aid spaced practice", "decision_authority": "reviewer",
             "priority": "low", "disposition": "deferred", "disposition_reason": "owner-reserved enhancement; deferred without loss"}]
    spec = stage(run, seed=seed)
    if cli("open", "--spec", spec, "--state", run)[0] != 0 or cli("preview", "--state", run)[0] != 0:
        FAILURES.append("linked-answer open/preview failed"); rmrun(run); return
    # approving WITHOUT --answer while a question is open must fail closed (the substantive decision is distinct)
    rc, _o, err = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes")
    if not (rc != 0 and "await a human answer" in err):
        FAILURES.append("approve without --answer for an open question did not fail closed: %s" % err.strip()[:120])
    # supply BOTH in one natural interaction: the answer (content) + the approval (who)
    rc, out, err = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes",
                       "--answer", "Yes — the intended order is W(beta, alpha).", "--json")
    if rc != 0:
        FAILURES.append("linked approve failed: %s" % (err or out).strip()[:160]); rmrun(run); return
    hd = yaml.safe_load(open(os.path.join(MROOT, run, "human_decision_trace.yml"), encoding="utf-8"))["decisions"]
    ans = next((d for d in hd if d.get("decision_id") == "EXT-HD" and d.get("status") == "passed_by_human"), None)
    wa = next((d for d in hd if d.get("decision_id") == "EXT-WA" and d.get("status") == "passed_by_human"), None)
    if not ans or not wa:
        FAILURES.append("linked events missing (answer=%s write=%s)" % (bool(ans), bool(wa)))
    elif wa.get("linked_answer_decision") != "EXT-HD" or wa.get("decision_type") == ans.get("decision_type"):
        FAILURES.append("the two events are not distinct + linked: %s" % {"wa_link": wa.get("linked_answer_decision")})
    else:
        print("  [pos] one 'Yes' -> EXT-HD (substantive answer) + EXT-WA (write authorization), distinct and linked")
    if cli("apply", "--state", run)[0] != 0 or cli("recheck", "--state", run)[0] != 0:
        FAILURES.append("linked apply/recheck failed")
    elif ledger_disp(run).get("EXT-WF1") != "resolved":
        FAILURES.append("interpretive finding not resolved after its recorded human answer")
    else:
        print("  [pos] interpretive finding resolved only WITH its recorded human answer; EXT-WF2 stays deferred")
    rmrun(run)


# ============================ POSITIVE: normal / detailed / audit from ONE state ===================
def positive_views():
    print("-- POSITIVE: normal / detailed / audit views derived from the same durable state --")
    run = os.path.join(STATE, "authz_views")
    spec = stage(run)
    cli("open", "--spec", spec, "--state", run); cli("preview", "--state", run)
    views = {}
    for lvl in ("normal", "detailed", "audit"):
        rc, out, _ = cli("show", "--state", run, "--level", lvl, "--json")
        views[lvl] = json.loads(out)[lvl] if rc == 0 else None
    n, d, a = views["normal"], views["detailed"], views["audit"]
    ok = (n and n.get("files_affected") == ["page.qmd"] and n.get("public_or_private") == "public"
          and n.get("private_access_used") is False and n.get("commit_or_publish_included") is False
          and n.get("reversible") is True and n.get("question") == "Apply these changes?"
          and n.get("working_tree_will_change") is True
          and d and d.get("diff") and d.get("required_checks")
          and a and a.get("preview_digest") and a.get("byte_identity") and a.get("sandbox_vs_live"))
    if not ok:
        FAILURES.append("progressive-disclosure views incomplete: normal=%s detailedDiff=%s audit=%s"
                        % (n, bool(d and d.get("diff")), bool(a and a.get("preview_digest"))))
    else:
        print("  [pos] normal(decision summary) / detailed(diff+checks) / audit(digest+byte-identity+sandbox_vs_live) all derived")
    rmrun(run)


# ============================ NEGATIVES (each a specific fail-closed error) ========================
# Every case runs in its OWN unique run dir so a silently-failed cleanup (Google-Drive-mirrored Windows path)
# can never leak stale _state into the next case; the acceptance gate is therefore deterministic.
def _spec(run):
    return os.path.join(run, "external_operation.yml").replace("\\", "/")


def _approved(run, **stage_kw):
    stage(run, **stage_kw)
    cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
    cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes")
    return run


def negatives():
    print("-- NEGATIVES: preview-binding, provenance, coherence, byte-identity, sandbox (each fail-closed) --")
    cases = []

    def n(name, fn):
        cases.append((name, fn))

    # 1. apply without any approval
    def no_approval(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("grant not found" in r[2] or "read-only" in r[2])
    n("apply without approval", no_approval)

    # 2. approval naming a DIFFERENT preview digest
    def wrong_digest(run):
        _approved(run); tamper_grant(run, {"authorized_preview_id": "a" * 64})
        r = cli("apply", "--state", run)
        return r[0] != 0 and "different preview digest" in r[2]
    n("approval for a different preview digest", wrong_digest)

    # 3. preview ALTERED after approval (re-preview a different transform under the same finding/target)
    def altered_preview(run):
        _approved(run)
        rr = os.path.join(MROOT, run, "repair_record.yml")
        d = yaml.safe_load(open(rr, encoding="utf-8"))
        d["transforms"] = [{"anchor": "W(alpha, beta)", "replacement": "W(beta, alpha) ", "occurrences": 1}]
        d.pop("preimage_sha256", None); d.pop("postimage_sha256", None)
        yaml.safe_dump(d, open(rr, "w", encoding="utf-8"), sort_keys=False)
        cli("preview", "--state", run)          # regenerates the batch with a NEW digest; the grant names the OLD one
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("different preview digest" in r[2] or "preview altered" in r[2])
    n("preview altered after approval", altered_preview)

    # 4/5/6. grant for a different operation / target / owner-lane
    def wrong_operation(run):
        _approved(run); tamper_grant(run, {"operation_id": "some_other_op"})
        r = cli("apply", "--state", run)
        return r[0] != 0 and "for operation" in r[2]
    n("approval for a different operation", wrong_operation)

    def wrong_target(run):
        _approved(run); tamper_grant(run, {"writable_scope": ["other.qmd"]})
        r = cli("apply", "--state", run)
        return r[0] != 0 and "not in the grant's writable scope" in r[2]
    n("approval for a different target", wrong_target)

    def wrong_lane(run):
        _approved(run); tamper_grant(run, {"owner_lane": "assessment_production"})
        r = cli("apply", "--state", run)
        return r[0] != 0 and "owner lane" in r[2]
    n("approval for a different owner lane/surface", wrong_lane)

    # 7. write approval treated as private-read: the public op never grants private access
    def private_read(run):
        _approved(run)
        rc, out, _ = cli("show", "--state", run, "--level", "normal", "--json")
        return rc == 0 and json.loads(out)["normal"]["private_access_used"] is False
    n("write approval NOT treated as private-read", private_read)

    # 8. write approval modifies the working tree but is NOT commit/publish (committed source untouched; no commit)
    def commit_publish(run):
        committed_before = _course_hash()
        _approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        rn, on, _ = cli("show", "--state", run, "--level", "normal", "--json")
        ra, oa, _ = cli("show", "--state", run, "--level", "audit", "--json")
        nv = json.loads(on)["normal"] if rn == 0 else {}
        note = json.loads(oa)["audit"]["sandbox_vs_live"]["note"] if ra == 0 else ""
        return (_course_hash() == committed_before and nv.get("commit_or_publish_included") is False
                and nv.get("working_tree_modified") is True and "NOT included in Apply" in note)
    n("write approval modifies the working tree but is NOT commit/publish", commit_publish)

    # 9/10. a machine/state/report may not manufacture an approval
    def machine_approver(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "Claude", "--response", "yes")
        return r[0] != 0 and "genuine human" in r[2]
    n("a model self-approving ('Claude')", machine_approver)

    def report_approver(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "run_report", "--response", "yes")
        return r[0] != 0 and "genuine human" in r[2]
    n("a report identity self-approving ('run_report')", report_approver)

    def machine_grant(run):
        _approved(run); tamper_grant(run, {"authorized_by": "automated model", "decision_maker": "automated model"})
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("genuine human" in r[2] or "human authorizer" in r[2])
    n("a tampered machine-authored grant", machine_grant)

    # 11. a declined approval records a decline and applies nothing
    def declined(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "No, hold off.")
        return r[0] != 0 and "declined" in r[2] and not os.path.exists(grant_path(run))
    n("a declined approval authorizes nothing", declined)

    # 12. raw-byte preimage changed after approval
    def stale_preimage(run):
        _approved(run)
        with open(os.path.join(MROOT, run, "working", "page.qmd"), "a", encoding="utf-8") as f:
            f.write("\n<!-- tamper -->\n")
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("moved baseline" in r[2] or "not canonical" in r[2])
    n("raw-byte preimage changed after approval", stale_preimage)

    # 13. a NON-canonical (CRLF) working copy (copyfile-staged) fails closed at preview
    def noncanonical_working(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run)
        wp = os.path.join(MROOT, run, "working", "page.qmd")
        raw = open(wp, "rb").read().replace(b"\n", b"\r\n")   # simulate a copyfile-staged CRLF working copy
        open(wp, "wb").write(raw)
        r = cli("preview", "--state", run)
        return r[0] != 0 and ("not canonical" in r[2] or "moved baseline" in r[2])
    n("a non-canonical (CRLF) working copy", noncanonical_working)

    # 14. sandbox escape: a manifest repointed outside the run sandbox
    def sandbox_escape(run):
        _approved(run)
        p = os.path.join(MROOT, run, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8"))
        d["baseline_manifest"][0]["target_file"] = "../../../../escape.qmd"
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"), sort_keys=False)
        r = cli("apply", "--state", run)
        return r[0] != 0 and "not bound to the single sandbox" in r[2]
    n("a manifest target repointed outside the sandbox", sandbox_escape)

    # 15. rollback without the exact governed preimage
    def rollback_no_preimage(run):
        _approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        shutil.rmtree(os.path.join(MROOT, run, "preimages"), ignore_errors=True)
        r = cli("rollback", "--state", run)
        return r[0] != 0 and "preimage" in r[2].lower()
    n("rollback without the exact governed preimage", rollback_no_preimage)

    # 16. a replacement that would write a carriage return (non-canonical _state bytes) is refused
    def cr_replacement(run):
        stage(run, repair_over={"transforms": [{"anchor": "W(alpha, beta)", "replacement": "W(beta,\r alpha)", "occurrences": 1}],
                                "preimage_sha256": "__DELETE__", "postimage_sha256": "__DELETE__"})
        cli("open", "--spec", _spec(run), "--state", run)
        r = cli("preview", "--state", run)
        return r[0] != 0 and "carriage return" in r[2] and "Traceback" not in r[2]
    n("a replacement introducing a carriage return is refused (postimage stays canonical LF)", cr_replacement)

    # 17. a corrupted durable line-ending policy fails CLOSED (specific error, not a raw traceback)
    def corrupt_policy(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run)
        wp = os.path.join(MROOT, run, "workspace.yml")
        ws = yaml.safe_load(open(wp, encoding="utf-8"))
        ws.setdefault("line_ending_model", {})["output_line_ending_policy"] = "bogus_policy"
        yaml.safe_dump(ws, open(wp, "w", encoding="utf-8"))
        r = cli("preview", "--state", run)
        return r[0] != 0 and "unsupported output_line_ending_policy" in r[2] and "Traceback" not in r[2]
    n("a corrupted durable line-ending policy fails closed (no traceback)", corrupt_policy)

    # 19/20. NO ASSUMED YES (CURR-HARNESS-V1-AUDIT-FIX-001): --response used to default to "yes", so an approval
    # could be recorded in words nobody said. Without one, or with a blank one, approve refuses and writes no grant.
    def no_response(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "Matt Hester")
        return r[0] != 0 and "--response" in r[2] and "Traceback" not in r[2] and not os.path.exists(grant_path(run))
    n("an approval without the human's literal response (--response) authorizes nothing", no_response)

    def blank_response(run):
        stage(run); cli("open", "--spec", _spec(run), "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "   ")
        return (r[0] != 0 and "literal answer" in r[2] and "Traceback" not in r[2]
                and not os.path.exists(grant_path(run)))
    n("an approval with a blank response authorizes nothing", blank_response)

    for i, (name, fn) in enumerate(cases, 1):
        run = os.path.join(STATE, "authz_neg_%02d" % i)   # UNIQUE per case (no cross-contamination on cleanup failure)
        rmrun(run)
        try:
            ok = fn(run)
        except Exception as e:  # noqa: BLE001
            ok = False; name += " [raised %r]" % e
        rmrun(run)
        print("  [neg %2d] %s -> %s" % (i, name, "fail-closed OK" if ok else "DID NOT FAIL CLOSED"))
        if not ok:
            FAILURES.append("authorization negative %d not fail-closed: %s" % (i, name))


# ============================ ambiguous SOURCE fails closed at open ================================
def ambiguous_source():
    print("-- ambiguous/unsupported SOURCE representation fails closed at open --")
    run = os.path.join(STATE, "authz_mixed_src")
    course = os.path.join(STATE, "authz_mixed_course")
    rmrun(run); rmrun(course)
    cdir = os.path.join(MROOT, course)
    os.makedirs(cdir)
    open(os.path.join(cdir, "page.qmd"), "wb").write(b"line one\r\nline two\nline three\r\n")   # MIXED endings
    spec = stage(run, spec_over={"artifact_root": course.replace("\\", "/")})
    rc, _o, err = cli("open", "--spec", spec, "--state", run)
    if rc != 0 and ("unsupported/ambiguous" in err or "ambiguous" in err):
        print("  [src] a mixed-line-ending source fails closed at open (never silently normalized): OK")
    else:
        FAILURES.append("a mixed-line-ending source did not fail closed at open: rc=%s %s" % (rc, err.strip()[:120]))
    rmrun(run); rmrun(course)


def main():
    print("=== curriculum-agent-v3 Polish change-set authorization validation ===")
    lineending_units()
    coherence_units()
    positive_approve()
    positive_linked_answer()
    positive_views()
    negatives()
    ambiguous_source()
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    print("=== summary ===")
    if FAILURES:
        for f in FAILURES:
            print("  FAILURE:", f)
        print("RESULT: %d FAILURE\nVERDICT: FAIL" % len(FAILURES))
        return 1
    print("RESULT: 0 FAILURE\nVERDICT: OK (preview-bound approval; digest binding; linked events; byte-identity; "
          "coherence; sandbox boundary — all hold; negatives fail closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
