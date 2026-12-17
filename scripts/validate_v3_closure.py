#!/usr/bin/env python3
"""validate_v3_closure — the Polish repair CLOSURE protocol.

Deterministic, synthetic-first. Every case builds its own records in a temp dir; the only test that touches
the real Integral Transforms tree REPLAYS its completed evidence read-only and asserts the course is
byte-identical before and after.

A test returns a LIST OF PROBLEM STRINGS; empty (or None) is a pass. A negative passes when the guarded
operation fails closed.
"""
import copy
import functools
import hashlib
import io
import os
import re
import shutil
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_closure as pc  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_format_consistency as fc  # noqa: E402  (C42/C43 drive the real operator path)
import polish_workbench as wb  # noqa: E402

# The ONE refusal C30 may treat as an expected skip rather than a failure. Pinned to the exact string the
# workbench raises, so a different refusal — or a changed one — surfaces instead of being swallowed.
STALE_PLAN_REFUSAL = ("stale/mismatched selected_control_set on disk — refusing to resume against a "
                      "moved plan")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITX_FC = os.path.join(ROOT, "_state", "polish", "integral_transforms_format_consistency_01")
ITX_REPAIR = os.path.join(ROOT, "_state", "polish", "itx_fc_repair_week15_01")
# WHERE THIS VALIDATOR WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). The C29/C42/C45 probes used to be
# `mkdtemp(dir=ROOT/_state/polish)`: inside the repository, because the external and format-consistency
# operations record their run and spec by paths RELATIVE to the root they are opened on, which a directory on
# another drive cannot provide. They now live under `<world>/repo/_state/polish/`, where `<world>/repo` is an
# independent byte copy of the checkout's working files (the committed synthetic inputs and the code; no
# `.git`, no `_state`), and those operations are opened on that copy as their root. The real ITX evidence
# above is still read from ROOT's `_state/polish/` (C43, canonical checkout only), every case still hashes the
# TRACKED tree of ROOT before and after, and nothing under ROOT is written by this validator any more.
WORLD = rt.ValidationWorld("closure-")


def _state_polish():
    """The polish state root this validator may write: `<world>/repo/_state/polish/` (created on first use)."""
    p = os.path.join(WORLD.mirror(), "_state", "polish")
    os.makedirs(p, exist_ok=True)
    return p

RESULTS = []
SKIPPED = []

_cases = rt.CaseRecorder(RESULTS)
_record, positive, negative = _cases.record, _cases.positive, _cases.negative


def expect_raises(fn, *exc):
    try:
        fn()
    except exc as e:
        return [], str(e)
    except Exception as e:                                             # noqa: BLE001
        return ["raised the WRONG error type %s: %s" % (type(e).__name__, e)], str(e)
    return ["did NOT fail closed — the guarded operation succeeded"], ""


def load(p):
    return yaml.safe_load(io.open(p, encoding="utf-8").read())


def _fc_spec_artifact_root(run):
    """The artifact root the format-consistency reader will validate when `run` is opened, or None.

    Mirrors `fc.FormatConsistencyOperation.from_workspace` -> `fc.load_spec` -> `fc.validate_spec` without
    running them: the workspace names its spec by `operation_spec_ref` (absolute, or relative to ROOT), and
    the spec's `artifact_root` is absolute or joined onto ROOT. Returns None when the workspace or spec
    cannot be read that far: the operation itself then reports the defect, which is not a missing input
    and must not become a skip. (Guard only, 2026-09-17: the real ITX spec names a SIBLING of the
    repository, absent since the 2026-09-11 move off the Teaching tree, so C43 raised inside the operation
    in the canonical checkout where the durable evidence exists.)
    """
    try:
        ref = (load(os.path.join(run, wb.WORKSPACE)) or {}).get("operation_spec_ref")
        if not ref:
            return None
        spec = load(ref if os.path.isabs(ref) else os.path.join(ROOT, ref)) or {}
    except Exception:  # noqa: BLE001
        return None
    aroot = str(spec.get("artifact_root") or "")
    if not aroot:
        return None
    return os.path.normpath(aroot if os.path.isabs(aroot) else os.path.join(ROOT, aroot))


def redigest(d, key):
    d[key] = pc._digest({k: v for k, v in d.items() if k != key})
    return d


# ============================ fixture integrity =================================================
# A mutation test that writes into the tracked tree stops being a test and becomes a change. Every case
# below builds its world in a UNIQUE scratch dir (allocated off the synced tree through `_validator_runtime`,
# so two concurrent runs cannot collide), and the suite additionally PROVES the tracked tree is byte-identical
# before and after — because "we intended not to write" and "we did not write" are different claims, and only
# the second is evidence.
SKIP_DIRS = rt.POLISH_SKIP_DIRS

# {relative path -> sha256} over every file under a root, skipping transient/untracked areas.
_tree_digest = functools.partial(rt.tree_digest, skip_dirs=SKIP_DIRS, posix_keys=True, unreadable="UNREADABLE")


def _diff_digests(before, after):
    """The named differences between two tree digests — added, removed, and CONTENT-changed alike."""
    diffs = []
    for rel in sorted(set(before) | set(after)):
        b, a = before.get(rel), after.get(rel)
        if b is None:
            diffs.append("ADDED %s" % rel)
        elif a is None:
            diffs.append("REMOVED %s" % rel)
        elif a != b:
            diffs.append("CHANGED %s (%s.. -> %s..)" % (rel, b[:12], a[:12]))
    return diffs


# ============================ a self-contained synthetic world ==================================
PAGE = "---\ntitle: Synthetic\n---\n\n## Orientation\n\nbody\n"
PAGE_FIXED = "---\ntitle: Synthetic\n---\n\n## Orientation note\n\nbody\n"


# Remove a scratch tree, defeating the read-only bits and the sync-mirror race. C45 forces C29's cleanup to
# fail by rebinding THIS module-level name around the probe, so it stays a rebinding here rather than a direct
# call into the runtime.
_rmtree_hard = rt.rmtree_hard


class World:
    """A tiny artifact root plus a matching applied change batch, built fresh per test."""

    def __init__(self, text=PAGE_FIXED):
        self.dir = rt.new_world_dir("closure_")
        self.root = os.path.join(self.dir, "synthetic_course")
        os.makedirs(os.path.join(self.root, "pages"))
        self.target = "pages/p.qmd"
        self.full = os.path.join(self.root, *self.target.split("/"))
        io.open(self.full, "w", encoding="utf-8", newline="").write(text)
        self.live_sha = pe.sha256_bytes(pe.read_bytes(self.full))
        self.profile = {"id": "template_profile:synthetic_family", "version": "0.1.0"}
        self.finding = {"finding_id": "SYN-1", "finding_class": "mechanical",
                        "baseline_ref": "a" * 64, "expectation_ref": "orientation",
                        "mismatch_kind": "preferred_label_difference"}
        self.handoff = pc.build_handoff(
            "syn_inspect_01", self.finding, "page_anatomy", self.profile, "synthetic_course",
            self.target, "authoring", "public",
            ["check:polish_change_batch", "check:live_artifact_intact"],
            expected_role_id="orientation", expected_outcome="conforms",
            expected_mismatch_absent="preferred_label_difference", date="2026-07-19")
        self.batch = {
            "batch_id": "syn-batch", "lifecycle": "applied", "owner_lane": "authoring",
            "target_surface": "public",
            "declarative_change": {"declared_postimage_sha256": self.live_sha,
                                   "transforms": [{"anchor": "## Orientation\n"}],
                                   "finding_refs": ["SYN-1"]},
            "live_artifact": {"target": self.target, "expected_output_bytes_sha256": self.live_sha,
                              "state": "applied"},
        }

    def ctx(self, **over):
        c = pc.build_check_context(self.handoff, self.batch, self.root, self.target,
                                   profile=self.profile, owner_scope_ok=True,
                                   sandbox_canonical_sha256=self.live_sha, key_leaks=[])
        c.update(over)
        return c

    def receipts(self, **over):
        return pc.dispatch_required_checks(self.handoff, self.ctx(**over), "syn_repair_01", "syn-batch",
                                           profile=self.profile, date="2026-07-19")

    def episode(self, seq, prev=None, receipts=None, basis_sha=None, **over):
        """One append-only recheck episode. `basis_sha` overrides the recorded basis to simulate an
        episode taken against an artifact state that is no longer on disk."""
        rs = receipts if receipts is not None else self.receipts(**over)
        ctx = {"live_target": self.target,
               "live_postimage_sha256": basis_sha or self.live_sha}
        return pc.build_episode(rs, self.handoff, self.batch, self.profile, ctx, seq,
                                prev_episode_digest=(prev or {}).get("episode_digest"),
                                repair_operation_id="syn_repair_01", date="2026-07-19")

    def observation(self, **over):
        """What the originating analyzer says about the artifact NOW — the one input a forged
        batch cannot author, and therefore the anchor closure rests on."""
        o = {"artifact": self.target, "currently_reproduced": False,
             "observed_artifact_sha256": self.live_sha, "outcomes": ["conforms"]}
        o.update(over)
        return o

    def close(self, handoff=None, batch=None, receipts=None, episodes=None, **kw):
        kw.setdefault("current_observation", self.observation())
        if episodes is None and receipts is None:
            receipts = self.receipts()
        return pc.reconcile_closure(
            self.finding, handoff=handoff if handoff is not None else self.handoff,
            batch=batch if batch is not None else self.batch,
            receipts=receipts, episodes=episodes,
            artifact_root=self.root, profile=self.profile, date="2026-07-19", **kw)

    def cleanup(self):
        rt.remove_world_dir(self.dir)


with_world = functools.partial(rt.with_world, World)


# ============================ positives =========================================================
@positive("C01 a bound handoff, applied batch, and passing receipts reconcile to verified_closed")
def c01():
    def body(w):
        probs = []
        c = w.close()
        if c["current_disposition"] != pc.VERIFIED_CLOSED:
            probs.append("expected verified_closed, got %r (%s)" % (c["current_disposition"], c["reasons"]))
        if pc.closure_problems(c):
            probs.append("the closure record does not verify: %s" % pc.closure_problems(c))
        if not c.get("original_observation"):
            probs.append("the original observation was not preserved")
        if len(c.get("receipts") or []) != len(w.handoff["required_checks"]):
            probs.append("closure did not record one receipt per required check")
        return probs
    return with_world(body)


@positive("C02 a handoff constrains a repair and confers no authority")
def c02():
    def body(w):
        probs = []
        h = w.handoff
        for f in pc.HANDOFF_FORBIDDEN_FIELDS:
            if f in h:
                probs.append("handoff carries authority-shaped field %r" % f)
        for k in ("write_authorization", "private_content", "release_authority", "operating_authorization"):
            if (h.get("grants") or {}).get(k) is not False:
                probs.append("grants.%s is not exactly false" % k)
        if pc.handoff_problems(h, profile=w.profile, artifact_root_id="synthetic_course",
                               finding_id="SYN-1"):
            probs.append("a well-formed handoff was rejected: %s"
                         % pc.handoff_problems(h, profile=w.profile,
                                               artifact_root_id="synthetic_course", finding_id="SYN-1"))
        return probs
    return with_world(body)


@positive("C03 every dispatched check leaves a receipt bound to what it actually checked")
def c03():
    def body(w):
        probs = []
        for r in w.receipts():
            if not r["executed"]:
                probs.append("%s did not record execution" % r["check_id"])
            if r["live_postimage_sha256"] != w.live_sha:
                probs.append("%s was not bound to the live artifact state" % r["check_id"])
            if r["checked_live_artifact"] is not True:
                probs.append("%s is not marked live-checked" % r["check_id"])
            if r["check_impl"] not in [e["impl"].__name__ for e in pc.TRUSTED_CHECKS.values()]:
                probs.append("%s names an implementation outside the registry" % r["check_id"])
            if pc.receipt_problems(r, w.handoff, batch=w.batch, live_postimage_sha256=w.live_sha,
                                   profile=w.profile, repair_operation_id="syn_repair_01"):
                probs.append("a fresh receipt failed its own re-verification: %s" % r["check_id"])
        return probs
    return with_world(body)


@positive("C04 repeated reconciliation keeps ONE closure per finding and preserves the original observation")
def c04():
    def body(w):
        probs = []
        first = w.close(current_observation={"outcomes": ["conforms"], "pass": 1})
        again = pc.reconcile_closure(w.finding, handoff=w.handoff, batch=w.batch, receipts=w.receipts(),
                                     artifact_root=w.root, profile=w.profile,
                                     current_observation={"outcomes": ["conforms"], "pass": 2},
                                     previous_closure=first, date="2026-07-19")
        if again["original_observation"] != first["original_observation"]:
            probs.append("the original observation changed across reconciliation")
        if again["current_observation"] == first["current_observation"]:
            probs.append("the current observation did not advance")
        many = pc.reconcile_many([w.finding, dict(w.finding)], {"SYN-1": first}, artifact_root=w.root,
                                 handoff=w.handoff, batch=w.batch, receipts=w.receipts(),
                                 profile=w.profile)
        if len(many) != 1:
            probs.append("a duplicated finding produced %d closures, expected 1" % len(many))
        return probs
    return with_world(body)


@positive("C05 the trusted registry contains only governed ids bound to internal implementations")
def c05():
    import check_polish_repair_closure as cprc
    probs = list(cprc.validate_registry())
    if pc.family_specific_tokens():
        probs.append("the closure engine carries course-family token(s): %s" % pc.family_specific_tokens())
    return probs


# ============================ negatives =========================================================
@negative("C10-C13 an unregistered, injected, path-shaped, or empty check id is refused")
def c10():
    probs = []
    for bad in ("check:not_registered", "scripts/evil.py", "check:x; rm -rf /", "../../etc/passwd",
                "os.system", "", None, "check:live_artifact_intact ; echo"):
        p, _ = expect_raises(lambda b=bad: pc.resolve_check_id(b), pc.ClosureError)
        if p:
            probs.append("check id %r: %s" % (bad, p))
    # ...and a handoff may not be built around one
    p, _ = expect_raises(
        lambda: pc.build_handoff("o", {"finding_id": "F"}, "a", None, "r", "t", "authoring", "public",
                                 ["scripts/evil.py"]), pc.ClosureError)
    probs += ["handoff with an injected check: " + s for s in p]
    # The SHAPE guard and the REGISTRY guard are independent defences and must be distinguishable: if the
    # shape guard silently deferred to the registry lookup, a path-shaped id would be refused only for
    # being absent, and the message would stop saying what is actually wrong with it.
    _p1, m_shape = expect_raises(lambda: pc.resolve_check_id("scripts/evil.py"), pc.ClosureError)
    _p2, m_missing = expect_raises(lambda: pc.resolve_check_id("check:not_registered"), pc.ClosureError)
    if "not a governed check id" not in m_shape:
        probs.append("a path-shaped id was not refused BY SHAPE: %s" % m_shape)
    if "not in the trusted check registry" not in m_missing:
        probs.append("an unregistered id was not refused by the registry: %s" % m_missing)
    if m_shape == m_missing:
        probs.append("the shape guard and the registry guard are indistinguishable")
    return probs


@negative("C14 a required check that produced no receipt cannot close the finding")
def c14():
    """A recheck that DISPATCHED but did not cover every required check is INCOMPLETE, not negative.

    This case previously expected `repair_applied_unverified`. The disposition is now the more precise
    `verification_incomplete`: nothing failed here, the requirement simply is not satisfied yet, and the
    two demand different human actions (finish the recheck vs. look at what went wrong). Both are equally
    NOT closed, which is the property this case exists to hold.
    """
    def body(w):
        c = w.close(receipts=[r for r in w.receipts() if r["check_id"] != "check:live_artifact_intact"])
        if c["current_disposition"] == pc.VERIFIED_CLOSED:
            return ["a missing required receipt still closed the finding"]
        if c["current_disposition"] != pc.VERIFICATION_INCOMPLETE:
            return ["expected verification_incomplete, got %r" % c["current_disposition"]]
        return []
    return with_world(body)


@negative("C31 the recheck ledger is APPEND-ONLY: it may not be rewound, rewritten, or unchained")
def c31():
    def body(w):
        probs = []
        e0 = w.episode(0)
        e1 = w.episode(1, prev=e0)
        led = pc.append_episode(pc.append_episode([], e0), e1)
        if [e["episode_seq"] for e in led] != [0, 1]:
            probs.append("a clean append did not produce the expected ordered ledger")
        if led[0] != e0:
            probs.append("appending an episode mutated the one before it")
        # (a) an episode that does not advance the sequence
        p, _ = expect_raises(lambda: pc.append_episode(led, w.episode(1, prev=e1)), pc.ClosureError)
        probs += ["(a) rewind: " + x for x in p]
        # (b) an episode that does not chain to the ledger's last
        p, _ = expect_raises(lambda: pc.append_episode(led, w.episode(2, prev=e0)), pc.ClosureError)
        probs += ["(b) broken chain: " + x for x in p]
        # (c) a ledger whose history was edited cannot be appended to at all
        tampered = copy.deepcopy(led)
        tampered[0]["receipts"][0]["result"] = pc.RESULT_FAILED
        p, _ = expect_raises(lambda: pc.append_episode(tampered, w.episode(2, prev=e1)), pc.ClosureError)
        probs += ["(c) edited history: " + x for x in p]
        # (d) the first episode may not claim a predecessor
        p, _ = expect_raises(lambda: pc.append_episode([], w.episode(0, prev=e0)), pc.ClosureError)
        probs += ["(d) invented predecessor: " + x for x in p]
        # (e) a rewritten middle episode is caught by the chain walk, not merely by the append guard
        broken = copy.deepcopy(led)
        broken[0]["receipts"] = list(broken[0]["receipts"])[:1]
        redigest(broken[0], "episode_digest")
        if not pc.verify_ledger_chain(broken):
            probs.append("(e) a rewritten earlier episode did not break the recorded chain")
        # (f) TRUNCATION to the tail: the deleted history is still detectable, because the surviving
        # episode carries a prev_episode_digest pointing at episodes that are no longer present. This is
        # the READ path, and it must not depend on the ledger having more than one entry.
        if not pc.verify_ledger_chain([e1]):
            probs.append("(f) a ledger truncated to its tail episode walked clean — the deleted history "
                         "left no trace")
        # (g) and the WRITE path must refuse to extend a truncated ledger, or one further recheck would
        # make the truncation permanent: the new episode chains to the tail, the ledger reaches length
        # two, and every later walk passes from the tail onward.
        p, _ = expect_raises(lambda: pc.append_episode([e1], w.episode(2, prev=e1)), pc.ClosureError)
        probs += ["(g) truncated ledger extended: " + x for x in p]
        return probs
    return with_world(body)


@negative("C37 a ledger TRUNCATED to its final episode cannot reconcile to verified_closed")
def c37():
    """The read path for the truncation hole. A rewriter who deletes the failing episodes must not be
    rewarded with a clean closure; the surviving episode's own predecessor pointer refutes it."""
    def body(w):
        probs = []
        failing = [r for r in w.receipts() if r["check_id"] != "check:live_artifact_intact"]
        e0 = w.episode(0, receipts=failing)
        e1 = w.episode(1, prev=e0, receipts=failing)
        e2 = w.episode(2, prev=e1, receipts=w.receipts())
        full = pc.append_episode(pc.append_episode(pc.append_episode([], e0), e1), e2)
        whole = w.close(episodes=full)
        if whole["current_disposition"] != pc.VERIFIED_CLOSED:
            probs.append("the INTACT three-episode ledger did not reconcile cleanly (%r) — the case is "
                         "not exercising truncation" % whole["current_disposition"])
        truncated = w.close(episodes=[copy.deepcopy(e2)])
        if truncated["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("a ledger stripped of its two FAILING episodes still reported verified_closed — "
                         "the repeated failure was erased and the report claimed a clean closure")
        if truncated["current_disposition"] != pc.CLOSURE_INVALIDATED:
            probs.append("expected closure_invalidated for a truncated ledger, got %r"
                         % truncated["current_disposition"])
        if not any("chain" in r or "rewritten" in r or "predecessor" in r for r in truncated["reasons"]):
            probs.append("the truncation was not disclosed in the reasons")
        return probs
    return with_world(body)


@negative("C32 REPEATED rechecks: the latest applicable episode governs, in both directions")
def c32():
    """The history that overwriting destroyed. A repair that failed once and then held, and a repair that
    held once and then broke, must be told apart — and neither may be read off "the last file written"."""
    def body(w):
        probs = []
        failing = [r for r in w.receipts() if r["check_id"] != "check:live_artifact_intact"]
        passing = w.receipts()
        # (a) failed first, passed second -> the current reading is CLOSED, and the failure is retained
        e0 = w.episode(0, receipts=failing)
        e1 = w.episode(1, prev=e0, receipts=passing)
        c = w.close(episodes=pc.append_episode(pc.append_episode([], e0), e1))
        if c["current_disposition"] != pc.VERIFIED_CLOSED:
            probs.append("(a) a later PASSING episode did not govern: %r / %s"
                         % (c["current_disposition"], c["reasons"]))
        if c.get("governing_episode_seq") != 1:
            probs.append("(a) the governing episode was %r, not the latest applicable one"
                         % c.get("governing_episode_seq"))
        if c.get("recheck_episode_count") != 2:
            probs.append("(a) the earlier episode was not retained in the ledger count")
        # (b) passed first, FAILED second -> the current reading is NOT closed
        f2 = w.receipts(owner_scope_ok=False)    # the applied batch is no longer owner-scoped
        if not any(r["result"] == pc.RESULT_FAILED for r in f2):
            probs.append("(b) the second episode did not actually fail, so the case is not exercised")
        e0b = w.episode(0, receipts=passing)
        e1b = w.episode(1, prev=e0b, receipts=f2)
        c2 = w.close(episodes=pc.append_episode(pc.append_episode([], e0b), e1b))
        if c2["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(b) a stale PASSING episode masked a later failing one — the exact defect "
                         "that overwriting hid")
        if c2["current_disposition"] != pc.REPAIR_APPLIED_UNVERIFIED:
            probs.append("(b) a resolved check FAILURE should read repair_applied_unverified, got %r"
                         % c2["current_disposition"])
        if c2.get("governing_episode_seq") != 1:
            probs.append("(b) the earlier passing episode governed instead of the later failing one")
        return probs
    return with_world(body)


@negative("C33 an episode whose BASIS no longer matches reality is stale and verifies nothing")
def c33():
    def body(w):
        probs = []
        # An episode recorded against a different artifact state cannot speak for what is on disk now.
        stale = w.episode(0, basis_sha="a" * 64)
        c = w.close(episodes=[stale])
        if c["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(a) an episode taken against other bytes still closed the finding")
        if c["current_disposition"] != pc.VERIFICATION_INCOMPLETE:
            probs.append("(a) expected verification_incomplete for a wholly stale ledger, got %r"
                         % c["current_disposition"])
        if not any("STALE" in r or "stale" in r for r in c["reasons"]):
            probs.append("(a) staleness was not disclosed in the reasons")
        if not c.get("superseded_episodes"):
            probs.append("(a) the superseded episode was not retained on the closure record")
        # An episode bound to another profile version is equally unable to speak for this run.
        other = {"id": w.profile["id"], "version": "9.9.9"}
        if not pc.episode_problems(w.episode(0), handoff=w.handoff, batch=w.batch, profile=other,
                                   live_postimage_sha256=w.live_sha):
            probs.append("(b) an episode from another profile version was accepted as applicable")
        return probs
    return with_world(body)


@negative("C34 a repair that was verified and later broke reports the break WITHOUT erasing the history")
def c34():
    """Recovery and regression are the same shape read at two times, and the difference is only legible if
    the earlier verified closure survives the later reading."""
    def body(w):
        probs = []
        closed = w.close(episodes=[w.episode(0)])
        if closed["current_disposition"] != pc.VERIFIED_CLOSED:
            return ["the case did not reach verified_closed to begin with: %s" % closed["reasons"]]
        # the artifact is edited after closure -> the closure no longer describes it
        io.open(w.full, "w", encoding="utf-8", newline="").write(PAGE_FIXED + "\ndrift\n")
        broke = w.close(episodes=[w.episode(0)], previous_closure=closed)
        if broke["current_disposition"] != pc.CLOSURE_INVALIDATED:
            probs.append("(a) a drifted artifact did not invalidate the closure: %r"
                         % broke["current_disposition"])
        hv = broke.get("historical_verified_closure")
        if not hv:
            probs.append("(b) the historical verified closure was ERASED by the invalidating reading")
        if not any("verified closed" in r for r in broke["reasons"]):
            probs.append("(c) the preserved history was not disclosed in the reasons")
        if not broke.get("closure_history"):
            probs.append("(d) the prior closure reading was not retained in closure_history")
        if broke.get("original_observation") != closed.get("original_observation"):
            probs.append("(e) the ORIGINAL observation did not survive the invalidating reading")
        # RECOVERY: the artifact is restored and re-verified; the history is still all there.
        io.open(w.full, "w", encoding="utf-8", newline="").write(PAGE_FIXED)
        again = w.close(episodes=[w.episode(0)], previous_closure=broke)
        if again["current_disposition"] != pc.VERIFIED_CLOSED:
            probs.append("(f) a restored, re-verified artifact did not recover to verified_closed: %r / %s"
                         % (again["current_disposition"], again["reasons"]))
        if len(again.get("closure_history") or []) < 2:
            probs.append("(g) closure_history did not accumulate across the three readings (got %d)"
                         % len(again.get("closure_history") or []))
        if [h.get("disposition") for h in again["closure_history"]] != \
                [pc.VERIFIED_CLOSED, pc.CLOSURE_INVALIDATED]:
            probs.append("(h) closure_history did not record the readings in order: %s"
                         % [h.get("disposition") for h in again["closure_history"]])
        return probs
    return with_world(body)


@negative("C35 a repair with NO recheck episode at all is applied-and-unverified, never incomplete")
def c35():
    """The two non-closed repaired dispositions must stay disjoint: 'never attempted' is a resolved fact
    about the operator, 'did not complete' is an unknown about the evidence."""
    def body(w):
        c = w.close(receipts=[], episodes=[])
        if c["current_disposition"] != pc.REPAIR_APPLIED_UNVERIFIED:
            return ["expected repair_applied_unverified for a repair with no recheck, got %r"
                    % c["current_disposition"]]
        if c.get("recheck_episode_count"):
            return ["a ledger with no episodes reported %r episodes" % c.get("recheck_episode_count")]
        return []
    return with_world(body)


@negative("C15 a forged or edited receipt closes nothing")
def c15():
    def body(w):
        probs = []
        # (a) edited field, stale digest
        rs = copy.deepcopy(w.receipts()); rs[0]["result"] = pc.RESULT_PASSED
        rs[0]["live_postimage_sha256"] = "0" * 64
        if w.close(receipts=rs)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(a) a receipt with an edited binding still closed the finding")
        # (b) edited AND re-digested by a determined forger — the live binding still refutes it
        rs2 = copy.deepcopy(w.receipts()); rs2[0]["live_target"] = "pages/other.qmd"
        redigest(rs2[0], "receipt_digest")
        if w.close(receipts=rs2)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(b) a re-digested receipt naming another target still closed the finding")
        # (c) a receipt claiming execution it did not do
        rs3 = copy.deepcopy(w.receipts()); rs3[0]["executed"] = False
        redigest(rs3[0], "receipt_digest")
        if w.close(receipts=rs3)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(c) a non-executed receipt still closed the finding")
        # (d) a receipt from a sandbox copy rather than the live artifact
        rs4 = copy.deepcopy(w.receipts()); rs4[0]["checked_live_artifact"] = False
        redigest(rs4[0], "receipt_digest")
        if w.close(receipts=rs4)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(d) a sandbox-only receipt still closed the finding")
        # (e) a receipt issued by a different repair operation / batch
        rs5 = copy.deepcopy(w.receipts()); rs5[0]["repair_batch_ref"] = "some-other-batch"
        redigest(rs5[0], "receipt_digest")
        if w.close(receipts=rs5)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(e) a receipt from another batch still closed the finding")
        # (f) THE DIGEST ALONE. Every case above is also refuted by a binding, so the digest guard could be
        #     removed and they would still pass. This one edits a field no binding covers (`detail`), so
        #     only the recomputed digest can catch it.
        rs6 = copy.deepcopy(w.receipts())
        rs6[0]["detail"] = "this check definitely passed, trust me"
        if not pc.receipt_problems(rs6[0], w.handoff, batch=w.batch, live_postimage_sha256=w.live_sha,
                                   profile=w.profile):
            probs.append("(f) a receipt edited in an unbound field was accepted — the digest is not "
                         "actually being recomputed")
        if w.close(receipts=rs6)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(f) a receipt with a stale digest still closed the finding")
        return probs
    return with_world(body)


@negative("C22 identity bindings are compared against something OTHER than the record being checked")
def c22():
    """Regression for a class of bug this protocol is especially prone to: a binding that compares a
    record with itself. Two such vacuous comparisons (artifact root, repair operation) shipped in the first
    cut and verified nothing."""
    def body(w):
        probs = []
        rs = w.receipts()
        # (a) a receipt smuggled in from a DIFFERENT repair operation, in either list position
        other = copy.deepcopy(rs[0]); other["repair_operation_id"] = "some_other_op"
        redigest(other, "receipt_digest")
        rest = [r for r in rs if r["check_id"] != other["check_id"]]
        for label, mixed in (("first", [other] + rest), ("last", rest + [other])):
            if w.close(receipts=mixed)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("(a) a receipt from another repair operation (%s) still closed the finding"
                             % label)
        # (b) DUPLICATE receipts for one check: a passing duplicate must not mask a failing run
        bad = copy.deepcopy(rs[0]); bad["result"] = pc.RESULT_FAILED
        redigest(bad, "receipt_digest")
        for label, dup in (("fail after pass", rs + [bad]), ("fail before pass", [bad] + rs)):
            if w.close(receipts=dup)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("(b) a passing duplicate masked a failing run (%s)" % label)
        # (c) no artifact root at all must not skip the live-artifact comparison
        c = pc.reconcile_closure(w.finding, handoff=w.handoff, batch=w.batch, receipts=rs,
                                 artifact_root=None, profile=w.profile)
        if c["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(c) closure with no artifact root reached verified_closed without reading the "
                         "live artifact")
        return probs
    return with_world(body)


@negative("C23 closure needs an anchor the audited records cannot choose")
def c23():
    """The deepest hole the review found: every live fact was compared against an expectation carried by
    the same `_state` records under audit, so a fabricated batch whose 'approved output' equalled the
    CURRENT unrepaired bytes satisfied everything with no repair having happened."""
    def body(w):
        probs = []
        rs = w.receipts()
        # (a) no analyzer observation at all is UNKNOWN, never a pass
        if w.close(receipts=rs, current_observation=None)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(a) closure with no analyzer observation still reported verified_closed")
        # (b) an observation that does not say whether it still reproduces is also unknown
        obs = w.observation(); obs.pop("currently_reproduced", None)
        if w.close(receipts=rs, current_observation=obs)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(b) an observation silent on reproduction was treated as a pass")
        # (c) the analyzer still reproducing the finding is reported, never closed
        c = w.close(receipts=rs, current_observation=w.observation(currently_reproduced=True))
        if c["current_disposition"] != pc.REPRODUCED_AFTER_REPAIR:
            probs.append("(c) a still-reproducing finding gave %r" % c["current_disposition"])
        # (d) an observation of a DIFFERENT artifact state cannot speak for what is on disk
        if w.close(receipts=rs, current_observation=w.observation(
                observed_artifact_sha256="f" * 64))["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(d) a stale observation of another artifact state still closed the finding")
        return probs
    return with_world(body)


@negative("C24 a receipt from a different check implementation or version verifies nothing")
def c24():
    def body(w):
        probs = []
        for field, value in (("check_version", "0.0.1"), ("check_impl", "_chk_something_else")):
            rs = copy.deepcopy(w.receipts())
            rs[0][field] = value
            redigest(rs[0], "receipt_digest")
            if not pc.receipt_problems(rs[0], w.handoff, batch=w.batch,
                                       live_postimage_sha256=w.live_sha, profile=w.profile):
                probs.append("a receipt with a mismatched %s was accepted" % field)
            if w.close(receipts=rs)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a receipt with a mismatched %s still closed the finding" % field)
        return probs
    return with_world(body)


@negative("C25 a handoff whose expectation is about another role cannot close the finding")
def c25():
    def body(w):
        probs = []
        for field, value in (("expected_role_id", "some_other_role"),
                             ("expected_mismatch_absent", "some_other_mismatch")):
            h = copy.deepcopy(w.handoff); h[field] = value
            redigest(h, "handoff_digest")
            # the profile MUST be supplied here: without it the profile-binding refusal fires and masks
            # the very check this case exists to prove
            hp = pc.handoff_problems(h, profile=w.profile, artifact_root_id="synthetic_course",
                                     finding_id="SYN-1", finding=w.finding)
            if not any(field.split("_")[1] in p or "finding is about" in p or "reports" in p for p in hp):
                probs.append("a handoff whose %s disagrees with the finding was accepted: %s" % (field, hp))
            if w.close(handoff=h)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a handoff bound to the wrong %s still closed the finding" % field)
        # an analyzer check with NO stated expectation verifies nothing and may not satisfy a requirement
        h2 = copy.deepcopy(w.handoff)
        h2["required_checks"] = ["check:format_consistency_page_anatomy"]
        h2["expected_outcome"] = None
        h2["expected_mismatch_absent"] = None
        redigest(h2, "handoff_digest")
        ctx = pc.build_check_context(h2, w.batch, w.root, w.target, profile=w.profile,
                                     owner_scope_ok=True, sandbox_canonical_sha256=w.live_sha)
        rs = pc.dispatch_required_checks(h2, ctx, "syn_repair_01", "syn-batch", profile=w.profile)
        if rs[0]["result"] == pc.RESULT_PASSED:
            probs.append("an analyzer check with no stated expectation reported PASSED")
        return probs
    return with_world(body)


@negative("C26 a profile pinned by the handoff may not be verified against no profile at all")
def c26():
    def body(w):
        hp = pc.handoff_problems(w.handoff, profile=None, artifact_root_id="synthetic_course",
                                 finding_id="SYN-1")
        if not hp:
            return ["a handoff pinning a profile was accepted with no profile supplied to verify against"]
        return []
    return with_world(body)


@negative("C27 a prior closure record that does not verify is not inherited")
def c27():
    def body(w):
        probs = []
        poisoned = {"schema_type": pc.CLOSURE_SCHEMA, "finding_ref": "SYN-1",
                    "current_disposition": pc.VERIFIED_CLOSED,
                    "original_observation": {"evidence": "attacker-chosen history"},
                    "required_checks": [], "receipts": [], "reasons": [],
                    "closure_digest": "0" * 64}
        c = w.close(previous_closure=poisoned)
        if c["original_observation"] == poisoned["original_observation"]:
            probs.append("an unverifiable prior closure's history was inherited")
        # ...and a WELL-FORMED closure belonging to a DIFFERENT finding is likewise not adopted. Its
        # original_observation is made distinctive on purpose: the fallback and the inherited value would
        # otherwise coincide, and the test would prove nothing either way.
        marker = {"evidence": "history belonging to a different finding"}
        other = copy.deepcopy(c)
        other["finding_ref"] = "SYN-OTHER"
        other["original_observation"] = marker
        redigest(other, "closure_digest")
        if pc.closure_problems(other):
            probs.append("the fixture for the wrong-finding case is not itself well-formed")
        if w.close(previous_closure=other)["original_observation"] == marker:
            probs.append("a prior closure for another finding was inherited")
        return probs
    return with_world(body)


@negative("C28 a check that raises still leaves a receipt; the rest are not discarded")
def c28():
    def body(w):
        h = copy.deepcopy(w.handoff)
        h["required_checks"] = ["check:polish_change_batch", "check:format_consistency_page_anatomy"]
        h["expected_role_id"] = "orientation"
        redigest(h, "handoff_digest")
        # a context that makes the analyzer implementation raise
        ctx = w.ctx(live_text=None)
        rs = pc.dispatch_required_checks(h, ctx, "syn_repair_01", "syn-batch", profile=w.profile)
        probs = []
        if len(rs) != 2:
            probs.append("a raising check discarded the other receipts (%d of 2 survived)" % len(rs))
        raised = [r for r in rs if r["check_id"] == "check:format_consistency_page_anatomy"]
        if not raised or raised[0]["result"] != pc.RESULT_FAILED:
            probs.append("a raising check did not produce a FAILED receipt")
        if raised and not raised[0]["executed"]:
            probs.append("a raising check was recorded as not executed, losing the ran/never-ran distinction")
        return probs
    return with_world(body)


def _c29_shed_probe():
    """The highest-severity defect the review found, exercised through the REAL external operation rather
    than the closure engine alone: the repair record's required_checks are bound into the preview digest —
    they are what the human approved — and a handoff naming fewer of them must fail closed, not quietly
    verify less than was approved."""
    import polish_external as px
    import polish_workbench as wbx
    src = os.path.join(ROOT, "examples", "polish_external", "synthetic_write")
    if not os.path.isdir(src):
        SKIPPED.append("SKIPPED[C29]: the synthetic external-write fixture is not present")
        return []
    # The probe lives under the world's polish state root (see the module note): the operation performs a
    # REAL write, and it records its run relative to the root it is opened on, which is the world's mirror.
    state_polish = _state_polish()
    mroot = WORLD.mirror()
    probe_root = tempfile.mkdtemp(prefix="closure_shed_", dir=state_polish)
    run = os.path.join(probe_root, "run")
    os.makedirs(run)
    # The operation APPLIES a real write, so it is pointed at a COPY of the fixture course under the
    # probe. A test that wrote to the tracked fixture would corrupt every other suite that depends on its
    # exact bytes — which is precisely what happened before this was fixed.
    course_src = os.path.join(ROOT, "examples", "polish_external", "synthetic", "course")
    course = os.path.join(run, "course")
    shutil.copytree(course_src, course)
    probs = []
    try:
        for fn in os.listdir(src):
            if fn.endswith(".yml"):
                shutil.copyfile(os.path.join(src, fn), os.path.join(run, fn))
        spec = load(os.path.join(run, "external_operation.yml"))
        # ABSOLUTE: the external adapter resolves a relative artifact_root against the process's working
        # directory (the repository), not against the root the operation is opened on.
        spec["artifact_root"] = course.replace(os.sep, "/")
        rr = load(os.path.join(run, "repair_record.yml"))
        # the approved repair record requires FIVE checks...
        rr["required_checks"] = ["check:polish_change_batch", "check:public_boundary_key_free",
                                 "check:external_repair_applied", "check:live_artifact_intact",
                                 "check:format_consistency_page_anatomy"]
        wbx.dump_yaml(rr, os.path.join(run, "repair_record.yml"))
        # ...while the handoff carries only ONE
        finding = {"finding_id": "EXT-WF1", "finding_class": "mechanical"}
        root_id = os.path.basename(os.path.realpath(course).rstrip("/\\"))
        h = pc.build_handoff("syn_inspect", finding, "page_anatomy", None, root_id,
                             rr["target_file"], "authoring", "public",
                             ["check:polish_change_batch"], date="2026-07-19")
        wbx.dump_yaml(h, os.path.join(run, "repair_handoff.yml"))
        spec["repair_handoff_ref"] = "repair_handoff.yml"
        wbx.dump_yaml(spec, os.path.join(run, "external_operation.yml"))

        op = px.ExternalOperation.open(run, mroot, os.path.join(run, "external_operation.yml"))
        op.preview(run, ["EXT-WF1"])
        op.approve(run, "Matt Hester", "yes")
        op.apply(run)
        sub, msg = expect_raises(lambda: op.run_recheck(run), px.ExternalOpError)
        probs += ["recheck did not refuse the shed requirement: " + s for s in sub]
        if not sub and "does not carry check" not in msg:
            probs.append("recheck refused for the wrong reason: %s" % msg[:160])
        batch = load(os.path.join(run, "change_batch.yml"))
        if str(batch.get("lifecycle")) not in ("rolled_back",):
            probs.append("a refused dispatch left the batch %r rather than rolled back"
                         % batch.get("lifecycle"))
        led = load(os.path.join(run, "findings_ledger.yml"))
        if any(f.get("disposition") == "resolved" for f in led.get("findings", [])):
            probs.append("a finding was resolved despite the refused recheck")
    finally:
        # OWNERSHIP RULE: this removes EXACTLY the directory `tempfile.mkdtemp` handed this invocation, by
        # its absolute path. Never a glob, never a prefix sweep, never a sibling — a cleanup that matched
        # `closure_shed_*` would delete a concurrent run's workspace and any directory a human had parked
        # there, and would look identical to a correct one on a quiet machine.
        #
        # WHY THE PLAIN rmtree LEAKED. This probe used to live inside the repository (the operation's spec
        # carries a ROOT-RELATIVE `artifact_root` and the run is recorded relative to the root, so the
        # course copy could not simply move to the scratch sandbox). Inside the repository it sat on the
        # Google Drive mirror, which sets the READ-ONLY attribute on directories it is syncing — `run`,
        # `run/course`, sometimes `run/preimages` and `run/working`. `shutil.rmtree(ignore_errors=True)`
        # then hit `PermissionError: [WinError 5]` and silently gave up, one directory per run, 171 of
        # them since 2026-07-18. `_rmtree_hard` clears the attribute and retries. The probe now lives under
        # the world's mirror (off the synced tree); the ownership rule and the reporting are unchanged.
        #
        # AND IT IS NOT SILENT. A cleanup that cannot complete is reported as a problem rather than
        # swallowed: suppressing it is what turned a real, reproducible defect into invisible accumulation.
        if not _rmtree_hard(probe_root):
            probs.append("C29 could not remove its own synthetic workspace %s. The case's assertions may "
                         "have passed, but it has leaked durable state into the repository, which is how "
                         "171 directories accumulated unnoticed." % probe_root)
    return probs


@negative("C29 a handoff may not shed a check the APPROVED repair record requires (real operation)")
def c29():
    """Registered wrapper. The body is a plain function so the cleanup regression case (C45) can drive it —
    including its exception path — without registering a second C29 result."""
    return _c29_shed_probe()


@negative("C16 a handoff for another course, finding, or profile version closes nothing")
def c16():
    def body(w):
        probs = []
        for label, mut in (("another course", lambda d: d.__setitem__("artifact_root_id", "other_course")),
                           ("another finding", lambda d: d.__setitem__("source_finding_ref", "SYN-OTHER")),
                           ("a stale profile version", lambda d: d.__setitem__("profile_version", "0.0.9")),
                           ("another target", lambda d: d.__setitem__("target", "pages/other.qmd"))):
            h = copy.deepcopy(w.handoff); mut(h); redigest(h, "handoff_digest")
            c = w.close(handoff=h)
            if c["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a handoff naming %s still closed the finding" % label)
        # an edited handoff whose digest was NOT recomputed
        h2 = copy.deepcopy(w.handoff); h2["target"] = "pages/other.qmd"
        if w.close(handoff=h2)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("a handoff edited without re-digesting still closed the finding")
        return probs
    return with_world(body)


@negative("C17 a handoff may not carry or grant write authority")
def c17():
    def body(w):
        probs = []
        for f in ("writable_scope", "write_authorized", "authorized_preview_id", "authorization_ceiling"):
            h = copy.deepcopy(w.handoff); h[f] = "anything"; redigest(h, "handoff_digest")
            if not pc.handoff_problems(h, artifact_root_id="synthetic_course", finding_id="SYN-1"):
                probs.append("a handoff carrying %r was accepted" % f)
            if w.close(handoff=h)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a handoff carrying %r still closed the finding" % f)
        # The grants block is checked DIRECTLY, not merely via the closure disposition: a handoff whose
        # grants block is not all-false must be refused by handoff_problems itself, or the block would be
        # decoration that happens to be caught by some other rule.
        for k in ("write_authorization", "private_content", "release_authority", "operating_authorization"):
            h2 = copy.deepcopy(w.handoff)
            h2["grants"] = dict(h2["grants"]); h2["grants"][k] = True
            redigest(h2, "handoff_digest")
            hp = pc.handoff_problems(h2, artifact_root_id="synthetic_course", finding_id="SYN-1")
            if not any("grants.%s" % k in p for p in hp):
                probs.append("a handoff asserting grants.%s was not refused by handoff_problems: %s"
                             % (k, hp))
            if w.close(handoff=h2)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a handoff asserting grants.%s still closed the finding" % k)
        return probs
    return with_world(body)


@negative("C18 closure without an applied batch, or against a drifted artifact, fails closed")
def c18():
    def body(w):
        probs = []
        # (a) no batch at all
        if pc.reconcile_closure(w.finding, handoff=w.handoff, batch=None, receipts=w.receipts(),
                                artifact_root=w.root)["current_disposition"] != pc.NOT_CLOSED:
            probs.append("(a) closure without a batch was not `not_closed`")
        # (b) previewed but never applied
        b = copy.deepcopy(w.batch); b["lifecycle"] = "previewed"
        if w.close(batch=b)["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("(b) a previewed-but-unapplied batch closed the finding")
        # (c) the artifact drifted AFTER the checks ran
        rs = w.receipts()
        io.open(w.full, "a", encoding="utf-8", newline="").write("\ndrifted\n")
        c = w.close(receipts=rs, current_observation=w.observation(
            observed_artifact_sha256=pe.sha256_bytes(pe.read_bytes(w.full))))
        if c["current_disposition"] != pc.CLOSURE_INVALIDATED:
            probs.append("(c) a drifted live artifact gave %r, expected closure_invalidated"
                         % c["current_disposition"])
        # (d) the artifact was deleted
        os.remove(w.full)
        if w.close(receipts=rs)["current_disposition"] != pc.CLOSURE_INVALIDATED:
            probs.append("(d) a deleted live artifact did not invalidate the closure")
        return probs
    return with_world(body)


@negative("C19 a REQUIRED check that could not be applied does not satisfy the requirement")
def c19():
    def body(w):
        h = copy.deepcopy(w.handoff)
        h["required_checks"] = sorted(set(h["required_checks"]) | {"check:format_consistency_page_anatomy"})
        h["expected_role_id"] = None            # makes the analyzer check not_applicable
        redigest(h, "handoff_digest")
        ctx = pc.build_check_context(h, w.batch, w.root, w.target, profile=w.profile,
                                     owner_scope_ok=True, sandbox_canonical_sha256=w.live_sha)
        rs = pc.dispatch_required_checks(h, ctx, "syn_repair_01", "syn-batch", profile=w.profile)
        na = [r for r in rs if r["result"] == pc.RESULT_NOT_APPLICABLE]
        if not na:
            return ["the analyzer check did not report not_applicable, so the case is not exercised"]
        c = w.close(handoff=h, receipts=rs)
        if c["current_disposition"] == pc.VERIFIED_CLOSED:
            return ["a required-but-inapplicable check still closed the finding"]
        return []
    return with_world(body)


@negative("C20 a repair that loses the semantic role is reported, not closed")
def c20():
    """The check that makes closure evidential: bytes changed, role destroyed."""
    probs = []
    w = World(text="---\ntitle: Synthetic\n---\n\nthe section is gone\n")
    try:
        prof = {"id": "template_profile:syn", "version": "0.1.0", "surface": "public",
                "lifecycle": "proposed", "overrides_controls": False,
                "grants_no_authority": {k: False for k in pev.REQUIRED_NO_AUTHORITY_KEYS},
                "match_policy": {"default_mode": "normalized"},
                "variants": [{"variant_id": "only", "default": True,
                              "selection_rules": [{"source": "profile_declared_path_pattern",
                                                   "pattern": "**/*.qmd", "role": "decisive"}]}],
                "title_policy": {"yaml_title": "required", "markdown_h1": "optional",
                                 "authority_basis": {"kind": "human_profile_decision", "evidence": "syn"}},
                "structural_roles": [{"role_id": "orientation", "preferred_label": "Orientation note",
                                      "accepted_labels": ["Orientation note", "Orientation"],
                                      "expected_level": 2, "applicability": {"default": "advisory"}}]}
        h = copy.deepcopy(w.handoff)
        h["required_checks"] = ["check:format_consistency_page_anatomy"]
        h["profile_ref"], h["profile_version"] = prof["id"], prof["version"]
        redigest(h, "handoff_digest")
        ctx = pc.build_check_context(h, w.batch, w.root, w.target, profile=prof, owner_scope_ok=True,
                                     sandbox_canonical_sha256=w.live_sha)
        rs = pc.dispatch_required_checks(h, ctx, "syn_repair_01", "syn-batch", profile=prof)
        if rs[0]["result"] != pc.RESULT_FAILED:
            probs.append("the analyzer accepted a repair that removed the role entirely (%s)"
                         % rs[0]["detail"])
        c = pc.reconcile_closure(w.finding, handoff=h, batch=w.batch, receipts=rs,
                                 artifact_root=w.root, profile=prof)
        if c["current_disposition"] not in (pc.REPRODUCED_AFTER_REPAIR, pc.REPAIR_APPLIED_UNVERIFIED):
            probs.append("a role-destroying repair gave %r" % c["current_disposition"])
    finally:
        w.cleanup()
    return probs


@negative("C21 a check may not be pointed at a private path, and a leak is reported")
def c21():
    probs = []
    w = World(text="---\ntitle: Synthetic\n---\n\n## Orientation note\n\nanswer key: 42\n")
    try:
        ctx = w.ctx(key_leaks=["answer key"])
        rs = pc.dispatch_required_checks(
            pc.build_handoff("o", w.finding, "a", w.profile, "synthetic_course", w.target,
                             "authoring", "public", ["check:public_boundary_key_free"]),
            ctx, "syn_repair_01", "syn-batch", profile=w.profile)
        if rs[0]["result"] != pc.RESULT_FAILED:
            probs.append("a key leak on the public result was not reported")
        # a private path may not be smuggled through the handoff's target field, and the whole downstream
        # chain (checks, receipts, closure) must therefore never be aimed at private material
        import polish_page_anatomy as pa
        if not pa.is_private_path("assessment_production/keys.yml"):
            probs.append("the private-path predicate does not recognize a private path")
        for bad_target in ("assessment_production/item.qmd", "bank/answer_key.yml",
                           "../outside.qmd", "/etc/passwd"):
            h = copy.deepcopy(w.handoff); h["target"] = bad_target
            redigest(h, "handoff_digest")
            hp = pc.handoff_problems(h, artifact_root_id="synthetic_course", finding_id="SYN-1")
            if not hp:
                probs.append("a handoff targeting %r was accepted" % bad_target)
            if w.close(handoff=h)["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("a handoff targeting %r still closed the finding" % bad_target)
    finally:
        w.cleanup()
    return probs


# ============================ the real replay ===================================================
# ============================ C30: RETIRED (owner decision, 2026-07-31) =========================
#
# C30 asserted that the COMPLETED Integral Transforms live-course repair replays to `verified_closed` from
# its durable evidence. That claim is no longer truthfully executable, and the owner retired it rather than
# let it sit as a permanent required-evidence skip.
#
# WHY IT CANNOT RUN — three independent obstacles, established by driving it to the bottom on 2026-07-31:
#   1. `policy:polish_format_consistency` moved 0.1.0 -> 0.4.0, so the resolver refuses to resume the stored
#      plan. This is the only obstacle a re-record could clear.
#   2. The CLOSURE PROTOCOL itself moved 0.1.0 -> 0.2.0. Re-resolving a COPY to current controls no longer
#      refuses — it returns `closure_invalidated`, because the current protocol deliberately does not
#      re-derive historical 0.1.0 evidence. That is exactly what C40 asserts as CORRECT, so no amount of
#      re-pinning clears it: the refusal IS the protocol working.
#   3. The handoff names the retired profile identity
#      `template_profile:course_family_page_anatomy_integral_transforms_public_notes`, while the plan now
#      pins its successor. The supersession alias makes the retired identity READABLE (which is what
#      un-skipped R20/R21/R23); it deliberately does not make the two identities EQUAL.
#
# WHY IT CANNOT BE RE-RECORDED. The repaired defect no longer exists — today's analyzer reports it gone,
# because it was fixed, which is the point of having fixed it. The only current Integral Transforms finding
# is `awaiting_human` / `human_reserved` (the open `Q-pedagogical_device_posture` question), which no
# automated repair may touch. A new repair would need a fresh PREVIEW-BOUND authorization; the historical
# grant names preview `dc3fe7041f185f59..` and the live file has since diverged from both its recorded
# preimage and its postimage, so reuse is refused as a TOCTOU violation. Manufacturing the precondition
# would mean writing the defect back into a live course and fabricating the very evidence under test.
#
# WHAT REPLACES IT. C42 below exercises the SAME closure property — a completed repair reconciles to
# `verified_closed` through the real operator path, with the artifact root byte-identical across the
# reconciliation — under the CURRENT protocol, over a governed synthetic course. C42 makes no claim about
# the historical live-course operation, and the two are kept semantically distinct by C44.
#
# WHAT IS PRESERVED. Every byte of the historical evidence under
# `_state/polish/integral_transforms_format_consistency_01` and `_state/polish/itx_fc_repair_week15_01`
# remains untouched and attributable. C43 asserts, against that real evidence, that it does NOT promote to
# a current `verified_closed` — so retirement removed the false claim without removing the guard.
RETIRED_CASES = {
    "C30": {
        "title": "the completed Integral Transforms case replays to verified_closed from durable evidence",
        "retired_on": "2026-07-31",
        "retired_by_decision": "owner_decision_c30_disposition_2026_07_31",
        "reason": ("the historical live-course replay is no longer truthfully executable: the closure "
                   "protocol moved 0.1.0 -> 0.2.0 and deliberately does not re-derive historical evidence "
                   "(C40), the handoff names a retired profile identity, and the stored plan's "
                   "format-consistency policy moved 0.1.0 -> 0.4.0"),
        "historical_evidence_preserved_at": [
            "_state/polish/integral_transforms_format_consistency_01",
            "_state/polish/itx_fc_repair_week15_01",
        ],
        "assurance_role_replaced_by": "C42",
        "non_promotion_guarded_by": "C43",
        "identifier_reuse_guarded_by": "C44",
        "is_not_a_permitted_skip": ("C30 is RETIRED, not skipped. It is absent from TESTS and emits no "
                                    "SKIPPED line, so it can neither be counted as executed nor sit in the "
                                    "expected-skip inventory as permanently excused."),
    },
}


# ============================ the current-protocol closure integration =========================
@positive("C42 a CURRENT-protocol repair reconciles to verified_closed through the real operator path "
          "over a governed synthetic course")
def c42():
    """THE REPLACEMENT FOR C30's ASSURANCE ROLE — and deliberately not a replay of it.

    What this proves: an inspection raises a mechanical finding, a human selects it, the operation issues a
    typed handoff, a SEPARATE preview-bound authorized external repair applies the fix, the required checks
    execute against the live artifact, the analyzer re-observes, and `reconcile_closures` derives
    `verified_closed` through the ordinary operator entry point — with the artifact root byte-identical
    across the reconciliation itself.

    What this does NOT prove, and never claims: anything about the historical Integral Transforms
    live-course repair. That operation is retired above; this case runs over a COPY of the committed
    synthetic course family and touches no live course. The copy lives under the gitignored durable-state
    tree because the repair performs a REAL write; writing to the tracked fixture would corrupt every other
    suite that depends on its exact bytes.
    """
    import polish_external as px
    fc_src = os.path.join(ROOT, "examples", "format_consistency", "synthetic_family_b")
    ext_src = os.path.join(ROOT, "examples", "polish_external", "synthetic_write")
    for d in (fc_src, ext_src):
        if not os.path.isdir(d):
            SKIPPED.append("SKIPPED[C42]: the committed synthetic fixture %s is not present"
                           % os.path.basename(d))
            return []
    state_polish = _state_polish()
    mroot = WORLD.mirror()   # the root BOTH operations below are opened on (see the module note)
    probe = tempfile.mkdtemp(prefix="closure_c42_", dir=state_polish)
    probs = []
    try:
        course = os.path.join(probe, "course")
        shutil.copytree(os.path.join(fc_src, "course"), course)
        course_rel = course.replace(os.sep, "/")   # absolute: see the C29 note on artifact_root resolution

        # --- the inspection, over the COPY, under CURRENT controls ---
        fc_run = os.path.join(probe, "fc")
        spec = load(os.path.join(fc_src, "format_consistency_operation.yml"))
        spec["artifact_root"] = course_rel
        spec["operation_id"] = "c42_fc_synth_01"
        spec_path = os.path.join(probe, "format_consistency_operation.yml")
        wb.dump_yaml(spec, spec_path)
        shutil.copyfile(os.path.join(fc_src, "selection_request.yml"),
                        os.path.join(probe, "selection_request.yml"))
        op = fc.FormatConsistencyOperation.open(fc_run, mroot, spec_path)
        op.inspect(fc_run)
        led = wb.load_ledger(fc_run)
        repairable = [f for f in led.get("findings") or []
                      if f.get("finding_class") == "mechanical"
                      and not str(f.get("artifact_ref") or "").startswith("corpus:")]
        if not repairable:
            probs.append("the synthetic family raised no mechanical artifact-level finding, so the closure "
                         "lifecycle has nothing to close")
            return probs
        f0 = repairable[0]
        fid = f0["finding_id"]
        rel_target = str(f0.get("artifact_ref") or "").replace("working/", "", 1)

        # --- selection is a HUMAN act, and the handoff is issued by the operation that observed it ---
        wb.transition_finding(led, fid, "selected")
        wb.save_ledger(fc_run, led)
        handoff = op.create_handoff(fc_run, fid)
        if str(handoff.get("protocol_version")) != pc.PROTOCOL_VERSION:
            probs.append("the handoff was issued at protocol %r, not the current %r — this case would then "
                         "be re-deriving historical evidence, which is precisely what it must not do"
                         % (handoff.get("protocol_version"), pc.PROTOCOL_VERSION))

        # --- the SEPARATE, preview-bound, human-approved external repair ---
        rep = os.path.join(probe, "repair")
        os.makedirs(rep, exist_ok=True)
        for fn in os.listdir(ext_src):
            if fn.endswith(".yml"):
                shutil.copyfile(os.path.join(ext_src, fn), os.path.join(rep, fn))
        wb.dump_yaml(handoff, os.path.join(rep, "repair_handoff.yml"))
        espec = load(os.path.join(rep, "external_operation.yml"))
        espec["operation_id"] = "c42_repair_synth_01"
        espec["artifact_root"] = course_rel
        espec["readable_scope"] = [rel_target]
        espec["repair_handoff_ref"] = "repair_handoff.yml"
        wb.dump_yaml(espec, os.path.join(rep, "external_operation.yml"))

        tgt_full = os.path.join(course, *rel_target.split("/"))
        pre = io.open(tgt_full, encoding="utf-8", newline="").read().replace("\r\n", "\n")
        anchor, replacement = "## Mechanics", "## How it works"
        if anchor not in pre:
            probs.append("the synthetic fixture no longer contains the anchor this repair rewrites (%r); "
                         "the case would otherwise 'pass' having changed nothing" % anchor)
            return probs
        post = pre.replace(anchor, replacement)
        rr = load(os.path.join(rep, "repair_record.yml"))
        rr["target_file"] = rel_target
        rr["selected_fixes"] = [fid]
        rr["preimage_sha256"] = hashlib.sha256(pre.encode("utf-8")).hexdigest()
        rr["postimage_sha256"] = hashlib.sha256(post.encode("utf-8")).hexdigest()
        rr["transforms"] = [{"anchor": anchor, "replacement": replacement, "occurrences": 1}]
        rr["required_checks"] = list(handoff["required_checks"])
        wb.dump_yaml(rr, os.path.join(rep, "repair_record.yml"))
        seed = load(os.path.join(rep, "findings_seed.yml"))
        seed["findings"] = [{"finding_id": fid, "tool_family": "T_external_operation",
                             "finding_class": "mechanical", "evidence": f0.get("evidence"),
                             "decision_authority": "reviewer", "priority": "medium",
                             "disposition": "selected"}]
        wb.dump_yaml(seed, os.path.join(rep, "findings_seed.yml"))
        gp = os.path.join(rep, "write_authorization.yml")
        grant = load(gp)
        grant["operation_id"] = espec["operation_id"]
        grant["writable_scope"] = [rel_target]
        if isinstance(grant.get("change_scope"), dict):
            grant["change_scope"] = {"target": rel_target, "finding_refs": [fid]}
        os.remove(gp)                 # the grant is materialized by `approve`, never authored by the spec

        eop = px.ExternalOperation.open(rep, mroot, os.path.join(rep, "external_operation.yml"))
        eop.preview(rep, [fid])
        eop.approve(rep, "Matt Hester", "yes")
        eop.apply(rep)
        eop.run_recheck(rep)
        batch = load(os.path.join(rep, "change_batch.yml"))
        if str(batch.get("lifecycle")) != "rechecked":
            probs.append("the repair batch is %r, not rechecked — the lifecycle did not complete"
                         % batch.get("lifecycle"))

        # --- the analyzer must SEE the repaired artifact before closure may verify ---
        op.inspect(fc_run)
        led2 = wb.load_ledger(fc_run)
        still = [f for f in led2.get("findings") or [] if f.get("finding_id") == fid]
        if not still:
            probs.append("re-inspection DROPPED the finding instead of refining it; a closure protocol that "
                         "loses the finding cannot report that it was closed")
            return probs
        if still[0].get("currently_reproduced"):
            probs.append("the analyzer still reproduces the finding after the repair landed")

        # --- closure through the REAL operator path; reconciliation must not move the course ---
        before_course = _tree_digest(course)
        closures = op.reconcile_closures(fc_run, repair_runs=[rep], date="2026-07-31")
        after_course = _tree_digest(course)
        moved = _diff_digests(before_course, after_course)
        if moved:
            probs.append("RECONCILIATION MODIFIED THE ARTIFACT ROOT: %s" % moved[:3])
        mine = [c for c in closures if c.get("finding_ref") == fid]
        if not mine:
            probs.append("the repaired finding produced no closure record")
            return probs
        c = mine[0]
        if c["current_disposition"] != pc.VERIFIED_CLOSED:
            probs.append("the completed CURRENT-protocol repair did not reconcile to verified_closed: "
                         "%r / %s" % (c["current_disposition"], c.get("reasons")))
        if pc.closure_problems(c):
            probs.append("the closure record does not verify: %s" % pc.closure_problems(c))
        if str(c.get("protocol_version")) != pc.PROTOCOL_VERSION:
            probs.append("the closure was recorded at protocol %r, not the current %r"
                         % (c.get("protocol_version"), pc.PROTOCOL_VERSION))
        if not c.get("original_observation"):
            probs.append("the original observation was not preserved through the closure")
        receipts = (load(os.path.join(rep, "recheck_receipts.yml")) or {}).get("receipts") or []
        ran = {r["check_id"] for r in receipts
               if r.get("executed") and r.get("result") == pc.RESULT_PASSED}
        if "check:format_consistency_page_anatomy" not in ran:
            probs.append("the originating analyzer was not among the executed passing checks — the very gap "
                         "this protocol exists to close")
        if not set(handoff["required_checks"]).issubset(ran):
            probs.append("required checks with no executed passing receipt: %s"
                         % sorted(set(handoff["required_checks"]) - ran))
    finally:
        _rmtree_hard(probe)
    return probs


@negative("C43 the RETIRED C30 historical evidence still does not promote to a current verified_closed")
def c43():
    """The guard retirement must not remove. C30's claim is gone; the danger it leaves behind is that some
    future change quietly starts re-deriving 0.1.0 evidence as current closure. This asserts the opposite
    against the REAL preserved historical workspaces: even with the stale plan re-resolved to current
    controls on a COPY, the historical repair must NOT reconcile to verified_closed.

    The historical evidence is copied, never touched. It is hashed before and after, and a difference fails
    the case: retirement preserves the record, and a test that mutated it would destroy what it protects.
    """
    for p_ in (ITX_FC, ITX_REPAIR):
        if not os.path.isdir(p_):
            SKIPPED.append("SKIPPED[C43]: the preserved historical ITX evidence (%s) is not present in this "
                           "checkout; durable `_state/` is gitignored" % os.path.basename(p_))
            return []
    # The workspaces alone are not enough: re-resolving the plan re-validates the operation spec, which
    # requires the COURSE TREE the spec names. A half-populated environment — durable state present, course
    # absent — is real (it is what copying `_state/` into a fresh checkout produces), and it must SKIP rather
    # than raise. Raising would report an absent input as a closure-protocol defect.
    try:
        _spec = load(os.path.join(ITX_REPAIR, "external_operation.yml")) or {}
    except Exception:  # noqa: BLE001
        _spec = {}
    _aroot = str(_spec.get("artifact_root") or "")
    if not _aroot or not os.path.isdir(_aroot if os.path.isabs(_aroot) else os.path.join(ROOT, _aroot)):
        SKIPPED.append("SKIPPED[C43]: the preserved historical ITX evidence is present but the course tree "
                       "it names (%s) is not reachable from this checkout" % (_aroot or "<undeclared>"))
        return []
    # The REPAIR spec above names its root absolutely; the FC workspace's own spec (a tracked fixture under
    # examples/) names the same course RELATIVELY, as a sibling of the repository, and opening the operation
    # below validates THAT root. Test it exactly as the reader resolves it before the operation can raise.
    _fc_root = _fc_spec_artifact_root(ITX_FC)
    if _fc_root is not None and not os.path.isdir(_fc_root):
        SKIPPED.append("SKIPPED[C43]: the preserved historical ITX evidence is present but the course tree "
                       "its operation spec names (%s) is not reachable from this checkout" % _fc_root)
        return []
    before_hist = _tree_digest(ITX_FC) | _tree_digest(ITX_REPAIR)
    probs = []
    workdir = tempfile.mkdtemp(prefix="closure_c43_")
    try:
        fc_copy = os.path.join(workdir, os.path.basename(ITX_FC))
        rp_copy = os.path.join(workdir, os.path.basename(ITX_REPAIR))
        shutil.copytree(ITX_FC, fc_copy)
        shutil.copytree(ITX_REPAIR, rp_copy)
        op = fc.FormatConsistencyOperation.from_workspace(fc_copy, ROOT)
        # Re-resolve the COPY to current controls, which is the strongest form of the regression: it removes
        # the stale-pin refusal so that ONLY the protocol rule and the identity rule can refuse.
        wb.resolve_plan(fc_copy, ROOT, op.selection, persist=True, template_kind=fc.TEMPLATE_KIND)
        closures = op.reconcile_closures(fc_copy, repair_runs=[rp_copy], date="2026-07-31")
        handoff = load(os.path.join(rp_copy, "repair_handoff.yml"))
        mine = [c for c in closures if c.get("finding_ref") == handoff.get("source_finding_ref")]
        if not mine:
            probs.append("the historical finding produced no closure record at all, so this guard asserted "
                         "nothing about promotion")
        else:
            c = mine[0]
            if c["current_disposition"] == pc.VERIFIED_CLOSED:
                probs.append("HISTORICAL 0.1.0 EVIDENCE WAS PROMOTED to a current verified_closed. C40's "
                             "refusal has been weakened and retired C30's claim has come back through the "
                             "side door.")
            blob = " ".join(str(r) for r in (c.get("reasons") or []))
            if "0.1.0" not in blob:
                probs.append("the refusal no longer names the historical protocol version, so a reader "
                             "cannot tell WHY the historical record does not close: %s" % blob[:200])
    except wb.WorkbenchError as e:
        # A refusal to resume at all is also a non-promotion, and is an acceptable outcome of this guard.
        if "stale/mismatched" not in str(e):
            raise
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
        after_hist = _tree_digest(ITX_FC) | _tree_digest(ITX_REPAIR)
        drift = _diff_digests(before_hist, after_hist)
        if drift:
            probs.append("THIS GUARD MUTATED THE PRESERVED HISTORICAL EVIDENCE: %s" % drift[:3])
    return probs


@negative("C44 the retired C30 identifier cannot be silently reused by an executing case")
def c44():
    """Retirement is only durable if the identifier cannot quietly come back meaning something else.

    Two ways it could: a new case could be registered under the name `C30`, or C30 could reappear in the
    expected-skip inventory as a permanently excused skip. Both are refused here. The historical record
    stays readable in RETIRED_CASES; what it may not do is execute or be counted.
    """
    probs = []
    for r in RESULTS:
        name = str(r.get("name") or "")
        if re.match(r"^C30\b", name):
            probs.append("an EXECUTING case is registered under the retired identifier C30 (%r). The "
                         "identifier names a claim that was withdrawn; reusing it would make a green suite "
                         "appear to still prove the historical replay." % name[:90])
    for s in SKIPPED:
        if s.startswith("SKIPPED[C30]"):
            probs.append("C30 emitted a SKIPPED line (%r). It is RETIRED, not skipped: a retired case that "
                         "still reports as skipped would sit in the expected-skip inventory as a permanently "
                         "excused required-evidence gap, which the owner decision explicitly refused."
                         % s[:90])
    rec = RETIRED_CASES.get("C30") or {}
    for field in ("retired_on", "retired_by_decision", "reason", "assurance_role_replaced_by",
                  "historical_evidence_preserved_at"):
        if not rec.get(field):
            probs.append("the C30 retirement record is missing %s — a retirement nobody can audit is "
                         "indistinguishable from a case that was quietly deleted" % field)
    if rec.get("assurance_role_replaced_by") != "C42":
        probs.append("the retirement record does not name C42 as the replacement")
    # The replacement must not describe itself as the historical replay.
    c42_name = next((str(r.get("name")) for r in RESULTS if str(r.get("name")).startswith("C42")), "")
    for forbidden in ("Integral Transforms", "replay"):
        if forbidden.lower() in c42_name.lower():
            probs.append("the replacement case's own name claims %r, which conflates it with the retired "
                         "historical replay: %r" % (forbidden, c42_name[:90]))
    return probs


@negative("C45 C29 leaves no synthetic workspace behind, on any path, and sweeps nothing it does not own")
def c45():
    """The housekeeping regression that 171 leaked directories earned.

    C29 allocates a real workspace inside the repository and performs a real write into it. Every one of
    those allocations must be given back — after success, after the expected refusal the case is built
    around, and after an unexpected exception. This asserts all three, plus the two failure modes a naive
    fix introduces: sweeping by prefix (which would delete a neighbour) and swallowing a cleanup error
    (which is exactly how the leak stayed invisible).
    """
    probs = []
    shed = _state_polish()

    def sheds():
        return {d for d in os.listdir(shed) if d.startswith("closure_shed_")}

    # A NEIGHBOUR that shares the prefix. Cleanup must not touch it; a glob sweep would.
    sentinel = tempfile.mkdtemp(prefix="closure_shed_SENTINEL_", dir=shed)
    io.open(os.path.join(sentinel, "do_not_delete.txt"), "w", encoding="utf-8").write(
        "C45 sentinel: a neighbouring workspace C29 does not own and must not remove.\n")
    try:
        # (1) SUCCESS PATH — the ordinary run leaves nothing new behind, and still reports its own result.
        before = sheds()
        result = _c29_shed_probe()
        after = sheds()
        leaked = sorted(after - before)
        if leaked:
            probs.append("a normal C29 run leaked %d workspace(s): %s" % (len(leaked), leaked[:3]))
        if result:
            probs.append("C29's own assertions regressed while repairing its cleanup: %s" % result[:2])
        if os.path.basename(sentinel) not in after:
            probs.append("cleanup removed the NEIGHBOURING sentinel workspace — it is sweeping by prefix "
                         "instead of removing only the directory it allocated")

        # (2) REPEATED EXECUTION — the leak was one directory per run, so once is not evidence.
        before2 = sheds()
        _c29_shed_probe()
        _c29_shed_probe()
        extra = sorted(sheds() - before2)
        if extra:
            probs.append("two further C29 runs leaked %d workspace(s): %s" % (len(extra), extra[:3]))

        # (3) EXCEPTION PATH — the operator entry point raises mid-run; the workspace must still be given
        #     back, and the exception must still escape rather than being hidden by the cleanup.
        import polish_external as px
        original_open = px.ExternalOperation.open
        before3 = sheds()

        def exploding_open(*_a, **_kw):
            raise RuntimeError("synthetic failure injected by C45")

        px.ExternalOperation.open = staticmethod(exploding_open)
        raised = None
        try:
            _c29_shed_probe()
        except RuntimeError as e:
            raised = e
        finally:
            px.ExternalOperation.open = original_open
        if raised is None:
            probs.append("the injected exception did not propagate; a cleanup that swallows the failure "
                         "would report a passing case over a run that never happened")
        if sorted(sheds() - before3):
            probs.append("an EXCEPTING C29 run leaked its workspace: %s" % sorted(sheds() - before3)[:3])

        # (4) A CLEANUP FAILURE MUST BE REPORTED, never swallowed. Force the removal to fail and require
        #     C29 to say so in its own result.
        real_rm = globals()["_rmtree_hard"]
        globals()["_rmtree_hard"] = lambda path, attempts=3: False
        try:
            silent = _c29_shed_probe()
        finally:
            globals()["_rmtree_hard"] = real_rm
        if not any("could not remove its own synthetic workspace" in str(x) for x in (silent or [])):
            probs.append("a FAILED cleanup produced no problem in C29's result; suppressing it is exactly "
                         "how 171 leaked directories accumulated without anything objecting")
        # that forced-failure run really did leave one behind; remove it here, by exact path.
        for d in sorted(sheds() - before3):
            if d != os.path.basename(sentinel):
                _rmtree_hard(os.path.join(shed, d))
    finally:
        _rmtree_hard(sentinel)
    return probs


@negative("C38 a missing, historical, or unsupported protocol_version on any record verifies nothing")
def c38():
    """The current protocol re-derives ONLY records that carry it. A record at a missing, historical
    (0.1.0), or unrecognized protocol_version is refused by the runtime re-derivation for its own record
    kind, so a closure can never rest on evidence produced under a protocol this code does not implement."""
    def body(w):
        probs = []
        base_recs = w.receipts()
        base_ep = w.episode(0)
        base_closure = w.close(episodes=[w.episode(0)])
        for bad in (None, "0.1.0", "9.9.9"):
            h = dict(w.handoff); h["protocol_version"] = bad; redigest(h, "handoff_digest")
            if not pc.handoff_problems(h, profile=w.profile, artifact_root_id="synthetic_course",
                                       finding=w.finding):
                probs.append("(handoff @ %r) bound clean at an off-protocol version" % bad)
            r = dict(base_recs[0]); r["protocol_version"] = bad; redigest(r, "receipt_digest")
            if not pc.receipt_problems(r, w.handoff, batch=w.batch, live_postimage_sha256=w.live_sha,
                                       profile=w.profile):
                probs.append("(receipt @ %r) verified clean at an off-protocol version" % bad)
            e = dict(base_ep); e["protocol_version"] = bad; redigest(e, "episode_digest")
            if not pc.episode_problems(e, handoff=w.handoff, batch=w.batch, profile=w.profile,
                                       live_postimage_sha256=w.live_sha):
                probs.append("(episode @ %r) verified clean at an off-protocol version" % bad)
            c = dict(base_closure); c["protocol_version"] = bad; redigest(c, "closure_digest")
            if not pc.closure_problems(c):
                probs.append("(closure @ %r) verified clean at an off-protocol version" % bad)
        return probs
    return with_world(body)


@negative("C39 a missing, malformed, or absent live_postimage_sha256 cannot produce a valid receipt")
def c39():
    """live_postimage_sha256 is required at CONSTRUCTION (build_receipt refuses when the live artifact is
    not hashable), at STRUCTURAL validation, and at RUNTIME re-derivation."""
    def body(w):
        probs = []
        # (a) construction: no live artifact under the root -> build_receipt refuses to stamp a receipt.
        os.remove(w.full)
        p, _ = expect_raises(lambda: pc.dispatch_required_checks(
            w.handoff, w.ctx(), "syn_repair_01", "syn-batch", profile=w.profile, date="d"), pc.ClosureError)
        probs += ["(a) %s" % e for e in p]
        io.open(w.full, "w", encoding="utf-8", newline="").write(PAGE_FIXED)   # restore for the rest
        # (b) runtime: a receipt whose recorded live hash is null or malformed verifies nothing.
        good = dict(w.receipts()[0])
        for bad in (None, "", "not-a-sha256", "abc"):
            r = dict(good); r["live_postimage_sha256"] = bad; redigest(r, "receipt_digest")
            if not pc.receipt_problems(r, w.handoff, batch=w.batch, live_postimage_sha256=w.live_sha,
                                       profile=w.profile):
                probs.append("(b) a receipt with live_postimage_sha256=%r verified clean" % bad)
        # (c) mismatch: a receipt whose live hash disagrees with the artifact NOW is stale.
        if not pc.receipt_problems(dict(good), w.handoff, batch=w.batch, live_postimage_sha256="b" * 64,
                                   profile=w.profile):
            probs.append("(c) a receipt taken against other live bytes was not stale")
        return probs
    return with_world(body)


@negative("C40 historical 0.1.0 evidence is preserved but does not re-derive a current verified_closed")
def c40():
    """The unsupported-historical-protocol TREATMENT: a real 0.1.0 record is not rewritten, but the current
    protocol will not produce a fresh verified_closed from it, and it names the version as historical."""
    def body(w):
        probs = []
        recs = [dict(x) for x in w.receipts()]
        for x in recs:
            x["protocol_version"] = "0.1.0"; redigest(x, "receipt_digest")
        rp = pc.receipt_problems(recs[0], w.handoff, batch=w.batch, live_postimage_sha256=w.live_sha,
                                 profile=w.profile)
        if not rp:
            probs.append("a 0.1.0 receipt verified clean")
        elif not any("historical protocol" in p for p in rp):
            probs.append("the 0.1.0 refusal did not disclose it as historical: %s" % rp)
        c = w.close(episodes=[w.episode(0, receipts=recs)])
        if c["current_disposition"] == pc.VERIFIED_CLOSED:
            probs.append("historical-protocol evidence still reconciled to verified_closed")
        if recs[0]["protocol_version"] != "0.1.0":
            probs.append("re-derivation MUTATED the historical record")
        return probs
    return with_world(body)


@negative("C41 the closure check record's declared scope may not drift from what the executable validates")
def c41():
    """The executable's declared-scope guard: a check record that omits a protocol record (e.g. the
    episode), or the episode-ledger integrity, or names a stale runtime protocol, is refused."""
    import check_polish_repair_closure as cc
    probs = []
    full = {"validates_protocol_records": ["polish_repair_handoff", "polish_recheck_receipt",
                                           "polish_recheck_episode", "polish_finding_closure"],
            "validates_episode_ledger_integrity": True, "runtime_protocol_version": pc.PROTOCOL_VERSION}
    if cc.validate_declared_scope(rec=full):
        probs.append("(a) the correct declared scope was rejected: %s" % cc.validate_declared_scope(rec=full))
    if not cc.validate_declared_scope(rec=dict(full, validates_protocol_records=[
            "polish_repair_handoff", "polish_recheck_receipt", "polish_finding_closure"])):
        probs.append("(b) a record OMITTING the episode from its declared scope was not flagged")
    if not cc.validate_declared_scope(rec=dict(full, validates_episode_ledger_integrity=False)):
        probs.append("(c) a record not declaring episode-ledger integrity was not flagged")
    if not cc.validate_declared_scope(rec=dict(full, runtime_protocol_version="0.1.0")):
        probs.append("(d) a record naming a stale runtime protocol was not flagged")
    return probs


# c30 is ABSENT deliberately — retired on 2026-07-31, see RETIRED_CASES. c42 replaces its assurance role,
# c43 keeps the non-promotion guard over the preserved historical evidence, and c44 stops the identifier
# being silently reused. c44 runs LAST because it inspects what the other cases registered.
TESTS = [c01, c02, c03, c04, c05,
         c10, c14, c15, c16, c17, c18, c19, c20, c21, c22, c23, c24, c25, c26, c27, c28, c29,
         c31, c32, c33, c34, c35, c37, c38, c39, c40, c41,
         c42, c43, c44, c45]


def main(argv):
    # The tracked tree is hashed BEFORE any case runs and again after every case has finished. This is the
    # suite's own fail-closed guard: a case that reached outside its unique temp dir and wrote into the
    # repository is reported as an ERROR here even if the case itself passed.
    before_tracked = _tree_digest(ROOT)
    for t in TESTS:
        t()
    after_tracked = _tree_digest(ROOT)
    drift = _diff_digests(before_tracked, after_tracked)
    _record("negative", "C36 the suite writes nothing into the tracked tree (fixture integrity)",
            ["a validation run modified the tracked tree: %s" % d for d in drift[:8]])
    failed = [r for r in RESULTS if r["problems"]]
    print("validate_v3_closure — Polish repair closure protocol")
    print("  %d positive case(s), %d negative case(s)"
          % (sum(1 for r in RESULTS if r["kind"] == "positive"),
             sum(1 for r in RESULTS if r["kind"] == "negative")))
    for r in RESULTS:
        print("  %-4s %-8s %s" % ("FAIL" if r["problems"] else "ok", r["kind"], r["name"]))
        for p in r["problems"]:
            print("        ERROR: %s" % p)
    for s in SKIPPED:
        # PRINTED IN THE GOVERNED SHAPE `SKIPPED[<case_id>]: <reason>` so check:skip_inventory can
        # reconcile it against registries/expected_skips.v3.yml. A skip reported only in prose cannot be
        # matched to anything, which is how the pre-inventory skips were able to drift unnoticed.
        print("  %s" % (s if s.startswith("SKIPPED[") else "SKIPPED: %s" % s))
    print("  fixture integrity: %d tracked file(s) hashed before/after; %d difference(s)"
          % (len(before_tracked), len(drift)))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK" if not failed else "FAIL"))
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
