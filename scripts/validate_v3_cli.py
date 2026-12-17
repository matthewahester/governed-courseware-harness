#!/usr/bin/env python3
"""curriculum-agent-v3 — operator-interface (polish_cli) validator.

Drives scripts/polish_cli.py as SEPARATE SUBPROCESS invocations — the way an operator runs it — over the three
authorized synthetic scenarios, proving: the full lifecycle is exercisable through one command surface (each
invocation reconstructs from durable state; distinct real pids evidence separate processes); human-readable AND
JSON output are available; deferred findings are shown as a normal group; and every required negative fails
closed with a specific error (not a traceback), NEVER a fourth proof and NEVER a raw-engine bypass. It also
verifies the operator interface + adapters are pure/thin (no proof ids or workbench bypass in the generic CLI)
and that committed synthetic fixtures are deterministic across a normal run (volatile session fields normalized).
Exit 0 only if the positive flow holds and every negative fails closed. Writes only inside its own validation
world; every read-only guard digests BOTH the tree an operation actually exercises and the original checkout.
"""
import functools
import hashlib
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_workbench as wb  # noqa: E402
import polish_scenarios as ps  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = "scripts/polish_cli.py"
# WHERE THIS VALIDATOR WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). This validator drives polish_cli.py as a
# SUBPROCESS and hands it root-relative `--state`, spec, answer-file and artifact_root paths; the CLI resolves
# every one of them against ITS OWN repository root (the directory its file lives in, or its working
# directory). An earlier attempt moved only `--state` off the repository and was reverted, because one run's
# outputs were then split across two roots. What moves now is the ROOT THE CLI RUNS FROM: `MROOT` is an
# independent byte copy of the checkout's working files (the code and the committed synthetic inputs; no
# `.git`, no `_state`) inside this validator's own `_scratch` allocation, the CLI is invoked from it, and every
# run is `<MROOT>/_state/polish/<run>` - the same relative layout, so every path the cases hand the CLI is
# unchanged in form. Until 2026-09-19 the runs were the repository's gitignored `_state/polish/`, which is
# why this validator had to run alone in the suite. This validator stages its inputs from the committed
# fixtures under ROOT; what the CLI then OPENS through a root-relative `artifact_root` is the mirror's copy.
WORLD = rt.ValidationWorld("operator-cli-")
MROOT = WORLD.mirror()
STATE = os.path.join("_state", "polish")
# THE TWO TREES EVERY READ-ONLY GUARD OBSERVES (CURR-SUITE-STATE-ISOLATION-V01-002, finding F1). Because the
# CLI runs FROM MROOT, a root-relative `artifact_root` in a committed fixture (the external synthetic course,
# the accessibility corpus) resolves to the MIRROR's copy: that copy is the tree the operation actually opens,
# and the one a write would land in. The original under ROOT is a different tree the operation never reads.
# Until 2026-09-20 the before/after digests read only the original, so a read-only operation could have
# modified the exercised copy without a guard noticing. Each guard now digests BOTH trees, by name: the
# exercised copy (where a write would land) and the original (which must stay untouched regardless of where
# the operation looked). Neither the operation's own "course_files_written" report nor a clean `git status`
# over ROOT stands in for these digests. The maps are module-level so a probe can point a label at a
# disposable tree; the validator itself never mutates either tree.
SYN = "examples/polish_external/synthetic"
AR_SYN = "examples/accessibility_readiness/synthetic_pages"
EXT_TREES = {"exercised copy (mirror)": os.path.join(MROOT, SYN, "course"),
             "original (checkout)": os.path.join(ROOT, SYN, "course")}
AR_TREES = {"exercised copy (mirror)": os.path.join(MROOT, AR_SYN, "course"),
            "original (checkout)": os.path.join(ROOT, AR_SYN, "course")}
# The only digest exclusions this validator uses, each bound to one context (C1): the paths a demo legitimately
# writes in the MIRROR it runs from, and the dirt-handling fixture's own git-administrative directory.
MIRROR_RUNTIME_PATHS = ("_state", "scripts/__pycache__")
DIRT_FIXTURE_GIT = (".git",)
FAILURES = []
# Sub-assertions that could not be exercised because this checkout lacks something they read (git
# metadata, a sibling root). They are REPORTED, never silently dropped: a case that quietly tested
# less than it claims is how a suite comes to pass for the wrong reason. They never suppress a
# FAILURE, and every safety-critical half of a split case is still asserted unconditionally.
NOT_EXERCISED = []


def cli(*args):
    r = subprocess.run([sys.executable, CLI, *args], cwd=MROOT, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


rmrun = functools.partial(rt.remove_polish_run, root=MROOT)


def _tree_digest(root, exclude=()):
    """sha256 over EVERY file under `root`: relative path and bytes, in sorted order, so an added, removed,
    renamed, or rewritten file all move it, whatever directory it sits in - a `_state`, `__pycache__` or
    `.git` INSIDE a read-only course counts like any other path (CURR-SUITE-STATE-ISOLATION-V01-003, C1;
    until 2026-09-20 those three names were skipped at any depth, so a file planted under `course/_state/`
    left the course digest unchanged). `exclude` names the ONLY paths left out, as root-relative paths of
    specific directories the caller knows the operation legitimately writes (an execution copy's own
    top-level `_state`, its `scripts/__pycache__`); it is matched on the relative path, so an allowed
    top-level `_state` does not exempt a nested `examples/.../course/_state`. Ordinary course guards pass
    nothing."""
    h = hashlib.sha256()
    skip = {e.replace("\\", "/").strip("/") for e in exclude}
    for dp, dns, fns in os.walk(root):
        rel_dir = os.path.relpath(dp, root).replace(os.sep, "/")
        rel_dir = "" if rel_dir == "." else rel_dir + "/"
        dns[:] = sorted(d for d in dns if (rel_dir + d) not in skip)
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            h.update((rel_dir + fn).encode("utf-8") + b"\0")
            with open(full, "rb") as f:
                h.update(f.read())
            h.update(b"\0")
    return h.hexdigest()


def _snapshot(trees):
    """One digest per named tree (`trees`: label -> path), taken BEFORE an operation."""
    return {label: _tree_digest(path) for label, path in trees.items()}


def _assert_unchanged(trees, before, what):
    """Re-digest every tree in `before`; a FAILURE per tree that moved, naming the tree, its path and the
    operation. Returns the labels that moved (empty when every tree is as it was)."""
    moved = [label for label, digest in before.items() if _tree_digest(trees[label]) != digest]
    for label in moved:
        FAILURES.append("%s MODIFIED the %s at %s (must be read-only)" % (what, label, trees[label]))
    return moved


# ============================ POSITIVE operator flow ============================
def positive_flow():
    print("-- operator flow driven through polish_cli (each command a SEPARATE process) --")
    rc, out, _ = cli("scenarios", "--json")
    scns = {s["proof_id"] for s in json.loads(out)}
    if scns != set(ps.authorized_scenarios()) or len(scns) != 3:
        FAILURES.append("scenarios command does not list exactly the three authorized scenarios: %s" % sorted(scns))
    else:
        print("  [scenarios] exactly the three authorized scenarios: %s" % sorted(scns))

    # step-by-step (polish_discovery_resumption exercises the question/answer path across separate processes)
    run = os.path.join(STATE, "cli_flow_p3")
    rmrun(run)
    steps = [("init", "--scenario", "polish_discovery_resumption", "--state", run), ("inspect", "--state", run),
             ("questions", "--state", run), ("answer", "--state", run), ("preview", "--state", run),
             ("apply", "--state", run), ("recheck", "--state", run), ("report", "--state", run)]
    for st in steps:
        rc, out, err = cli(*st)
        if rc != 0:
            FAILURES.append("cli %s failed (%d): %s" % (st[0], rc, (err or out).strip()[:160]))
            rmrun(run)
            return
    # status (json) shows the durable result: F1/F2 resolved, F3 deferred (shown, not lost); distinct pids
    rc, out, _ = cli("status", "--state", run, "--json")
    d = json.loads(out)
    groups = {k: [f["finding_id"] for f in v] for k, v in d["findings"].items()}
    if "F3" not in groups.get("deferred", []) or set(groups.get("resolved", [])) != {"F1", "F2"}:
        FAILURES.append("cli status durable result wrong: %s" % groups)
    if d["lane"] != "authoring" or d["target_surface"] != "public" or d["purpose"] != "polish":
        FAILURES.append("cli status run attributes wrong")
    rc, hist, _ = cli("history", "--state", run, "--json")
    pids = {s["pid"] for s in json.loads(hist)["sessions"] if isinstance(s["pid"], int)}
    if len(pids) < 3:
        FAILURES.append("operator flow not multi-process: < 3 distinct pids (%s)" % sorted(pids))
    else:
        print("  [flow] init->inspect->questions->answer->preview->apply->recheck->report through the CLI; "
              "F1/F2 resolved, F3 deferred (shown); %d distinct process ids" % len(pids))
    coh = wb.verify_coherence(os.path.join(MROOT, run))
    if coh:
        FAILURES.append("cli-driven durable state incoherent: %s" % coh)
    else:
        print("  [flow] durable state coherent (verify_coherence: 0 problem)")

    # an explicit `rollback` of the applied+rechecked repair must be COMPLETE: the artifact reverts AND the
    # reverted findings return to `deferred` (re-selectable) — never left `resolved` over a reverted artifact.
    disc = wb.load_baseline(os.path.join(MROOT, run))["discovery_hash"]
    rc, out, err = cli("rollback", "--state", run, "--json")
    if rc != 0:
        FAILURES.append("cli rollback failed (%d): %s" % (rc, (err or out).strip()[:160]))
    else:
        led = wb.load_ledger(os.path.join(MROOT, run))
        disp = {f["finding_id"]: f["disposition"] for f in led["findings"]}
        reverted = [fid for fid in ("F1", "F2") if disp.get(fid) != "deferred"]
        art_reverted = wb.artifact_hash(os.path.join(MROOT, run), "working/artifact.qmd") == disc
        coh2 = wb.verify_coherence(os.path.join(MROOT, run))
        if reverted:
            FAILURES.append("rollback left findings not reconciled to deferred: %s (%s)" % (reverted, disp))
        elif not art_reverted:
            FAILURES.append("rollback did not revert the artifact to the discovery preimage")
        elif coh2:
            FAILURES.append("durable state incoherent after rollback: %s" % coh2)
        else:
            print("  [rollback] explicit rollback reverted the artifact AND reconciled F1/F2 -> deferred; coherent (no standing repair over a reverted artifact)")
    rmrun(run)

    # the AP-owned + rollback-demonstration scenarios also drive end to end via the `run` demo
    for pid in ("ap_polish_proof_2", "public_course_repair"):
        run = os.path.join(STATE, "cli_run_" + pid)
        rmrun(run)
        rc, out, err = cli("run", "--scenario", pid, "--state", run, "--json")
        if rc != 0:
            FAILURES.append("cli run %s failed (%d): %s" % (pid, rc, (err or out).strip()[:160]))
        else:
            d = json.loads(out)
            if d["coherence_problems"]:
                FAILURES.append("cli run %s incoherent: %s" % (pid, d["coherence_problems"]))
            else:
                print("  [run %s] full demo through the CLI -> findings %s ; coherent" % (pid, d["findings"]))
        rmrun(run)


# ============================ fail-closed NEGATIVES (driven through the CLI) ============================
def negatives():
    print("-- fail-closed negatives (each a specific error, not a traceback) --")
    run = os.path.join(STATE, "cli_neg")
    cases = []

    def prep(answer=True):
        rmrun(run)
        cli("init", "--scenario", "polish_discovery_resumption", "--state", run)
        cli("inspect", "--state", run)
        if answer:
            cli("answer", "--state", run)
        return run

    # 1. opening a missing/corrupt workspace
    def n_missing():
        rmrun(run)
        rc, _o, err = cli("status", "--state", run)
        return rc != 0 and "no Polish workspace" in err
    cases.append(("open a missing/corrupt workspace", n_missing))

    # 2. an unauthorized / fourth proof (widening the proof set) fails closed at the interface
    def n_fourth_scenario():
        rc, _o, err = cli("init", "--scenario", "ap_polish_proof_4", "--state", os.path.join(STATE, "cli_bad"))
        rmrun(os.path.join(STATE, "cli_bad"))
        return rc != 0 and "unauthorized scenario" in err
    cases.append(("an unauthorized / fourth proof scenario at the interface", n_fourth_scenario))

    # 3. apply without a preview
    def n_apply_no_preview():
        prep()
        rc, _o, err = cli("apply", "--state", run)
        return rc != 0 and ("previewed" in err or "missing" in err)
    cases.append(("apply without a preview", n_apply_no_preview))

    # 4. operating from a STALE ARTIFACT (tampered after inspection)
    def n_stale_artifact():
        prep()
        art = os.path.join(MROOT, run, "working", "artifact.qmd")
        with open(art, "a", encoding="utf-8") as f:
            f.write("\n<!-- tampered -->\n")
        rc, _o, err = cli("preview", "--state", run)
        return rc != 0 and "moved baseline" in err
    cases.append(("operating from a stale (tampered) artifact", n_stale_artifact))

    # 5. operating from a STALE PLAN (tampered resolved_run_plan)
    def n_stale_plan():
        prep()
        p = os.path.join(MROOT, run, "resolved_run_plan.yml")
        d = yaml.safe_load(open(p, encoding="utf-8")); d["authorization"] = "promote_public"
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
        rc, _o, err = cli("status", "--state", run)
        return rc != 0 and "stale" in err.lower()
    cases.append(("operating from a stale resolved plan", n_stale_plan))

    # 6. an illegal lifecycle transition (select a resolved finding)
    def n_illegal_transition():
        prep()
        cli("preview", "--state", run); cli("apply", "--state", run); cli("recheck", "--state", run)
        rc, _o, err = cli("select", "--state", run, "--finding", "F1")
        return rc != 0 and "illegal finding lifecycle transition" in err
    cases.append(("an illegal lifecycle transition (select a resolved finding)", n_illegal_transition))

    # 7. recording an answer against the WRONG finding
    def n_wrong_answer():
        prep(answer=False)
        bad = os.path.join(MROOT, run, "bad_answer.yml")
        a = yaml.safe_load(open(os.path.join(ROOT, ps.get("polish_discovery_resumption").answer_input), encoding="utf-8"))
        a["finding_ref"] = "F1"; a["scope"] = "finding F1 only"
        yaml.safe_dump(a, open(bad, "w", encoding="utf-8"))
        rc, _o, err = cli("answer", "--state", run, "--answer-file", os.path.relpath(bad, MROOT))
        return rc != 0 and ("awaiting_human" in err or "does not name" in err or "no open question" in err)
    cases.append(("a human answer recorded against the wrong finding", n_wrong_answer))

    # 8. rollback without a change batch (no valid on-disk preimages)
    def n_rollback_no_batch():
        rmrun(run)
        cli("init", "--scenario", "public_course_repair", "--state", run)
        cli("inspect", "--state", run)
        rc, _o, err = cli("rollback", "--state", run)
        return rc != 0 and "no change batch" in err
    cases.append(("rollback without a change batch / preimages", n_rollback_no_batch))

    # 9. a defer/reject without a substantive reason
    def n_defer_no_reason():
        prep(answer=False)
        rc, _o, err = cli("defer", "--state", run, "--finding", "F1")
        return rc != 0 and "reason" in err
    cases.append(("defer/reject without a substantive reason", n_defer_no_reason))

    # 10. a CORRUPT (malformed-YAML) durable file -> a specific fail-closed message, NOT a traceback
    def n_corrupt_yaml():
        prep(answer=False)
        with open(os.path.join(MROOT, run, "workspace.yml"), "w", encoding="utf-8") as f:
            f.write("workspace_id: 'unterminated\n  : : :\n")
        rc, _o, err = cli("status", "--state", run)
        return rc != 0 and "malformed/corrupt" in err and "Traceback" not in err
    cases.append(("a corrupt (malformed-YAML) durable file (specific error, not a traceback)", n_corrupt_yaml))

    # 11. the `run` demo pointed at a committed path (outside _state/polish/) fails closed (no traceback; no delete).
    #     The CLI runs FROM the mirror, so the tree a delete would have hit is the MIRROR's copy of the proof
    #     directory: it is digested before and after, and the original's README is asserted present as before.
    def n_run_bad_state():
        proof = "examples/polish_proofs/public_course_repair"
        exercised = os.path.join(MROOT, proof)
        before = _tree_digest(exercised)
        rc, _o, err = cli("run", "--scenario", "public_course_repair", "--state", proof)
        return rc != 0 and "_state/polish/" in err and "Traceback" not in err \
            and os.path.exists(os.path.join(ROOT, proof, "README.md")) \
            and _tree_digest(exercised) == before
    cases.append(("the run demo pointed outside _state/polish/ (fail closed; committed tree untouched)", n_run_bad_state))

    for i, (name, fn) in enumerate(cases, 1):
        try:
            ok = fn()
        except Exception as e:  # noqa: BLE001
            ok = False
            name += " [raised %r]" % e
        rmrun(run)
        if ok:
            print("  [neg %d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [neg %d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("cli negative %d not fail-closed: %s" % (i, name))


# ============================ structure + determinism ============================
def structure_and_determinism():
    print("-- structure + determinism --")
    for path, who in ((os.path.join(HERE, "polish_cli.py"), "operator CLI"),
                      (os.path.join(HERE, "polish_scenarios.py"), "scenario adapters")):
        b = wb.driver_bypass_problems(path)
        if b:
            FAILURES.append("%s bypasses the workbench: %s" % (who, b))
        else:
            print("  [structure] %s routes lifecycle/apply/rollback through the workbench -> OK" % who)
    cli_pure = wb.runtime_purity_problems(os.path.join(HERE, "polish_cli.py"))
    if cli_pure:
        FAILURES.append("operator CLI embeds proof-specific ids/answers: %s" % cli_pure)
    else:
        print("  [structure] operator CLI embeds no proof id / expected answer -> OK")

    # determinism: two `run` demos + a status re-render produce identical committed... here we assert the DEMO
    # emits nothing under examples/ (demos live only in _state/) so a normal run never dirties the committed tree.
    # The demos run FROM the mirror, so the tree they could dirty is the MIRROR; the original checkout's
    # `git status` is kept as the independent guarantee over ROOT. The mirror digest leaves out exactly the two
    # runtime-owned paths a demo legitimately writes in the tree it runs from - its top-level `_state/` (the run
    # area) and `scripts/__pycache__/` (the interpreter's bytecode for the mirror's own modules) - named as
    # root-relative paths, so a `_state` or `__pycache__` anywhere else in the mirror (inside a copied course,
    # say) still counts (C1).
    run = os.path.join(STATE, "cli_det")
    rmrun(run)
    cli("run", "--scenario", "polish_discovery_resumption", "--state", run)
    before = _git_dirty()
    mirror_before = _tree_digest(MROOT, exclude=MIRROR_RUNTIME_PATHS)
    rmrun(run)
    cli("run", "--scenario", "polish_discovery_resumption", "--state", run)
    after = _git_dirty()
    mirror_moved = _tree_digest(MROOT, exclude=MIRROR_RUNTIME_PATHS) != mirror_before
    rmrun(run)
    if before != after:
        FAILURES.append("a normal CLI demo dirties the committed tree (nondeterministic): %s" % ((after - before) | (before - after)))
    if mirror_moved:
        FAILURES.append("a normal CLI demo wrote outside _state/ in the tree it runs from (the mirror %s)" % MROOT)
    if before == after and not mirror_moved:
        print("  [determinism] CLI demos write only under _state/polish/; the tree they run from (mirror) and the "
              "committed tree (checkout) unchanged (no manual restore)")


def _git_dirty():
    r = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
    return {ln[3:] for ln in r.stdout.splitlines() if not ln.endswith("/") and "_state/" not in ln}


# ============================ EXTERNAL operations (file-supplied, proof-neutral) ============================
_DELETE = "__DELETE__"


def _deep(dst, over):
    for k, v in (over or {}).items():
        if v == _DELETE:
            dst.pop(k, None)
        elif isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep(dst[k], v)
        else:
            dst[k] = v
    return dst


def _stage_external(run, spec_over=None, req_over=None, repair_over=None):
    rmrun(run)
    d = os.path.join(MROOT, run)
    os.makedirs(d, exist_ok=True)

    def load(f):
        return yaml.safe_load(open(os.path.join(ROOT, SYN, f), encoding="utf-8"))
    files = {"external_operation.yml": _deep(load("external_operation.yml"), spec_over),
             "selection_request.yml": _deep(load("selection_request.yml"), req_over),
             "repair_record.yml": _deep(load("repair_record.yml"), repair_over),
             "findings_seed.yml": load("findings_seed.yml")}
    for name, data in files.items():
        yaml.safe_dump(data, open(os.path.join(d, name), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
    return run


def _dirt_course():
    """A COPY of the committed synthetic course under the world's scratch, made a git repository of its own
    (one commit) when git is available, so the adapter's working-tree report reads that copy exactly as it
    read the repository's tree before. Until 2026-09-19 the dirt-handling case planted its file in the
    committed course itself: a transient write into the tracked tree that a tree-hashing validator running
    beside this one could observe as drift (CURR-SUITE-STATE-ISOLATION-V01-001). The file bytes are the
    committed ones; without git the reporting half of the case is reported NOT_EXERCISED, as it already was
    for a checkout without git metadata."""
    dst = WORLD.scratch("ext_dirt_course")
    shutil.copytree(os.path.join(ROOT, SYN, "course"), dst, dirs_exist_ok=True)
    for args in (["init", "-q"], ["add", "-A"],
                 ["-c", "user.name=validate_v3_cli", "-c", "user.email=validate_v3_cli@localhost",
                  "commit", "-q", "-m", "synthetic course copy for the dirt-handling case"]):
        try:
            r = subprocess.run(["git"] + args, cwd=dst, capture_output=True, text=True)
        except OSError:
            break
        if r.returncode != 0:
            break
    return dst


def external_flow():
    print("-- EXTERNAL operation flow (file-supplied; a DISTINCT entry type from a proof) --")
    run = os.path.join(STATE, "cli_ext_flow")
    _stage_external(run)
    before = _snapshot(EXT_TREES)      # the exercised copy under the mirror AND the original under ROOT
    rc, out, err = cli("open", "--spec", os.path.join(run, "external_operation.yml").replace("\\", "/"), "--state", run, "--json")
    if rc != 0:
        FAILURES.append("external open failed (%d): %s" % (rc, (err or out).strip()[:200])); rmrun(run); return
    d = json.loads(out)
    if d.get("entry_type") != "external_operation" or d["authorities"]["proof_authorization"] is not None:
        FAILURES.append("external open is not a distinct non-proof entry: %s" % d.get("authorities"))
    if d["authorities"]["artifact_write_authority"] is not False or d["writable_scope"]:
        FAILURES.append("read-only external op reports write authority / a writable scope: %s" % d["authorities"])
    # opening an external op must NOT add a fourth proof scenario
    rc, sc, _ = cli("scenarios", "--json")
    if len(json.loads(sc)) != 3:
        FAILURES.append("opening an external op changed the authorized proof set (now %d)" % len(json.loads(sc)))
    # findings loaded from the declarative seed; preview reproduces the declarative diff; NO course write
    rc, fnd, _ = cli("findings", "--state", run, "--json")
    if "EXT-F1" not in [f["finding_id"] for g in json.loads(fnd)["findings"].values() for f in g]:
        FAILURES.append("external findings did not load the declarative seed (EXT-F1)")
    rc, pv, err = cli("preview", "--state", run, "--json")
    if rc != 0:
        FAILURES.append("external preview failed (%d): %s" % (rc, (err or out).strip()[:200]))
    else:
        pd = json.loads(pv)
        phys = [m["target_file"] for m in pd["baseline_manifest"]]           # physical write target = sandboxed working copy
        course = [m.get("course_target") for m in pd["baseline_manifest"]]    # policy target = the course-relative path
        if "W(beta, alpha)" not in pd["diff"] or "-course). In prose it names a widget as `W(alpha, beta)`" not in pd["diff"]:
            FAILURES.append("external preview did not reproduce the declarative diff")
        if phys != ["working/page.qmd"] or course != ["page.qmd"]:
            FAILURES.append("external preview manifest wrong (phys=%s course=%s)" % (phys, course))
    moved = _assert_unchanged(EXT_TREES, before, "the read-only external operation (open/findings/preview)")
    # apply must fail closed (read-only: no write-authorization grant)
    rc, _o, err = cli("apply", "--state", run)
    if not (rc != 0 and "read-only" in err and ("write-authorization" in err or "grant" in err)):
        FAILURES.append("external apply did not fail closed for a read-only op: %s" % err.strip()[:160])
    if not moved:   # the refused apply must not have written either (one report per moved tree, not two)
        _assert_unchanged(EXT_TREES, before, "the refused read-only external apply")
    coh = wb.verify_coherence(os.path.join(MROOT, run))
    if coh:
        FAILURES.append("external durable state incoherent: %s" % coh)
    if not FAILURES:
        print("  [external] open(non-proof)->findings(seed)->preview(declarative diff, no write)->apply(fail-closed); "
              "course unchanged (exercised copy under the mirror AND the original under the checkout); coherent; "
              "proof set still 3")
    rmrun(run)


def external_negatives():
    print("-- EXTERNAL operation fail-closed negatives --")
    run = os.path.join(STATE, "cli_ext_neg")
    cases = []

    def open_only(spec_over=None, req_over=None):
        _stage_external(run, spec_over=spec_over, req_over=req_over)
        return cli("open", "--spec", os.path.join(run, "external_operation.yml").replace("\\", "/"), "--state", run)

    def n(name, fn):
        cases.append((name, fn))

    n("no human authorization record", lambda: (lambda r: r[0] != 0 and ("authorized_by" in r[2] or "human_authorization" in r[2]))(open_only({"human_authorization": {"authorized_by": ""}})))
    n("a spec that authorizes itself", lambda: (lambda r: r[0] != 0 and "not a human authorizer" in r[2])(open_only({"human_authorization": {"authorized_by": "self"}})))
    n("a model/AI self-authorizer ('Claude')", lambda: (lambda r: r[0] != 0 and "not a human authorizer" in r[2])(open_only({"human_authorization": {"authorized_by": "Claude"}})))
    n("a CASE-VARIED private/excluded path in a public op", lambda: (lambda r: r[0] != 0 and "private/excluded path" in r[2])(open_only({"readable_scope": ["page.qmd", "ASSESSMENT_PRODUCTION/secret.qmd"]})))
    n("a request declaring a proof_id (proof-neutral binding)", lambda: (lambda r: r[0] != 0 and ("proof_id" in r[2] or "proof-gated" in r[2]))(open_only(req_over={"proof_id": "ap_polish_proof_2"})))
    n("unknown purpose", lambda: (lambda r: r[0] != 0 and "purpose unknown" in r[2])(open_only({"operation": {"purpose": "bogus"}})))
    n("unknown lane", lambda: (lambda r: r[0] != 0 and "owner_lane unknown" in r[2])(open_only({"operation": {"owner_lane": "bogus"}})))
    n("release/out-of-remit authorization ceiling", lambda: (lambda r: r[0] != 0 and "authorization_ceiling" in r[2])(open_only({"operation": {"authorization_ceiling": "release"}})))
    n("unknown target surface", lambda: (lambda r: r[0] != 0 and "target_surface unknown" in r[2])(open_only({"operation": {"target_surface": "bogus"}})))
    n("a readable target outside the declared root", lambda: (lambda r: r[0] != 0 and ("escapes the root" in r[2] or "outside artifact_root" in r[2]))(open_only({"readable_scope": ["../escape.qmd"]})))
    n("a private/excluded path in a public operation", lambda: (lambda r: r[0] != 0 and "private/excluded path" in r[2])(open_only({"readable_scope": ["page.qmd", "private/secret.qmd"]})))
    n("a writable scope declared in the spec (write authority lives in the separate grant)", lambda: (lambda r: r[0] != 0 and "writable_scope must be empty" in r[2])(open_only({"writable_scope": ["page.qmd"]})))
    n("executable code in the spec", lambda: (lambda r: r[0] != 0 and "executable code" in r[2])(open_only({"human_authorization": {"scope_statement": "read-only; import os then os.system('x')"}})))
    n("an unregistered/code adapter", lambda: (lambda r: r[0] != 0 and "unregistered/code adapter" in r[2])(open_only({"adapter": "my_evil_adapter.py"})))
    n("entry_type declaring a proof", lambda: (lambda r: r[0] != 0 and "entry_type must be 'external_operation'" in r[2])(open_only({"entry_type": "proof"})))

    def n_init_as_proof():
        rc, _o, err = cli("init", "--scenario", "ext_synth_readonly_01", "--state", os.path.join(STATE, "cli_ext_asproof"))
        rmrun(os.path.join(STATE, "cli_ext_asproof"))
        return rc != 0 and "unauthorized scenario" in err
    n("an external operation id offered as a proof scenario", n_init_as_proof)

    def n_state_widens_auth():
        # state (a resolver state_claim) attempting to raise the authorization above the ceiling fails closed
        r = open_only(req_over={"state_claim": {"authorization": "release"}})
        return r[0] != 0 and ("raise authorization" in r[2] or "release" in r[2].lower())
    n("state widening the real-operation authorization", n_state_widens_auth)

    def n_stale_hash():
        open_only()
        with open(os.path.join(MROOT, run, "working", "page.qmd"), "a", encoding="utf-8") as f:
            f.write("\n<!-- tampered -->\n")
        rc, _o, err = cli("preview", "--state", run)
        return rc != 0 and "moved baseline" in err
    n("a stale (tampered) staged artifact", n_stale_hash)

    def n_stale_plan():
        open_only()
        p = os.path.join(MROOT, run, "resolved_run_plan.yml")
        d = yaml.safe_load(open(p, encoding="utf-8")); d["authorization"] = "promote_public"
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
        rc, _o, err = cli("status", "--state", run)
        return rc != 0 and "stale" in err.lower()
    n("a stale resolved plan", n_stale_plan)

    def n_undeclared_preview_target():
        open_only()
        rr = os.path.join(MROOT, run, "repair_record.yml")
        d = yaml.safe_load(open(rr, encoding="utf-8")); d["target_file"] = "undeclared.qmd"
        yaml.safe_dump(d, open(rr, "w", encoding="utf-8"))
        rc, _o, err = cli("preview", "--state", run)
        return rc != 0 and "not in the declared readable scope" in err
    n("a preview against an undeclared target", n_undeclared_preview_target)

    for i, (name, fn) in enumerate(cases, 1):
        try:
            ok = fn()
        except Exception as e:  # noqa: BLE001
            ok = False
            name += " [raised %r]" % e
        rmrun(run)
        if ok:
            print("  [ext-neg %d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [ext-neg %d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("external negative %d not fail-closed: %s" % (i, name))


def external_dirty_tree_and_purity():
    print("-- EXTERNAL operation dirty-tree handling + generic-purity --")
    # (1) unrelated dirt in the course is REPORTED but never staged/reverted/added to the manifest
    run = os.path.join(STATE, "cli_ext_dirt")
    course_copy = _dirt_course()
    _stage_external(run, spec_over={"artifact_root": course_copy.replace(os.sep, "/")})
    dirt = os.path.join(course_copy, "_unrelated_dirt.tmp")
    try:
        with open(dirt, "w", encoding="utf-8") as f:
            f.write("unrelated untracked file\n")
        # the copy IS the exercised tree here. It is a git repository of its own (made by _dirt_course so the
        # adapter's working-tree report has something to read), and the adapter's `git status` runs in it, so
        # its OWN top-level `.git/` is the one path left out of this digest - bound to this fixture only, never
        # to an ordinary course guard (C1); every other file in the copy, the planted dirt included, counts.
        before = _tree_digest(course_copy, exclude=DIRT_FIXTURE_GIT)
        rc, out, _ = cli("open", "--spec", os.path.join(run, "external_operation.yml").replace("\\", "/"), "--state", run, "--json")
        git = json.loads(out).get("course_git", {}) if rc == 0 else {}
        # git's NORMAL untracked mode (kept on purpose: it reports 'assessment_production/' as a directory without
        # enumerating/opening private file names) collapses an untracked file under an untracked parent into the
        # parent entry — so accept either the file OR its containing course subtree as evidence it was reported.
        unt = [p.replace("\\", "/") for p in (git.get("untracked") or [])]
        reported = git.get("available") and bool(unt) and any(("_unrelated_dirt" in p) or ("synthetic/course" in p) for p in unt)
        rc2, pv, _ = cli("preview", "--state", run, "--json")
        manifest = [m.get("course_target") for m in json.loads(pv)["baseline_manifest"]] if rc2 == 0 else ["<preview failed>"]
        still_there = os.path.exists(dirt)
        untouched = _tree_digest(course_copy, exclude=DIRT_FIXTURE_GIT) == before
        # TWO separable claims, and only one of them needs git metadata.
        #
        # The SAFETY claim — the dirt was left alone, the course was not touched, and the dirt did not
        # enter the change manifest — is what stops an operation from quietly absorbing or reverting work
        # that is not its own. It is asserted unconditionally, because it depends on nothing but the
        # filesystem.
        #
        # The REPORTING claim — that the dirt was surfaced to the operator — reads `git status` through
        # the adapter. A checkout without git metadata (a cold `git archive`, an exported tree) has
        # nothing for it to read, and `git_report()` correctly answers `available: false`. Folding that
        # into the safety assertion made the whole case fail for the environment, which said "dirty-tree
        # handling wrong" about a run in which the handling was in fact correct. It is now reported as
        # explicitly not exercised, and it is still asserted in full wherever git metadata exists.
        safe = still_there and untouched and "_unrelated_dirt.tmp" not in manifest and manifest == ["page.qmd"]
        if not safe:
            FAILURES.append("dirty-tree handling wrong (untouched=%s still=%s manifest=%s)"
                            % (untouched, still_there, manifest))
        elif git.get("available"):
            if reported:
                print("  [ext-dirt] unrelated untracked dirt REPORTED, left untouched, and NOT in the change manifest")
            else:
                FAILURES.append("dirty-tree handling wrong: the course working tree was readable and the "
                                "unrelated dirt was NOT reported (untracked=%s)" % unt)
        else:
            print("  [ext-dirt] unrelated untracked dirt left untouched and NOT in the change manifest; "
                  "the REPORTING half is not exercised here — this checkout carries no git metadata, so "
                  "there is no working-tree state for the adapter to read")
            NOT_EXERCISED.append("ext-dirt reporting half: no git metadata in this checkout, so "
                                 "`git status` reporting could not be exercised (the safety half — "
                                 "untouched, unstaged, not in the manifest — was asserted in full)")
    finally:
        if os.path.exists(dirt):
            os.remove(dirt)
        rmrun(run)
    # (2) the generic CLI / workbench / external modules embed NO course-specific (Integral Transforms) path or
    # repair text — the interface stays course-neutral (as well as proof-neutral).
    course_tokens = ("integral-transforms", "integral_transforms", "week-01-transform-viewpoint", "ITX-",
                     "new variable}, \\text{variable")
    for fn, who in (("polish_cli.py", "CLI"), ("polish_workbench.py", "workbench"), ("polish_external.py", "external adapter")):
        text = open(os.path.join(HERE, fn), encoding="utf-8").read()
        hits = [t for t in course_tokens if t in text]
        if hits:
            FAILURES.append("%s embeds course-specific tokens: %s" % (who, hits))
    # the thin CLI must hold no proof id/expected answer; the external adapter must route lifecycle/apply/rollback
    # through the workbench (an adapter legitimately builds generic batch ids, so the proof-token purity scan is
    # for the generic RUNTIME + CLI, not adapters).
    prf = wb.runtime_purity_problems(os.path.join(HERE, "polish_cli.py"))
    if prf:
        FAILURES.append("CLI embeds proof-specific ids: %s" % prf)
    b = wb.driver_bypass_problems(os.path.join(HERE, "polish_external.py"))
    if b:
        FAILURES.append("external adapter bypasses the workbench: %s" % b)
    if not any("bypass" in f or "course-specific" in f or "proof-specific" in f for f in FAILURES):
        print("  [ext-purity] generic CLI/workbench/external hold no course path or repair text; CLI proof-pure; adapter routes through the workbench")


# ============================ EXTERNAL authorized WRITE path (synthetic-only; LIVE artifact-root Apply) ===
SW = "examples/polish_external/synthetic_write"
SYN_COURSE = os.path.join(ROOT, "examples", "polish_external", "synthetic", "course", "page.qmd")


def _sha256(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _live_course(run):
    return os.path.join(MROOT, run, "course_root", "page.qmd")


def _setup_live_course(run):
    """A gitignored SYNTHETIC live course root under _state (NEVER the committed fixture) — live Apply writes here.
    Written deterministically as LF, independent of the checkout's line-ending convention."""
    croot = os.path.join(MROOT, run, "course_root")
    os.makedirs(croot, exist_ok=True)
    with open(os.path.join(croot, "page.qmd"), "w", encoding="utf-8", newline="\n") as f:
        f.write(open(SYN_COURSE, encoding="utf-8").read())
    return os.path.relpath(croot, MROOT).replace(os.sep, "/")


def _stage_write(run, spec_over=None, repair_over=None, req_over=None, seed_over=None):
    """Stage the write op pointing artifact_root at a SYNTHETIC _state course (so live Apply never touches a
    committed fixture). The grant is materialized AFTER preview via _put_grant (digest binding is mandatory)."""
    rmrun(run)
    d = os.path.join(MROOT, run)
    os.makedirs(d, exist_ok=True)
    aroot = _setup_live_course(run)

    def load(f):
        return yaml.safe_load(open(os.path.join(ROOT, SW, f), encoding="utf-8"))
    spec = _deep(load("external_operation.yml"), spec_over)
    if not spec_over or "artifact_root" not in spec_over:
        spec["artifact_root"] = aroot                    # override the committed default -> the _state live course
    files = {"external_operation.yml": spec,
             "selection_request.yml": _deep(load("selection_request.yml"), req_over),
             "repair_record.yml": _deep(load("repair_record.yml"), repair_over),
             "findings_seed.yml": _deep(load("findings_seed.yml"), seed_over)}
    for name, data in files.items():
        yaml.safe_dump(data, open(os.path.join(d, name), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
    return run


def _put_grant(run, grant_over=None):
    """Materialize the write-authorization grant AFTER preview, injecting the REQUIRED exact preview digest from the
    previewed change batch (+ optional overrides). A general external write is now preview-bound: a grant must name
    authorized_preview_id, so we inject the freshly-computed digest rather than shipping a stale static one."""
    batch = yaml.safe_load(open(os.path.join(MROOT, run, "change_batch.yml"), encoding="utf-8"))
    g = yaml.safe_load(open(os.path.join(ROOT, SW, "write_authorization.yml"), encoding="utf-8"))
    g["authorized_preview_id"] = batch.get("preview_digest")
    _deep(g, grant_over)
    yaml.safe_dump(g, open(os.path.join(MROOT, run, "write_authorization.yml"), "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)


def external_write_flow():
    print("-- EXTERNAL authorized LIVE-Apply flow (read-only start -> approve-bound grant -> apply -> recheck -> rollback) --")
    run = os.path.join(STATE, "cli_ext_write")
    _stage_write(run)                                   # begins read-only: no grant yet
    # the live course is a synthetic copy under the run; the committed fixture must stay untouched in BOTH the
    # mirror the CLI runs from (where the fixture's own artifact_root would have resolved) and the checkout
    committed_before = _snapshot(EXT_TREES)
    live_before = _sha256(_live_course(run))
    spec = os.path.join(run, "external_operation.yml").replace("\\", "/")
    if cli("open", "--spec", spec, "--state", run)[0] != 0:
        FAILURES.append("write open failed"); rmrun(run); return
    disp = {f["finding_id"]: g for g, fs in json.loads(cli("findings", "--state", run, "--json")[1])["findings"].items() for f in fs}
    if disp.get("EXT-WF1") != "actionable" or disp.get("EXT-WF2") != "deferred":
        FAILURES.append("write findings wrong (need 1 selected + 1 deferred): %s" % disp)
    if cli("preview", "--state", run)[0] != 0:
        FAILURES.append("write preview failed")
    rc, _o, err = cli("apply", "--state", run)          # read-only: no grant yet -> fail closed
    if not (rc != 0 and "grant not found" in err):
        FAILURES.append("write apply did not fail closed while read-only: %s" % err.strip()[:140])
    _put_grant(run)                                     # a preview-DIGEST-bound grant (mandatory)
    if cli("apply", "--state", run)[0] != 0:
        FAILURES.append("authorized live apply failed after supplying the grant"); rmrun(run); return
    if _sha256(_live_course(run)) == live_before:
        FAILURES.append("apply did not modify the LIVE artifact-root working tree")
    # apply ALONE must not resolve the finding (resolution requires focused recheck evidence)
    d_after_apply = {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}
    if d_after_apply.get("EXT-WF1") == "resolved":
        FAILURES.append("apply resolved a finding WITHOUT recheck evidence")
    if cli("recheck", "--state", run)[0] != 0:
        FAILURES.append("write recheck failed")
    d2 = {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}
    if d2.get("EXT-WF1") != "resolved" or d2.get("EXT-WF2") != "deferred":
        FAILURES.append("post-recheck dispositions wrong (deferred finding must not be repaired): %s" % d2)
    hd = yaml.safe_load(open(os.path.join(MROOT, run, "human_decision_trace.yml"), encoding="utf-8"))
    if not any(x.get("decision_type") == "external_write_authorization" and x.get("status") == "passed_by_human" for x in (hd.get("decisions") or [])):
        FAILURES.append("write authorization not recorded as passed_by_human")
    if wb.verify_coherence(os.path.join(MROOT, run)):
        FAILURES.append("write durable state incoherent after recheck")
    disc = wb.load_baseline(os.path.join(MROOT, run))["discovery_hash"]
    if cli("rollback", "--state", run)[0] != 0:
        FAILURES.append("write rollback failed")
    d3 = {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}
    if _sha256(_live_course(run)) != live_before:
        FAILURES.append("rollback did not restore the EXACT live preimage bytes")
    if wb.artifact_hash(os.path.join(MROOT, run), "working/page.qmd") != disc:
        FAILURES.append("rollback did not restore the EXACT sandbox preimage")
    if d3.get("EXT-WF1") != "deferred":
        FAILURES.append("rollback did not reconcile the resolved finding to deferred: %s" % d3)
    if wb.verify_coherence(os.path.join(MROOT, run)):
        FAILURES.append("incoherent after rollback")
    _assert_unchanged(EXT_TREES, committed_before, "the write flow")
    if not any("write" in f or "rollback" in f or "recheck" in f or "apply" in f or "MODIFIED" in f for f in FAILURES):
        print("  [write] read-only -> preview -> apply(fail: no grant) -> preview-DIGEST-bound grant -> apply(LIVE "
              "working-tree write) -> recheck(EXT-WF1 resolved, EXT-WF2 deferred) -> rollback(exact live+sandbox "
              "bytes, EXT-WF1 reconciled); passed_by_human; committed fixture unchanged in the mirror and the "
              "checkout; coherent throughout")
    rmrun(run)


def external_write_unified_diff():
    print("-- EXTERNAL authorized LIVE-Apply via a single-file unified_diff (apply-path coverage) --")
    import difflib
    run = os.path.join(STATE, "cli_ext_udiff")
    content = open(SYN_COURSE, encoding="utf-8").read()
    post = content.replace("W(alpha, beta)", "W(beta, alpha)")
    diff = "".join(difflib.unified_diff(content.splitlines(keepends=True), post.splitlines(keepends=True),
                                        fromfile="a/page.qmd", tofile="b/page.qmd"))
    _stage_write(run, repair_over={"transforms": _DELETE, "unified_diff": diff})
    live_before = _sha256(_live_course(run))
    spec = os.path.join(run, "external_operation.yml").replace("\\", "/")
    ok1 = cli("open", "--spec", spec, "--state", run)[0] == 0 and cli("preview", "--state", run)[0] == 0
    _put_grant(run)
    steps_ok = ok1 and cli("apply", "--state", run)[0] == 0 and cli("recheck", "--state", run)[0] == 0
    d = {f["finding_id"]: f["disposition"] for f in wb.load_ledger(os.path.join(MROOT, run))["findings"]}
    live_changed = _sha256(_live_course(run)) != live_before
    coh = not wb.verify_coherence(os.path.join(MROOT, run))
    if steps_ok and d.get("EXT-WF1") == "resolved" and d.get("EXT-WF2") == "deferred" and coh and live_changed:
        print("  [udiff] a single-file unified_diff repair previews, applies to the LIVE working tree, rechecks, resolves EXT-WF1; coherent")
    else:
        FAILURES.append("unified_diff live-apply path failed (steps_ok=%s disp=%s coherent=%s live_changed=%s)" % (steps_ok, d, coh, live_changed))
    rmrun(run)


def external_write_negatives():
    print("-- EXTERNAL authorized live-write fail-closed negatives --")
    run = os.path.join(STATE, "cli_ext_wneg")
    cases = []

    def spec():
        return os.path.join(run, "external_operation.yml").replace("\\", "/")

    def opened(**stage):
        _stage_write(run, **stage)
        return cli("open", "--spec", spec(), "--state", run)

    def preview_after(**stage):
        _stage_write(run, **stage); cli("open", "--spec", spec(), "--state", run)
        return cli("preview", "--state", run)

    def apply_after(mutate=None, grant_over=None, **stage):
        _stage_write(run, **stage); cli("open", "--spec", spec(), "--state", run); cli("preview", "--state", run)
        _put_grant(run, grant_over)
        if mutate:
            mutate(run)
        return cli("apply", "--state", run)

    def n(name, fn):
        cases.append((name, fn))

    n("a spec self-granting write (writable_scope in the spec)", lambda: (lambda r: r[0] != 0 and "writable_scope must be empty" in r[2])(opened(spec_over={"writable_scope": ["page.qmd"]})))
    n("a model-authored write grant ('Claude')", lambda: (lambda r: r[0] != 0 and "no genuine human authorizer" in r[2])(apply_after(grant_over={"authorized_by": "Claude"})))
    n("a grant referenced at a generated/state record", lambda: (lambda r: r[0] != 0 and "generated/state record" in r[2])(opened(spec_over={"write_authorization_ref": "workspace.yml"})))
    n("a grant without authorized_preview_id (the required preview binding)", lambda: (lambda r: r[0] != 0 and "authorized_preview_id" in r[2])(apply_after(grant_over={"authorized_preview_id": _DELETE})))
    n("a grant naming a DIFFERENT preview digest", lambda: (lambda r: r[0] != 0 and "different preview digest" in r[2])(apply_after(grant_over={"authorized_preview_id": "a" * 64})))
    n("a write grant for ANOTHER operation", lambda: (lambda r: r[0] != 0 and "for operation" in r[2])(apply_after(grant_over={"operation_id": "some_other_op"})))
    n("a grant whose change scope excludes the selected finding", lambda: (lambda r: r[0] != 0 and "outside the grant's change scope" in r[2])(apply_after(grant_over={"change_scope": {"finding_refs": ["EXT-OTHER"], "target": "page.qmd"}})))
    n("a write grant with an empty writable scope", lambda: (lambda r: r[0] != 0 and "empty/absent writable_scope" in r[2])(apply_after(grant_over={"writable_scope": []})))
    n("a target outside the grant's writable scope", lambda: (lambda r: r[0] != 0 and "not in the grant's writable scope" in r[2])(apply_after(grant_over={"writable_scope": ["other.qmd"]})))
    n("a grant with a mismatched target surface", lambda: (lambda r: r[0] != 0 and "target_surface" in r[2])(apply_after(grant_over={"target_surface": "private"})))
    n("a grant authorization ceiling above the operation ceiling", lambda: (lambda r: r[0] != 0 and "ceiling" in r[2])(apply_after(grant_over={"authorization_ceiling": "produce_private"})))

    def apply_no_preview():
        _stage_write(run); cli("open", "--spec", spec(), "--state", run)
        return cli("apply", "--state", run)
    n("apply before preview", lambda: (lambda r: r[0] != 0 and "PREVIEWED change batch" in r[2])(apply_no_preview()))

    def tamper_working(rn):
        with open(os.path.join(MROOT, rn, "working", "page.qmd"), "a", encoding="utf-8") as f:
            f.write("\n<!-- tamper -->\n")
    n("a stale (tampered) sandbox preimage before apply", lambda: (lambda r: r[0] != 0 and ("moved baseline" in r[2] or "postimage" in r[2] or "preimage" in r[2].lower()))(apply_after(mutate=tamper_working)))

    def tamper_live(rn):   # the LIVE artifact-root file changed after preview (TOCTOU) -> fail closed
        with open(_live_course(rn), "a", encoding="utf-8") as f:
            f.write("\n<!-- live tamper -->\n")
    n("a live artifact-root file changed after preview (TOCTOU)", lambda: (lambda r: r[0] != 0 and ("live target changed" in r[2] or "TOCTOU" in r[2] or "canonical text changed" in r[2]))(apply_after(mutate=tamper_live)))

    def tamper_plan(rn):
        p = os.path.join(MROOT, rn, "resolved_run_plan.yml"); d = yaml.safe_load(open(p, encoding="utf-8")); d["authorization"] = "promote_public"; yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
    n("a stale resolved plan before apply", lambda: (lambda r: r[0] != 0 and "stale" in r[2].lower())(apply_after(mutate=tamper_plan)))

    def tamper_post(rn):
        p = os.path.join(MROOT, rn, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8")); d["declarative_change"]["declared_postimage_sha256"] = "deadbeef" * 8; yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
    n("an expected-postimage hash mismatch", lambda: (lambda r: r[0] != 0 and "postimage" in r[2])(apply_after(mutate=tamper_post)))

    baddiff = "--- a/page.qmd\n+++ b/page.qmd\n@@ -1 +1 @@\n-x\n+y\n--- a/other.qmd\n+++ b/other.qmd\n@@ -1 +1 @@\n-a\n+b\n"
    n("a unified diff touching more than the declared target", lambda: (lambda r: r[0] != 0 and ("exactly ONE file" in r[2] or "not the declared target" in r[2]))(preview_after(repair_over={"transforms": _DELETE, "unified_diff": baddiff})))
    n("an exact replacement matching zero locations", lambda: (lambda r: r[0] != 0 and "expected exactly 1" in r[2])(preview_after(repair_over={"transforms": [{"anchor": "NONEXISTENT-TOKEN", "replacement": "x", "occurrences": 1}], "preimage_sha256": _DELETE, "postimage_sha256": _DELETE})))
    n("executable code in the change request", lambda: (lambda r: r[0] != 0 and "executable code" in r[2])(opened(repair_over={"required_checks": ["read-only; import os then os.system('x')"]})))
    n("writing a DEFERRED finding", lambda: (lambda r: r[0] != 0 and ("not selectable" in r[2] or "outside the grant" in r[2]))(apply_after(repair_over={"selected_fixes": ["EXT-WF2"], "postimage_sha256": _DELETE}, grant_over={"change_scope": {"finding_refs": ["EXT-WF2"], "target": "page.qmd"}})))

    def rollback_no_preimage():
        _stage_write(run); cli("open", "--spec", spec(), "--state", run); cli("preview", "--state", run)
        _put_grant(run)
        cli("apply", "--state", run); cli("recheck", "--state", run)
        shutil.rmtree(os.path.join(MROOT, run, "preimages"), ignore_errors=True)
        return cli("rollback", "--state", run)
    n("rollback without valid on-disk preimages", lambda: (lambda r: r[0] != 0 and "preimage" in r[2].lower())(rollback_no_preimage()))

    def tamper_manifest(rn):   # add an extra ../.. escaping manifest entry between preview and apply
        p = os.path.join(MROOT, rn, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8"))
        d["baseline_manifest"].append({"target_file": "../../../../escape.qmd", "preimage_hash": "0" * 64, "size": 1, "owner": "authoring"})
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
    n("a tampered manifest (extra sandbox-escaping target)", lambda: (lambda r: r[0] != 0 and "not bound to the single sandbox" in r[2])(apply_after(mutate=tamper_manifest)))

    def tamper_manifest_target(rn):   # repoint the single manifest entry outside the sandbox
        p = os.path.join(MROOT, rn, "change_batch.yml"); d = yaml.safe_load(open(p, encoding="utf-8"))
        d["baseline_manifest"][0]["target_file"] = "../../../../escape.qmd"
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"))
    n("a manifest target repointed outside the sandbox", lambda: (lambda r: r[0] != 0 and "not bound to the single sandbox" in r[2])(apply_after(mutate=tamper_manifest_target)))

    n("a grant omitting its change_scope (fail-open finding scope)", lambda: (lambda r: r[0] != 0 and "non-empty change_scope" in r[2])(apply_after(grant_over={"change_scope": _DELETE})))
    n("a state/report-identified write grant ('run_report')", lambda: (lambda r: r[0] != 0 and "no genuine human authorizer" in r[2])(apply_after(grant_over={"authorized_by": "run_report"})))
    n("a replacement with occurrences>1 (non-unique)", lambda: (lambda r: r[0] != 0 and ("occurrences must be 1" in r[2] or "single-location" in r[2]))(preview_after(repair_over={"transforms": [{"anchor": "the", "replacement": "x", "occurrences": 2}], "preimage_sha256": _DELETE, "postimage_sha256": _DELETE})))
    n("a change request with more than one transform", lambda: (lambda r: r[0] != 0 and "exactly ONE bounded transform" in r[2])(preview_after(repair_over={"transforms": [{"anchor": "W(alpha, beta)", "replacement": "W(beta, alpha)", "occurrences": 1}, {"anchor": "Overview", "replacement": "OVERVIEW", "occurrences": 1}], "preimage_sha256": _DELETE, "postimage_sha256": _DELETE})))

    def bad_recheck():   # a repair that writes a key-leak: apply succeeds (live+sandbox), recheck FAILS closed + reverts BOTH
        committed_before = _snapshot(EXT_TREES)
        _stage_write(run, repair_over={"transforms": [{"anchor": "W(alpha, beta)", "replacement": "W(beta, alpha) <!-- answer key: 42 -->", "occurrences": 1}], "preimage_sha256": _DELETE, "postimage_sha256": _DELETE})
        live_before = _sha256(_live_course(run))
        cli("open", "--spec", spec(), "--state", run); cli("preview", "--state", run); _put_grant(run); cli("apply", "--state", run)
        r = cli("recheck", "--state", run)
        resolved = any(f["disposition"] == "resolved" for f in wb.load_ledger(os.path.join(MROOT, run))["findings"])
        live_reverted = _sha256(_live_course(run)) == live_before          # the failed recheck reverted the live write
        committed_ok = _snapshot(EXT_TREES) == committed_before            # the fixture, in the mirror AND the checkout
        extra = ("" if (not resolved and live_reverted and committed_ok) else
                 " [resolved=%s live_reverted=%s committed_ok=%s]" % (resolved, live_reverted, committed_ok))
        return (r[0], r[1], r[2] + extra)
    n("a failed focused recheck (key-leak) reverts live+sandbox + resolves nothing", lambda: (lambda r: r[0] != 0 and "recheck FAILED" in r[2] and "[resolved=" not in r[2])(bad_recheck()))

    for i, (name, fn) in enumerate(cases, 1):
        try:
            ok = fn()
        except Exception as e:  # noqa: BLE001
            ok = False
            name += " [raised %r]" % e
        rmrun(run)
        if ok:
            print("  [wneg %d] %s -> fail-closed OK" % (i, name))
        else:
            print("  [wneg %d] %s -> DID NOT FAIL CLOSED" % (i, name))
            FAILURES.append("write negative %d not fail-closed: %s" % (i, name))


def _stage_ar(run, spec_over=None, req_over=None):
    """Stage a mutable copy of the committed synthetic accessibility operation + its resolver request.

    `artifact_root` in the fixture is root-relative, so it resolves from the staged location against the
    root the CLI runs from - the MIRROR's copy of the corpus (AR_TREES names it beside the original); the
    selection request is copied alongside because the adapter resolves it relative to the spec.
    """
    rmrun(run)
    d = os.path.join(MROOT, run)
    os.makedirs(d, exist_ok=True)

    def load(f):
        return yaml.safe_load(open(os.path.join(ROOT, AR_SYN, f), encoding="utf-8"))
    files = {"accessibility_readiness_operation.yml": _deep(load("accessibility_readiness_operation.yml"), spec_over),
             "selection_request.yml": _deep(load("selection_request.yml"), req_over)}
    for name, data in files.items():
        yaml.safe_dump(data, open(os.path.join(d, name), "w", encoding="utf-8"),
                       sort_keys=False, allow_unicode=True)
    return os.path.join(run, "accessibility_readiness_operation.yml").replace("\\", "/")


def accessibility_flow():
    """The whole operator path for the READ-ONLY accessibility-readiness family: discover it in `open --help`,
    open it from a file-supplied request, inspect, read all three presentations, report, and re-inspect —
    without the CLI restating any posture, ceiling, or non-claim of its own."""
    print("-- ACCESSIBILITY READINESS flow (file-supplied, READ-ONLY, LANE-LESS) --")
    run = os.path.join(STATE, "cli_ar_flow")
    spec = _stage_ar(run)
    before = _snapshot(AR_TREES)       # the exercised corpus under the mirror AND the original under ROOT
    rc, out, err = cli("open", "--spec", spec, "--state", run, "--json")
    if rc != 0:
        FAILURES.append("accessibility open failed (%d): %s" % (rc, (err or out).strip()[:200])); rmrun(run); return
    d = json.loads(out)
    # the load-bearing shape of this entry type, as the OPERATOR sees it
    if d.get("entry_type") != "accessibility_readiness_operation":
        FAILURES.append("accessibility open reports the wrong entry type: %r" % d.get("entry_type"))
    if d.get("lane") not in (None, "none"):
        FAILURES.append("accessibility open reports an owner lane (must be LANE-LESS): %r" % d.get("lane"))
    if d.get("authorization") != "diagnose":
        FAILURES.append("accessibility open reports authorization %r (must be diagnose)" % d.get("authorization"))
    if d.get("output_target_surface") != "private" or d.get("inspected_surface") != "public":
        FAILURES.append("output/inspected surfaces not declared separately: %s / %s"
                        % (d.get("output_target_surface"), d.get("inspected_surface")))
    au = d.get("authorities") or {}
    if au.get("artifact_write_authority") is not False or au.get("private_content_access") is not False \
            or au.get("proof_authorization") is not None:
        FAILURES.append("read-only accessibility op reports an authority it does not have: %s" % au)
    if not (d.get("activation") or {}).get("decision_maker"):
        FAILURES.append("accessibility open does not name the human whose target selection activated the profile")
    if d.get("claim_ceiling") != "ready_for_human_review" or d.get("conformance_verdict_reachable_here") is not False:
        FAILURES.append("accessibility open misstates the claim ceiling / conformance reachability: %s %s"
                        % (d.get("claim_ceiling"), d.get("conformance_verdict_reachable_here")))
    if d.get("conformance_verdict_authority") != "control:accessibility_rendered_review":
        FAILURES.append("accessibility open does not route the verdict to the human-reserved control: %r"
                        % d.get("conformance_verdict_authority"))
    if sorted(d.get("human_assisted_checks") or []) != ["link_text_discernible", "media_review_routing"]:
        FAILURES.append("accessibility open does not name the human-assisted items: %s"
                        % d.get("human_assisted_checks"))
    if not d.get("not_evaluated_at_source_level"):
        FAILURES.append("accessibility open does not name the deliberately-unevaluated conditions")
    # opening it must NOT add a fourth proof
    _rc, sc, _e = cli("scenarios", "--json")
    if len(json.loads(sc)) != 3:
        FAILURES.append("opening an accessibility op changed the authorized proof set (now %d)" % len(json.loads(sc)))
    # inspect -> findings must PRINT (a dict-shaped evidence record must not traceback)
    rc, ins, err = cli("inspect", "--state", run)
    if rc != 0 or "Traceback" in (ins + err):
        FAILURES.append("accessibility inspect did not print findings cleanly (%d): %s" % (rc, (err or ins)[-200:]))
    rc, fnd, _e = cli("findings", "--state", run, "--json")
    fids = [f["finding_id"] for g in json.loads(fnd)["findings"].values() for f in g]
    if not any(i.startswith("AR-") for i in fids):
        FAILURES.append("accessibility findings did not load into the ordinary ledger: %s" % fids[:4])
    # the three presentations come from the ADAPTER's decision_views
    for level in ("normal", "detailed", "audit"):
        rc, sv, err = cli("show", "--state", run, "--level", level, "--json")
        if rc != 0:
            FAILURES.append("accessibility show --level %s failed: %s" % (level, (err or sv).strip()[:160])); continue
        view = json.loads(sv).get(level) or {}
        if not view:
            FAILURES.append("accessibility show --level %s returned an empty view" % level)
        if level == "normal" and view.get("conformance_verdict", "").find("ready_for_human_review") < 0:
            FAILURES.append("normal view does not cap at ready_for_human_review: %r" % view.get("conformance_verdict"))
        if level == "audit" and not view.get("untouched_verification"):
            FAILURES.append("audit view carries no untouched verification")
    rc, sv, err = cli("show", "--state", run, "--level", "bogus")
    if rc == 0 or "unknown --level" not in (err + sv):
        FAILURES.append("an unknown --level did not fail closed: %s" % (err or sv).strip()[:120])
    # the human-readable normal view must say what it is and is not
    rc, nv, _e = cli("show", "--state", run, "--level", "normal")
    for phrase in ("EVIDENCE, not certification", "ready_for_human_review", "no writable scope"):
        if phrase not in nv:
            FAILURES.append("the normal view omits %r" % phrase)
    # report + read-only re-inspection
    rc, rep, err = cli("report", "--state", run)
    if rc != 0 or "0 course file(s) changed" not in rep:
        FAILURES.append("accessibility report missing/does not claim zero writes: %s" % (err or rep)[-160:])
    rc, rk, err = cli("recheck", "--state", run, "--json")
    if rc != 0:
        FAILURES.append("accessibility recheck failed: %s" % (err or rk).strip()[:160])
    else:
        r = json.loads(rk)
        if r.get("gate_status") != "passed_automated" or r.get("new_finding_ids") or r.get("duplicated_finding_ids"):
            FAILURES.append("read-only re-inspection was not stable: %s" % r)
        if r.get("course_files_written"):
            FAILURES.append("re-inspection reported course writes: %s" % r["course_files_written"])
    # every write verb refuses, with a specific fail-closed message and no traceback
    for verb, args in (("preview", ["preview"]), ("approve", ["approve", "--by", "A Human", "--response", "yes"]),
                       ("apply", ["apply"])):
        rc, o, e = cli(*args, "--state", run)
        if rc == 0 or "Traceback" in (o + e) or "READ-ONLY accessibility-readiness inspection" not in (o + e):
            FAILURES.append("accessibility %s did not fail closed with a specific message: rc=%s %s"
                            % (verb, rc, (e or o).strip()[:160]))
    # the corpus digests are the guard; the operation's own "course_files_written" report above is a claim
    # the guard checks, not evidence in its own right
    moved = _assert_unchanged(AR_TREES, before, "the accessibility operation")
    coh = wb.verify_coherence(os.path.join(MROOT, run))
    if coh:
        FAILURES.append("accessibility durable state incoherent: %s" % coh)
    # discoverability: the operator can learn the entry type and its ceiling from --help alone
    rc, h, _e = cli("open", "--help")
    for phrase in ("accessibility_readiness_operation", "ready_for_human_review", "LANE-LESS"):
        if phrase not in h:
            FAILURES.append("`open --help` does not disclose %r" % phrase)
    print("  [accessibility] open(lane-less, private output / public inspected, no write authority)->inspect->"
          "findings->show(normal|detailed|audit)->report->recheck(stable); preview/approve/apply fail closed; "
          "corpus %s; coherent; proof set still 3"
          % ("unchanged (exercised copy under the mirror AND the original under the checkout)" if not moved
             else "MODIFIED: %s" % moved))
    rmrun(run)


def accessibility_negatives():
    """Every unsafe accessibility request an operator could file must fail closed through the CLI, with a
    specific message and never a traceback."""
    print("-- ACCESSIBILITY READINESS negatives (unsafe requests fail closed) --")
    cases = [
        ("an owner lane (not lane-less)", {"operation": {"owner_lane": "authoring"}}, None, "LANE-LESS"),
        ("a PUBLIC output surface", {"operation": {"target_surface": "public"}}, None, "private"),
        ("an authorization ceiling above diagnose",
         {"operation": {"authorization_ceiling": "produce_private"}}, None, "authorization_ceiling"),
        ("a writable scope", {"writable_scope": ["pages/*.qmd"]}, None, "NO write path"),
        ("a write-authorization ref", {"write_authorization_ref": "somewhere.yml"}, None, "NO write path"),
        ("a private-content grant", {"private_content_grants": ["k.yml"]}, None, "NO write path"),
        ("a proof id", {"proof_id": "ap_polish_proof_2"}, None, "NO write path"),
        ("the sibling course-family profile kind",
         {"course_family_profile": "template_profile:whatever"}, None, "NO write path"),
        ("a readable scope reaching a private path",
         {"readable_scope": ["../assessment_production/*.qmd"]}, None, "private"),
        ("an excluded_paths list omitting a private marker",
         {"excluded_paths": ["private/"]}, None, "excluded_paths"),
        ("an unknown analyzer", {"analyzers": ["page_anatomy"]}, None, "unknown analyzer"),
        ("an unknown inspection depth", {"inspection_depth": "forensic"}, None, "inspection_depth"),
        ("a profile that is not an accessibility profile",
         {"accessibility_profile": "template_profile:page_anatomy_public_course_page"}, None, ""),
        ("a lane-bound resolver request (resolver disagrees with the spec)", None,
         {"operation": {"lane": "authoring", "target_surface": "public"}}, ""),
    ]
    for label, spec_over, req_over, expect in cases:
        run = os.path.join(STATE, "cli_ar_neg")
        spec = _stage_ar(run, spec_over=spec_over, req_over=req_over)
        rc, out, err = cli("open", "--spec", spec, "--state", run)
        blob = out + err
        if rc == 0:
            FAILURES.append("accessibility negative NOT refused (%s)" % label)
        elif "Traceback" in blob:
            FAILURES.append("accessibility negative traced back instead of failing closed (%s)" % label)
        elif expect and expect not in blob:
            FAILURES.append("accessibility negative %s refused without naming %r: %s" % (label, expect, blob.strip()[:160]))
        else:
            print("  [ar neg] %s -> fail-closed OK" % label)
        rmrun(run)


# ============================ CURR-HARNESS-V1-AUDIT-FIX-001: the operator surface's repairs ========================
# Each check below failed on the code before the repair (baseline a9aff0f) and holds after it:
#   open        a curriculum sweep spec fell through to the EXTERNAL opener and was refused with its spec errors;
#   answer      an operation kind with no answers (sweep, accessibility readiness, Instructor Guide Prepare) raised
#               AttributeError and traced back;
#   preview     an Instructor Guide Prepare render's descriptor has no batch_id: KeyError AFTER the render was written;
#   handoff     a relative --out / --state was joined to the repository root, not the current folder, and the
#               unjoined path was reported;
#   --help      a misnamed CURRICULUM_AGENT_V3_PDFTOTEXT with a pdflatex on PATH killed `polish_cli.py --help` at
#               import (cluster A's lazy _pdf_render probe is what makes this pass; this file only checks it);
#   git names   the git calls of the external, format-consistency, accessibility and Instructor Guide adapters
#               decoded git's UTF-8 path and branch names with the platform codec (cp1252 here).
FC_SYN = "examples/format_consistency/synthetic_family_b"
IG_SPEC = "examples/instructor_guide_prepare/synthetic_week/instructor_guide_prepare_operation.yml"
SWEEP_SPEC = "examples/curriculum_sweep/portfolio_shell_health/curriculum_sweep_operation.yml"
UTF8_BRANCH = "week-Ł"            # U+0141: UTF-8 C5 81, and 0x81 is a byte cp1252 does not define
UTF8_UNTRACKED = "Łódź.qmd"


def _clean_refusal(label, rc, out, err, rc_wanted, needle):
    """True when the CLI refused with exit `rc_wanted`, named `needle`, and printed no traceback."""
    blob = out + err
    if rc != rc_wanted or "Traceback" in blob or needle not in blob:
        FAILURES.append("%s: expected exit %d naming %r with no traceback, got exit %s: %s"
                        % (label, rc_wanted, needle, rc, blob.strip()[-300:]))
        return False
    return True


def _audit_open_and_answer():
    run = os.path.join(STATE, "cli_audit_sweep")
    rmrun(run)
    opened = 0
    for attempt in ("open", "reopen"):
        rc, out, err = cli("open", "--spec", SWEEP_SPEC, "--state", run, "--json")
        if rc != 0 or "Traceback" in (out + err):
            FAILURES.append("curriculum sweep %s failed (exit %s): %s" % (attempt, rc, (err or out).strip()[-300:]))
            break
        d = json.loads(out)
        au = d.get("authorities") or {}
        if d.get("entry_type") != "curriculum_sweep_operation" or au.get("artifact_write_authority") is not False \
                or au.get("proof_authorization") is not None or not d.get("active_courses"):
            FAILURES.append("curriculum sweep %s did not open as a read-only sweep: %s"
                            % (attempt, {k: d.get(k) for k in ("entry_type", "authorities", "active_courses")}))
            break
        opened += 1
    if opened == 2:
        rc, out, err = cli("answer", "--state", run)
        if _clean_refusal("answer on a curriculum sweep", rc, out, err, 2, "curriculum_sweep_operation takes no answers"):
            print("  [audit] a curriculum sweep spec opens and reopens as a read-only sweep; `answer` refuses it by "
                  "kind (exit 2, no traceback)")
    rmrun(run)
    run = os.path.join(STATE, "cli_audit_ar_answer")
    spec = _stage_ar(run)
    rc, out, err = cli("open", "--spec", spec, "--state", run)
    if rc != 0:
        FAILURES.append("accessibility open for the answer check failed (%d): %s" % (rc, (err or out).strip()[:200]))
    else:
        rc, out, err = cli("answer", "--state", run, "--json")
        if _clean_refusal("answer on an accessibility-readiness inspection", rc, out, err, 2,
                          "accessibility_readiness_operation takes no answers"):
            print("  [audit] `answer` refuses an accessibility-readiness inspection by kind (exit 2, no traceback)")
    rmrun(run)


def _audit_instructor_guide_preview():
    run = os.path.join(STATE, "cli_audit_ig")
    rmrun(run)
    rc, out, err = cli("open", "--spec", IG_SPEC, "--state", run)
    if rc != 0:
        FAILURES.append("Instructor Guide open failed (%d): %s" % (rc, (err or out).strip()[-300:]))
        rmrun(run)
        return
    rc, out, err = cli("inspect", "--state", run)
    if rc != 0:
        FAILURES.append("Instructor Guide inspect failed (%d): %s" % (rc, (err or out).strip()[-300:]))
        rmrun(run)
        return
    rc, out, err = cli("preview", "--state", run, "--json")
    blob = out + err
    if rc == 3 and ("toolchain" in blob.lower() or "pdflatex" in blob.lower()):
        NOT_EXERCISED.append("the Instructor Guide preview through the CLI (no PDF toolchain here: %s)"
                             % blob.strip()[-160:])
    elif rc != 0 or "Traceback" in blob:
        FAILURES.append("Instructor Guide preview did not report its render (exit %s): %s" % (rc, blob.strip()[-300:]))
    else:
        d = json.loads(out)
        pdf = os.path.join(MROOT, run, str(d.get("pdf") or "?"))
        if d.get("entry_type") != "instructor_guide_prepare_operation" or d.get("change_batch") is not None \
                or not d.get("guide_ref") or not os.path.isfile(pdf):
            FAILURES.append("Instructor Guide preview reported a wrong descriptor: %s" % d)
        else:
            print("  [audit] an Instructor Guide Prepare preview reports its render descriptor (%s, %s page(s)), "
                  "no change batch" % (d.get("guide_ref"), d.get("pages")))
    rc, out, err = cli("answer", "--state", run)
    if _clean_refusal("answer on an Instructor Guide Prepare operation", rc, out, err, 2,
                      "instructor_guide_prepare_operation takes no answers"):
        print("  [audit] `answer` refuses an Instructor Guide Prepare operation by kind (exit 2, no traceback)")
    rmrun(run)


def _audit_handoff_elsewhere():
    run = os.path.join(STATE, "cli_audit_handoff")
    rmrun(run)
    d = os.path.join(MROOT, run)
    os.makedirs(d, exist_ok=True)
    spec = yaml.safe_load(open(os.path.join(ROOT, FC_SYN, "format_consistency_operation.yml"), encoding="utf-8"))
    yaml.safe_dump(spec, open(os.path.join(d, "format_consistency_operation.yml"), "w", encoding="utf-8"),
                   sort_keys=False, allow_unicode=True)
    shutil.copyfile(os.path.join(ROOT, FC_SYN, "selection_request.yml"), os.path.join(d, "selection_request.yml"))
    for args in (("open", "--spec", os.path.join(run, "format_consistency_operation.yml").replace("\\", "/"),
                  "--state", run), ("inspect", "--state", run)):
        rc, out, err = cli(*args)
        if rc != 0:
            FAILURES.append("handoff setup: %s failed (%d): %s" % (args[0], rc, (err or out).strip()[-300:]))
            rmrun(run)
            return
    repairable = [f for f in wb.load_ledger(d).get("findings") or []
                  if f.get("finding_class") == "mechanical" and not str(f.get("artifact_ref") or "").startswith("corpus:")]
    if not repairable:
        FAILURES.append("handoff setup: the synthetic family raised no mechanical artifact-level finding")
        rmrun(run)
        return
    fid = repairable[0]["finding_id"]
    rc, out, err = cli("select", "--state", run, "--finding", fid)
    if rc != 0:
        FAILURES.append("handoff setup: select failed (%d): %s" % (rc, (err or out).strip()[-300:]))
        rmrun(run)
        return
    # THE CURRENT FOLDER IS ELSEWHERE: the CLI is run by its absolute path, with --state relative to that folder.
    elsewhere = WORLD.scratch("handoff_elsewhere")
    state_rel = os.path.relpath(d, elsewhere)
    script = os.path.join(MROOT, CLI)
    ok = True
    for out_arg, expected in (("handoff.elsewhere.yml", os.path.join(elsewhere, "handoff.elsewhere.yml")),
                              (None, os.path.join(d, "repair_handoff.yml"))):
        if os.path.exists(expected):
            os.remove(expected)
        argv = [sys.executable, script, "handoff", "--state", state_rel, "--finding", fid, "--json"]
        if out_arg:
            argv += ["--out", out_arg]
        r = subprocess.run(argv, cwd=elsewhere, capture_output=True, text=True)
        try:
            reported = json.loads(r.stdout).get("written_to") if r.returncode == 0 else None
        except ValueError:
            reported = None
        label = "handoff --out %s from another folder" % out_arg if out_arg else "handoff (default out) from another folder"
        if r.returncode != 0 or not os.path.isfile(expected) or reported is None \
                or os.path.normcase(os.path.abspath(reported)) != os.path.normcase(os.path.abspath(expected)):
            FAILURES.append("%s did not write and report %s (exit %s, reported %r): %s"
                            % (label, expected, r.returncode, reported, (r.stderr or r.stdout).strip()[-300:]))
            ok = False
    stray = os.path.join(MROOT, "handoff.elsewhere.yml")
    if os.path.exists(stray):
        FAILURES.append("handoff --out wrote under the repository root (%s) rather than the current folder" % stray)
        os.remove(stray)
        ok = False
    if ok:
        print("  [audit] handoff resolves a relative --out and --state against the current folder and reports the "
              "path it wrote")
    rmrun(run)


def _audit_help_with_misnamed_pdftotext():
    stub_dir = WORLD.scratch("help_stub_bin")
    stub = os.path.join(stub_dir, "pdflatex.cmd" if os.name == "nt" else "pdflatex")
    with open(stub, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("exit 1\n")
    if os.name != "nt":
        os.chmod(stub, 0o755)
    env = dict(os.environ)
    env["CURRICULUM_AGENT_V3_PDFTOTEXT"] = os.path.join(stub_dir, "no-such-pdftotext.exe")
    env["PATH"] = stub_dir + os.pathsep + env.get("PATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([sys.executable, "-B", CLI, "--help"], cwd=MROOT, capture_output=True, text=True, env=env)
    if r.returncode != 0 or "usage" not in r.stdout.lower() or "Traceback" in (r.stdout + r.stderr):
        FAILURES.append("polish_cli --help with a misnamed CURRICULUM_AGENT_V3_PDFTOTEXT and a pdflatex on PATH did not "
                        "print its usage (exit %s): %s" % (r.returncode, (r.stderr or r.stdout).strip()[-300:]))
    else:
        print("  [audit] `polish_cli.py --help` prints its usage with a misnamed CURRICULUM_AGENT_V3_PDFTOTEXT and a "
              "pdflatex on PATH")


# What a stand-in for git prints, as git prints it: UTF-8 bytes for path and branch names (a raw path under
# core.quotePath=false; a branch always raw), and a warning naming the branch on stderr.
_GIT_EMITTER = r"""
import json, sys
command = json.loads(sys.argv[1])
args = [a for a in command[1:] if a not in ("-C",)]
out, err = b"", b""
if "--porcelain" in args:
    out = ("?? %s\n M page.qmd\n" % sys.argv[3]).encode("utf-8")
elif "--abbrev-ref" in args:
    out = (sys.argv[2] + "\n").encode("utf-8")
elif "--show-prefix" in args:
    out = b"\n"
elif "HEAD" in args:
    out = b"0123456789abcdef0123456789abcdef01234567\n"
    err = ("warning: refname '%s' is ambiguous.\n" % sys.argv[2]).encode("utf-8")
sys.stdout.buffer.write(out)
sys.stderr.buffer.write(err)
"""


class _GitStandIn:
    """The subprocess module, except that `run` starts the emitter above in git's place with the CALLER'S OWN
    keyword arguments (its capture and decoding choices are what is under test). Everything else is the real
    module's, so the adapters' except clauses name the real exception types."""

    def __init__(self, real):
        self._real = real

    def __getattr__(self, name):
        return getattr(self._real, name)

    def run(self, command, **kwargs):
        kwargs.pop("cwd", None)
        return self._real.run([sys.executable, "-B", "-c", _GIT_EMITTER, json.dumps(list(command)), UTF8_BRANCH,
                               UTF8_UNTRACKED], **kwargs)


def _audit_git_names_in_utf8():
    import threading
    import polish_external as px
    import polish_format_consistency as fc
    import polish_accessibility_readiness as ar
    import polish_instructor_guide as ig
    root = WORLD.scratch("git_utf8_names")
    raised = []
    saved_hook = threading.excepthook

    def hook(args):                    # a reader thread that cannot decode its stream dies here, silently otherwise
        raised.append("%s: %s" % (args.exc_type.__name__, args.exc_value))
    reports = {}
    threading.excepthook = hook
    real = sys.modules["subprocess"]
    stand_in = _GitStandIn(real)
    try:
        for label, module, cls in (("external", px, px.ExternalOperation), ("format consistency", fc,
                                   fc.FormatConsistencyOperation), ("accessibility readiness", ar,
                                   ar.AccessibilityReadinessOperation)):
            op = object.__new__(cls)
            op.artifact_root, op.excluded_paths, op.writable_scope = root, [], []
            saved = module.subprocess
            module.subprocess = stand_in
            try:
                reports[label] = op.git_report()
            except Exception as exc:                                       # noqa: BLE001
                reports[label] = "%s: %s" % (type(exc).__name__, exc)
            finally:
                module.subprocess = saved
        op = object.__new__(ig.InstructorGuidePrepareOperation)
        op.public_root = root
        sys.modules["subprocess"] = stand_in          # _git_head imports subprocess inside the method
        try:
            reports["instructor guide head"] = op._git_head()
        except Exception as exc:                                           # noqa: BLE001
            reports["instructor guide head"] = "%s: %s" % (type(exc).__name__, exc)
        finally:
            sys.modules["subprocess"] = real
    finally:
        threading.excepthook = saved_hook
    problems = []
    ext, fcr, arr, head = (reports.get(k) for k in ("external", "format consistency", "accessibility readiness",
                                                    "instructor guide head"))
    if not isinstance(ext, dict) or not ext.get("available") or UTF8_UNTRACKED not in (ext.get("untracked") or []):
        problems.append("external git_report: %r" % (ext,))
    if not isinstance(fcr, dict) or fcr.get("branch") != UTF8_BRANCH or UTF8_UNTRACKED not in (fcr.get("untracked") or []):
        problems.append("format-consistency git_report: %r" % (fcr,))
    if not isinstance(arr, dict) or not arr.get("available") or arr.get("dirty") is not True:
        problems.append("accessibility-readiness git_report: %r" % (arr,))
    if head != "0123456789abcdef0123456789abcdef01234567":
        problems.append("Instructor Guide _git_head: %r" % (head,))
    if raised:
        problems.append("a reader thread could not decode git's output: %s" % raised[:3])
    if problems:
        FAILURES.append("git's UTF-8 names were not read as UTF-8: %s" % "; ".join(problems))
    else:
        print("  [audit] the four adapters' git calls read git's UTF-8 branch and path names (%s, %s) as UTF-8"
              % (UTF8_BRANCH.encode("ascii", "backslashreplace").decode(),
                 UTF8_UNTRACKED.encode("ascii", "backslashreplace").decode()))


def audit_fix_operator_surface():
    print("-- CURR-HARNESS-V1-AUDIT-FIX-001: the operator surface's repairs --")
    _audit_open_and_answer()
    _audit_instructor_guide_preview()
    _audit_handoff_elsewhere()
    _audit_help_with_misnamed_pdftotext()
    _audit_git_names_in_utf8()


def main():
    print("=== curriculum-agent-v3 Polish operator interface (polish_cli) validation ===")
    positive_flow()
    negatives()
    structure_and_determinism()
    external_flow()
    external_negatives()
    external_dirty_tree_and_purity()
    external_write_flow()
    external_write_unified_diff()
    external_write_negatives()
    accessibility_flow()
    accessibility_negatives()
    audit_fix_operator_surface()
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    print("=== summary ===")
    for n in NOT_EXERCISED:
        print("  NOT EXERCISED HERE: %s" % n)
    if FAILURES:
        for f in FAILURES:
            print("  FAILURE:", f)
        print("RESULT: %d FAILURE\nVERDICT: FAIL" % len(FAILURES))
        return 1
    print("RESULT: 0 FAILURE\nVERDICT: OK (operator interface exercises the full lifecycle; negatives fail closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
