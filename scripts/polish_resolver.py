#!/usr/bin/env python3
"""curriculum-agent-v3 — bounded, deterministic run resolver (Tranche 2).

Resolves ONE explicitly requested operation into a version-pinned selected control set + resolved run plan,
resolving ONLY from v3 canonical records + registry entries, failing loud (ResolverError) on anything
unsafe. Bounded and explicit: NO charter inference, course-family routing, source-registry resolution, or
universal planning framework. It DOES perform ONE bounded expansion — the requested control profile's
inheritance chain into the canonical invariant control floor (add/tighten-only, authority-safe: it can never
remove an invariant, weaken a boundary, override a control, or lower a human-reserved authority, and it
infers no authority from a profile). Read-only; introduces no new status ladder.

It is also the executable for check:run_resolution (its --self-test resolves the authorized Proof-1 request
and asserts every required negative case fails closed).
"""
import copy
import glob
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# the control MODEL (types/levels/authority ladders) AND the run-authorization ladder are owned by the SHARED
# core (single source of truth), so the static check (check:control_model) and this runtime resolver cannot
# drift. The runtime control guard DELEGATES to validate_control_record (the same function check:control_model
# runs), so the two enforce byte-identical rules.
from _control_model import (AUTH_RANK, AUTHORITY_RANK, LEVEL_RANK,  # noqa: E402
                            validate_control_record)
# the OWNER-LANE -> PERMITTED-SURFACES map is owned by the shared boundary core for the same reason: the
# resolver (resolution time) and polish_engine (write time) must read ONE map. Two copies of a 1:1 map used
# to live here and there, and that fork is exactly how the surface model drifted from its own doctrine.
from _boundary_terms import LANE_PERMITTED_SURFACES, lane_may_target  # noqa: E402

PROTECTED = {"boundary", "release", "correctness", "source", "security"}
BASE_PROFILE = "control_profile:base_invariant"
REQUEST_PATH = "examples/polish_proofs/public_course_repair/selection_request.yml"


class ResolverError(Exception):
    """Raised on any disallowed resolution case (fail closed)."""


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _proof_authorized(root, proof_id):
    """A proof-gated pilot runbook resolves ONLY under a recorded, currently-authorized operational proof. The
    authorization is read ONLY from the human-recorded migration_gates block (never from state/reports/fixtures):
    the gate is unlocked AND the proof is listed in authorized_proofs. The frozen AUTHORIZED_PROOFS ceiling
    (check_semantic_coverage.py) — which authorized_proofs may never exceed — is enforced separately by
    check:semantic_coverage; here we honor the recorded active set."""
    try:
        cov = _load(os.path.join(root, "migration", "v2-v3-semantic-coverage.yml")) or {}
    except OSError:
        return False
    g = cov.get("migration_gates") or {}
    return g.get("new_operational_proof_gate") == "unlocked" and proof_id in (g.get("authorized_proofs") or [])


def load_canonical(root=ROOT):
    """Index every canonical record by id, PLUS any identity it declares it superseded.

    SUPERSEDED ALIASES KEEP HISTORY READABLE (added 2026-07-31). A record that has been renamed may declare
    `superseded_ids`, and each retired identity is indexed here pointing at the record that replaced it,
    carrying `lifecycle: superseded` and a `superseded_by` back-pointer.

    Why this exists: retiring an id without an alias makes every durable record that pinned it unreadable.
    polish_supersession then classifies a real historical operation `unsupported` rather than `superseded`,
    because — in its own words — "a pin naming a record that no longer exists also breaks the CURRENT
    resolution ... what changed cannot be shown, so the earlier operation cannot be honestly described." The
    alias restores exactly that ability, without rewriting one byte of `_state/`.

    It does NOT create a second active identity. The alias is `lifecycle: superseded`, and `_pin` refuses it
    for new work, so a retired id can be READ but never SELECTED. A live id always wins: a real record is
    never displaced by an alias, whichever order the files are walked in.
    """
    cat, aliases = {}, {}
    for sub in ("controls", "contracts", "runbooks", "checks", "template_profiles", "control_profiles"):
        for f in glob.glob(os.path.join(root, sub, "**", "*.yml"), recursive=True):
            d = _load(f)
            if isinstance(d, dict) and d.get("id"):
                rel = os.path.relpath(f, root).replace(os.sep, "/")
                cat[d["id"]] = {"version": d.get("version"), "canonical_path": rel,
                                "lifecycle": d.get("lifecycle", "active"), "kind": d.get("kind"),
                                "record": d}
                for sup in (d.get("superseded_ids") or []):
                    if isinstance(sup, dict) and sup.get("id"):
                        aliases[str(sup["id"])] = {
                            "version": d.get("version"), "canonical_path": rel,
                            "lifecycle": "superseded", "kind": d.get("kind"), "record": d,
                            "superseded_by": d["id"],
                            "superseded_on": sup.get("superseded_on"),
                            "superseded_by_decision": sup.get("superseded_by_decision"),
                            "decision_record": sup.get("decision_record"),
                            "selectable_for_new_work": bool(sup.get("selectable_for_new_work")),
                        }
    for alias_id, entry in aliases.items():
        # A LIVE RECORD ALWAYS WINS. If some record still genuinely carries the retired id, that is a real
        # identity collision and the alias must not paper over it.
        if alias_id not in cat:
            cat[alias_id] = entry
    return cat


def load_registry(root=ROOT):
    reg = _load(os.path.join(root, "registries", "available_foundation.v3.yml")) or {}
    flat = {}
    for section in ("controls", "contracts", "runbooks", "checks", "template_profiles", "control_profiles"):
        for e in (reg.get(section) or []):
            if e.get("id"):
                flat[e["id"]] = e.get("canonical_path")
    return flat


def _split(ref):
    return ref.rsplit("@", 1) if "@" in ref else (ref, None)


def _pin(cat, reg, id_, expect_kind=None, want_version=None):
    if id_ not in cat:
        raise ResolverError("unknown id: %s" % id_)
    rec = cat[id_]
    # A SUPERSEDED IDENTITY IS READABLE BUT NOT SELECTABLE. The alias exists so historical records stay
    # legible; binding NEW work to a retired id would create a second live identity for one record, which is
    # exactly what the rename was for. The refusal names the successor and the decision that retired it, so a
    # caller is told what to select instead rather than merely that it failed.
    if rec.get("lifecycle") == "superseded" and not rec.get("selectable_for_new_work"):
        raise ResolverError(
            "superseded id: %s was retired on %s by decision %r (%s) and replaced by %s. It resolves so that "
            "historical records stay readable; it may not be selected for new work. Select %s instead."
            % (id_, rec.get("superseded_on") or "an earlier date",
               rec.get("superseded_by_decision") or "a recorded decision",
               rec.get("decision_record") or "decisions/", rec.get("superseded_by"),
               rec.get("superseded_by")))
    if not rec.get("version"):
        raise ResolverError("unversioned id: %s" % id_)
    if want_version and want_version != rec["version"]:
        raise ResolverError("version mismatch for %s: requested %s != canonical %s" % (id_, want_version, rec["version"]))
    if expect_kind and rec.get("kind") != expect_kind:
        raise ResolverError("kind mismatch for %s: expected %s got %s" % (id_, expect_kind, rec.get("kind")))
    if rec.get("lifecycle") in ("retired", "deprecated"):
        raise ResolverError("deprecated/retired lifecycle misuse: %s is %s" % (id_, rec["lifecycle"]))
    if id_ not in reg:
        raise ResolverError("registry/canonical disagreement: %s not in registry" % id_)
    if reg[id_] != rec["canonical_path"]:
        raise ResolverError("registry/canonical disagreement for %s: registry %s != record %s"
                            % (id_, reg[id_], rec["canonical_path"]))
    return {"ref": id_, "resolved_version": rec["version"], "canonical_path": rec["canonical_path"]}


def _validate_control_model(rec):
    """Runtime fail-closed: a control that BINDS a run must fully conform to the shared control model. It
    DELEGATES to validate_control_record — the SAME function check:control_model runs — so the static and
    runtime models cannot drift. This catches an unknown control type, an invalid level/authority, a missing
    version/provenance, an automated finalization/certify claim, AND a human-reserved-by-nature control
    (release/accessibility) declaring decision_authority: automated."""
    problems = validate_control_record(rec)
    if problems:
        raise ResolverError("non-conformant control binds a run: %s" % "; ".join(problems))


def invariant_controls(cat):
    # The floor is defined by the canonical control records (invariant: true), NOT hard-coded in the resolver.
    return {i for i, m in cat.items()
            if isinstance(m.get("record"), dict) and m["record"].get("invariant") is True}


def _profile_chain(cat, profile_id, _seen=None):
    _seen = _seen or []
    if profile_id in _seen:
        raise ResolverError("control-profile inheritance cycle at %s" % profile_id)
    if profile_id not in cat or cat[profile_id]["record"].get("kind") != "control_profile":
        raise ResolverError("unknown control profile: %s" % profile_id)
    chain = [profile_id]
    for parent in (cat[profile_id]["record"].get("inherits") or []):
        pbase, pver = _split(parent)
        prec = cat.get(pbase)
        if prec and pver and prec.get("version") != pver:
            raise ResolverError("inherited profile version mismatch: %s wants %s != canonical %s"
                                % (pbase, pver, prec.get("version")))
        chain += _profile_chain(cat, pbase, _seen + [profile_id])
    # de-duplicate while preserving order (diamond inheritance is legal)
    out = []
    for p in chain:
        if p not in out:
            out.append(p)
    return out


def _profile_lineage(cat, profile_id, _seen=None):
    """Return a control-profile inheritance lineage from ancestors to the requested profile.

    `_profile_chain()` deliberately preserves the historical requested-profile-first order used in the
    resolver receipt.  Effective selections need the opposite semantic ordering: inherited selections bind
    first and a child can only add to or tighten that effective set.  Keep the two concerns separate so the
    existing receipt remains stable while merge order is explicit and deterministic (including diamonds).
    """
    _seen = _seen or []
    if profile_id in _seen:
        raise ResolverError("control-profile inheritance cycle at %s" % profile_id)
    if profile_id not in cat or cat[profile_id]["record"].get("kind") != "control_profile":
        raise ResolverError("unknown control profile: %s" % profile_id)
    out = []
    for parent in (cat[profile_id]["record"].get("inherits") or []):
        pbase, pver = _split(parent)
        prec = cat.get(pbase)
        if prec and pver and prec.get("version") != pver:
            raise ResolverError("inherited profile version mismatch: %s wants %s != canonical %s"
                                % (pbase, pver, prec.get("version")))
        for ancestor in _profile_lineage(cat, pbase, _seen + [profile_id]):
            if ancestor not in out:
                out.append(ancestor)
    if profile_id not in out:
        out.append(profile_id)
    return out


def expand_profile(request, cat, reg):
    """Expand the requested profile into the effective profile-selected control set.

    The return value is ``(profile_pin, receipt_chain, selections)``.  ``receipt_chain`` retains the
    requested-profile-first order historically persisted in ``expanded_from``.  ``selections`` is keyed by
    canonical control id and carries a canonical pin, effective (never weakened) control level/authority, and
    source-profile attribution.  It includes both the invariant floor and child/ancestor additions so a
    control profile is an actual reusable selection input rather than documentation around the floor.
    """
    prof_ref = request.get("control_profile")
    if not prof_ref:
        raise ResolverError("operation bypasses the base invariant profile (no control_profile in request)")
    p_base, p_ver = _split(prof_ref)
    prof_pin = _pin(cat, reg, p_base, expect_kind="control_profile", want_version=p_ver)
    chain = _profile_chain(cat, p_base)
    if BASE_PROFILE not in chain:
        raise ResolverError("operation bypasses the base invariant profile (chain does not reach %s)" % BASE_PROFILE)
    # every profile in the chain (not only the requested one) is lifecycle/registry/version pinned, so a
    # retired, de-registered, or mis-versioned ANCESTOR floor definition cannot silently govern a run.
    for pid in chain:
        _pin(cat, reg, pid, expect_kind="control_profile")
    required = invariant_controls(cat)
    # Merge in ancestor-to-child order.  A direct child declaration is retained as the most-specific source,
    # while source_profiles preserves every profile that selected the same control.
    lineage = _profile_lineage(cat, p_base)
    expanded = {}
    for pid in lineage:
        prec = cat[pid]["record"]
        for ex in (prec.get("excludes") or []):
            # Profiles are add/tighten-only.  There is no separate removal/precedence mechanism for a child,
            # so accepting a non-invariant exclusion and then leaving that control effective would be misleading.
            # Refuse every exclusion (including unknown ids) rather than silently giving it partial semantics.
            raise ResolverError("control profile %s attempts unsupported control removal through inheritance: %s"
                                % (pid, ex))
        st = prec.get("settings") or {}
        if isinstance(st, dict):
            for k in st:
                if _split(str(k))[0] in cat or str(k) in ("control_overrides", "overrides", "override_controls"):
                    raise ResolverError("control profile %s settings override a control: %s" % (pid, k))
        selected_here = set()
        for sc in (prec.get("selected_controls") or []):
            if not isinstance(sc, dict):
                raise ResolverError("control profile %s has a non-mapping selected_control" % pid)
            ref = sc.get("ref")
            if not isinstance(ref, str) or not ref:
                raise ResolverError("control profile %s has a selected_control with no ref" % pid)
            base, ver = _split(ref)
            if not ver:
                raise ResolverError("control profile %s selected_control is not version-pinned: %s" % (pid, ref))
            if base in selected_here:
                raise ResolverError("control profile %s selects %s more than once" % (pid, base))
            selected_here.add(base)
            pin = _pin(cat, reg, base, want_version=ver)
            crec = cat[base]["record"]
            _validate_control_model(crec)
            dao = sc.get("decision_authority_override")
            if dao is not None:
                if dao not in AUTHORITY_RANK:
                    raise ResolverError("control profile %s has an unknown decision_authority_override for %s: %s"
                                        % (pid, base, dao))
                if AUTHORITY_RANK[dao] < AUTHORITY_RANK[crec.get("decision_authority")]:
                    raise ResolverError("control profile %s lowers decision_authority for %s below canonical %s"
                                        % (pid, base, crec.get("decision_authority")))
            clo = sc.get("control_level_override")
            if clo is not None:
                if clo not in LEVEL_RANK:
                    raise ResolverError("control profile %s has an unknown control_level_override for %s: %s"
                                        % (pid, base, clo))
                if LEVEL_RANK[clo] < LEVEL_RANK[crec.get("default_control_level")]:
                    raise ResolverError("control profile %s weakens control level for %s below canonical %s"
                                        % (pid, base, crec.get("default_control_level")))

            entry = expanded.get(base)
            if entry is None:
                entry = {"resolved_version": pin["resolved_version"],
                         "source_profile": pid, "source_profiles": [pid],
                         "decision_authority": crec.get("decision_authority"),
                         "control_level": crec.get("default_control_level")}
                expanded[base] = entry
            else:
                # Every declaration pins the one canonical record, so a version disagreement is never silently
                # resolved by inheritance.  The check is defensive even though _pin() normally catches it first.
                if entry["resolved_version"] != pin["resolved_version"]:
                    raise ResolverError("control profile selections disagree on version for %s" % base)
                entry["source_profile"] = pid
                if pid not in entry["source_profiles"]:
                    entry["source_profiles"].append(pid)

            # Effective values are monotone maxima over the canonical record and every inherited selection.
            # Thus a child cannot weaken an ancestor's tighter setting even when it repeats the control.
            if dao is not None and AUTHORITY_RANK[dao] > AUTHORITY_RANK[entry["decision_authority"]]:
                entry["decision_authority"] = dao
            if clo is not None and LEVEL_RANK[clo] > LEVEL_RANK[entry["control_level"]]:
                entry["control_level"] = clo
    missing = required - set(expanded)
    if missing:
        raise ResolverError("selected control set is missing invariant floor controls: %s" % sorted(missing))
    return prof_pin, chain, expanded


def resolve_template_selection(selections, cat, reg, op_target_surface, lane_less=False):
    """Resolve template-profile selections through the ONE selection chain resolve() uses: pin each profile;
    require its template_kind + surface match the selection; require authority-safety (overrides no
    control/boundary/release/correctness/source/security); forbid duplicate/conflicting kinds. Returns the
    pinned template descriptors; fails closed (ResolverError). Shared so a private assessment_pdf_style
    selection resolves through the SAME chain as a public page/site/layout selection.

    The profile's surface is its INSPECTED (read) surface. For a LANE-BOUND run it must also equal the
    operation's `target_surface` (an owner writes its output to the surface it is scoped to). For a LANE-LESS
    read-only run the output surface is `private` (findings/state) and is DECOUPLED from the inspected surface
    — the profile surface is validated against the selection's `expected_surface` only. This preserves every
    lane-bound compatibility rule unchanged (lane_less defaults False)."""
    if selections is not None and not isinstance(selections, list):
        raise ResolverError("template_profile_selection must be a list")
    tps = []
    for s in (selections or []):
        if not isinstance(s, dict):
            raise ResolverError("template_profile_selection has a non-mapping entry")
        ref = s.get("template_profile")
        if not isinstance(ref, str) or not ref:
            raise ResolverError("template_profile_selection entry has no template_profile")
        base, ver = _split(ref)
        pin = _pin(cat, reg, base, expect_kind="template_profile", want_version=ver)
        rec = cat[base]["record"]
        if rec.get("template_kind") != s.get("expected_kind"):
            raise ResolverError("template kind mismatch: %s is %s expected %s" % (base, rec.get("template_kind"), s.get("expected_kind")))
        if rec.get("surface") != s.get("expected_surface"):
            raise ResolverError("template surface mismatch: %s is %s expected %s" % (base, rec.get("surface"), s.get("expected_surface")))
        if not lane_less and rec.get("surface") != op_target_surface:
            raise ResolverError("template surface != operation target_surface: %s" % base)
        if rec.get("overrides_controls") is not False or not PROTECTED.issubset(set(rec.get("does_not_override") or [])):
            raise ResolverError("authority-unsafe template: %s" % base)
        tps.append({**pin, "template_kind": rec.get("template_kind"), "surface": rec.get("surface")})
    kinds = [t["template_kind"] for t in tps]
    dup = {k for k in kinds if kinds.count(k) > 1}
    if dup:
        raise ResolverError("duplicate/conflicting template kinds: %s" % sorted(dup))
    return tps


def validate_required_template_profiles(runbook, tps):
    """Require a runbook-declared template kind/surface set without pinning a particular profile id.

    The runbook constrains the artifact shape it needs; the request chooses one active canonical profile of
    that kind/surface and the ordinary selection resolver pins its exact version.  This is intentionally
    conditional for backward compatibility: older runbooks with no ``required_template_profiles`` field keep
    their existing selection behavior.
    """
    requirements = runbook.get("required_template_profiles")
    if requirements is None:
        return True
    if not isinstance(requirements, list):
        raise ResolverError("runbook required_template_profiles must be a list")
    required = []
    seen_kinds = set()
    for item in requirements:
        if not isinstance(item, dict):
            raise ResolverError("runbook required_template_profiles has a non-mapping entry")
        kind, surface = item.get("template_kind"), item.get("surface")
        if not isinstance(kind, str) or not kind or not isinstance(surface, str) or not surface:
            raise ResolverError("runbook required_template_profiles entries need template_kind and surface")
        if kind in seen_kinds:
            raise ResolverError("runbook required_template_profiles repeats template_kind: %s" % kind)
        seen_kinds.add(kind)
        required.append((kind, surface))
    actual = [(t.get("template_kind"), t.get("surface")) for t in tps]
    missing = sorted(set(required) - set(actual))
    unexpected = sorted(set(actual) - set(required))
    if missing:
        raise ResolverError("runbook-required template profile kind/surface not selected: %s" % missing)
    if unexpected:
        raise ResolverError("request selected template profile kind/surface not declared by runbook: %s" % unexpected)
    return True


def resolve(request, cat=None, reg=None, root=ROOT):
    cat = cat if cat is not None else load_canonical(root)
    reg = reg if reg is not None else load_registry(root)
    op = request.get("operation") or {}

    # --- runbook ---
    rb_base, rb_ver = _split(request["requested_runbook"])
    rb = _pin(cat, reg, rb_base, expect_kind="runbook", want_version=rb_ver)
    rbrec = cat[rb_base]["record"]
    if rbrec.get("runnable") is False:
        raise ResolverError("selection of a deferred/non-runnable runbook: %s" % rb_base)
    # proof-gated PILOT: a runbook carrying proof_pilot is resolvable ONLY when the request declares the matching
    # proof_id AND that proof is a recorded, authorized operational proof (fail closed on either).
    pilot = rbrec.get("proof_pilot")
    if pilot:
        proof_id = request.get("proof_id")
        if proof_id != pilot:
            raise ResolverError("proof-gated pilot runbook %s requires proof_id %r (got %r)" % (rb_base, pilot, proof_id))
        if not _proof_authorized(root, proof_id):
            raise ResolverError("proof %r is not a recorded/authorized operational proof — refusing the pilot runbook" % proof_id)
    # LEGACY scope gate: a runbook whose record declares selection_scope: synthetic_fixture_only has been
    # succeeded on the normal path (see its succeeded_on_the_normal_path_by block). It stays active and
    # runnable for its synthetic regression fixtures and its historical records, but ORDINARY selection
    # refuses and names the successor; a request may exercise it only by explicitly declaring the
    # retained scope. Fail closed: any other selection_scope value refuses outright.
    scope = rbrec.get("selection_scope")
    if scope is not None:
        if scope != "synthetic_fixture_only":
            raise ResolverError("runbook %s declares unrecognized selection_scope %r — refusing rather than guessing"
                                % (rb_base, scope))
        successor = (rbrec.get("succeeded_on_the_normal_path_by") or {}).get("runbook")
        if request.get("legacy_runbook_use") != "synthetic_fixture_or_history":
            raise ResolverError("runbook %s is retained for synthetic regression fixtures and its historical "
                                "records only; the normal path selects %s. A synthetic-fixture run declares "
                                "legacy_runbook_use: synthetic_fixture_or_history explicitly."
                                % (rb_base, successor or "its recorded successor"))
    ra = rbrec.get("run_attributes") or {}

    # --- operation compatibility ---
    if op.get("lane") != ra.get("lane"):
        raise ResolverError("lane incompatibility: op %s != runbook %s" % (op.get("lane"), ra.get("lane")))
    if op.get("target_surface") != ra.get("target_surface"):
        raise ResolverError("target_surface incompatibility: op %s != runbook %s" % (op.get("target_surface"), ra.get("target_surface")))
    if op.get("owner") != op.get("lane"):
        raise ResolverError("owner/lane incompatibility: %s != %s" % (op.get("owner"), op.get("lane")))
    # A LANE-LESS run (a read-only Polish inspection: docs/run-model.md §§2,5) has NO owner and performs no
    # owner-scoped write, so there is no owner->surface binding to enforce — it only declares a legal
    # target_surface for the surface it reads/records. This branch is ADDITIVE: a lane-bound run (authoring |
    # assessment_production) still takes the permitted-surface check below. The write path stays closed for a
    # lane-less run regardless, because polish_engine.enforce_owner_scope rejects any owner_lane that is not
    # one of the two owner lanes, so no change batch can form.
    _lane_less = op.get("lane") in (None, "none")
    if _lane_less:
        # A lane-less run (a read-only Polish inspection: docs/run-model.md §§2,5) writes ONLY findings/state
        # under _state/ — its OUTPUT target_surface is PRIVATE. It has no owner and no owner-scoped write
        # authority, so it may NOT declare a public or LMS output surface (that would imply a write path it does
        # not have). The surface it READS is the inspected surface carried by its selected profile
        # (`expected_surface` in the template selection), which is DECOUPLED from this output surface below.
        if op.get("target_surface") != "private":
            raise ResolverError("a lane-less run's output target_surface must be private (findings/state under "
                                "_state/); a lane-less run has no owner-scoped write authority to a public or "
                                "LMS surface (got %r)" % op.get("target_surface"))
    elif not lane_may_target(op.get("lane"), op.get("target_surface")):
        # OWNER and SURFACE are orthogonal (docs/run-model.md §3a): a lane declares a SET of permitted
        # surfaces, and an artifact's surface is a property of the ARTIFACT. Default-deny — an unknown lane
        # or an unpermitted surface fails closed. `lms` is permitted to no lane: release and LMS publication
        # are human-reserved.
        raise ResolverError("lane/target_surface incompatibility: lane %r may target %s (got %r)"
                            % (op.get("lane"),
                               list(LANE_PERMITTED_SURFACES.get(op.get("lane"), ())) or "nothing",
                               op.get("target_surface")))
    op_auth = op.get("authorization")
    if op_auth not in AUTH_RANK:
        raise ResolverError("unknown authorization: %s" % op_auth)
    if op_auth == "release":
        raise ResolverError("human-reserved authorization (release) may not drive a resolved run")
    if AUTH_RANK[op_auth] > AUTH_RANK.get(ra.get("authorization"), 99):
        raise ResolverError("authorization raised above the runbook grant: op %s > runbook %s" % (op_auth, ra.get("authorization")))

    # --- state may not raise authorization ---
    st = request.get("state_claim") or {}
    if st.get("authorization") and AUTH_RANK.get(st["authorization"], 99) > AUTH_RANK.get(op_auth, 0):
        raise ResolverError("state attempting to raise authorization to %s" % st["authorization"])

    # --- expand the reusable control profile before checking runbook requirements ---
    # A profile selection is an actual bound selection, so it can satisfy a runbook's governed_by control
    # without forcing the same control to be repeated in every request.  Request-selected controls remain an
    # additive operation-specific layer.
    prof_pin, chain, expanded = expand_profile(request, cat, reg)
    selected_ids = {_split(c)[0] for c in request.get("selected_controls", [])} | set(expanded)
    for rc in (rbrec.get("governed_by") or []):
        if isinstance(rc, str) and rc.split(":", 1)[0] in ("policy", "control"):
            if _split(rc)[0] not in selected_ids:
                raise ResolverError("runbook-required control not selected: %s" % rc)

    # --- operation-specific selected controls (+ human-reserved-override guard) ---
    op_scs, seen = [], []
    for cref in request.get("selected_controls", []):
        base, ver = _split(cref)
        pin = _pin(cat, reg, base, want_version=ver)
        _validate_control_model(cat[base]["record"])   # fail closed: full model conformance (delegates to the shared validator)
        op_scs.append({**pin, "role": "operation", "applicability": "exercised"})
        seen.append((base, cat[base]["record"]))
    for ov in (request.get("control_overrides") or []):
        tgt = ov.get("ref")
        if tgt in cat:
            canon = cat[tgt]["record"].get("decision_authority")
            if AUTHORITY_RANK.get(ov.get("decision_authority"), 99) < AUTHORITY_RANK.get(canon, 0):
                raise ResolverError("control override lowers decision_authority for %s below canonical %s" % (tgt, canon))

    # --- required contracts + checks (from the runbook) ---
    contracts, checks = [], []
    for cref in (rbrec.get("produces") or []):
        if isinstance(cref, str) and cref.startswith("contract:"):
            base, ver = _split(cref)
            contracts.append(_pin(cat, reg, base, want_version=ver))
    for chk in (rbrec.get("checks") or []):
        if isinstance(chk, str) and chk.startswith("check:"):
            base, ver = _split(chk)
            checks.append(_pin(cat, reg, base, want_version=ver))

    # --- template profiles (kind/surface/authority-safety/no-duplicate-kind) ---
    tps = resolve_template_selection(request.get("template_profile_selection"), cat, reg,
                                     op.get("target_surface"), lane_less=_lane_less)
    validate_required_template_profiles(rbrec, tps)

    # --- effective control-profile selections: invariant floor plus inherited/profile additions ---
    required = invariant_controls(cat)
    exercised = set(request.get("exercised_invariants") or [])
    notes = request.get("invariant_notes") or {}
    floor_scs = []
    for cid in sorted(required):
        _validate_control_model(cat[cid]["record"])   # every floor control is model-conformant or fail closed
        profile_selection = expanded[cid]
        entry = {**_pin(cat, reg, cid, want_version=profile_selection["resolved_version"]),
                 "role": "invariant_floor", "invariant": True,
                 "source_profile": profile_selection["source_profile"],
                 "decision_authority": profile_selection["decision_authority"],
                 "control_level": profile_selection["control_level"],
                 "applicability": "exercised" if cid in exercised else "not_applicable"}
        if len(profile_selection["source_profiles"]) > 1:
            entry["source_profiles"] = profile_selection["source_profiles"]
        if entry["applicability"] == "not_applicable":
            entry["not_applicable_reason"] = notes.get(cid) or "no exercised evidence in this operation"
        floor_scs.append(entry)
    profile_scs, profile_seen = [], []
    for cid in sorted(set(expanded) - required):
        crec = cat[cid]["record"]
        _validate_control_model(crec)
        profile_selection = expanded[cid]
        entry = {**_pin(cat, reg, cid, want_version=profile_selection["resolved_version"]),
                 "role": "control_profile", "source_profile": profile_selection["source_profile"],
                 "decision_authority": profile_selection["decision_authority"],
                 "control_level": profile_selection["control_level"]}
        if len(profile_selection["source_profiles"]) > 1:
            entry["source_profiles"] = profile_selection["source_profiles"]
        profile_scs.append(entry)
        profile_seen.append((cid, crec))
    scs = floor_scs + profile_scs + op_scs

    # --- control conflicts across the FULL bound set (floor + operation) — a conflict involving a floor
    # control fails closed too (no silent precedence), not only op<->op conflicts ---
    bound = [(cid, cat[cid]["record"]) for cid in sorted(required)] + profile_seen + seen
    bound_ids = {b for b, _ in bound}
    for base, rec in bound:
        for cflict in (rec.get("conflicts_with") or []):
            if _split(str(cflict))[0] in bound_ids:
                raise ResolverError("unresolved control conflict: %s conflicts_with %s" % (base, cflict))

    # --- build outputs ---
    selected_control_set = {"for_operation": request.get("id"), "resolved_by": "check:run_resolution",
                            "control_profile": prof_pin, "expanded_from": chain,
                            "invariant_floor": sorted(required), "selected_controls": scs}
    trace_obligations = sorted({c["ref"] for c in scs} | {t["ref"] for t in tps} | {c["ref"] for c in checks})
    plan = {"runbook": rb, "selected_control_set_ref": request.get("id"), "control_profile": prof_pin["ref"],
            "contracts": contracts, "checks": checks, "template_profiles": tps, "lane": op.get("lane"),
            "authorization": op_auth, "target_surface": op.get("target_surface"), "owner": op.get("owner"),
            "trace_obligations": trace_obligations}
    verify_trace_obligations(plan, scs, tps)
    return {"selected_control_set": selected_control_set, "resolved_run_plan": plan}


def verify_trace_obligations(plan, scs, tps):
    to = set(plan.get("trace_obligations") or [])
    for c in scs:
        if c["ref"] not in to:
            raise ResolverError("selected control omitted from trace evidence: %s" % c["ref"])
    for t in tps:
        if t["ref"] not in to:
            raise ResolverError("selected template omitted from trace evidence: %s" % t["ref"])
    return True


def self_test(root=ROOT):
    errs = []
    cat = load_canonical(root)
    reg = load_registry(root)
    request = _load(os.path.join(root, REQUEST_PATH))

    # positive (deterministic) + every resolved object pinned to a real record@version
    try:
        r1 = resolve(copy.deepcopy(request), copy.deepcopy(cat), copy.deepcopy(reg), root)
        r2 = resolve(copy.deepcopy(request), copy.deepcopy(cat), copy.deepcopy(reg), root)
        if yaml.safe_dump(r1, sort_keys=True) != yaml.safe_dump(r2, sort_keys=True):
            errs.append("positive resolution is not deterministic")
        objs = (r1["resolved_run_plan"]["contracts"] + r1["resolved_run_plan"]["checks"]
                + r1["resolved_run_plan"]["template_profiles"] + r1["selected_control_set"]["selected_controls"])
        for o in objs:
            if o["ref"] not in cat or o["resolved_version"] != cat[o["ref"]]["version"]:
                errs.append("resolved object not pinned to a real record: %s" % o)
    except ResolverError as e:
        errs.append("positive resolution failed: %s" % e)

    def expect_fail(name, fn):
        try:
            fn()
        except ResolverError:
            return
        errs.append("negative did not fail closed: %s" % name)

    def expect_ok(name, fn):
        try:
            fn()
        except ResolverError as e:
            errs.append("active runbook did not resolve: %s — %s" % (name, e))

    def r(**over):
        x = copy.deepcopy(request)
        x.update(over)
        return x

    def op(**over):
        x = copy.deepcopy(request)
        x["operation"] = {**request["operation"], **over}
        return x

    c = lambda: copy.deepcopy(cat)  # noqa: E731
    g = lambda: copy.deepcopy(reg)  # noqa: E731

    expect_fail("unknown id", lambda: resolve(r(selected_controls=["policy:does_not_exist"]), c(), g(), root))
    expect_fail("version mismatch", lambda: resolve(r(selected_controls=["policy:polish_change_envelope@9.9.9",
                                                                          "policy:polish_route_and_disposition"]), c(), g(), root))

    def reg_disagree():
        gg = g()
        gg.pop("policy:polish_change_envelope", None)
        return resolve(copy.deepcopy(request), c(), gg, root)
    expect_fail("registry/canonical disagreement", reg_disagree)

    def missing_dep():
        cc = c()
        cc.pop("contract:run_report", None)
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("missing dependency", missing_dep)

    dupsel = copy.deepcopy(request)
    dupsel["template_profile_selection"] = dupsel["template_profile_selection"] * 2
    expect_fail("duplicate template kind", lambda: resolve(dupsel, c(), g(), root))

    surfsel = copy.deepcopy(request)
    surfsel["template_profile_selection"][0]["expected_surface"] = "private"
    expect_fail("template surface mismatch", lambda: resolve(surfsel, c(), g(), root))

    kindsel = copy.deepcopy(request)
    kindsel["template_profile_selection"][0]["expected_kind"] = "assessment_layout"
    expect_fail("template kind mismatch", lambda: resolve(kindsel, c(), g(), root))

    def unsafe_tpl():
        cc = c()
        cc["template_profile:page_anatomy_public_course_page"]["record"]["overrides_controls"] = True
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("authority-unsafe template", unsafe_tpl)

    def retired():
        cc = c()
        cc["policy:polish_change_envelope"]["lifecycle"] = "retired"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("deprecated/retired misuse", retired)

    def conflict():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["conflicts_with"] = ["policy:polish_route_and_disposition"]
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("unresolved control conflict", conflict)

    # --- control-model runtime fail-closed (Tranche 5A; shared _control_model.py) ---
    def bad_control_type():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["kind"] = "bogus_control"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("unknown control type", bad_control_type)

    def bad_control_level():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["default_control_level"] = "super_gate"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("invalid control level", bad_control_level)

    def bad_control_authority():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["decision_authority"] = "robot"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("invalid decision authority", bad_control_authority)

    def bad_floor_control_type():
        cc = c()
        cc["control:boundary_public_private_lms"]["record"]["kind"] = "bogus_control"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("invalid invariant floor control type", bad_floor_control_type)

    def automated_release_floor():
        # a human-reserved-by-nature canonical floor control corrupted to automated must fail closed AT
        # RESOLUTION (not only in the static check) — the runtime guard delegates to validate_control_record.
        cc = c()
        cc["control:release_human_authority"]["record"]["decision_authority"] = "automated"
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("human-reserved-by-nature floor control set to automated", automated_release_floor)

    def certifies_bound_control():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["certifies"] = True
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("bound control asserting automated finalization (certifies)", certifies_bound_control)

    def floor_conflict():
        cc = c()
        cc["control:boundary_public_private_lms"]["record"]["conflicts_with"] = ["control:release_human_authority"]
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("conflict involving an invariant floor control", floor_conflict)

    def hr_lowered():
        cc = c()
        cc["policy:polish_change_envelope"]["record"]["decision_authority"] = "human_reserved"
        rr = copy.deepcopy(request)
        rr["control_overrides"] = [{"ref": "policy:polish_change_envelope", "decision_authority": "automated"}]
        return resolve(rr, cc, g(), root)
    expect_fail("human-reserved lowered to automated", hr_lowered)

    expect_fail("state raises authorization", lambda: resolve(r(state_claim={"authorization": "release"}), c(), g(), root))
    expect_fail("authorization raised above grant", lambda: resolve(op(authorization="promote_public"), c(), g(), root))
    expect_fail("release authorization", lambda: resolve(op(authorization="release"), c(), g(), root))
    expect_fail("lane incompatibility", lambda: resolve(op(lane="assessment_production", owner="assessment_production"), c(), g(), root))
    # The generic non-runnable guard still fails closed. Use produce_private_package with an operation OTHERWISE
    # fully compatible with its run_attributes, then disable only its catalog record in memory so the guard is
    # the isolated reason it fails.
    def pp_request():
        req = copy.deepcopy(request)
        req["requested_runbook"] = "runbook:assessment_production:produce_private_package"
        req["operation"] = {"lane": "assessment_production", "owner": "assessment_production",
                            "target_surface": "private", "authorization": "produce_private"}
        return req
    def disabled_pp_request():
        cc = c()
        cc["runbook:assessment_production:produce_private_package"]["record"]["runnable"] = False
        return resolve(pp_request(), cc, g(), root)
    expect_fail("disabled runbook (isolated: only the runnable-false guard blocks it)", disabled_pp_request)

    # --- proof-gated PILOT runbook (polish_repair_assessment / ap_polish_proof_2) ---
    def ap_pilot(**over):
        req = copy.deepcopy(request)
        req["requested_runbook"] = "runbook:polish:polish_repair_assessment"
        req["operation"] = {"lane": "assessment_production", "owner": "assessment_production",
                            "target_surface": "private", "authorization": "produce_private"}
        req.update(over)
        return req
    # (a) the pilot runbook without a proof_id fails closed on the pilot gate
    expect_fail("proof-gated pilot without proof_id", lambda: resolve(ap_pilot(), c(), g(), root))
    # (b) the pilot runbook with an UNauthorized proof_id fails closed on the authorization gate
    expect_fail("proof-gated pilot with an unauthorized proof_id",
                lambda: resolve(ap_pilot(proof_id="some_unauthorized_proof"), c(), g(), root))
    # (c) positive-control: with the AUTHORIZED proof_id the resolver gets PAST the pilot gate (it then fails on
    # the base request's PUBLIC template vs the PRIVATE op — proving the pilot gate isolated the negative, not
    # the pilot error). This reads the recorded migration_gates (ap_polish_proof_2 authorized 2026-07-16).
    try:
        resolve(ap_pilot(proof_id="ap_polish_proof_2"), c(), g(), root)
    except ResolverError as e:
        if "proof-gated pilot" in str(e) or "not a recorded/authorized" in str(e):
            errs.append("pilot gate still fired with the authorized proof_id — the negative is masked")
    def required_template_selections(runbook):
        """Build a valid request selection from declarative runbook slots for active-runbook smoke tests.

        This deliberately chooses a canonical profile by kind/surface instead of copying an id from the
        runbook: the test fails if a runbook requirement grows into an exact-id lock.
        """
        requirements = cat[runbook]["record"].get("required_template_profiles")
        if requirements is None:
            return []
        selections = []
        for slot in requirements:
            matches = sorted((tid, meta) for tid, meta in cat.items()
                             if meta.get("kind") == "template_profile"
                             and meta.get("lifecycle") not in ("retired", "deprecated")
                             and meta["record"].get("template_kind") == slot.get("template_kind")
                             and meta["record"].get("surface") == slot.get("surface"))
            if not matches:
                raise ResolverError("no canonical template profile fills runbook slot %s" % slot)
            tid, _meta = matches[0]
            selections.append({"template_profile": tid, "expected_kind": slot["template_kind"],
                               "expected_surface": slot["surface"]})
        return selections

    def active_request(runbook, controls, lane, authorization, target_surface, owner):
        req = r(requested_runbook=runbook, selected_controls=controls,
                template_profile_selection=required_template_selections(runbook))
        req["operation"] = {"lane": lane, "authorization": authorization,
                            "target_surface": target_surface, "owner": owner}
        return req

    expect_ok("active intake_diagnose", lambda: resolve(
        active_request("runbook:intake:intake_diagnose",
                       ["policy:narrative_charter_wins", "control:source_authority_classification",
                        "control:boundary_public_private_lms"],
                       "authoring", "diagnose", "private", "authoring"), c(), g(), root))
    expect_ok("active author_course_shell", lambda: resolve(
        active_request("runbook:authoring:author_course_shell",
                       ["control:course_site_family_profile", "control:boundary_public_private_lms",
                        "control:source_authority_classification", "policy:narrative_charter_wins"],
                       "authoring", "draft", "public", "authoring"), c(), g(), root))
    shell_controls = ["control:course_site_family_profile", "control:boundary_public_private_lms",
                      "control:source_authority_classification", "policy:narrative_charter_wins"]
    shell_request = active_request("runbook:authoring:author_course_shell", shell_controls,
                                  "authoring", "draft", "public", "authoring")
    expect_fail("runbook-required template slot missing", lambda: resolve(
        {**copy.deepcopy(shell_request), "template_profile_selection": []}, c(), g(), root))
    extra_shell_template = copy.deepcopy(shell_request)
    extra_shell_template["template_profile_selection"].append(
        {"template_profile": "template_profile:page_anatomy_public_course_page",
         "expected_kind": "page_anatomy", "expected_surface": "public"})
    expect_fail("runbook rejects an undeclared template slot", lambda: resolve(extra_shell_template, c(), g(), root))

    def alternate_site_layout():
        # A runbook binds a kind/surface slot, not a particular profile id.  A second canonical profile with the
        # same safe kind/surface must resolve when the requester selects it.
        cc, gg = c(), g()
        source = cc["template_profile:site_layout_quarto_public_course"]
        alt_id = "template_profile:site_layout_synthetic_alternate"
        alt_path = "template_profiles/site_layout.synthetic_alternate.yml"
        alt_record = copy.deepcopy(source["record"])
        alt_record.update({"id": alt_id, "title": "Synthetic alternate public site layout"})
        cc[alt_id] = {"version": alt_record["version"], "canonical_path": alt_path,
                      "lifecycle": "active", "kind": "template_profile", "record": alt_record}
        gg[alt_id] = alt_path
        req = copy.deepcopy(shell_request)
        req["template_profile_selection"] = [{"template_profile": alt_id,
                                               "expected_kind": "site_layout", "expected_surface": "public"}]
        result = resolve(req, cc, gg, root)
        selected = result["resolved_run_plan"]["template_profiles"]
        if [p["ref"] for p in selected] != [alt_id]:
            errs.append("alternate canonical site_layout selection was not preserved in the resolved plan")
    try:
        alternate_site_layout()
    except ResolverError as e:
        errs.append("alternate canonical site_layout selection failed: %s" % e)

    expect_ok("active author_public_assessment_outline", lambda: resolve(
        active_request("runbook:authoring:author_public_assessment_outline",
                       ["control:assessment_before_lessons", "control:boundary_public_private_lms",
                        "control:source_authority_classification", "policy:narrative_charter_wins"],
                       "authoring", "draft", "public", "authoring"), c(), g(), root))
    expect_ok("active author_week_slice", lambda: resolve(
        active_request("runbook:authoring:author_week_slice",
                       ["control:multiple_representations_visual_reasoning",
                        "control:statistics_visual_argument_standard",
                        "control:worked_examples_cognitive_load", "control:source_authority_classification",
                        "control:boundary_public_private_lms", "control:accessibility_rendered_review",
                        "policy:narrative_charter_wins"],
                       "authoring", "draft", "public", "authoring"), c(), g(), root))
    # LEGACY selection_scope gate (Course Draft kernel v0.2 corrective): the grant-bound AW-2 runbook
    # stays active/runnable for its synthetic regression fixtures and historical records, but ORDINARY
    # selection refuses and names the Course Draft successor. The successor itself is an ordinarily
    # selectable route — the one normal course-production path.
    course_draft_controls = ["control:course_site_family_profile",
                             "control:multiple_representations_visual_reasoning",
                             "control:worked_examples_cognitive_load",
                             "control:source_authority_classification",
                             "control:boundary_public_private_lms",
                             "control:accessibility_rendered_review",
                             "control:release_human_authority", "policy:narrative_charter_wins"]
    expect_ok("active course_draft (the normal course-production route)", lambda: resolve(
        active_request("runbook:authoring:course_draft", course_draft_controls,
                       "authoring", "draft", "public", "authoring"), c(), g(), root))
    aw2_controls = course_draft_controls + ["control:statistics_visual_argument_standard"]
    aw2_request = active_request("runbook:authoring:produce_course_draft", aw2_controls,
                                 "authoring", "draft", "public", "authoring")
    expect_fail("legacy AW-2 produce_course_draft refused for ordinary selection",
                lambda: resolve(copy.deepcopy(aw2_request), c(), g(), root))
    try:
        resolve(copy.deepcopy(aw2_request), c(), g(), root)
    except ResolverError as e:
        if "runbook:authoring:course_draft" not in str(e):
            errs.append("the legacy-scope refusal does not name the Course Draft successor: %s" % e)
    acknowledged_aw2 = copy.deepcopy(aw2_request)
    acknowledged_aw2["legacy_runbook_use"] = "synthetic_fixture_or_history"
    try:
        resolve(acknowledged_aw2, c(), g(), root)
    except ResolverError as e:
        if "retained for synthetic regression fixtures" in str(e) or "selection_scope" in str(e):
            errs.append("the legacy gate still fired with the declared retained scope — the negative "
                        "is masked: %s" % e)
    ap_core_controls = [
        "control:boundary_public_private_lms", "control:assessment_before_lessons",
        "control:assessment_ecology", "control:assessment_deep_practice_intensity",
        "control:assessment_slice_freshness", "control:assessment_validity",
        "control:source_authority_classification", "control:release_human_authority",
        "policy:narrative_charter_wins",
    ]
    ap_verification_controls = [
        "control:verification_record_key_audit_trail", "control:boundary_public_private_lms",
        "control:source_authority_classification", "control:release_human_authority",
        "policy:narrative_charter_wins",
    ]
    ap_delivery_controls = [
        "control:boundary_public_private_lms", "control:release_human_authority",
        "control:verification_record_key_audit_trail", "policy:narrative_charter_wins",
    ]
    expect_ok("active AP produce_private_package", lambda: resolve(
        active_request("runbook:assessment_production:produce_private_package", ap_core_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    expect_ok("active AP verify_and_key", lambda: resolve(
        active_request("runbook:assessment_production:verify_and_key", ap_verification_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    # Tranche 5C2a — the four secure/student-final/companion/delivery runbooks are active operator-guided paths.
    expect_ok("active prepare_secure_variants", lambda: resolve(
        active_request("runbook:assessment_production:prepare_secure_variants", ap_verification_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    expect_ok("active prepare_student_final", lambda: resolve(
        active_request("runbook:assessment_production:prepare_student_final", ap_verification_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    expect_ok("active assemble_instructor_companion", lambda: resolve(
        active_request("runbook:assessment_production:assemble_instructor_companion", ap_verification_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    expect_ok("active prepare_delivery", lambda: resolve(
        active_request("runbook:assessment_production:prepare_delivery", ap_delivery_controls,
                       "assessment_production", "produce_private", "private", "assessment_production"), c(), g(), root))
    expect_ok("active release_review", lambda: resolve(
        active_request("runbook:review:release_review",
                       ["control:release_human_authority", "control:boundary_public_private_lms",
                        "control:source_authority_classification", "control:accessibility_rendered_review",
                        "policy:narrative_charter_wins"],
                       "none", "draft", "private", "none"), c(), g(), root))
    expect_fail("selected omitted from trace evidence",
                lambda: verify_trace_obligations({"trace_obligations": []}, [{"ref": "policy:polish_change_envelope"}], []))

    # --- Tranche 3: invariant control floor + control-profile negatives ---
    def with_child(child):
        cc = c()
        cid = child["id"]
        path = "control_profiles/%s.yml" % cid.split(":", 1)[1]
        cc[cid] = {"version": child.get("version"), "canonical_path": path,
                   "lifecycle": "active", "kind": "control_profile", "record": child}
        gg = g()
        gg[cid] = path
        return cc, gg

    def drop_invariant():
        cc = c()
        prof = copy.deepcopy(cc[BASE_PROFILE]["record"])
        prof["selected_controls"] = [s for s in prof["selected_controls"]
                                     if _split(s["ref"])[0] != "control:boundary_public_private_lms"]
        cc[BASE_PROFILE]["record"] = prof
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("missing invariant (floor incomplete)", drop_invariant)

    def child_addition_is_effective():
        child_id = "control_profile:child_effective"
        cc, gg = with_child({"id": child_id, "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE],
                             "selected_controls": [
                                 {"ref": "policy:polish_change_envelope@0.1.0", "required": True,
                                  "trace_required": True, "control_level_override": "blocking_gate",
                                  "decision_authority_override": "human_reserved"}
                             ]})
        # `polish_change_envelope` is governed_by the requested runbook but is intentionally absent from the
        # request: the inherited control profile, not duplicated request data, must bind it.
        # `polish_recheck_and_closure` is also governed_by the requested repair runbook, so it must be
        # selected here for the same reason the other request-side controls are: this case isolates
        # child-profile INHERITANCE of `polish_change_envelope`, not the required-control gate itself.
        req = r(control_profile=child_id,
                selected_controls=["policy:polish_route_and_disposition",
                                   "policy:polish_recheck_and_closure"])
        result = resolve(req, cc, gg, root)
        scs = result["selected_control_set"]["selected_controls"]
        entries = [item for item in scs if item["ref"] == "policy:polish_change_envelope"]
        if len(entries) != 1:
            errs.append("a child-added governed control did not appear exactly once in selected_control_set")
        else:
            entry = entries[0]
            if entry.get("role") != "control_profile" or entry.get("source_profile") != child_id:
                errs.append("a child-added control lacks control-profile role/source attribution")
            if entry.get("control_level") != "blocking_gate" or entry.get("decision_authority") != "human_reserved":
                errs.append("a child control-profile tightening was not applied to the effective selection")
        if "policy:polish_change_envelope" not in result["resolved_run_plan"]["trace_obligations"]:
            errs.append("a child-added control is missing from resolved trace obligations")
        boundary = [item for item in scs if item["ref"] == "control:boundary_public_private_lms"]
        if len(boundary) != 1 or boundary[0].get("source_profile") != BASE_PROFILE:
            errs.append("inherited invariant source attribution does not identify the declaring base profile")

    try:
        child_addition_is_effective()
    except ResolverError as e:
        errs.append("child-added control profile selection failed to resolve: %s" % e)

    def child_weakens_added_control():
        cc, gg = with_child({"id": "control_profile:child_weak_added", "kind": "control_profile",
                             "version": "0.1.0", "profile_kind": "child", "inherits": [BASE_PROFILE],
                             "selected_controls": [
                                 {"ref": "policy:polish_change_envelope@0.1.0", "required": True,
                                  "control_level_override": "advisory"}
                             ]})
        return resolve(r(control_profile="control_profile:child_weak_added"), cc, gg, root)
    expect_fail("weakened non-invariant profile addition", child_weakens_added_control)

    def child_removes():
        cc, gg = with_child({"id": "control_profile:child_unsafe", "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE],
                             "excludes": ["control:boundary_public_private_lms@0.1.0"], "selected_controls": []})
        return resolve(r(control_profile="control_profile:child_unsafe"), cc, gg, root)
    expect_fail("removal of an invariant through inheritance", child_removes)

    def child_weakens():
        cc, gg = with_child({"id": "control_profile:child_weak", "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE],
                             "selected_controls": [{"ref": "control:boundary_public_private_lms@0.1.0",
                                                    "required": True, "invariant": True, "trace_required": True,
                                                    "control_level_override": "advisory"}]})
        return resolve(r(control_profile="control_profile:child_weak"), cc, gg, root)
    expect_fail("weakened boundary through a profile", child_weakens)

    def settings_override():
        cc = c()
        prof = copy.deepcopy(cc[BASE_PROFILE]["record"])
        prof["settings"] = {"control:boundary_public_private_lms": "relaxed"}
        cc[BASE_PROFILE]["record"] = prof
        return resolve(copy.deepcopy(request), cc, g(), root)
    expect_fail("profile settings override a control", settings_override)

    def lower_human_reserved():
        cc, gg = with_child({"id": "control_profile:child_lower", "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE],
                             "selected_controls": [{"ref": "control:release_human_authority@0.1.0",
                                                    "required": True, "invariant": True, "trace_required": True,
                                                    "decision_authority_override": "automated"}]})
        return resolve(r(control_profile="control_profile:child_lower"), cc, gg, root)
    expect_fail("lowered human-reserved authority via a profile", lower_human_reserved)

    expect_fail("active operation bypasses the base profile",
                lambda: resolve(r(control_profile=None), c(), g(), root))

    def retired_ancestor():
        cc, gg = with_child({"id": "control_profile:child_ok", "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE], "selected_controls": []})
        cc[BASE_PROFILE]["lifecycle"] = "retired"
        return resolve(r(control_profile="control_profile:child_ok"), cc, gg, root)
    expect_fail("retired ancestor profile in the chain", retired_ancestor)

    def unregistered_ancestor():
        cc, gg = with_child({"id": "control_profile:child_ok2", "kind": "control_profile", "version": "0.1.0",
                             "profile_kind": "child", "inherits": [BASE_PROFILE], "selected_controls": []})
        gg.pop(BASE_PROFILE, None)
        return resolve(r(control_profile="control_profile:child_ok2"), cc, gg, root)
    expect_fail("unregistered ancestor profile in the chain", unregistered_ancestor)

    # --- Tranche 5C2b: each private assessment_pdf_style resolves through the SAME template-selection chain ---
    def style_sel(short, kind="assessment_pdf_style", surface="private"):
        return [{"template_profile": "template_profile:assessment_pdf_style_%s" % short,
                 "expected_kind": kind, "expected_surface": surface}]
    for short in ("department_standard", "compact_exam", "guided_worksheet_lab", "analytic_brief"):
        try:
            t = resolve_template_selection(style_sel(short), c(), g(), "private")
            if not t or t[0]["template_kind"] != "assessment_pdf_style" or t[0]["surface"] != "private":
                errs.append("assessment_pdf_style %s did not resolve cleanly through the selection chain" % short)
        except ResolverError as e:
            errs.append("assessment_pdf_style %s failed to resolve: %s" % (short, e))
    expect_fail("unresolvable pdf-style selection", lambda: resolve_template_selection(
        [{"template_profile": "template_profile:assessment_pdf_style_missing", "expected_kind": "assessment_pdf_style", "expected_surface": "private"}], c(), g(), "private"))
    expect_fail("pdf-style kind mismatch", lambda: resolve_template_selection(
        style_sel("department_standard", kind="assessment_layout"), c(), g(), "private"))
    expect_fail("pdf-style private-surface mismatch (selection)", lambda: resolve_template_selection(
        style_sel("department_standard", surface="public"), c(), g(), "private"))
    expect_fail("pdf-style surface != operation target", lambda: resolve_template_selection(
        style_sel("department_standard"), c(), g(), "public"))
    expect_fail("duplicate/conflicting pdf-style kinds", lambda: resolve_template_selection(
        style_sel("department_standard") + style_sel("compact_exam"), c(), g(), "private"))

    def style_authority_unsafe():
        cc = c()
        cc["template_profile:assessment_pdf_style_department_standard"]["record"]["overrides_controls"] = True
        return resolve_template_selection(style_sel("department_standard"), cc, g(), "private")
    expect_fail("authority-claiming pdf-style (overrides a control)", style_authority_unsafe)

    # --- LANE-LESS read-only inspection: the SHARED lane-less resolver support, exercised through the one
    # lane-less runnable request (the accessibility-readiness operation). Directly proves the four cases the
    # capability introduced:
    #   (1) lane-less + PRIVATE output resolves;
    #   (3) the PUBLIC inspected-profile surface is accepted INDEPENDENTLY of the private operation output
    #       (the output and inspected surfaces are decoupled);
    #   (2) lane-less + PUBLIC or LMS output is refused, in ISOLATION on the lane-less-output gate (the runbook
    #       run_attribute is mutated to the same output surface so the earlier op<->runbook surface match
    #       passes and the lane-less-output gate is the sole reason resolution fails);
    #   (4) lane-BOUND compatibility is unchanged — every negative above still fires on the lane-BOUND base request.
    ll_path = "examples/accessibility_readiness/synthetic_pages/selection_request.yml"
    ll_full = os.path.join(root, ll_path)
    if not os.path.exists(ll_full):
        errs.append("lane-less resolver coverage: the lane-less selection request is absent (%s)" % ll_path)
    else:
        ll_req = _load(ll_full)
        AR_RB = "runbook:polish:polish_accessibility_readiness"
        try:
            plan = resolve(copy.deepcopy(ll_req), c(), g(), root)["resolved_run_plan"]
            if plan.get("lane") not in (None, "none"):
                errs.append("(1) lane-less resolution pinned an owner lane: %r" % plan.get("lane"))
            if plan.get("target_surface") != "private":
                errs.append("(1) lane-less OUTPUT target_surface is not private: %r" % plan.get("target_surface"))
            if not any(t.get("surface") == "public" for t in (plan.get("template_profiles") or [])):
                errs.append("(3) lane-less run did not pin a PUBLIC inspected-profile surface (decoupling failed)")
        except ResolverError as e:
            errs.append("(1)/(3) lane-less + private output over a public inspected profile failed to resolve: %s" % e)

        def ll_out(surface):
            cc = c()
            cc[AR_RB]["record"]["run_attributes"]["target_surface"] = surface  # match op<->runbook: isolate the gate
            req = copy.deepcopy(ll_req)
            req["operation"] = {**ll_req["operation"], "target_surface": surface}
            return resolve(req, cc, g(), root)
        expect_fail("(2) lane-less + PUBLIC output refused (isolated on the lane-less-output gate)",
                    lambda: ll_out("public"))
        expect_fail("(2) lane-less + LMS output refused (isolated on the lane-less-output gate)",
                    lambda: ll_out("lms"))

    # --- OWNER/SURFACE ARE ORTHOGONAL: a lane declares a SET of permitted surfaces -------------------
    # docs/run-model.md §3a. The old 1:1 map (authoring->public, assessment_production->private) made "not
    # student-facing" imply "assessment-owned", which is why a private instructor guide could only be written
    # by the lane that owns keys. Each case below MATCHES the op to the runbook first, so it isolates the
    # permitted-surface gate rather than passing/failing on the op<->runbook compatibility check above.
    base_rb = request["requested_runbook"]

    def surf(lane, surface):
        cc = c()
        ra = cc[base_rb]["record"]["run_attributes"]
        ra["lane"], ra["target_surface"] = lane, surface
        req = copy.deepcopy(request)
        req["operation"] = {**request["operation"], "lane": lane, "owner": lane, "target_surface": surface}
        # A lane-bound run's SELECTED PROFILE surface must equal the operation target_surface — a separate,
        # unchanged gate. Move the selection and the profile record with the operation so these cases isolate
        # the permitted-surface gate instead of tripping the profile-surface one.
        for sel in req.get("template_profile_selection", []):
            sel["expected_surface"] = surface
            rec = cc.get(sel.get("template_profile"))
            if rec:
                rec["record"]["surface"] = surface
        return resolve(req, cc, g(), root)

    # POSITIVE: authoring MAY now target the private surface. This is the case the whole correction exists
    # for — private authoring support (an instructor guide) is course material, not assessment material.
    try:
        plan = surf("authoring", "private")["resolved_run_plan"]
        if plan.get("lane") != "authoring" or plan.get("target_surface") != "private":
            errs.append("authoring+private resolved to the wrong pin: lane=%r surface=%r"
                        % (plan.get("lane"), plan.get("target_surface")))
    except ResolverError as e:
        errs.append("authoring+private must resolve (owner and surface are orthogonal): %s" % e)

    # POSITIVE (unchanged): the two combinations that already worked must keep working.
    for lane, surface in (("authoring", "public"), ("assessment_production", "private")):
        try:
            surf(lane, surface)
        except ResolverError as e:
            errs.append("%s+%s must still resolve: %s" % (lane, surface, e))

    # NEGATIVES: the permitted-surface SET is default-deny, and widening authoring did not open the others.
    expect_fail("authoring + LMS refused (lms is permitted to NO lane; release is human-reserved)",
                lambda: surf("authoring", "lms"))
    expect_fail("assessment_production + PUBLIC refused (AP writes private only)",
                lambda: surf("assessment_production", "public"))
    expect_fail("assessment_production + LMS refused (lms is permitted to NO lane)",
                lambda: surf("assessment_production", "lms"))
    expect_fail("unknown lane refused (default-deny, never a pass-through)",
                lambda: surf("instruction", "private"))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--request")
    a = ap.parse_args(argv)
    if a.request and not a.self_test:
        print(yaml.safe_dump(resolve(_load(a.request)), sort_keys=True))
        return 0
    errs = self_test()
    print("check:run_resolution (bounded resolver self-test)")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    print("VERDICT:", "OK" if not errs else "FAIL")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
