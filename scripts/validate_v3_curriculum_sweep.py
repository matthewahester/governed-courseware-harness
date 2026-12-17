#!/usr/bin/env python3
"""validate_v3_curriculum_sweep — the read-only Curriculum Sweep (course shell and profile health).

Deterministic and synthetic-first. Every case builds its own portfolio in a UNIQUE scratch directory
(allocated off the synced tree through `_validator_runtime`, so two concurrent runs cannot collide); no case
reads the real course portfolio, and the suite hashes the tracked tree before and after every case and fails
if a byte moved.

A test returns a LIST OF PROBLEM STRINGS; empty (or None) is a pass. A negative passes when the guarded
operation fails closed.
"""
import copy
import functools
import io
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_curriculum_sweep as cs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RESULTS = []
SKIPPED = []

SKIP_DIRS = rt.POLISH_SKIP_DIRS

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


_tree_digest = functools.partial(rt.tree_digest, skip_dirs=SKIP_DIRS, posix_keys=True, unreadable="UNREADABLE")


def _diff_digests(before, after):
    diffs = []
    for rel in sorted(set(before) | set(after)):
        b, a = before.get(rel), after.get(rel)
        if b is None:
            diffs.append("ADDED %s" % rel)
        elif a is None:
            diffs.append("REMOVED %s" % rel)
        elif a != b:
            diffs.append("CHANGED %s" % rel)
    return diffs


# ============================ a self-contained synthetic portfolio ==============================
INDEX = ("---\npagetitle: Home\n---\n\n# %s\n\nSee the [syllabus](syllabus.qmd) and the "
         "[schedule](schedule.qmd).\n")
SYLLABUS = "---\ntitle: Syllabus\n---\n\nInstructor: A. Person. Contact: a.person@example.edu\n"
SCHEDULE = "---\ntitle: Schedule\n---\n\nWeek 1.\n"
QUARTO = """project:
  type: website
website:
  title: "%s"
  site-url: "%s"
  navbar:
    left:
      - text: Home
        href: index.qmd
      - text: Syllabus
        href: syllabus.qmd
      - text: Schedule
        href: schedule.qmd
"""

SCOPE = ["index.qmd", "syllabus.qmd", "schedule.qmd"]
# BOTH shapes, because the shell scan tests a bare filename and a directory-bearing glob cannot match one.
EXCL = ["assessment_production/**", "**/*_key.*", "**/secure_*", "lms/**", "holds/**",
        "*_key.*", "secure_*", "lms_*", "holds*", "assessment_production*"]


class World:
    """A tiny synthetic portfolio: a registry, N course checkouts, and a binding file. Built per test."""

    def __init__(self, n=2, with_contact=True, term=None):
        self.dir = rt.new_world_dir("sweep_")
        self.courses = []
        self.bindings = []
        for i in range(n):
            slug = "course-%02d" % i
            path = os.path.join(self.dir, "checkouts", slug)
            os.makedirs(path)
            url = "https://example.test/%s/" % slug
            self._write(path, "_quarto.yml", QUARTO % ("Course %d" % i, url))
            self._write(path, "index.qmd", INDEX % ("Course %d" % i))
            syl = SYLLABUS if with_contact else "---\ntitle: Syllabus\n---\n\nNo contact here.\n"
            if term:
                syl += "\nTerm: %s\n" % term
            self._write(path, "syllabus.qmd", syl)
            self._write(path, "schedule.qmd", SCHEDULE)
            self.courses.append({"course_id": "course:%s" % slug, "slug": slug,
                                 "title": "Course %d" % i, "sweep_membership": "active",
                                 "deployment": {"repository": "x/%s" % slug, "site_url": url,
                                                "deployed_path": "/%s/" % slug},
                                 "course_family": None, "profile_binding": None})
            self.bindings.append({"course_id": "course:%s" % slug, "path": path})
        self.registry = {"registry_type": "course_portfolio_registry", "status": "active",
                         "generated": False, "version": "0.1.0",
                         "authority": {"membership_decided_by": "human"},
                         "courses": self.courses}
        self.registry_rel = "registry.yml"
        self._dump(os.path.join(self.dir, self.registry_rel), self.registry)
        self.binding_path = os.path.join(self.dir, "local_checkouts.yml")
        self._dump(self.binding_path, {"binding_type": "local_checkout_bindings",
                                       "machine": "synthetic", "bindings": self.bindings})

    def _write(self, d, name, text):
        with io.open(os.path.join(d, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def _dump(self, path, data):
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(data, f, sort_keys=True, default_flow_style=False, width=100000,
                           allow_unicode=True)

    def checkout(self, i=0):
        return self.bindings[i]["path"]

    def summarize(self, i=0, profile_health=None):
        c, path = self.courses[i], self.checkout(i)
        obs = cs.analyze_shell(path, SCOPE, EXCL)
        probes = cs.verify_exclusions(EXCL)
        ph = profile_health or {"state": "absent", "profile_ref": None, "profile_version": None}
        return cs.build_summary(c, path, obs, ph, probes, date="synthetic"), obs, path

    def basis(self, i=0, **over):
        _s, obs, _path = self.summarize(i)
        b = {"public_input_digest": cs.public_input_digest(obs),
             "analyzer_id": cs.ANALYZER_ID, "analyzer_version": cs.ANALYZER_VERSION,
             "control_ref": cs.CONTROL_REF, "control_version": cs.CONTROL_VERSION,
             "profile_ref": None, "profile_version": None, "profile_artifact_digest": None,
             "decision_refs_digest": None}
        b.update(over)
        return b

    def cleanup(self):
        rt.remove_world_dir(self.dir)


with_world = functools.partial(rt.with_world, World)


# ============================ positives =========================================================
@positive("S01 the named registry drives the sweep and every active course is accounted for")
def s01():
    def body(w):
        reg = cs.load_portfolio_registry(w.dir, w.registry_rel)
        act = cs.active_courses(reg)
        if len(act) != 2:
            return ["expected 2 active courses, got %d" % len(act)]
        bindings, _doc = cs.load_checkout_bindings(w.binding_path)
        accounted = []
        for c in act:
            path, rec = cs.resolve_checkout(c, bindings)
            if path is None:
                return ["a bound, existing checkout failed to resolve: %s" % rec.get("reason")]
            ok, _url, why = cs.verify_course_identity(c, path)
            if not ok:
                return ["a matching site-url failed identity verification: %s" % why]
            accounted.append(c["course_id"])
        if sorted(accounted) != sorted(c["course_id"] for c in act):
            return ["not every active course was accounted for"]
        return []
    return with_world(body)


@positive("S02 a summary carries a falsifiable basis and a VERIFIED zero private-path exclusion")
def s02():
    def body(w):
        s, _obs, _p = w.summarize()
        probs = cs.summary_problems(s)
        if probs:
            return ["a freshly built summary does not verify: %s" % probs]
        basis = s["cache_basis"]
        for f in ("public_input_digest", "analyzer_id", "analyzer_version", "control_ref",
                  "control_version"):
            if not basis.get(f):
                probs.append("the cache basis omits %s, so it could never be shown stale" % f)
        pce = s["private_content_exclusion"]
        if pce.get("verified") is not True or pce.get("private_paths_opened") != 0:
            probs.append("the exclusion is not recorded as a verified zero")
        if not pce.get("probes"):
            probs.append("the exclusion carries no behavioural probe results")
        if any(not p["rejected"] for p in pce["probes"]):
            probs.append("a required private shape was not actually rejected")
        return probs
    return with_world(body)


@positive("S03 an unchanged portfolio reuses its summaries; a MOVED basis recomputes")
def s03():
    def body(w):
        probs = []
        s, _obs, _p = w.summarize()
        mismatches = cs.cache_is_reusable(s, w.basis())
        if mismatches:
            return ["an unchanged course did not reuse its summary: %s" % mismatches]
        # each basis field independently invalidates the cache
        for field, value in (("analyzer_version", "0.0.9"), ("control_version", "0.0.9"),
                             ("public_input_digest", "0" * 64), ("profile_ref", "template_profile:other"),
                             ("analyzer_id", "other"), ("control_ref", "policy:other")):
            if not cs.cache_is_reusable(s, w.basis(**{field: value})):
                probs.append("a changed %s did NOT invalidate the cache — a summary reusable across a "
                             "changed basis is a cache answering for the artifact" % field)
        return probs
    return with_world(body)


@positive("S04 profile ABSENCE is aggregated as coverage, never emitted as a finding")
def s04():
    def body(w):
        reg = cs.load_portfolio_registry(w.dir, w.registry_rel)
        summaries = {}
        findings = []
        for i, c in enumerate(cs.active_courses(reg)):
            s, _obs, _p = w.summarize(i)
            summaries[c["course_id"]] = s
            findings += cs.evaluate_course(c, s, {"resolved": True})
        cov = cs.portfolio_profile_coverage(reg, summaries)
        probs = []
        if cov["without_profile"] != 2 or cov["coverage_fraction"] != "0/2":
            probs.append("coverage was not aggregated correctly: %s" % cov)
        if any(f["finding_kind"] == cs.PROFILE_BINDING_INVALID for f in findings):
            probs.append("ordinary profile absence produced a per-course finding — ten identical urgent "
                         "findings for a deferred decision is exactly what the aggregate prevents")
        return probs
    return with_world(body)


@positive("S05 the sweep engine is course-agnostic and its finding-kind set is exactly the governed six")
def s05():
    probs = []
    toks = cs.family_specific_tokens()
    if toks:
        probs.append("the sweep engine carries course-family-specific tokens %s" % toks[:5])
    if len(cs.FINDING_KINDS) != 6:
        probs.append("the engine defines %d finding kinds, not the governed six" % len(cs.FINDING_KINDS))
    import check_curriculum_sweep_summary as chk
    probs += chk.validate_finding_kinds()
    return probs


@positive("S06 a resolved course with a clean shell and a contact produces no finding")
def s06():
    def body(w):
        s, _obs, _p = w.summarize()
        findings = cs.evaluate_course(w.courses[0], s, {"resolved": True})
        if findings:
            return ["a clean synthetic course produced %d finding(s): %s"
                    % (len(findings), [f["finding_kind"] for f in findings])]
        return []
    return with_world(body)


# ============================ negatives =========================================================
@negative("S10 an ABSENT or wrong-typed registry stops the sweep instead of assembling a portfolio")
def s10():
    def body(w):
        probs = []
        p, msg = expect_raises(lambda: cs.load_portfolio_registry(w.dir, "no_such_registry.yml"),
                               cs.CurriculumSweepError)
        probs += ["(a) absent registry: " + x for x in p]
        if p == [] and "ABSENT" not in msg:
            probs.append("(a) the refusal did not disclose that the registry is absent")
        # wrong type
        bad = os.path.join(w.dir, "wrong.yml")
        w._dump(bad, {"registry_type": "available_foundation_registry", "courses": w.courses})
        p, _ = expect_raises(lambda: cs.load_portfolio_registry(w.dir, "wrong.yml"),
                             cs.CurriculumSweepError)
        probs += ["(b) wrong registry type: " + x for x in p]
        # duplicate identity
        dup = os.path.join(w.dir, "dup.yml")
        w._dump(dup, {"registry_type": "course_portfolio_registry",
                      "courses": [w.courses[0], copy.deepcopy(w.courses[0])]})
        p, _ = expect_raises(lambda: cs.load_portfolio_registry(w.dir, "dup.yml"),
                             cs.CurriculumSweepError)
        probs += ["(c) duplicate course_id: " + x for x in p]
        # an absolute / escaping registry path
        p, _ = expect_raises(lambda: cs.load_portfolio_registry(w.dir, "../outside.yml"),
                             cs.CurriculumSweepError)
        probs += ["(d) escaping registry path: " + x for x in p]
        return probs
    return with_world(body)


@negative("S11 a spec carrying a write-shaped field, an inline course list, or a proof_id is REFUSED")
def s11():
    base = {
        "schema_type": cs.SCHEMA_TYPE, "entry_type": cs.ENTRY_TYPE, "operation_id": "op",
        "human_authorization": {"authorized_by": "H", "date": "2026-07-19",
                                "authorization_kind": "read_only_portfolio_sweep"},
        "portfolio_registry": "registries/course_portfolio.v3.yml",
        "checkout_binding_ref": "local_checkouts.yml",
        "readable_scope": ["index.qmd"], "excluded_paths": EXCL,
        "operation": {"purpose": "polish", "owner_lane": "authoring",
                      "authorization_ceiling": "diagnose", "target_surface": "public"},
        "resolver_selection_request": "selection_request.yml",
        "workspace_location": "_state/polish/x", "permitted_checks": ["check:curriculum_sweep_summary"],
        "sweep_depth": "normal",
    }
    probs = []
    if cs.validate_spec(copy.deepcopy(base), None, ROOT):
        probs.append("a well-formed read-only spec was rejected: %s"
                     % cs.validate_spec(copy.deepcopy(base), None, ROOT))
    for field, value in (("writable_scope", ["x"]), ("write_authorized", True),
                         ("repair_record", {"a": 1}), ("repair_handoff", {"a": 1}),
                         ("proof_id", "public_course_repair"),
                         ("courses", [{"course_id": "course:x"}]),
                         ("course_list", ["x"]), ("portfolio_members", ["x"]),
                         ("private_content_grants", ["k"]), ("profile_decisions", [{"a": 1}])):
        d = copy.deepcopy(base)
        d[field] = value
        errs = cs.validate_spec(d, None, ROOT)
        if not any(field in e for e in errs):
            probs.append("a spec carrying %r was NOT refused for that field" % field)
    # a write-capable ceiling / private surface / wrong authorization kind
    for patch, why in (({"operation": dict(base["operation"], authorization_ceiling="draft")}, "ceiling"),
                       ({"operation": dict(base["operation"], target_surface="private")}, "surface"),
                       ({"human_authorization": dict(base["human_authorization"],
                                                     authorization_kind="repair")}, "auth kind")):
        d = copy.deepcopy(base)
        d.update(patch)
        if not cs.validate_spec(d, None, ROOT):
            probs.append("a spec with a bad %s was accepted" % why)
    return probs


@negative("S12 a readable_scope that descends into a course is refused (no deep all-course scan)")
def s12():
    base = {
        "schema_type": cs.SCHEMA_TYPE, "entry_type": cs.ENTRY_TYPE, "operation_id": "op",
        "human_authorization": {"authorized_by": "H", "date": "d",
                                "authorization_kind": "read_only_portfolio_sweep"},
        "portfolio_registry": "registries/course_portfolio.v3.yml",
        "checkout_binding_ref": "b.yml", "excluded_paths": EXCL,
        "operation": {"purpose": "polish", "owner_lane": "authoring",
                      "authorization_ceiling": "diagnose", "target_surface": "public"},
        "resolver_selection_request": "s.yml", "workspace_location": "_state/polish/x",
        "permitted_checks": ["check:curriculum_sweep_summary"], "sweep_depth": "normal",
    }
    probs = []
    for pat in ("notes/*.qmd", "**/*.qmd", "../outside.qmd", "notes/week-01.qmd"):
        d = copy.deepcopy(base)
        d["readable_scope"] = [pat]
        if not any("TOP-LEVEL" in e for e in cs.validate_spec(d, None, ROOT)):
            probs.append("a descending readable_scope %r was accepted — walking every page is the deep "
                         "all-course scan this scope forbids" % pat)
    return probs


@negative("S13 exclusions that do not BEHAVIOURALLY reject a private shape are refused")
def s13():
    probs = []
    # a decoy that merely mentions the right words excludes nothing
    p, _ = expect_raises(lambda: cs.verify_exclusions(["# keys and secure items are excluded"]),
                         cs.CurriculumSweepError)
    probs += ["(a) decoy pattern: " + x for x in p]
    p, _ = expect_raises(lambda: cs.verify_exclusions([]), cs.CurriculumSweepError)
    probs += ["(b) empty exclusions: " + x for x in p]
    # the real list must pass, or the probe is vacuous
    try:
        res = cs.verify_exclusions(EXCL)
        if not res or any(not r["rejected"] for r in res):
            probs.append("(c) the genuine exclusion list did not reject every probe")
    except cs.CurriculumSweepError as e:
        probs.append("(c) the genuine exclusion list was rejected: %s" % e)
    return probs


@negative("S14 an unbound, missing, or MIS-AIMED checkout is reported, never silently swept")
def s14():
    def body(w):
        probs = []
        bindings, _doc = cs.load_checkout_bindings(w.binding_path)
        # (a) an active course with no binding at all
        orphan = {"course_id": "course:not-bound", "slug": "nb",
                  "deployment": {"site_url": "https://example.test/nb/"}}
        path, rec = cs.resolve_checkout(orphan, bindings)
        if path is not None or rec["bound"]:
            probs.append("(a) an unbound course resolved anyway")
        f = cs.evaluate_course(orphan, None, rec)
        if not f or f[0]["finding_kind"] != cs.SOURCE_UNAVAILABLE:
            probs.append("(a) an unbound course did not produce source_unavailable")
        # (b) a binding that points nowhere
        gone = {"course_id": "course:gone", "deployment": {"site_url": "u"}}
        path, rec = cs.resolve_checkout(gone, {"course:gone": os.path.join(w.dir, "no_such_dir")})
        if path is not None:
            probs.append("(b) a missing checkout path resolved")
        if "does not exist" not in (rec.get("reason") or ""):
            probs.append("(b) the missing path was not disclosed")
        # (c) a MIS-AIMED binding: a real checkout whose site-url is another course's
        wrong = copy.deepcopy(w.courses[0])
        wrong["deployment"]["site_url"] = "https://example.test/some-other-course/"
        ok, found, why = cs.verify_course_identity(wrong, w.checkout(0))
        if ok:
            probs.append("(c) a checkout whose site-url does not match the registry was accepted — a "
                         "mis-aimed binding would review one course under another's identity")
        if not why or "not the course it was bound to" not in why:
            probs.append("(c) the identity mismatch was not disclosed")
        # (d) a directory with no _quarto.yml cannot be identified at all
        empty = os.path.join(w.dir, "empty")
        os.makedirs(empty, exist_ok=True)
        ok, _f, why = cs.verify_course_identity(w.courses[0], empty)
        if ok:
            probs.append("(d) a directory with no _quarto.yml was accepted as a course")
        return probs
    return with_world(body)


@negative("S15 the write verbs do not exist on a sweep, and routing creates nothing")
def s15():
    def body(w):
        probs = []

        class _Stub(cs.CurriculumSweepOperation):
            def __init__(self):                                          # noqa: D107
                pass

        op = _Stub()
        for verb in ("preview", "approve", "apply", "create_handoff"):
            p, msg = expect_raises(lambda v=verb: getattr(op, v)(), cs.CurriculumSweepError)
            probs += ["%s: %s" % (verb, x) for x in p]
            if p == [] and "no writable scope" not in msg:
                probs.append("%s failed for the wrong reason: %s" % (verb, msg))
        # a routed recommendation confers nothing
        f = cs._finding(cs.DISCOVERABILITY_GAP, "course:x", "s", "e", review_question="q?")
        rec = f["recommended_deep_review"]
        if not rec or rec.get("course_id") != "course:x":
            probs.append("a routed finding did not name the course a Course Review would examine")
        for k, v in (f.get("grants") or {}).items():
            if v is not False:
                probs.append("a portfolio finding grants %s=%r — it must confer nothing" % (k, v))
        if "handoff" in str(f).lower() and f["grants"]["repair_handoff"] is not False:
            probs.append("a portfolio finding carries a repair handoff")
        return probs
    return with_world(body)


@negative("S16 an ungoverned finding kind cannot be minted")
def s16():
    probs = []
    for bogus in ("profile_absent", "stale_cache", "page_malformed", "anything"):
        p, _ = expect_raises(lambda b=bogus: cs._finding(b, "course:x", "s", "e"),
                             cs.CurriculumSweepError)
        probs += ["%s: %s" % (bogus, x) for x in p]
    return probs


@negative("S17 a summary that cannot show a zero private-path count is REFUSED, not annotated")
def s17():
    def body(w):
        probs = []
        s, _obs, _p = w.summarize()
        bad = copy.deepcopy(s)
        bad["private_content_exclusion"]["private_paths_opened"] = 1
        bad["private_content_exclusion"]["verified"] = True
        if not cs.summary_problems(bad):
            probs.append("(a) a summary claiming a private path was opened still verified")
        bad2 = copy.deepcopy(s)
        bad2["private_content_exclusion"]["verified"] = False
        if not cs.summary_problems(bad2):
            probs.append("(b) an unverified exclusion still verified")
        edited = copy.deepcopy(s)
        edited["course_id"] = "course:someone-else"
        if not cs.summary_problems(edited):
            probs.append("(c) an edited summary whose digest no longer recomputes still verified")
        return probs
    return with_world(body)


@negative("S23 a private top-level file is REFUSED before any read, and the refusal is re-verified after")
def s23():
    def body(w):
        probs = []
        path = w.checkout(0)
        # a private-shaped file that MATCHES the declared scope pattern set, so only the exclusion stops it
        w._write(path, "syllabus_key.qmd", "ANSWER KEY: do not read\n")
        obs = cs.analyze_shell(path, SCOPE + ["syllabus_key.qmd"], EXCL)
        if "syllabus_key.qmd" in (obs.get("opened") or []):
            probs.append("(a) a private-shaped top-level file was OPENED despite the exclusions")
        if "syllabus_key.qmd" not in (obs.get("private_paths_skipped") or []):
            probs.append("(b) the refused private path was not recorded as skipped — a summary that shows "
                         "nothing was turned away implies nothing was there")
        if obs.get("private_paths_opened") != 0:
            probs.append("(c) the post-hoc verification did not settle at a zero private-path count")
        # (d) the post-hoc verification must be REAL: if the guard were bypassed, it must still catch it
        leaky = dict(obs)
        leaky["opened"] = list(obs["opened"]) + ["notes/unit_key.md"]
        leaked = sorted({p for p in leaky["opened"]
                         if cs.pa.is_private_path(p) or cs._excluded(p, EXCL)})
        if not leaked:
            probs.append("(d) the post-hoc test would not have detected an opened private path, so the "
                         "'verified' claim rests on the guard alone rather than on evidence")
        return probs
    return with_world(body)


@negative("S24 a link that ESCAPES the checkout is unresolved, and is never probed outside the course")
def s24():
    def body(w):
        probs = []
        path = w.checkout(0)
        outside = os.path.join(w.dir, "outside.qmd")
        io.open(outside, "w", encoding="utf-8").write("not part of any course\n")
        # The file genuinely exists one level above the checkout. A resolver that joined the href naively
        # would find it and report the link as fine — while having tested for a file outside the tree the
        # sweep was pointed at.
        for esc in ("../outside.qmd", "../../outside.qmd", "/etc/passwd", "c:/windows/win.ini"):
            ok, resolved = cs._resolve_target(path, esc)
            if ok:
                probs.append("an escaping href %r RESOLVED — the sweep reached outside the checkout it "
                             "was bound to" % esc)
        # a normal in-tree link still resolves, or the guard has broken the feature it protects
        ok, _r = cs._resolve_target(path, "syllabus.qmd")
        if not ok:
            probs.append("an ordinary in-checkout link no longer resolves — the containment guard is too "
                         "strict and has disabled the check it protects")
        return probs
    return with_world(body)


@positive("S25 the cache basis names the control version the control record ACTUALLY declares")
def s25():
    """A hardcoded copy of the governing control's version is a lie waiting to happen: the control moves,
    the constant does not, and every cached summary then claims a control version that no longer exists."""
    probs = []
    declared = None
    p = os.path.join(ROOT, "controls", "policy", "polish_format_consistency.yml")
    with io.open(p, encoding="utf-8") as f:
        for line in f:
            if line.startswith("version:"):
                declared = line.split(":", 1)[1].strip()
                break
    if not declared:
        return ["the governing control record declares no version"]
    if cs.CONTROL_VERSION != declared:
        probs.append("the engine's CONTROL_VERSION is %r but the control record declares %r — the cache "
                     "basis would name a control version that does not exist"
                     % (cs.CONTROL_VERSION, declared))
    if cs.CONTROL_REF != "policy:polish_format_consistency":
        probs.append("the engine names control %r, not the governing one" % cs.CONTROL_REF)
    return probs


@negative("S26 deleting a LINKED page moves the basis, so a link failure cannot hide behind a cache hit")
def s26():
    """The subtlest cache hole: a link's verdict depends on a file that is never OPENED. Without target
    resolution in the basis, deleting a linked page leaves every opened byte identical, the cache hits,
    and a real top_level_link_failure is suppressed — while the symmetric case reports a repaired link as
    broken forever."""
    def body(w):
        probs = []
        path = w.checkout(0)
        # index.qmd links to syllabus.qmd and schedule.qmd, neither of which is itself re-read for the
        # digest. Add a page, link to it, and confirm the basis tracks its existence.
        w._write(path, "index.qmd", INDEX % "Course 0" + "\nAlso see [about](about.qmd).\n")
        w._write(path, "about.qmd", "---\ntitle: About\n---\n\nHello.\n")
        s_before, obs_before, _p = w.summarize(0)
        basis_before = cs.public_input_digest(obs_before)
        if any(not l["resolves"] for l in obs_before["surfaces"]["index"]["links"]):
            probs.append("the linked page did not resolve while it existed, so the case is not exercised")
        # DELETE the linked page. No OPENED file changes: about.qmd was never in the scope.
        os.remove(os.path.join(path, "about.qmd"))
        s_after, obs_after, _p = w.summarize(0)
        if "about.qmd" in (obs_after.get("opened") or []):
            probs.append("about.qmd was opened, so the case does not test an unopened dependency")
        basis_after = cs.public_input_digest(obs_after)
        if basis_before == basis_after:
            probs.append("deleting a LINKED page left the cache basis unchanged — a real "
                         "top_level_link_failure would be suppressed behind a cache hit")
        if not cs.cache_is_reusable(s_before, w.basis(0)) :
            pass  # basis recomputed below from the post-delete observation
        mismatches = cs.cache_is_reusable(s_before, {**w.basis(0), "public_input_digest": basis_after})
        if not mismatches:
            probs.append("the pre-delete summary was still reusable after the target vanished")
        # and the fresh evaluation really does raise the finding the cache would have hidden
        kinds = {f["finding_kind"] for f in cs.evaluate_course(w.courses[0], s_after, {"resolved": True})}
        if cs.TOP_LEVEL_LINK_FAILURE not in kinds:
            probs.append("the broken link produced no top_level_link_failure on a fresh pass")
        return probs
    return with_world(body)


@negative("S27 the exclusion probes cover the BARE-NAME shape the read path actually enforces")
def s27():
    """verify_exclusions certifies a pattern list. If every probe is a nested path while the enforcement
    point tests bare listdir names, it certifies a list that protects nothing where it is applied."""
    probs = []
    bare = [p for _label, p in cs.REQUIRED_EXCLUSION_PROBES if "/" not in p]
    if not bare:
        probs.append("no probe uses the bare-name shape the enforcement point produces, so a passing "
                     "probe suite would not establish that the top-level scan excludes anything")
    # a directory-only pattern list must now FAIL, because it cannot match a bare name
    dir_only = ["assessment_production/**", "**/secure_*", "**/lms/**", "holds/**", "**/*_key.*"]
    p, _msg = expect_raises(lambda: cs.verify_exclusions(dir_only), cs.CurriculumSweepError)
    probs += ["a directory-only exclusion list was accepted: " + x for x in p]
    # the SHIPPED spec's exclusions must satisfy every probe, or the real operation is unprotected
    import yaml as _y
    spec_p = os.path.join(ROOT, "examples", "curriculum_sweep", "portfolio_shell_health",
                          "curriculum_sweep_operation.yml")
    spec = _y.safe_load(io.open(spec_p, encoding="utf-8").read())
    try:
        cs.verify_exclusions(spec.get("excluded_paths") or [])
    except cs.CurriculumSweepError as e:
        probs.append("the SHIPPED operation spec's exclusions do not reject every probe: %s" % e)
    # and a real top-level private file must be refused under a permissive wildcard scope
    def body(w):
        out = []
        path = w.checkout(0)
        w._write(path, "secure_exam.qmd", "SECURE ITEM\n")
        w._write(path, "lms_export.qmd", "LMS EXPORT\n")
        obs = cs.analyze_shell(path, ["*.qmd"], spec.get("excluded_paths") or [])
        for name in ("secure_exam.qmd", "lms_export.qmd"):
            if name in (obs.get("opened") or []):
                out.append("a top-level private file %r was OPENED under a wildcard scope" % name)
            if name not in (obs.get("private_paths_skipped") or []):
                out.append("a top-level private file %r was not recorded as skipped" % name)
        return out
    probs += with_world(body)
    return probs


@negative("S28 the bound profile RECORD changing moves the basis, not only its pinned version")
def s28():
    """Binding the pin alone cannot notice the canonical record moved underneath: when the pin matched at
    cache time the ref and version are identical before and after, so a governed profile_binding_invalid
    finding would be suppressed behind a cache hit."""
    def body(w):
        probs = []
        ph = cs.profile_binding_health(
            {"course_id": "c",
             "profile_binding": {"profile_ref": "template_profile:course_family_page_anatomy_"
                                                "reading_guide_unit_note",
                                 "profile_version": "0.1.0"}}, ROOT)
        if ph.get("state") != "resolved":
            return ["the reference binding did not resolve, so the case is not exercised"]
        if not ph.get("profile_artifact_digest"):
            probs.append("profile-binding health carries no artifact digest, so the basis binds only the "
                         "PIN and cannot notice the canonical record itself changed")
        s, _obs, _p = w.summarize(0, profile_health=ph)
        same = w.basis(0, profile_ref=ph["profile_ref"], profile_version=ph["profile_version"],
                       profile_artifact_digest=ph["profile_artifact_digest"])
        if cs.cache_is_reusable(s, same):
            probs.append("an unchanged profile did not reuse the summary")
        moved = dict(same, profile_artifact_digest="0" * 64)
        if not cs.cache_is_reusable(s, moved):
            probs.append("a CHANGED profile record left the summary reusable — the pin matched, so only "
                         "the artifact digest could have caught it")
        return probs
    return with_world(body)


@negative("S18 a STALE cache is recomputed, never reported as a finding")
def s18():
    def body(w):
        probs = []
        s, _obs, _p = w.summarize()
        stale = copy.deepcopy(s)
        stale["cache_basis"]["public_input_digest"] = "0" * 64
        import polish_closure as pc
        stale["summary_digest"] = pc._digest({k: v for k, v in stale.items() if k != "summary_digest"})
        if not cs.cache_is_reusable(stale, w.basis()):
            probs.append("a stale summary was treated as reusable")
        findings = cs.evaluate_course(w.courses[0], s, {"resolved": True})
        for f in findings:
            if "stale" in f["finding_kind"] or "cache" in f["finding_kind"]:
                probs.append("staleness was emitted as a finding rather than recomputed")
        # a summary that does not verify at all is never reusable either
        broken = copy.deepcopy(s)
        broken["summary_digest"] = "0" * 64
        if not cs.cache_is_reusable(broken, w.basis()):
            probs.append("an unverifiable summary was treated as reusable")
        return probs
    return with_world(body)


@negative("S19 the six governed kinds each fire on their own trigger and only on it")
def s19():
    def body(w):
        probs = []
        # a shell with no landing page, no schedule, and no contact
        path = w.checkout(0)
        os.remove(os.path.join(path, "index.qmd"))
        os.remove(os.path.join(path, "schedule.qmd"))
        w._write(path, "syllabus.qmd", "---\ntitle: Syllabus\n---\n\n[gone](missing-page.qmd)\n")
        s, _obs, _p = w.summarize(0)
        kinds = {f["finding_kind"] for f in cs.evaluate_course(w.courses[0], s, {"resolved": True})}
        for want in (cs.SHELL_UNRESOLVED, cs.DISCOVERABILITY_GAP, cs.TOP_LEVEL_LINK_FAILURE):
            if want not in kinds:
                probs.append("a broken shell did not produce %s (got %s)" % (want, sorted(kinds)))
        if cs.CURRENTNESS_CONFLICT in kinds:
            probs.append("a course with NO term signal produced a currentness conflict — absence is not "
                         "disagreement, and treating it as one would flag most of a real portfolio")
        return probs
    return with_world(body)


@negative("S20 currentness CONFLICT requires disagreement; agreement and absence do not")
def s20():
    probs = []

    def check(term_a, term_b, expect_conflict, label):
        w = World(n=1)
        try:
            path = w.checkout(0)
            w._write(path, "syllabus.qmd", SYLLABUS + ("\nTerm: %s\n" % term_a if term_a else ""))
            w._write(path, "schedule.qmd", SCHEDULE + ("\nTerm: %s\n" % term_b if term_b else ""))
            s, _obs, _p = w.summarize(0)
            got = bool((s["currentness_signals"] or {}).get("conflict"))
            if got != expect_conflict:
                probs.append("%s: conflict=%s, expected %s" % (label, got, expect_conflict))
            kinds = {f["finding_kind"] for f in cs.evaluate_course(w.courses[0], s, {"resolved": True})}
            if expect_conflict and cs.CURRENTNESS_CONFLICT not in kinds:
                probs.append("%s: a real disagreement produced no currentness_conflict" % label)
            if not expect_conflict and cs.CURRENTNESS_CONFLICT in kinds:
                probs.append("%s: no disagreement, yet a conflict was raised" % label)
        finally:
            w.cleanup()

    check("Fall 2026", "Spring 2027", True, "two different terms")
    check("Fall 2026", "Fall 2026", False, "the same term twice")
    check(None, None, False, "no term signal at all")
    check("Fall 2026", None, False, "one term, stated once")
    return probs


@negative("S21 profile-binding health: only a PRESENT-and-broken binding is a finding")
def s21():
    def body(w):
        probs = []
        absent = cs.profile_binding_health({"course_id": "c", "profile_binding": None}, ROOT)
        if absent["state"] != "absent":
            probs.append("(a) a course with no binding was not reported absent")
        unknown = cs.profile_binding_health(
            {"course_id": "c", "profile_binding": {"profile_ref": "template_profile:nope",
                                                   "profile_version": "0.1.0"}}, ROOT)
        if unknown["state"] != "invalid":
            probs.append("(b) a binding naming an unregistered profile was not invalid")
        wrong_kind = cs.profile_binding_health(
            {"course_id": "c", "profile_binding": {"profile_ref": "template_profile:site_layout_quarto_public_course",
                                                   "profile_version": "0.1.0"}}, ROOT)
        if wrong_kind["state"] != "invalid":
            probs.append("(c) a binding to a non-course-family profile was not invalid")
        stale = cs.profile_binding_health(
            {"course_id": "c",
             "profile_binding": {"profile_ref": "template_profile:course_family_page_anatomy_"
                                                "reading_guide_unit_note",
                                 "profile_version": "9.9.9"}}, ROOT)
        if stale["state"] != "stale":
            probs.append("(d) a binding pinned at a superseded version was not stale (got %s)"
                         % stale["state"])
        good = cs.profile_binding_health(
            {"course_id": "c",
             "profile_binding": {"profile_ref": "template_profile:course_family_page_anatomy_"
                                                "reading_guide_unit_note",
                                 "profile_version": "0.1.0"}}, ROOT)
        if good["state"] != "resolved":
            probs.append("(e) a correct binding did not resolve (got %s: %s)"
                         % (good["state"], good.get("detail")))
        # only invalid/stale become findings
        for st in ("invalid", "stale"):
            s, _obs, _p = w.summarize(0, profile_health={"state": st, "profile_ref": "p",
                                                         "profile_version": "0.1.0", "detail": "d"})
            kinds = {f["finding_kind"] for f in cs.evaluate_course(w.courses[0], s, {"resolved": True})}
            if cs.PROFILE_BINDING_INVALID not in kinds:
                probs.append("(f) a %s binding produced no profile_binding_invalid finding" % st)
        return probs
    return with_world(body)


TESTS = [s01, s02, s03, s04, s05, s06, s25,
         s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s23, s24, s26, s27, s28]


def main(argv):
    before = _tree_digest(ROOT)
    for t in TESTS:
        t()
    after = _tree_digest(ROOT)
    drift = _diff_digests(before, after)
    _record("negative", "S22 the suite writes nothing into the tracked tree (fixture integrity)",
            ["a validation run modified the tracked tree: %s" % d for d in drift[:8]])
    failed = [r for r in RESULTS if r["problems"]]
    print("validate_v3_curriculum_sweep — read-only Curriculum Sweep (course shell and profile health)")
    print("  %d positive case(s), %d negative case(s)"
          % (sum(1 for r in RESULTS if r["kind"] == "positive"),
             sum(1 for r in RESULTS if r["kind"] == "negative")))
    for r in RESULTS:
        print("  %-4s %-8s %s" % ("FAIL" if r["problems"] else "ok", r["kind"], r["name"]))
        for p in r["problems"]:
            print("        ERROR: %s" % p)
    for s in SKIPPED:
        # GOVERNED SHAPE `SKIPPED[<case_id>]: <reason>` so check:skip_inventory can reconcile it. This
        # sweep has no skip path today; the shape is here so a future one cannot arrive untagged.
        print("  %s" % (s if s.startswith("SKIPPED[") else "SKIPPED: %s" % s))
    print("  fixture integrity: %d tracked file(s) hashed before/after; %d difference(s)"
          % (len(before), len(drift)))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
