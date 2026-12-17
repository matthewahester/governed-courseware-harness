#!/usr/bin/env python3
"""curriculum-agent-v3 — the CURRICULUM SWEEP: a read-only pass over a declared course portfolio.

    named portfolio REGISTRY -> explicit local BINDING -> per-course SHELL SUMMARY (with a cache basis)
                             -> PORTFOLIO-NATIVE findings -> routed Course Review recommendations

This is the portfolio scope of the Format and Course Consistency family. It shares the family's analyzers,
vocabulary, and observation-is-not-judgement discipline with the Course Review scope; what differs is WHAT
IS BEING REVIEWED, and therefore what a finding may honestly be about.

FOUR SEPARATIONS, none of which may be collapsed:

* **The registry is the enumeration.** The portfolio comes from a named authoritative registry and nowhere
  else. Nothing here scans a directory for things that look like courses, keeps an inline course list, or
  infers membership from how often a course appears in state — a planted directory must not be able to
  join the portfolio, and frequency is not membership. Absent a registry, this module reports it absent
  and stops rather than assembling one.

* **Identity is not a path.** A course IS its `course_id` in the registry: stable and machine-independent.
  Where its checkout sits is a per-machine binding supplied separately and verified against the registry's
  own `site_url` before a directory is read as that course. Without that cross-check a mis-aimed binding
  would review one course under another's identity, and every finding it produced would name the wrong one.

* **A summary is evidence with a basis, never a substitute for the artifact.** It carries shell-level facts
  and the exact basis that makes them reusable. A question that needs artifact-level evidence is ROUTED to
  a Course Review, not answered from the cache. A stale summary is recomputed, never silently used.

* **Findings are portfolio-native.** Their subject is coverage and resolvability, never the contents of a
  page. "Page X of course Y is malformed" is a claim this scope cannot make on this evidence; the sweep's
  job is to route to the review that can.

An HONEST LIMIT: reading a shell tells you a course is REACHABLE, not that it is good. Every finding here
is evidence that prepares a human decision, and a clean sweep certifies nothing whatsoever.
"""
import fnmatch
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_closure as pc  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_lineends as le  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402
import polish_supersession as sup  # noqa: E402  (supersession classification + the reinspection linkage)
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA_TYPE = "polish_curriculum_sweep_operation"
ENTRY_TYPE = "curriculum_sweep_operation"
SUMMARY_SCHEMA = "course_shell_summary"
TOOL_FAMILY = "T1_format_and_course_consistency"
GOVERNED_BY = "policy:polish_format_consistency"
REGISTRY_TYPE = "course_portfolio_registry"

ANALYZER_ID = "course_shell_and_profile_health"
ANALYZER_VERSION = "0.1.0"
SUMMARY_VERSION = "0.1.0"
CONTROL_REF = GOVERNED_BY


def _governing_control_version(root=None):
    """Read the governing control's version from the control RECORD, never from a constant here.

    This is part of the cache basis — "a changed control changes what the answers MEAN" — so a hardcoded
    copy is not a convenience but a lie waiting to happen: the control moves, the constant does not, and
    every cached summary silently claims to have been produced under a control version that no longer
    exists. Deriving it means the basis cannot drift from the doctrine it names.
    """
    p = os.path.join(root or ROOT, "controls", "policy", "polish_format_consistency.yml")
    try:
        with open(p, encoding="utf-8") as f:
            for line in f:
                if line.startswith("version:"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


CONTROL_VERSION = _governing_control_version()

AUTH_KINDS = ("read_only_portfolio_sweep",)
CEILINGS = ("diagnose",)
DEPTHS = ("normal", "detailed", "audit")

SUMMARY_DIR = "summaries"
SWEEP_FILE = "sweep_state.yml"

# ---- the COMPLETE set of portfolio-native finding kinds ------------------------------------------
# Six, and no seventh. Each names something the sweep can establish from portfolio-level evidence alone.
# Anything else it notices is ROUTED to a Course Review rather than asserted here.
SOURCE_UNAVAILABLE = "source_unavailable"
SHELL_UNRESOLVED = "shell_unresolved"
DISCOVERABILITY_GAP = "discoverability_gap"
TOP_LEVEL_LINK_FAILURE = "top_level_link_failure"
CURRENTNESS_CONFLICT = "currentness_conflict"
PROFILE_BINDING_INVALID = "profile_binding_invalid"
FINDING_KINDS = (SOURCE_UNAVAILABLE, SHELL_UNRESOLVED, DISCOVERABILITY_GAP, TOP_LEVEL_LINK_FAILURE,
                 CURRENTNESS_CONFLICT, PROFILE_BINDING_INVALID)

# Profile ABSENCE is deliberately NOT in that set. Profile authoring is a deferred human decision, and
# emitting one urgent finding per uncovered course would bury the six real kinds under ten copies of a
# decision nobody has been asked to make yet. It is aggregated as ONE coverage figure instead.
# A STALE CACHE is likewise not a finding: staleness is a fact about a cache, and the honest response is to
# recompute it, which costs a file read.

# Private/assessment/LMS shapes that must never be opened, each paired with a PROBE the configured
# exclusions must actually reject. Behavioural, so a decoy pattern cannot satisfy the requirement
# textually — the same discipline the Course Review scope already applies.
# Both SHAPES are probed, and the bare-name half is the load-bearing one. The enforcement point iterates
# `os.listdir` and tests a BARE FILENAME, so a directory-bearing glob like `**/secure_*` can never match
# there — a probe suite made only of nested paths would certify a pattern list that protects nothing at
# the only place it is applied. Probing the shape the read path actually produces is what makes
# `verify_exclusions` a guarantee rather than a ceremony.
REQUIRED_EXCLUSION_PROBES = (
    ("assessment_production", "assessment_production/item.qmd"),
    ("answer keys", "notes/unit_key.md"),
    ("secure items", "notes/secure_exam.qmd"),
    ("LMS material", "lms/export.qmd"),
    ("holds", "holds/held.qmd"),
    ("answer keys, top level", "syllabus_key.qmd"),
    ("secure items, top level", "secure_exam.qmd"),
    ("LMS material, top level", "lms_export.qmd"),
    ("holds, top level", "holds.qmd"),
    ("assessment production, top level", "assessment_production.qmd"),
)

FORBIDDEN_SPEC_FIELDS = ("writable_scope", "write_authorization_ref", "write_authorized", "repair_record",
                         "repair_handoff", "private_content_grants", "proof_id", "adapter", "findings_seed",
                         # An inline course list would be a SECOND, drifting portfolio definition. The
                         # registry is the enumeration; a spec may NAME it and nothing else.
                         "courses", "course_list", "portfolio_members",
                         "profile_decisions", "profile_posture", "profile_approval", "selection")

REQUIRED_SPEC_FIELDS = ("schema_type", "entry_type", "operation_id", "human_authorization",
                        "portfolio_registry", "checkout_binding_ref", "readable_scope", "excluded_paths",
                        "operation", "resolver_selection_request", "workspace_location", "permitted_checks",
                        "sweep_depth")


class CurriculumSweepError(Exception):
    """Any fail-closed violation of a Curriculum Sweep operation."""


def _short(value, limit=100):
    s = " ".join(str(value).split())
    return s if len(s) <= limit else s[:limit] + "..."


def _excluded(rel, patterns):
    r = str(rel).replace("\\", "/")
    return any(fnmatch.fnmatch(r, p) or fnmatch.fnmatch(os.path.basename(r), p) for p in (patterns or []))


# ============================ the named authoritative registry ==================================
def load_portfolio_registry(root, rel):
    """Load the NAMED portfolio registry, or fail closed. There is no discovery path here on purpose.

    Every refusal below exists because the alternative is a portfolio the harness assembled for itself:
    a missing registry that were treated as "no courses yet" would make an empty sweep look clean, and a
    file of the wrong type would let any list of mappings become the portfolio.
    """
    if not rel or pc.path_escapes(str(rel)):
        raise CurriculumSweepError("the portfolio registry must be named by a repo-relative path (got %r) — "
                                   "a sweep iterates a NAMED registry and never discovers one" % _short(rel))
    full = os.path.join(root, *str(rel).replace("\\", "/").split("/"))
    if not os.path.isfile(full):
        raise CurriculumSweepError(
            "the named portfolio registry %s is ABSENT. A Curriculum Sweep does not guess a portfolio: "
            "which courses are in scope is a recorded human decision, and without it there is nothing to "
            "sweep." % _short(rel))
    reg = wb.load_yaml(full) or {}
    if reg.get("registry_type") != REGISTRY_TYPE:
        raise CurriculumSweepError("%s is not a %s (registry_type=%r) — a sweep may not treat an arbitrary "
                                   "list as the portfolio" % (_short(rel), REGISTRY_TYPE,
                                                              _short(reg.get("registry_type"))))
    courses = reg.get("courses")
    if not isinstance(courses, list) or not courses:
        raise CurriculumSweepError("%s declares no courses" % _short(rel))
    seen = set()
    for c in courses:
        if not isinstance(c, dict) or not c.get("course_id"):
            raise CurriculumSweepError("%s carries a course entry with no course_id" % _short(rel))
        if c["course_id"] in seen:
            raise CurriculumSweepError("%s lists course_id %r twice — a duplicated identity would make "
                                       "per-course results ambiguous" % (_short(rel), c["course_id"]))
        seen.add(c["course_id"])
        if c.get("sweep_membership") not in ("active", "excluded"):
            raise CurriculumSweepError("course %r declares sweep_membership %r (must be active or excluded)"
                                       % (c["course_id"], _short(c.get("sweep_membership"))))
    return reg


def active_courses(reg):
    return [c for c in (reg.get("courses") or []) if c.get("sweep_membership") == "active"]


def excluded_courses(reg):
    return [c for c in (reg.get("courses") or []) if c.get("sweep_membership") == "excluded"]


# ============================ machine-local checkout binding ====================================
def load_checkout_bindings(path):
    """Load the per-machine course_id -> local path map. Explicit, never discovered.

    This file is the ONLY place a filesystem path enters the sweep, and it is deliberately not the
    registry: identity must mean the same thing on every machine, and a path does not.
    """
    if not os.path.isfile(path):
        raise CurriculumSweepError("the checkout binding file %s does not exist — local resolution is "
                                   "EXPLICIT: a sweep never scans for course directories" % _short(path))
    data = wb.load_yaml(path) or {}
    if data.get("binding_type") != "local_checkout_bindings":
        raise CurriculumSweepError("%s is not a local_checkout_bindings record" % _short(path))
    out = {}
    for b in (data.get("bindings") or []):
        if not isinstance(b, dict) or not b.get("course_id") or not b.get("path"):
            raise CurriculumSweepError("%s carries a binding with no course_id and/or path" % _short(path))
        if b["course_id"] in out:
            raise CurriculumSweepError("%s binds course_id %r twice" % (_short(path), b["course_id"]))
        out[b["course_id"]] = str(b["path"])
    return out, data


def resolve_checkout(course, bindings):
    """Resolve ONE course to a local directory, and say precisely why if it cannot be resolved.

    Returns (abspath_or_None, resolution_record). Every negative outcome is REPORTED rather than skipped:
    a course quietly dropped from a portfolio pass is a course nobody looked at, reported as clean.
    """
    cid = course["course_id"]
    rec = {"course_id": cid, "bound": False, "resolved": False, "path": None, "reason": None,
           "site_url_verified": False}
    raw = bindings.get(cid)
    if not raw:
        rec["reason"] = ("no local checkout is bound for this active course; bindings are explicit and are "
                         "never guessed from a directory name")
        return None, rec
    rec["bound"] = True
    full = os.path.realpath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))
    rec["path"] = full
    if not os.path.isdir(full):
        rec["reason"] = "the bound checkout path does not exist or is not a directory"
        return None, rec
    rec["resolved"] = True
    return full, rec


def verify_course_identity(course, checkout):
    """Cross-check that the resolved directory really IS this course.

    The registry records the deployed `site_url`; a Quarto course records its own. Comparing them is what
    stops a mis-aimed binding from reviewing one course under another's identity — the single most
    consequential silent failure available to a portfolio pass, because every finding it produced would
    name the wrong course.
    """
    declared = ((course.get("deployment") or {}).get("site_url") or "").strip().rstrip("/")
    qpath = os.path.join(checkout, "_quarto.yml")
    if not os.path.isfile(qpath):
        return False, None, "the checkout carries no _quarto.yml, so it cannot be identified as this course"
    try:
        q = wb.load_yaml(qpath) or {}
    except Exception as e:                                                 # noqa: BLE001
        return False, None, "the checkout's _quarto.yml could not be parsed (%s)" % type(e).__name__
    found = str(((q.get("website") or {}).get("site-url") or "")).strip().rstrip("/")
    if not declared:
        return False, found, "the registry records no site_url for this course, so the binding cannot be verified"
    if not found:
        return False, found, "the checkout declares no website.site-url, so the binding cannot be verified"
    if found != declared:
        return False, found, ("the checkout's site-url %r is not the registry's %r — this directory is not "
                              "the course it was bound to" % (_short(found, 60), _short(declared, 60)))
    return True, found, None


# ============================ private-content exclusion (verified) ==============================
def verify_exclusions(excluded_paths):
    """Behaviourally prove the configured exclusions reject known private shapes.

    Textual inspection of the pattern list is not enough: a decoy pattern that merely CONTAINS the word
    "key" would satisfy a string check while excluding nothing. Each probe is a path that must actually be
    rejected, either by `is_private_path` or by a configured pattern.
    """
    results = []
    for label, probe in REQUIRED_EXCLUSION_PROBES:
        rejected = bool(pa.is_private_path(probe)) or _excluded(probe, excluded_paths)
        results.append({"shape": label, "probe": probe, "rejected": rejected})
    missed = [r["shape"] for r in results if not r["rejected"]]
    if missed:
        raise CurriculumSweepError("the declared exclusions do not actually reject %s — a read-only sweep "
                                   "must be unable to open private material, not merely intend not to"
                                   % missed)
    return results


# ============================ the shell analyzer ================================================
TERM_RE = re.compile(r"\b(Spring|Summer|Fall|Autumn|Winter)\s+(20\d{2})\b")
# A markdown/Quarto link or image whose target is LOCAL (not http(s):, not mailto:, not an anchor).
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s#][^)\s]*?)\s*(?:\"[^\"]*\")?\)")
NAV_KEYS = ("left", "right", "tools")


def _read_public(path):
    return le.to_canonical_text(pe.read_bytes(path))


def _nav_targets(quarto):
    """Every local page the navbar and sidebar PROMISE, as declared hrefs."""
    out = []
    site = (quarto.get("website") or {})
    nav = site.get("navbar") or {}
    if isinstance(nav, dict):
        for k in NAV_KEYS:
            for entry in (nav.get(k) or []):
                if isinstance(entry, dict) and entry.get("href"):
                    out.append({"label": entry.get("text") or entry.get("href"), "href": str(entry["href"]),
                                "source": "navbar.%s" % k})
        if nav.get("logo"):
            out.append({"label": "navbar logo", "href": str(nav["logo"]), "source": "navbar.logo",
                        "asset": True})
    sb = site.get("sidebar") or {}
    if isinstance(sb, dict):
        for entry in (sb.get("contents") or []):
            if isinstance(entry, dict) and entry.get("href"):
                out.append({"label": entry.get("text") or entry.get("href"), "href": str(entry["href"]),
                            "source": "sidebar.contents"})
    return out


def _is_local_target(href):
    h = str(href or "").strip()
    if not h or h.startswith(("http://", "https://", "mailto:", "#", "//")):
        return False
    return True


def _resolve_target(checkout, href):
    """Does a declared local target exist INSIDE the checkout? Quarto maps .qmd -> .html, so both count.

    Containment is re-checked on the RESOLVED realpath of every candidate, not on the spelling of the
    href. A link like `../../elsewhere.qmd` must not cause even an existence probe outside the course
    tree: a sweep is bounded by the checkout it was pointed at, and testing for files outside it would be
    a boundary crossing whether or not anything was read. An escaping target is reported UNRESOLVED —
    which is also the honest answer, since it does not resolve within the course.
    """
    h = str(href).split("#", 1)[0].split("?", 1)[0].strip()
    if not h or pc.path_escapes(h):
        return False, None
    h = h.lstrip("/")
    if not h:
        return False, None
    cands = [h]
    stem, ext = os.path.splitext(h)
    if ext.lower() in (".html", ""):
        cands += [stem + ".qmd", stem + ".md"]
    if ext.lower() == ".qmd":
        cands += [stem + ".md"]
    if h.endswith("/"):
        cands += [h + "index.qmd", h + "index.md"]
    root = os.path.realpath(checkout)
    for c in cands:
        full = os.path.realpath(os.path.join(checkout, *c.split("/")))
        try:
            contained = os.path.commonpath([full, root]) == root
        except ValueError:                      # different drives on Windows -> definitively outside
            contained = False
        if not contained:
            continue
        if os.path.exists(full):
            return True, c
    return False, None


CONTACT_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CONTACT_HINT_RE = re.compile(r"\b(instructor|office hours|contact|email|e-mail)\b", re.I)


def analyze_shell(checkout, readable_scope, excluded_paths):
    """Observe ONE course's public SHELL. Records what exists; judges nothing.

    Only top-level public shell files are opened — this is a sweep, not a deep scan, and the difference is
    load-bearing: walking every lesson page of every course is precisely the all-course scan this scope is
    forbidden to perform.
    """
    obs = {"opened": [], "landing": None, "quarto": None, "nav_targets": [], "unresolved_targets": [],
           "surfaces": {}, "terms": [], "contact": {"found": False, "evidence": None, "where": None},
           "private_paths_skipped": [], "input_hashes": {}, "target_resolution": {}}

    qpath = os.path.join(checkout, "_quarto.yml")
    quarto = {}
    if os.path.isfile(qpath):
        obs["opened"].append("_quarto.yml")
        # Hashed HERE, from the bytes this observation is actually derived from. Re-reading the file later
        # to compute a digest would hash a second, possibly different read — the basis that was compared
        # would not be the basis that was stored, which is the one thing a basis may never be.
        obs["input_hashes"]["_quarto.yml"] = pe.sha256_bytes(pe.read_bytes(qpath))
        try:
            quarto = wb.load_yaml(qpath) or {}
        except Exception:                                                  # noqa: BLE001
            quarto = {}
        if not isinstance(quarto, dict):
            # A _quarto.yml that parses to a scalar or a list is not a site config. Treating it as one
            # would raise deep in the `.get()` chain below; an empty mapping degrades to "no navigation
            # declared", which the shell checks then report honestly.
            quarto = {}
        obs["quarto"] = {"title": ((quarto.get("website") or {}).get("title")),
                         "site_url": ((quarto.get("website") or {}).get("site-url")),
                         "has_navbar": bool((quarto.get("website") or {}).get("navbar")),
                         "has_sidebar": bool((quarto.get("website") or {}).get("sidebar")),
                         "has_footer": bool((quarto.get("website") or {}).get("page-footer"))}

    # the shell files themselves, matched from the DECLARED scope only
    for pat in (readable_scope or []):
        for name in sorted(os.listdir(checkout)):
            full = os.path.join(checkout, name)
            if not os.path.isfile(full) or not fnmatch.fnmatch(name, pat):
                continue
            if pa.is_private_path(name) or _excluded(name, excluded_paths):
                # Encountered and REFUSED before any read. Its NAME is recorded (a name is not content)
                # so the summary can show what was turned away rather than implying nothing was there.
                if name not in obs["private_paths_skipped"]:
                    obs["private_paths_skipped"].append(name)
                continue
            if name in obs["surfaces"]:
                continue
            raw = pe.read_bytes(full)
            text = le.to_canonical_text(raw)
            obs["opened"].append(name)
            obs["input_hashes"][name] = pe.sha256_bytes(raw)
            stem = os.path.splitext(name)[0].lower()
            links = []
            for m in LINK_RE.finditer(text):
                href = m.group(1)
                if _is_local_target(href):
                    ok, resolved = _resolve_target(checkout, href)
                    links.append({"href": href, "resolves": ok, "resolved_as": resolved})
                    # A link's verdict depends on whether a file that is NEVER OPENED exists. Recording
                    # that verdict is what lets the cache basis notice it: without it, deleting a linked
                    # page leaves every opened byte identical, the basis unchanged, and a real
                    # top_level_link_failure suppressed behind a cache hit.
                    obs["target_resolution"]["%s->%s" % (name, href)] = bool(ok)
            terms = sorted({"%s %s" % (a, b) for a, b in TERM_RE.findall(text)})
            for t in terms:
                obs["terms"].append({"term": t, "where": name})
            if not obs["contact"]["found"]:
                em = CONTACT_RE.search(text)
                if em and CONTACT_HINT_RE.search(text):
                    obs["contact"] = {"found": True, "evidence": "an address beside an instructor/contact "
                                                                "cue", "where": name}
            obs["surfaces"][stem] = {"file": name, "bytes": len(text), "links": links,
                                     "terms": terms}
            if stem == "index":
                obs["landing"] = name

    # what the navigation PROMISES, and whether each promise resolves on disk
    for t in _nav_targets(quarto):
        if not _is_local_target(t["href"]):
            continue
        ok, resolved = _resolve_target(checkout, t["href"])
        rec = dict(t)
        rec["resolves"], rec["resolved_as"] = ok, resolved
        obs["nav_targets"].append(rec)
        obs["target_resolution"]["nav:%s->%s" % (t.get("source"), t["href"])] = bool(ok)
        if not ok:
            obs["unresolved_targets"].append(rec)

    # currentness: what disagrees, not what is missing
    distinct = sorted({t["term"] for t in obs["terms"]})
    obs["currentness"] = {"signals": obs["terms"], "distinct": distinct,
                          "conflict": len(distinct) > 1,
                          "absent": not distinct}

    # POST-HOC VERIFICATION, not a construction claim. The guard above refuses a private path before any
    # read, but "the guard runs" and "nothing private was opened" are different statements, and only the
    # second is evidence. So the set of paths actually opened is re-tested here, independently. A hit
    # means the guard failed and the observation is discarded rather than annotated.
    leaked = sorted({p for p in obs["opened"]
                     if pa.is_private_path(p) or _excluded(p, excluded_paths)})
    if leaked:
        raise CurriculumSweepError(
            "the sweep opened path(s) that its own exclusions reject: %s — the observation is discarded. "
            "A read-only pass must be shown not to have opened private material, not merely intended not "
            "to." % leaked)
    obs["private_paths_opened"] = 0
    obs["exclusion_verified_over"] = sorted(obs["opened"])
    return obs


# ============================ the typed course summary ==========================================
def public_input_digest(obs):
    """A digest over everything the shell evidence actually depends on.

    THREE parts, because the summary can be wrong if any of them moves:

    * the exact file SET read — a different set is a different shell even if every shared file matches;
    * the BYTES of those files, hashed at the moment they were read, inside `analyze_shell`. Re-reading
      them here to hash would digest a second, possibly different read: the basis that was COMPARED would
      not be the basis that was STORED, and a basis that does not describe its own observation is not a
      basis at all;
    * the RESOLUTION VERDICT of every link and navigation target. This is the part that is easy to miss
      and the most consequential: a link's verdict depends on whether a file that is NEVER OPENED exists.
      Delete a linked page and every opened byte stays identical — so without this, the basis would not
      move, the cache would hit, and a real `top_level_link_failure` would be silently suppressed. The
      symmetric case is as bad: a repaired link would keep being reported broken forever.
    """
    parts = []
    hashes = (obs or {}).get("input_hashes") or {}
    for rel in sorted(set((obs or {}).get("opened") or [])):
        parts.append("file:%s:%s" % (rel, hashes.get(rel, "UNHASHED")))
    for key, resolves in sorted(((obs or {}).get("target_resolution") or {}).items()):
        parts.append("target:%s:%s" % (key, bool(resolves)))
    return pe.sha256_bytes("\n".join(parts).encode("utf-8"))


def build_summary(course, checkout, obs, profile_health, exclusion_results, decision_refs_digest=None,
                  date=None):
    body = {
        "schema_type": SUMMARY_SCHEMA,
        "summary_version": SUMMARY_VERSION,
        "course_id": course["course_id"],
        "slug": course.get("slug"),
        "title": course.get("title"),
        "resolution": {"resolved": True, "site_url_verified": True},
        "public_shell_evidence": {
            "landing": obs.get("landing"),
            "quarto": obs.get("quarto"),
            "surfaces": {k: {"file": v["file"], "link_count": len(v["links"]),
                             "unresolved_links": [l["href"] for l in v["links"] if not l["resolves"]]}
                         for k, v in sorted((obs.get("surfaces") or {}).items())},
            "nav_targets": obs.get("nav_targets"),
            "unresolved_nav_targets": obs.get("unresolved_targets"),
            "contact": obs.get("contact"),
        },
        "currentness_signals": obs.get("currentness"),
        "profile_binding_health": profile_health,
        "cache_basis": {
            "public_input_digest": public_input_digest(obs),
            "analyzer_id": ANALYZER_ID,
            "analyzer_version": ANALYZER_VERSION,
            "control_ref": CONTROL_REF,
            "control_version": CONTROL_VERSION,
            "profile_ref": (profile_health or {}).get("profile_ref"),
            "profile_version": (profile_health or {}).get("profile_version"),
            "profile_artifact_digest": (profile_health or {}).get("profile_artifact_digest"),
            "decision_refs_digest": decision_refs_digest,
            "computed_date": date,
        },
        "private_content_exclusion": {
            "probes": exclusion_results,
            "public_paths_opened": len(obs.get("opened") or []),
            "private_paths_opened": int(obs.get("private_paths_opened") or 0),
            "private_paths_skipped": list(obs.get("private_paths_skipped") or []),
            "verified_over": list(obs.get("exclusion_verified_over") or []),
            "verified": int(obs.get("private_paths_opened") or 0) == 0,
            "method": ("three independent layers: the declared exclusions are probed BEHAVIOURALLY so a "
                       "decoy pattern cannot satisfy the requirement textually; a private shape is "
                       "refused before any read; and the set of paths ACTUALLY OPENED is re-tested "
                       "against those exclusions afterwards, because 'the guard runs' and 'nothing "
                       "private was opened' are different statements and only the second is evidence"),
        },
        "observed_paths": sorted(set(obs.get("opened") or [])),
        "date": date,
        "limitations": ("Public shell structure and profile-binding health for one course at one moment "
                        "under one stated basis. Evidence, not certification."),
    }
    body["summary_digest"] = pc._digest({k: v for k, v in body.items() if k != "summary_digest"})
    return body


def summary_problems(summary):
    """Re-verify a stored summary's own integrity. A summary that does not recompute is not evidence."""
    probs = []
    if not isinstance(summary, dict):
        return ["course summary is not a record"]
    if summary.get("schema_type") != SUMMARY_SCHEMA:
        probs.append("schema_type %r is not %r" % (_short(summary.get("schema_type")), SUMMARY_SCHEMA))
    for f in ("course_id", "cache_basis", "public_shell_evidence", "private_content_exclusion",
              "profile_binding_health", "currentness_signals", "resolution"):
        if summary.get(f) in (None, ""):
            probs.append("missing %s" % f)
    pce = summary.get("private_content_exclusion") or {}
    if pce.get("verified") is not True or int(pce.get("private_paths_opened") or 0) != 0:
        probs.append("does not carry a VERIFIED zero private-path exclusion — a summary that cannot show "
                     "it opened no private material is refused, not annotated")
    stored = summary.get("summary_digest")
    recomputed = pc._digest({k: v for k, v in summary.items() if k != "summary_digest"})
    if not stored:
        probs.append("carries no summary_digest")
    elif stored != recomputed:
        probs.append("summary_digest does not recompute — the summary was edited after it was produced")
    return probs


def cache_is_reusable(summary, current_basis):
    """Every basis field must match, or the summary is RECOMPUTED. [] means reuse is legitimate.

    Reuse is all-or-nothing on purpose: the fields of a summary were computed together against one basis,
    so mixing a fresh field into a stale record would produce an observation that was never true at any
    single moment.
    """
    if not isinstance(summary, dict):
        return ["no prior summary"]
    if summary_problems(summary):
        return ["the stored summary does not verify"]
    basis = summary.get("cache_basis") or {}
    mismatches = []
    for key, label in (("public_input_digest", "the public inputs or link targets changed"),
                       ("analyzer_id", "a different analyzer"),
                       ("analyzer_version", "the analyzer version moved"),
                       ("control_ref", "a different governing control"),
                       ("control_version", "the control version moved"),
                       ("profile_ref", "the profile binding changed"),
                       ("profile_version", "the profile version moved"),
                       ("profile_artifact_digest", "the bound profile record itself changed"),
                       ("decision_refs_digest", "the grounding decisions changed")):
        if str(basis.get(key)) != str(current_basis.get(key)):
            mismatches.append("%s (%s)" % (label, key))
    return mismatches


# ============================ profile-binding health ============================================
def profile_binding_health(course, root):
    """Is this course's profile binding absent, resolved, or PRESENT-AND-BROKEN?

    Absence is the ordinary state of this portfolio and is NOT a defect: profile authoring is a deferred
    human decision, and it is aggregated as coverage rather than emitted per course. Only a binding that
    exists and does not hold is a finding.
    """
    binding = course.get("profile_binding")
    if not binding:
        return {"state": "absent", "profile_ref": None, "profile_version": None,
                "detail": "no course-family profile is bound (profile authoring is deferred)"}
    ref = binding.get("profile_ref")
    want_version = binding.get("profile_version")
    reg = wb.load_yaml(os.path.join(root, "registries", "available_foundation.v3.yml")) or {}
    entry = None
    for e in (reg.get("template_profiles") or []):
        if e.get("id") == ref:
            entry = e
            break
    if entry is None:
        return {"state": "invalid", "profile_ref": ref, "profile_version": want_version,
                "detail": "the bound profile is not in the canonical registry"}
    cp = os.path.join(root, *str(entry.get("canonical_path") or "").split("/"))
    if not os.path.isfile(cp):
        return {"state": "invalid", "profile_ref": ref, "profile_version": want_version,
                "detail": "the bound profile's canonical record is missing from disk"}
    # The ARTIFACT digest, not just the pin. Binding only the pinned version cannot notice that the
    # canonical record itself moved: when the pin matched at cache time, `profile_ref`/`profile_version`
    # are identical before and after, so a profile edited underneath would leave the basis unchanged and a
    # governed `profile_binding_invalid` finding would be suppressed behind a cache hit.
    artifact_digest = pe.sha256_bytes(pe.read_bytes(cp))
    prof = wb.load_yaml(cp) or {}
    if str(prof.get("template_kind")) != "course_family_page_anatomy":
        return {"state": "invalid", "profile_ref": ref, "profile_version": want_version,
                "profile_artifact_digest": artifact_digest,
                "detail": "the bound profile is template_kind %r, not a course-family page profile"
                          % _short(prof.get("template_kind"))}
    have = str(prof.get("version"))
    if want_version is not None and str(want_version) != have:
        return {"state": "stale", "profile_ref": ref, "profile_version": want_version,
                "canonical_version": have, "profile_artifact_digest": artifact_digest,
                "detail": "the binding pins version %s; the canonical record is version %s, so the "
                          "expectations it was bound to may differ" % (_short(want_version), _short(have))}
    return {"state": "resolved", "profile_ref": ref, "profile_version": have,
            "lifecycle": prof.get("lifecycle"), "profile_artifact_digest": artifact_digest,
            "detail": "the bound profile resolves at the pinned version"}


# ============================ portfolio-native findings =========================================
def _finding(kind, course_id, statement, evidence, review_question=None, severity="medium"):
    """One portfolio-native finding. Its SUBJECT is the portfolio, never the contents of a page."""
    if kind not in FINDING_KINDS:
        raise CurriculumSweepError("%r is not a governed portfolio finding kind %s" % (kind, list(FINDING_KINDS)))
    body = {
        "finding_id": None,
        "finding_kind": kind,
        "scope": "curriculum_sweep",
        "course_id": course_id,
        "statement": statement,
        "evidence": evidence,
        "severity": severity,
        # A recommendation CREATES NOTHING: no handoff, no preview, no authorization, no selection, no
        # write. The Course Review it names is a separate, separately-authorized operation.
        "recommended_deep_review": ({"course_id": course_id, "question": review_question,
                                     "creates": "nothing — a Course Review is separately authorized"}
                                    if review_question else None),
        "grants": {"write_authorization": False, "private_content": False, "release_authority": False,
                   "repair_handoff": False},
    }
    body["finding_id"] = "SWP-%s-%s" % (kind[:4].upper(),
                                        pc._digest({"k": kind, "c": course_id, "s": statement})[:12])
    return body


def evaluate_course(course, summary, resolution):
    """Turn ONE course's summary into portfolio-native findings. Absence-of-profile is NOT among them."""
    cid = course["course_id"]
    out = []
    if summary is None:
        return [_finding(SOURCE_UNAVAILABLE, cid,
                         "the course could not be read for this sweep",
                         resolution.get("reason") or "unresolved",
                         review_question=None, severity="high")]

    ev = summary["public_shell_evidence"]
    if not ev.get("landing"):
        out.append(_finding(SHELL_UNRESOLVED, cid,
                            "no landing page was found on the declared public shell scope",
                            "surfaces observed: %s" % sorted(ev.get("surfaces") or {}),
                            review_question="does this course have a landing page under a different name?",
                            severity="high"))

    # Discoverability: a promised top-level surface that is not there, and contact presentation.
    for want, label in (("syllabus", "syllabus"), ("schedule", "schedule")):
        if want not in (ev.get("surfaces") or {}):
            out.append(_finding(DISCOVERABILITY_GAP, cid,
                                "no %s surface is discoverable at the top level of the public shell" % label,
                                "top-level surfaces: %s" % sorted(ev.get("surfaces") or {}),
                                review_question="is the %s published under another name or nested?" % label))
    if not (ev.get("contact") or {}).get("found"):
        out.append(_finding(DISCOVERABILITY_GAP, cid,
                            "no instructor or contact presentation is discoverable on the public shell",
                            "no address beside an instructor/contact cue on any top-level surface",
                            review_question="where should a student find instructor contact for this course?",
                            severity="low"))

    # Top-level link failures: nav promises and in-page local links that do not resolve on disk.
    for t in (ev.get("unresolved_nav_targets") or []):
        out.append(_finding(TOP_LEVEL_LINK_FAILURE, cid,
                            "a navigation target does not resolve in the checkout",
                            "%s -> %s (declared in %s)" % (t.get("label"), t.get("href"), t.get("source"))))
    for stem, s in sorted((ev.get("surfaces") or {}).items()):
        for href in (s.get("unresolved_links") or []):
            out.append(_finding(TOP_LEVEL_LINK_FAILURE, cid,
                                "a local link on a top-level surface does not resolve in the checkout",
                                "%s -> %s" % (s.get("file"), href)))

    # Currentness: only a DISAGREEMENT is a conflict. Absence is the majority state and says nothing.
    cur = summary.get("currentness_signals") or {}
    if cur.get("conflict"):
        out.append(_finding(CURRENTNESS_CONFLICT, cid,
                            "top-level surfaces disagree about the current term",
                            "distinct signals %s at %s" % (cur.get("distinct"),
                                                           [t["where"] for t in cur.get("signals") or []]),
                            review_question="which term is current for this course?"))

    # Profile binding: only PRESENT-AND-BROKEN. Absence is aggregated as coverage elsewhere.
    ph = summary.get("profile_binding_health") or {}
    if ph.get("state") in ("invalid", "stale"):
        out.append(_finding(PROFILE_BINDING_INVALID, cid,
                            "the bound course-family profile is %s" % ph["state"],
                            ph.get("detail"),
                            review_question="should this course's profile binding be re-pinned or removed?"))
    return out


def portfolio_profile_coverage(reg, summaries):
    """Profile coverage as ONE aggregate figure, which is why absence is not ten findings."""
    act = active_courses(reg)
    states = {}
    for c in act:
        s = summaries.get(c["course_id"])
        state = ((s or {}).get("profile_binding_health") or {}).get("state") or "unknown"
        states.setdefault(state, []).append(c["course_id"])
    covered = len(states.get("resolved") or [])
    return {
        "active_courses": len(act),
        "with_resolved_profile": covered,
        "without_profile": len(states.get("absent") or []),
        "invalid_or_stale_profile": len(states.get("invalid") or []) + len(states.get("stale") or []),
        "unknown": len(states.get("unknown") or []),
        "coverage_fraction": "%d/%d" % (covered, len(act)) if act else "0/0",
        "by_state": {k: sorted(v) for k, v in sorted(states.items())},
        "note": ("Absent coverage is ONE aggregated portfolio figure, not one finding per course: profile "
                 "authoring is a deferred human decision, and ten identical urgent findings would bury the "
                 "six real finding kinds."),
    }


def family_specific_tokens(path=None):
    """Executable evidence that the sweep engine is course-agnostic."""
    return pa.family_specific_tokens(path or os.path.abspath(__file__))


# ============================ spec validation (the SINGLE source of the shape rules) ============
def validate_spec(spec, spec_path, root=ROOT):
    """Return a LIST of problems with a sweep spec; [] means it is admissible. Never raises.

    Read-only is enforced in FOUR independent layers, not one, because any single layer could be edited
    away by a spec that looked plausible: no write-shaped FIELD may exist; the authorization kind and
    ceiling are restricted; the surface must be public; and the three write verbs raise unconditionally on
    this entry type regardless of what any spec says.
    """
    errs = []
    if not isinstance(spec, dict):
        return ["operation spec is not a mapping"]
    if spec.get("schema_type") != SCHEMA_TYPE:
        errs.append("schema_type %r is not %r" % (_short(spec.get("schema_type")), SCHEMA_TYPE))
    if spec.get("entry_type") != ENTRY_TYPE:
        errs.append("entry_type must be %r (a sweep is never a proof or a repair)" % ENTRY_TYPE)
    for f in REQUIRED_SPEC_FIELDS:
        if spec.get(f) in (None, "", [], {}):
            errs.append("missing %s" % f)
    for f in FORBIDDEN_SPEC_FIELDS:
        if f in spec:
            errs.append("carries %r - a Curriculum Sweep has no write path and no portfolio of its own; "
                        "this field is REFUSED rather than ignored, because a silently-ignored write or "
                        "course-list field is a trap" % f)
    ha = spec.get("human_authorization") or {}
    if not ha.get("authorized_by") or not ha.get("date"):
        errs.append("human_authorization must name authorized_by and date")
    if str(ha.get("authorization_kind")) not in AUTH_KINDS:
        errs.append("authorization_kind %r is not one of %s" % (_short(ha.get("authorization_kind")),
                                                                list(AUTH_KINDS)))
    op = spec.get("operation") or {}
    if str(op.get("authorization_ceiling")) not in CEILINGS:
        errs.append("authorization_ceiling %r is not one of %s - a sweep is read-only"
                    % (_short(op.get("authorization_ceiling")), list(CEILINGS)))
    if str(op.get("target_surface")) != "public":
        errs.append("target_surface must be public - a sweep reads published course shells only")
    if str(op.get("purpose")) != "polish":
        errs.append("purpose must be polish")
    if str(spec.get("sweep_depth")) not in DEPTHS:
        errs.append("sweep_depth %r is not one of %s" % (_short(spec.get("sweep_depth")), list(DEPTHS)))
    reg_rel = str(spec.get("portfolio_registry") or "")
    if reg_rel and pc.path_escapes(reg_rel):
        errs.append("portfolio_registry must be a repo-relative path")
    for pat in (spec.get("readable_scope") or []):
        p = str(pat)
        if "/" in p or "\\" in p or ".." in p:
            errs.append("readable_scope pattern %r descends into the course - a sweep reads the TOP-LEVEL "
                        "shell only; walking every page is the deep all-course scan this scope forbids"
                        % _short(p))
    # behavioural, not textual: the declared exclusions must actually reject known private shapes
    try:
        verify_exclusions(spec.get("excluded_paths") or [])
    except CurriculumSweepError as e:
        errs.append(str(e))
    return errs


def load_spec(spec_path, root=ROOT):
    """The ONLY read path into a sweep spec. A spec with any problem is refused, never partly honoured."""
    if not os.path.isfile(spec_path):
        raise CurriculumSweepError("operation spec not found: %s" % _short(spec_path))
    spec = wb.load_yaml(spec_path) or {}
    errs = validate_spec(spec, spec_path, root)
    if errs:
        raise CurriculumSweepError("the Curriculum Sweep spec is not admissible: %s" % errs[:5])
    return spec


# ============================ the operation =====================================================
class CurriculumSweepOperation:
    """A read-only Curriculum Sweep. NEVER a proof (`proof_id` stays None) and never a writer."""

    proof_id = None
    entry_type = ENTRY_TYPE
    tool_family = TOOL_FAMILY

    def __init__(self, run, root, spec, spec_path, identity=None):
        self.run, self.root, self.spec, self.spec_path = run, root, spec, spec_path
        # See polish_format_consistency.FormatConsistencyOperation.__init__: a supplied identity is how a
        # REINSPECTION becomes a new internal operation rather than a second run of the same one. It is
        # persisted on the workspace so every later process reads it from disk.
        self.identity = dict(identity) if identity else None
        self.base_op_id = spec["operation_id"]
        self.generation = 1
        self.op_id = spec["operation_id"]
        if self.identity:
            self.op_id = str(self.identity["operation_id"])
            self.base_op_id = str(self.identity.get("base_operation_id") or self.base_op_id)
            self.generation = int(self.identity.get("generation") or 1)
        ha = spec.get("human_authorization") or {}
        self.date = ha.get("date") or "read-only"
        self.title = spec.get("title") or "Curriculum sweep - course shell and profile health"
        self.registry_rel = str(spec["portfolio_registry"])
        self.readable_scope = list(spec.get("readable_scope") or [])
        self.excluded_paths = list(spec.get("excluded_paths") or [])
        self.depth = spec.get("sweep_depth", "normal")
        op = spec.get("operation") or {}
        self.owner_lane, self.target_surface = op.get("owner_lane"), op.get("target_surface")
        self.ceiling, self.purpose = op.get("authorization_ceiling"), op.get("purpose")
        self.permitted_checks = list(spec.get("permitted_checks") or [])
        self.workspace_id = "%s-workspace" % self.op_id
        self.ledger_id = "%s-ledger" % self.op_id
        self.selection = os.path.relpath(
            os.path.join(os.path.dirname(spec_path), spec["resolver_selection_request"]),
            root).replace(os.sep, "/")
        self.binding_path = os.path.join(os.path.dirname(spec_path), str(spec["checkout_binding_ref"]))
        self.registry = load_portfolio_registry(root, self.registry_rel)

    # ---- lifecycle -----------------------------------------------------------------------------
    @classmethod
    def open(cls, run, root, spec_path, identity=None):
        spec = load_spec(spec_path, root)
        if identity is None and os.path.exists(wb.sp(run, wb.WORKSPACE)):
            identity = (wb.load_workspace(run) or {}).get("operation_identity")
        self = cls(run, root, spec, spec_path, identity=identity)
        if os.path.exists(wb.sp(run, wb.WORKSPACE)):
            existing = wb.load_workspace(run)
            if existing.get("entry_type") != ENTRY_TYPE:
                raise CurriculumSweepError("the workspace at %s is not a Curriculum Sweep (entry_type=%r)"
                                           % (run, existing.get("entry_type")))
            self._verify_plan()
            wb.append_session(run, "reopen", "reopened curriculum sweep %s from durable state" % self.op_id,
                              self.date)
            return self
        self._init(run)
        return self

    @classmethod
    def from_workspace(cls, run, root):
        ws = wb.load_workspace(run)
        if ws.get("entry_type") != ENTRY_TYPE:
            raise CurriculumSweepError("workspace at %s is not a Curriculum Sweep" % run)
        ref = ws.get("operation_spec_ref")
        if not ref:
            raise CurriculumSweepError("workspace at %s records no operation_spec_ref" % run)
        spec_path = ref if os.path.isabs(ref) else os.path.join(root, ref)
        return cls(run, root, load_spec(spec_path, root), spec_path,
                   identity=ws.get("operation_identity"))

    def _verify_plan(self):
        scs, plan, expectation, tp_path = wb.reresolve_and_verify(self.run, self.root, self.selection,
                                                                  template_kind="site_layout")
        self._bind(plan)
        return scs, plan, expectation, tp_path

    def _bind(self, plan):
        """Fail closed on any mismatch between the spec and the resolved plan."""
        rb = wb.load_yaml(os.path.join(self.root, plan["runbook"]["canonical_path"]))
        if rb.get("proof_pilot"):
            raise CurriculumSweepError("a Curriculum Sweep may not resolve a proof-gated pilot runbook %s "
                                       "- the proof ceiling is frozen and a sweep is never a proof"
                                       % plan["runbook"]["ref"])
        req = wb.load_yaml(os.path.join(self.root, self.selection))
        if req.get("proof_id"):
            raise CurriculumSweepError("the selection request declares proof_id %r - a sweep is never a "
                                       "proof" % req.get("proof_id"))
        ra = rb.get("run_attributes") or {}
        if str(ra.get("authorization")) != str(self.ceiling):
            raise CurriculumSweepError("the resolved runbook's authorization %r does not match the spec's "
                                       "declared ceiling %r" % (ra.get("authorization"), self.ceiling))
        if str(ra.get("target_surface")) != str(self.target_surface):
            raise CurriculumSweepError("the resolved runbook's surface %r does not match the spec's %r"
                                       % (ra.get("target_surface"), self.target_surface))

    def _init(self, run):
        os.makedirs(wb.sp(run, SUMMARY_DIR), exist_ok=True)
        wb.resolve_plan(run, self.root, self.selection, template_kind="site_layout")
        self._verify_plan()
        ha = self.spec.get("human_authorization") or {}
        spec_rel = os.path.relpath(self.spec_path, self.root).replace(os.sep, "/")
        act = active_courses(self.registry)
        targets = [{"artifact_ref": "portfolio:%s" % c["course_id"], "role": "public_course_shell",
                    "surface": "public", "owner": self.owner_lane,
                    "baseline_ref": "registry:%s" % self.registry_rel} for c in act]
        ws, ledger, baseline = wb.init_workspace(run, {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "ledger_mode": "inspection",
            # The course_ref is the REGISTRY, not a filesystem path: a sweep is bound to a portfolio
            # identity, and the machine-local checkouts are a separate, per-machine binding.
            "course_ref": {"portfolio_registry": self.registry_rel,
                           "bound_by": "stable course identity; local paths are a separate binding",
                           "active_courses": len(act)},
            "target_artifacts": targets,
            "selected_tools": [TOOL_FAMILY],
            "preferences": {"analyzer": ANALYZER_ID, "analyzer_version": ANALYZER_VERSION,
                            "sweep_depth": self.depth, "readable_scope": self.readable_scope},
            "allowed_scope": ("read-only observation of each active course's TOP-LEVEL public shell; no "
                              "course file is written and no lesson page is walked"),
            "no_change_boundaries": ("every course working tree, all private assessment material, and "
                                     "every excluded path"),
            "non_goals": ("repair, preview, apply, a course-native finding, a deep all-course scan, "
                          "render, publish, deploy, or any certification"),
            "authorization": {"value": self.ceiling, "granted_by": ha.get("authorized_by"),
                              "date": ha.get("date"), "scope": ha.get("scope_statement")},
            "private_content_grants": [],
            "current_focus": "workspace initialized; read-only portfolio sweep pending",
        }, self.date)
        ws["entry_type"] = ENTRY_TYPE
        ws["operation_spec_ref"] = spec_rel
        ws["scenario_ref"] = None
        ws["analyzer_family"] = TOOL_FAMILY
        ws["governed_by"] = GOVERNED_BY
        if self.identity:
            ws["operation_identity"] = dict(self.identity)
        wb.save_workspace(run, ws)
        wb.append_session(run, "open", "opened read-only curriculum sweep %s over %d active course(s)"
                          % (self.op_id, len(act)), self.date)
        return {"workspace": ws, "ledger": ledger, "baseline": baseline}

    # ---- the write verbs, which do not exist here ------------------------------------------------
    def _no_write(self, verb):
        raise CurriculumSweepError(
            "`%s` is not available on a Curriculum Sweep: this entry type has no lane, no writable scope, "
            "and no write-authorization path. A portfolio pass ROUTES to a Course Review; the repair of "
            "anything it finds is a separate, separately-authorized owner-scoped operation." % verb)

    def preview(self, *a, **k):
        self._no_write("preview")

    def approve(self, *a, **k):
        self._no_write("approve")

    def apply(self, *a, **k):
        self._no_write("apply")

    def create_handoff(self, *a, **k):
        self._no_write("handoff")

    # ---- the sweep ------------------------------------------------------------------------------
    def run_sweep(self, run, date=None):
        """One bounded read-only pass. Returns the durable sweep state it writes.

        Every course the registry marks active is ACCOUNTED FOR - resolved and summarized, or reported
        unavailable with the reason. A course quietly dropped from a portfolio pass is a course nobody
        looked at, reported as clean.
        """
        self._verify_plan()
        date = date or self.date
        bindings, binding_doc = load_checkout_bindings(self.binding_path)
        exclusion_results = verify_exclusions(self.excluded_paths)
        act = active_courses(self.registry)

        summaries, resolutions, findings = {}, [], []
        cache = {"reused": [], "recomputed": [], "reasons": {}}
        for course in act:
            cid = course["course_id"]
            checkout, rec = resolve_checkout(course, bindings)
            if checkout is None:
                resolutions.append(rec)
                findings += evaluate_course(course, None, rec)
                continue
            ok, found_url, why = verify_course_identity(course, checkout)
            rec["site_url_verified"] = ok
            rec["observed_site_url"] = found_url
            if not ok:
                rec["reason"] = why
                resolutions.append(rec)
                # Resolved a directory, but it is not identifiably this course. That is SHELL UNRESOLVED,
                # not source-unavailable: something was read, and it was not what the binding claimed.
                findings.append(_finding(SHELL_UNRESOLVED, cid,
                                         "the bound checkout could not be verified as this course", why,
                                         review_question="is this checkout binding pointing at the right "
                                                         "course?", severity="high"))
                continue
            resolutions.append(rec)

            ph = profile_binding_health(course, self.root)
            obs = analyze_shell(checkout, self.readable_scope, self.excluded_paths)
            # The basis is derived from THIS observation, so what is compared is what was observed.
            basis = {"public_input_digest": public_input_digest(obs),
                     "analyzer_id": ANALYZER_ID, "analyzer_version": ANALYZER_VERSION,
                     "control_ref": CONTROL_REF, "control_version": CONTROL_VERSION,
                     "profile_ref": ph.get("profile_ref"), "profile_version": ph.get("profile_version"),
                     "profile_artifact_digest": ph.get("profile_artifact_digest"),
                     "decision_refs_digest": None}
            prior = self._load_summary(run, cid)
            mismatches = cache_is_reusable(prior, basis)
            if not mismatches:
                # A legitimate cache hit: same public inputs, same analyzer, same control, same bindings.
                summary = prior
                cache["reused"].append(cid)
            else:
                # A stale summary is RECOMPUTED, never emitted as a finding and never silently used.
                summary = build_summary(course, checkout, obs, ph, exclusion_results, date=date)
                self._save_summary(run, cid, summary)
                cache["recomputed"].append(cid)
                cache["reasons"][cid] = mismatches
            summaries[cid] = summary
            findings += evaluate_course(course, summary, rec)

        coverage = portfolio_profile_coverage(self.registry, summaries)
        state = {
            "schema_type": "curriculum_sweep_state",
            "operation_id": self.op_id,
            "analyzer": {"id": ANALYZER_ID, "version": ANALYZER_VERSION},
            "control": {"ref": CONTROL_REF, "version": CONTROL_VERSION},
            "portfolio_registry": self.registry_rel,
            "registry_authority": (self.registry.get("authority") or {}),
            "active_courses": [c["course_id"] for c in act],
            "excluded_courses": [{"course_id": c["course_id"], "reason": c.get("excluded_reason")}
                                 for c in excluded_courses(self.registry)],
            "resolutions": resolutions,
            "courses_reviewed": sorted(summaries),
            "courses_unavailable": [r["course_id"] for r in resolutions
                                    if not r.get("resolved") or not r.get("site_url_verified")],
            "findings": findings,
            "profile_coverage": coverage,
            "cache": cache,
            "binding_source": {"path": os.path.basename(self.binding_path),
                               "machine_local": True,
                               "note": binding_doc.get("note")},
            "no_course_file_written": True,
            "date": date,
            "limitations": ("A read-only portfolio pass over public course shells. Evidence, not "
                            "certification."),
        }
        wb.dump_yaml(state, wb.sp(run, SWEEP_FILE))
        wb.append_session(run, "sweep", "read-only curriculum sweep over %d active course(s): %d reviewed, "
                          "%d unavailable, %d finding(s)"
                          % (len(act), len(summaries), len(state["courses_unavailable"]), len(findings)),
                          date)
        return state

    def _summary_path(self, run, course_id):
        safe = re.sub(r"[^a-z0-9_.-]", "_", str(course_id).lower())
        return wb.sp(run, SUMMARY_DIR, "%s.yml" % safe)

    def _load_summary(self, run, course_id):
        p = self._summary_path(run, course_id)
        return wb.load_yaml(p) if os.path.exists(p) else None

    def _save_summary(self, run, course_id, summary):
        os.makedirs(wb.sp(run, SUMMARY_DIR), exist_ok=True)
        wb.dump_yaml(summary, self._summary_path(run, course_id))

    # ---- reporting: three levels from ONE durable state -------------------------------------------
    def sweep_state(self, run):
        p = wb.sp(run, SWEEP_FILE)
        if not os.path.exists(p):
            raise CurriculumSweepError("no sweep has been run in %s yet" % run)
        return wb.load_yaml(p) or {}

    def reinspection_contrast(self, run):
        """ONE derivation of historical-vs-current, or None when this sweep is not a reinspection.

        Identical in role to the Course Review scope's version: every level below reads THIS object, so
        the normal and audit views can never disagree about what the earlier pass concluded.
        """
        ws = wb.load_workspace(run)
        ref = ws.get("reinspection_link_ref")
        if not ref:
            return None
        p = wb.sp(run, str(ref))
        if not os.path.exists(p):
            return {"link_verifies": False,
                    "link_problems": ["the workspace names a reinspection link that is not on disk: %s"
                                      % ref],
                    "historical_operation": {"run": ws.get("historical_run_ref")},
                    "current_operation": {"run": run}, "historical_outcome": {"kind": "none"},
                    "current_outcome": sup.outcome_snapshot(run),
                    "outcome_delta": {"still_reported": [], "no_longer_reported": [],
                                      "newly_reported": []},
                    "decision_carry": [], "decisions_reopened": [], "decisions_carried_binding": []}
        return sup.historical_contrast(wb.load_yaml(p), self.root, current_run=run)

    def decision_views(self, run):
        """Normal, detailed, and audit - all derived from ONE durable state, differing only in how much of
        it they display. A second computation of "what did the sweep find" would be the two-ledgers problem
        this family exists to end, at portfolio scale."""
        s = self.sweep_state(run)
        findings = s.get("findings") or []
        by_kind = {}
        for f in findings:
            by_kind.setdefault(f.get("finding_kind"), []).append(f)
        routed = [f for f in findings if f.get("recommended_deep_review")]

        # A finding kind that affects most of the portfolio is one SYSTEMIC fact, not N independent
        # defects, and reporting it as N invites the reader to work through a list whose every row says
        # the same thing. The findings themselves are kept per course — each course really does need its
        # own fix — but the normal view names the pattern so the shape of the portfolio is legible at a
        # glance. This is the same judgement the profile-coverage aggregate makes, applied to whatever
        # else turns out to be portfolio-wide.
        active_n = len(s.get("active_courses") or [])
        systemic = []
        for kind, rows in sorted(by_kind.items()):
            affected = sorted({f["course_id"] for f in rows})
            if active_n and len(affected) >= max(2, (active_n + 1) // 2):
                systemic.append({"finding_kind": kind, "courses_affected": len(affected),
                                 "of_active": active_n,
                                 "reading": ("%d of %d active courses share this — one portfolio-wide "
                                             "pattern to decide about, not %d unrelated problems"
                                             % (len(affected), active_n, len(rows)))})

        contrast = self.reinspection_contrast(run)
        normal = {
            "portfolio_swept": {"registry": s.get("portfolio_registry"),
                                "active_courses": len(s.get("active_courses") or []),
                                "excluded_courses": len(s.get("excluded_courses") or [])},
            "systemic_patterns": systemic,
            "courses_reviewed": len(s.get("courses_reviewed") or []),
            "courses_unavailable": len(s.get("courses_unavailable") or []),
            "unavailable_course_ids": s.get("courses_unavailable") or [],
            "findings_total": len(findings),
            "findings_by_kind": {k: len(v) for k, v in sorted(by_kind.items())},
            # The aggregate, not one finding per course. This is the whole point of the coverage figure.
            "profile_coverage": (s.get("profile_coverage") or {}).get("coverage_fraction"),
            "profile_coverage_note": (s.get("profile_coverage") or {}).get("note"),
            "recommended_deep_reviews": len(routed),
            "cache": {"reused": len(s.get("cache", {}).get("reused") or []),
                      "recomputed": len(s.get("cache", {}).get("recomputed") or [])},
            "course_files_changed": 0,
            "any_write_performed": False,
            # The historical outcome never replaces the current one: a reinspected sweep reports what the
            # earlier pass concluded AND what this pass concludes, and names the difference.
            "carries_forward_historical_operation": bool(contrast),
            "historical_summary": (None if not contrast else {
                "historical_operation_id": contrast["historical_operation"]["operation_id"],
                "historical_run": contrast["historical_operation"]["run"],
                "generation": contrast.get("generation"),
                "historical_findings_total": (contrast["historical_outcome"] or {}).get("findings_total"),
                "current_findings_total": (contrast["current_outcome"] or {}).get("findings_total"),
                "still_reported": len(contrast["outcome_delta"]["still_reported"]),
                "no_longer_reported": len(contrast["outcome_delta"]["no_longer_reported"]),
                "newly_reported": len(contrast["outcome_delta"]["newly_reported"]),
                "historical_evidence_preserved_unchanged":
                    contrast["historical_operation"].get("evidence_preserved_unchanged"),
                "linkage_verifies": contrast.get("link_verifies"),
            }),
            "next_useful_decision": _next_decision(s),
        }
        detailed = {
            "findings_by_kind": {k: [{"finding_id": f["finding_id"], "course_id": f["course_id"],
                                      "statement": f["statement"], "evidence": f["evidence"],
                                      "severity": f["severity"],
                                      "recommended_deep_review": f.get("recommended_deep_review")}
                                     for f in v]
                                 for k, v in sorted(by_kind.items())},
            "resolutions": s.get("resolutions"),
            "profile_coverage": s.get("profile_coverage"),
            "cache_decisions": s.get("cache"),
            "excluded_courses": s.get("excluded_courses"),
            "recommended_deep_reviews": [f.get("recommended_deep_review") for f in routed],
            "historical_contrast": (None if not contrast else {
                "historical_operation": contrast["historical_operation"],
                "supersession": contrast["supersession"],
                "artifact_basis": contrast["artifact_basis"],
                "historical_outcome": contrast["historical_outcome"],
                "current_outcome": contrast["current_outcome"],
                "outcome_delta": contrast["outcome_delta"],
                "decision_carry": contrast["decision_carry"],
            }),
        }
        audit = {
            "sweep_state": s,
            "registry_authority": s.get("registry_authority"),
            "analyzer": s.get("analyzer"),
            "control": s.get("control"),
            "summaries": {cid: self._load_summary(run, cid) for cid in (s.get("courses_reviewed") or [])},
            "binding_source": s.get("binding_source"),
            "governed_finding_kinds": list(FINDING_KINDS),
            "not_findings": ("ordinary profile absence is aggregated as coverage; a stale cache is "
                             "recomputed - neither is emitted as a finding"),
            "no_write_verification": {
                "course_files_written": [], "write_path_present": False,
                "note": ("this entry type has no writable scope and no write-authorization path, and "
                         "preview/approve/apply raise unconditionally"),
            },
            "authorization_record": {k: v for k, v in (self.spec.get("human_authorization") or {}).items()},
            "historical_contrast": contrast,
            "operation_identity": (wb.load_workspace(run).get("operation_identity") or
                                   {"operation_id": self.op_id, "generation": self.generation,
                                    "base_operation_id": self.base_op_id}),
        }
        return {"normal": normal, "detailed": detailed, "audit": audit}

    def report(self, run, date=None):
        v = self.decision_views(run)
        n, d = v["normal"], v["detailed"]
        s = self.sweep_state(run)
        unavailable = n["unavailable_course_ids"]
        changed = ("None. A Curriculum Sweep has no writable scope; no course file was opened for writing.")
        unresolved = []
        for kind, rows in sorted((d.get("findings_by_kind") or {}).items()):
            for r in rows:
                unresolved.append("- [%s] %s - %s (%s)" % (kind, r["course_id"], r["statement"],
                                                           r["evidence"]))
        warnings = []
        if unavailable:
            warnings.append("- %d active course(s) could not be read and are reported unavailable, not "
                            "skipped: %s" % (len(unavailable), unavailable))
        cov = s.get("profile_coverage") or {}
        warnings.append("- course-family profile coverage is %s; absence is aggregated by decision, not "
                        "raised per course" % cov.get("coverage_fraction"))
        for pat in (n.get("systemic_patterns") or []):
            warnings.append("- SYSTEMIC: %s affects %d of %d active courses — %s"
                            % (pat["finding_kind"], pat["courses_affected"], pat["of_active"],
                               "one portfolio-wide decision, not that many separate ones"))
        text = wb.assemble_run_report(self.title, {
            "Run identity": ("operation `%s` - read-only Curriculum Sweep (course shell and profile "
                             "health)\nanalyzer %s v%s under %s v%s\nportfolio registry: %s\nactive %d / "
                             "excluded %d"
                             % (self.op_id, ANALYZER_ID, ANALYZER_VERSION, CONTROL_REF, CONTROL_VERSION,
                                s.get("portfolio_registry"), len(s.get("active_courses") or []),
                                len(s.get("excluded_courses") or []))),
            "Changed files": changed,
            "Unresolved issues": ("\n".join(unresolved) if unresolved
                                  else "None. Every active course that could be read resolved cleanly."),
            "Warnings": "\n".join(warnings) if warnings else "None.",
            "Gates": ("No gate is claimed, flipped, or prepared. A sweep produces EVIDENCE and certifies "
                      "nothing: not correctness, pedagogy, accessibility conformance, source legality, or "
                      "release readiness."),
            "Human-reserved decisions": (
                "- whether to open a Course Review for any routed course (%d recommended; a "
                "recommendation creates nothing)\n"
                "- whether and when to author course-family profiles (coverage %s; deferred by decision)\n"
                "- portfolio membership itself, which is recorded in the registry and never inferred here"
                % (n["recommended_deep_reviews"], cov.get("coverage_fraction"))),
        })
        # A distinct heading, never one of the six required separated sections.
        hc = v["audit"].get("historical_contrast")
        if hc:
            text = text.rstrip("\n") + "\n\n## Historical operation carried forward\n\n" + "\n".join(
                sup.contrast_lines(hc)) + "\n"
        wb.save_run_report(run, text)
        ws = wb.load_workspace(run)
        ws.setdefault("run_report_refs", []).append(wb.RUN_REPORT)
        wb.save_workspace(run, ws)
        wb.append_session(run, "report", "assembled the curriculum sweep run report", date or self.date)
        return text


def _next_decision(state):
    unavailable = state.get("courses_unavailable") or []
    if unavailable:
        return ("bind or repair the checkout(s) for %s, then re-run the sweep - an unreadable course is "
                "reported, never assumed clean" % unavailable)
    findings = state.get("findings") or []
    if findings:
        routed = [f for f in findings if f.get("recommended_deep_review")]
        if routed:
            return ("review the %d routed question(s) and decide whether to open a Course Review for any "
                    "of them" % len(routed))
        return "review the %d portfolio finding(s)" % len(findings)
    return "nothing is outstanding at portfolio scope; profile authoring remains a deferred decision"
