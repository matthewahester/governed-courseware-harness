#!/usr/bin/env python3
"""curriculum-agent-v3 — focused validator for LIVE artifact-root Apply (synthetic external roots only).

Exercises the NEW tranche: after a preview + exact-preview-bound approval, Apply writes the EXTERNAL artifact-root
working tree (not only the _state sandbox), with raw-byte TOCTOU verification, atomic write, byte-identity /
line-ending materialization (LF / CRLF / no-final-newline preserved), governed exact-byte LIVE rollback (from the
_state archive, never git), and a mandatory-recheck rollback. Every synthetic course lives under _state (gitignored)
so no committed fixture is ever written. It drives the operator CLI as separate processes. Exit 0 only if every
positive holds and every negative fails closed. It commits/publishes nothing and opens no private content.

The broader grant/digest/provenance negatives live in validate_v3_polish_authorization.py and validate_v3_cli.py
(retained); this suite adds the LIVE-write behaviours: byte-identity preservation, TOCTOU, artifact-root escape,
expected-output binding, and live rollback edge cases.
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
WORLD = rt.ValidationWorld("live-apply-")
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


_sha = rt.sha256_file


# a synthetic public course page: the SAME content as the committed fixture (so the W(alpha, beta) anchor exists),
# rebuilt here so we control the exact bytes / line endings deterministically.
BASE_TEXT = open(os.path.join(ROOT, "examples", "polish_external", "synthetic", "course", "page.qmd"),
                 encoding="utf-8").read()   # universal-newlines -> LF


def as_lf(final_newline=True):
    t = BASE_TEXT if BASE_TEXT.endswith("\n") else BASE_TEXT + "\n"
    return (t if final_newline else t.rstrip("\n")).encode("utf-8")


def as_crlf():
    return as_lf().replace(b"\n", b"\r\n")


def live_path(run):
    return os.path.join(MROOT, run, "course_root", "page.qmd")


def stage(run, source_bytes, repair_over=None, seed=None, spec_over=None):
    """Set up a gitignored _state synthetic course (exact bytes) + the op pointing artifact_root at it. No grant
    (the `approve` interface materializes a preview-DIGEST-bound grant). The repair's pinned canonical hashes are
    dropped so the op recomputes them for whatever byte-identity the source carries."""
    rmrun(run)
    d = os.path.join(MROOT, run)
    croot = os.path.join(d, "course_root")
    os.makedirs(croot, exist_ok=True)
    with open(os.path.join(croot, "page.qmd"), "wb") as f:
        f.write(source_bytes)
    aroot = os.path.relpath(croot, MROOT).replace(os.sep, "/")
    spec = _deep(_load("external_operation.yml"), spec_over)
    if not spec_over or "artifact_root" not in spec_over:
        spec["artifact_root"] = aroot
    repair = _deep(_load("repair_record.yml"), {"preimage_sha256": "__DELETE__", "postimage_sha256": "__DELETE__"})
    _deep(repair, repair_over)
    seeds = _load("findings_seed.yml")
    if seed is not None:
        seeds["findings"] = seed
    files = {"external_operation.yml": spec, "selection_request.yml": _load("selection_request.yml"),
             "repair_record.yml": repair, "findings_seed.yml": seeds}
    for name, data in files.items():
        yaml.safe_dump(data, open(os.path.join(d, name), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
    return os.path.join(run, "external_operation.yml").replace("\\", "/")


def open_preview_approve(run, spec, by="Matt Hester", answer=None):
    cli("open", "--spec", spec, "--state", run)
    cli("preview", "--state", run)
    args = ["approve", "--state", run, "--by", by, "--response", "yes"]   # the literal answer is required
    if answer:
        args += ["--answer", answer]
    return cli(*args)


def disp(run):
    return {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}


def batch(run):
    return yaml.safe_load(open(os.path.join(MROOT, run, "change_batch.yml"), encoding="utf-8"))


# ============================ POSITIVES ============================
def positive_byte_identity():
    for name, src, endings, final_nl in (("LF exact replacement", as_lf(), b"\n", True),
                                         ("CRLF preservation", as_crlf(), b"\r\n", True),
                                         ("no-final-newline preservation", as_lf(final_newline=False), b"\n", False)):
        run = os.path.join(STATE, "live_pos_%s" % name.split()[0].lower())
        spec = stage(run, src)
        live = live_path(run)
        before = _sha(live)
        if open_preview_approve(run, spec)[0] != 0 or cli("apply", "--state", run)[0] != 0:
            FAILURES.append("positive '%s': open/preview/approve/apply failed" % name); rmrun(run); continue
        out = open(live, "rb").read()
        bi = batch(run).get("byte_identity") or {}
        raw_ok = _sha(live) == bi.get("expected_output_bytes_sha256")
        ending_ok = (b"\r\n" in out) == (endings == b"\r\n")
        finalnl_ok = out.endswith(b"\n") == final_nl and (out.endswith(b"\r\n") == (endings == b"\r\n") if final_nl else True)
        changed = _sha(live) != before
        applied_anchor = b"W(beta, alpha)" in out and b"W(alpha, beta)" not in out
        if cli("recheck", "--state", run)[0] != 0:
            FAILURES.append("positive '%s': recheck failed" % name)
        elif not (raw_ok and ending_ok and finalnl_ok and changed and applied_anchor):
            FAILURES.append("positive '%s': byte-identity wrong (raw_ok=%s endings=%s finalnl=%s changed=%s anchor=%s)"
                            % (name, raw_ok, ending_ok, finalnl_ok, changed, applied_anchor))
        elif cli("rollback", "--state", run)[0] != 0 or _sha(live) != before:
            FAILURES.append("positive '%s': live rollback did not restore the exact preimage bytes" % name)
        elif wb.verify_coherence(os.path.join(MROOT, run)):
            FAILURES.append("positive '%s': incoherent after rollback" % name)
        else:
            print("  [pos] %s: live output verified (%s, final-newline=%s); recheck ok; exact-byte rollback restores; coherent"
                  % (name, "CRLF" if endings == b"\r\n" else "LF", final_nl))
        rmrun(run)


def positive_answer_plus_apply():
    print("-- POSITIVE: one open question -> answer + live Apply as two linked events --")
    run = os.path.join(STATE, "live_pos_answer")
    seed = [{"finding_id": "EXT-WF1", "tool_family": "T_external_operation", "finding_class": "interpretive",
             "evidence": "prose names W(alpha, beta); the definition writes W(beta, alpha) — intended order is a human call",
             "decision_authority": "reviewer", "priority": "medium",
             "question": {"id": "Q-WF1", "text": "Which argument order is intended — W(beta, alpha)?"}},
            {"finding_id": "EXT-WF2", "tool_family": "T_external_operation", "finding_class": "interpretive",
             "evidence": "a second worked example could aid spaced practice", "decision_authority": "reviewer",
             "priority": "low", "disposition": "deferred", "disposition_reason": "owner-reserved enhancement"}]
    spec = stage(run, as_lf(), seed=seed)
    live = live_path(run); before = _sha(live)
    # approving WITHOUT --answer while a question is open must fail closed
    cli("open", "--spec", spec, "--state", run); cli("preview", "--state", run)
    rc, _o, err = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes")
    q_gated = rc != 0 and "await a human answer" in err
    r = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes",
            "--answer", "Yes — the intended order is W(beta, alpha).")
    live_unchanged_pre_apply = _sha(live) == before        # approval records; it does NOT write the live artifact
    ok_apply = cli("apply", "--state", run)[0] == 0 and cli("recheck", "--state", run)[0] == 0
    hd = yaml.safe_load(open(os.path.join(MROOT, run, "human_decision_trace.yml"), encoding="utf-8"))["decisions"]
    ans = next((d for d in hd if d.get("decision_id") == "EXT-HD" and d.get("status") == "passed_by_human"), None)
    wa = next((d for d in hd if d.get("decision_id") == "EXT-WA" and d.get("status") == "passed_by_human"), None)
    if not (q_gated and r[0] == 0 and live_unchanged_pre_apply and ok_apply and ans and wa
            and wa.get("linked_answer_decision") == "EXT-HD" and _sha(live) != before and disp(run).get("EXT-WF1") == "resolved"):
        FAILURES.append("answer+apply wrong (q_gated=%s live_pre=%s apply=%s ans=%s wa=%s)"
                        % (q_gated, live_unchanged_pre_apply, ok_apply, bool(ans), bool(wa)))
    else:
        print("  [pos] question gates approval; one 'Yes' -> EXT-HD (answer) + EXT-WA (write), linked; the LIVE artifact "
              "changes only AFTER authorization; interpretive finding resolved")
    rmrun(run)


def positive_views():
    print("-- POSITIVE: normal / detailed / audit views distinguish prepared / sandbox / live / commit-excluded --")
    run = os.path.join(STATE, "live_pos_views")
    spec = stage(run, as_lf())
    cli("open", "--spec", spec, "--state", run); cli("preview", "--state", run)
    pre = json.loads(cli("show", "--state", run, "--level", "normal", "--json")[1])["normal"]
    open_preview_approve(run, spec); cli("apply", "--state", run); cli("recheck", "--state", run)
    n = json.loads(cli("show", "--state", run, "--level", "normal", "--json")[1])["normal"]
    a = json.loads(cli("show", "--state", run, "--level", "audit", "--json")[1])["audit"]
    ok = (pre.get("working_tree_will_change") is True and pre.get("working_tree_modified") is False
          and pre.get("commit_or_publish_included") is False
          and n.get("working_tree_modified") is True and n.get("commit_or_publish_included") is False
          and a.get("live_artifact") and a.get("live_artifact", {}).get("state") == "applied"
          and a.get("sandbox") and "NOT included in Apply" in a.get("sandbox_vs_live", {}).get("note", ""))
    if not ok:
        FAILURES.append("views wrong: pre=%s n=%s live=%s" % (pre.get("working_tree_will_change"), n.get("working_tree_modified"), bool(a.get("live_artifact"))))
    else:
        print("  [pos] normal(prepared->will change; applied->modified; commit excluded) / audit(sandbox + live_artifact "
              "blocks + sandbox_vs_live note) all derived from one state")
    rmrun(run)


def positive_failed_recheck_rollback():
    print("-- POSITIVE: live write succeeds, mandatory recheck FAILS, exact live preimage auto-restored --")
    run = os.path.join(STATE, "live_pos_badrecheck")
    # a repair that writes a key-leak into the live file: apply succeeds, recheck fails closed and reverts the live write
    spec = stage(run, as_lf(), repair_over={"transforms": [{"anchor": "W(alpha, beta)",
                 "replacement": "W(beta, alpha) <!-- answer key: 42 -->", "occurrences": 1}]})
    live = live_path(run); before = _sha(live)
    open_preview_approve(run, spec)
    applied = cli("apply", "--state", run)[0] == 0
    live_written = _sha(live) != before
    r = cli("recheck", "--state", run)
    reverted = _sha(live) == before
    resolved = any(f["disposition"] == "resolved" for f in wb.load_ledger(os.path.join(MROOT, run))["findings"])
    if not (applied and live_written and r[0] != 0 and "recheck FAILED" in r[2] and reverted and not resolved
            and not wb.verify_coherence(os.path.join(MROOT, run))):
        FAILURES.append("failed-recheck rollback wrong (applied=%s written=%s reverted=%s resolved=%s)" % (applied, live_written, reverted, resolved))
    else:
        print("  [pos] apply(live write) -> recheck FAILS (key-leak) -> exact live preimage auto-restored; nothing resolved; coherent")
    rmrun(run)


# ============================ NEGATIVES (live-specific; each fail-closed) ============================
def negatives():
    print("-- NEGATIVES: live escape / TOCTOU / expected-output / rollback / risk (each fail-closed) --")
    cases = []

    def n(name, fn):
        cases.append((name, fn))

    def approved(run, **kw):
        spec = stage(run, kw.pop("source", as_lf()), **kw)
        open_preview_approve(run, spec)
        return spec

    # 1. artifact-root identity substitution after approval -> preview digest changes -> fail closed
    def root_substitution(run):
        approved(run)
        p = os.path.join(MROOT, run, "external_operation.yml")
        other = os.path.join(MROOT, run, "other_root"); os.makedirs(other, exist_ok=True)
        shutil.copyfile(live_path(run), os.path.join(other, "page.qmd"))
        d = yaml.safe_load(open(p, encoding="utf-8")); d["artifact_root"] = os.path.relpath(other, MROOT).replace(os.sep, "/")
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"), sort_keys=False)
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("different preview digest" in r[2] or "digest" in r[2].lower())
    n("artifact-root identity substituted after approval", root_substitution)

    # 2. live raw-byte preimage changed after preview (TOCTOU)
    def live_tampered(run):
        approved(run)
        with open(live_path(run), "a", encoding="utf-8") as f:
            f.write("\n<!-- live tamper -->\n")
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("live target changed" in r[2] or "TOCTOU" in r[2] or "canonical text changed" in r[2])
    n("live raw-byte preimage changed after preview (TOCTOU)", live_tampered)

    # 3. live target replaced by a symlink escaping the artifact root (skipped if unprivileged). Caught by the
    #    scope-containment guard (load_spec) AND the _live_abspath islink/realpath guard — defense in depth.
    def symlink_escape(run):
        approved(run)
        outside = os.path.join(MROOT, run, "outside_secret.qmd")
        open(outside, "w", encoding="utf-8").write("secret\n")
        tgt = live_path(run)
        try:
            os.remove(tgt); os.symlink(outside, tgt)
        except (OSError, NotImplementedError, AttributeError):
            return "SKIP"
        if not os.path.islink(tgt):
            return "SKIP"
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("symbolic link" in r[2] or "outside artifact_root" in r[2] or "outside the artifact root" in r[2] or "changed since preview" in r[2] or "TOCTOU" in r[2])
    n("live target replaced by an escaping symlink", symlink_escape)

    # 4. a subdirectory junction/reparse point escaping the root (Windows; skipped if unavailable). The op declares
    #    sub/page.qmd; a junction sub -> outside makes the realpath escape -> caught at open by scope containment.
    def junction_escape(run):
        outdir = os.path.join(MROOT, run, "outside_dir"); os.makedirs(outdir, exist_ok=True)
        open(os.path.join(outdir, "page.qmd"), "w", encoding="utf-8", newline="\n").write(BASE_TEXT if BASE_TEXT.endswith("\n") else BASE_TEXT + "\n")
        spec = stage(run, as_lf(), spec_over={"readable_scope": ["sub/page.qmd"]}, repair_over={"target_file": "sub/page.qmd"})
        sub = os.path.join(MROOT, run, "course_root", "sub")
        try:
            r = subprocess.run('mklink /J "%s" "%s"' % (sub, outdir), shell=True, capture_output=True, text=True)
            if r.returncode != 0 or not os.path.exists(os.path.join(sub, "page.qmd")):
                return "SKIP"
        except Exception:  # noqa: BLE001
            return "SKIP"
        rr = cli("open", "--spec", spec, "--state", run)
        return rr[0] != 0 and ("outside artifact_root" in rr[2] or "outside the artifact root" in rr[2])
    n("a subdirectory junction/reparse point escaping the artifact root", junction_escape)

    # 5. a repair target escaping the readable/writable scope (../) is refused at open (scope guard)
    def escape_target(run):
        spec = stage(run, as_lf(), repair_over={"target_file": "../escape.qmd"})
        r = cli("open", "--spec", spec, "--state", run)
        return r[0] != 0 and ("not in the declared readable scope" in r[2] or "escapes" in r[2] or "outside" in r[2])
    n("a repair target escaping the declared scope (../)", escape_target)

    # 6. an excluded/private target is refused (outside the readable scope / excluded)
    def excluded_target(run):
        spec = stage(run, as_lf(), repair_over={"target_file": "assessment_production/secret.qmd"})
        r = cli("open", "--spec", spec, "--state", run)
        return r[0] != 0 and ("readable scope" in r[2] or "excluded" in r[2] or "private" in r[2])
    n("an excluded/private live target", excluded_target)

    # 7. a tampered canonical postimage hash in the persisted batch fails closed BEFORE any live write (the digest
    #    also binds it). (The expected-output field is no longer trusted — it is RECOMPUTED from the reviewed
    #    postimage — so tampering that specific field is intentionally a no-op, not a security event.)
    def declared_postimage_tamper(run):
        approved(run)
        p = os.path.join(MROOT, run, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8"))
        d["declarative_change"]["declared_postimage_sha256"] = "deadbeef" * 8
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"), sort_keys=False)
        before = _sha(live_path(run))
        r = cli("apply", "--state", run)
        return r[0] != 0 and ("postimage" in r[2] or "digest" in r[2].lower()) and _sha(live_path(run)) == before
    n("a tampered declared postimage hash (live left untouched)", declared_postimage_tamper)

    # 8. rollback without a governed live preimage archive
    def rollback_no_live_preimage(run):
        approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        shutil.rmtree(os.path.join(MROOT, run, "preimages"), ignore_errors=True)
        r = cli("rollback", "--state", run)
        return r[0] != 0 and "preimage" in r[2].lower()
    n("rollback without the governed live preimage archive", rollback_no_live_preimage)

    # 9. rollback whose archived live preimage bytes do not match the recorded hash — fail closed WITHOUT
    #    corrupting the live artifact (the archive is VERIFIED before any write to the live file)
    def rollback_wrong_bytes(run):
        approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        applied = _sha(live_path(run))
        pdir = os.path.join(MROOT, run, "preimages")
        for dp, _dn, fns in os.walk(pdir):
            for fn in fns:
                with open(os.path.join(dp, fn), "wb") as f:
                    f.write(b"CORRUPTED-PREIMAGE")
        r = cli("rollback", "--state", run)
        live_intact = _sha(live_path(run)) == applied     # the failed rollback never wrote the corrupted bytes live
        return r[0] != 0 and ("does not match" in r[2] or "did not restore" in r[2] or "preimage" in r[2].lower()) and live_intact
    n("rollback with corrupted archive fails closed WITHOUT corrupting the live file", rollback_wrong_bytes)

    # 9b. a live ROLLBACK may not escape the artifact root (tampered _state manifest/target -> `../victim`)
    def rollback_escape(run):
        import hashlib
        approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        victim = os.path.join(MROOT, run, "victim.qmd")
        victim_before = os.path.exists(victim)
        # tamper BOTH the reviewed repair record AND the persisted live_batch to escape to ../victim.qmd, and place a
        # matching archive so an UNGUARDED rollback would write attacker bytes outside the root and pass its post-hash.
        rrp = os.path.join(MROOT, run, "repair_record.yml"); rrd = yaml.safe_load(open(rrp, encoding="utf-8"))
        rrd["target_file"] = "../victim.qmd"; yaml.safe_dump(rrd, open(rrp, "w", encoding="utf-8"), sort_keys=False)
        p = os.path.join(MROOT, run, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8"))
        d["live_artifact"]["live_batch"]["baseline_manifest"][0]["target_file"] = "../victim.qmd"
        d["live_artifact"]["live_batch"]["baseline_manifest"][0]["preimage_hash"] = hashlib.sha256(b"EVIL").hexdigest()
        d["live_artifact"]["target"] = "../victim.qmd"
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"), sort_keys=False)
        pdir = os.path.join(MROOT, run, "preimages", "ext_synth_write_01-live"); os.makedirs(pdir, exist_ok=True)
        open(os.path.join(pdir, wb._mangle("../victim.qmd")), "wb").write(b"EVIL")
        r = cli("rollback", "--state", run)
        escaped = os.path.exists(victim) and not victim_before
        return r[0] != 0 and not escaped
    n("a live rollback escaping the artifact root (tampered _state target) is refused", rollback_escape)

    # 9c. a reparse point (symlink/junction) that redirects an approved PUBLIC target into an EXCLUDED subtree is
    #     refused — the exclusion + redirect guard is re-run on the RESOLVED realpath, not just the lexical target.
    def reparse_into_excluded(run):
        rmrun(run)
        d = os.path.join(MROOT, run); croot = os.path.join(d, "course_root")
        os.makedirs(os.path.join(croot, "private"), exist_ok=True)
        with open(os.path.join(croot, "private", "page.qmd"), "wb") as f:
            f.write(as_lf())                      # the excluded/private target (holds the W(alpha,beta) anchor)
        excluded_before = _sha(os.path.join(croot, "private", "page.qmd"))
        try:
            os.symlink(os.path.join(croot, "private"), os.path.join(croot, "notes"))   # notes -> private (excluded)
            if not os.path.islink(os.path.join(croot, "notes")):
                return "SKIP"
        except (OSError, NotImplementedError, AttributeError):
            return "SKIP"
        aroot = os.path.relpath(croot, MROOT).replace(os.sep, "/")
        spec = _deep(_load("external_operation.yml"), {"readable_scope": ["notes/page.qmd"], "artifact_root": aroot})
        repair = _deep(_load("repair_record.yml"), {"preimage_sha256": "__DELETE__", "postimage_sha256": "__DELETE__", "target_file": "notes/page.qmd"})
        for nm, dd in {"external_operation.yml": spec, "selection_request.yml": _load("selection_request.yml"),
                       "repair_record.yml": repair, "findings_seed.yml": _load("findings_seed.yml")}.items():
            yaml.safe_dump(dd, open(os.path.join(d, nm), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
        sp = os.path.join(run, "external_operation.yml").replace("\\", "/")
        cli("open", "--spec", sp, "--state", run); cli("preview", "--state", run)
        cli("approve", "--state", run, "--by", "Matt Hester", "--response", "yes")
        r = cli("apply", "--state", run)
        # the excluded/private file must be untouched (the redirect+exclusion guard fired before any write)
        unchanged = _sha(os.path.join(croot, "private", "page.qmd")) == excluded_before
        return r[0] != 0 and ("excluded/private path" in r[2] or "reparse point" in r[2] or "resolves" in r[2]) and unchanged
    n("a reparse point redirecting a public target into an excluded subtree", reparse_into_excluded)

    # 9d. a _state-tampered byte-identity (pre-approving the current out-of-band live bytes) cannot defeat the
    #     TOCTOU guard — the references are trusted/digest-bound, not read from the persisted batch.
    def tampered_byte_identity(run):
        import hashlib
        import polish_lineends as _le
        approved(run)
        live = live_path(run)
        with open(live, "ab") as f:                        # BINARY append (avoid text-mode CRLF translation -> mixed)
            f.write(b"\n<!-- out of band edit -->\n")       # the live file changed after preview (stays LF)
        pprime = open(live, "rb").read()
        # tamper BOTH the workspace line-ending model AND the change batch to pre-approve the current (P') bytes
        for path, key in ((os.path.join(MROOT, run, "workspace.yml"), "line_ending_model"),
                          (os.path.join(MROOT, run, "change_batch.yml"), "byte_identity")):
            dd = yaml.safe_load(open(path, encoding="utf-8"))
            blk = dd[key]
            blk["source_bytes_sha256"] = hashlib.sha256(pprime).hexdigest()
            ck = "canonical_text_sha256" if key == "line_ending_model" else "canonical_preimage_sha256"
            blk[ck] = hashlib.sha256(_le.to_canonical_text(pprime).encode("utf-8")).hexdigest()
            yaml.safe_dump(dd, open(path, "w", encoding="utf-8"), sort_keys=False)
        r = cli("apply", "--state", run)
        survived = open(live, "rb").read() == pprime      # apply refused; the out-of-band edit is NOT clobbered
        return r[0] != 0 and survived
    n("a _state-tampered byte-identity cannot defeat the live TOCTOU guard", tampered_byte_identity)

    # 10. mixed/unsupported live source representation fails closed at open
    def mixed_source(run):
        spec = stage(run, b"line one\r\nline two\nline three\r\n")   # mixed CRLF + bare LF
        r = cli("open", "--spec", spec, "--state", run)
        return r[0] != 0 and ("unsupported/ambiguous" in r[2] or "ambiguous" in r[2])
    n("a mixed-line-ending live source (fails closed at open)", mixed_source)

    # 11. a CR-introducing repair keeps the canonical postimage LF (refused)
    def cr_repair(run):
        spec = stage(run, as_lf(), repair_over={"transforms": [{"anchor": "W(alpha, beta)", "replacement": "W(beta,\r alpha)", "occurrences": 1}]})
        cli("open", "--spec", spec, "--state", run)
        r = cli("preview", "--state", run)
        return r[0] != 0 and "carriage return" in r[2]
    n("a repair introducing a carriage return", cr_repair)

    # 12. a declined approval performs no live write
    def declined(run):
        spec = stage(run, as_lf())
        before = _sha(live_path(run))
        cli("open", "--spec", spec, "--state", run); cli("preview", "--state", run)
        r = cli("approve", "--state", run, "--by", "Matt Hester", "--response", "No, hold off.")
        return r[0] != 0 and "declined" in r[2] and _sha(live_path(run)) == before and not os.path.exists(os.path.join(MROOT, run, "write_authorization.yml"))
    n("a declined approval performs no live write", declined)

    # 13. risk_category is DERIVED (descriptive), not settable by the request/spec to gain a path
    def risk_not_request_controlled(run):
        # a spec/request field claiming a low risk must NOT appear as the batch's risk_category; it is derived from finding_class
        spec = stage(run, as_lf(), spec_over={"risk_category": "trivial_self_asserted", "operation": {"risk_category": "trivial"}})
        cli("open", "--spec", spec, "--state", run); cli("preview", "--state", run)
        axes = (batch(run).get("coherence") or {}).get("axes") or {}
        # EXT-WF1 is mechanical -> derived risk must be 'bounded_mechanical', never the self-asserted 'trivial*'
        return axes.get("risk_category") == "bounded_mechanical"
    n("risk_category is derived, not self-asserted by the request", risk_not_request_controlled)

    # 14. no leftover temp-sibling files after a normal atomic live write (atomicity leaves no residue)
    def no_temp_residue(run):
        approved(run); cli("apply", "--state", run); cli("recheck", "--state", run)
        croot = os.path.join(MROOT, run, "course_root")
        residue = [f for f in os.listdir(croot) if f.startswith(".polish_tmp_")]
        return not residue
    n("an atomic live write leaves no temp-sibling residue", no_temp_residue)

    run = os.path.join(STATE, "live_neg")
    for i, (name, fn) in enumerate(cases, 1):
        rmrun(run)
        try:
            res = fn(run)
        except Exception as e:  # noqa: BLE001
            res = False; name += " [raised %r]" % e
        rmrun(run)
        if res == "SKIP":
            # GOVERNED SHAPE. These cases are platform/privilege dependent (symlink creation, junctions), so
            # they genuinely cannot run everywhere — but "could not run" must never read as "ran and was
            # clean". The id is the case's position in the ordered `cases` list, which is the only stable
            # handle it has, and check:skip_inventory reconciles it against the expected-skip inventory.
            print("  [neg %2d] %s" % (i, name))
            print("  SKIPPED[LA%02d]: %s — the privilege or platform facility this negative test needs is "
                  "not available here, so the fail-closed behaviour it proves was NOT exercised" % (i, name))
        elif res:
            print("  [neg %2d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [neg %2d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("live negative %d not fail-closed: %s" % (i, name))


def main():
    print("=== curriculum-agent-v3 LIVE artifact-root Apply validation (synthetic roots under _state) ===")
    print("-- POSITIVE: byte-identity preservation (LF / CRLF / no-final-newline) --")
    positive_byte_identity()
    positive_answer_plus_apply()
    positive_views()
    positive_failed_recheck_rollback()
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
    print("RESULT: 0 FAILURE\nVERDICT: OK (live artifact-root Apply: exact-preview-bound, byte-identity-preserving, "
          "TOCTOU-guarded, atomic, exact-byte reversible; escapes + tampering fail closed; no commit/publish)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
