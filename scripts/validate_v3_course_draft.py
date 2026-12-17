#!/usr/bin/env python3
"""validate_v3_course_draft — Course Draft kernel v0.2 (the NORMAL course-production path, corrected).

Evidence, not certification: this validator proves the kernel's boundaries with synthetic fixtures in
isolated scratch worlds and a byte-for-byte repository MIRROR (the produce seam deliberately has no
root/ledger_root parameter, so functional cases drive the mirror's own canonical root — the same harness
idiom as validate_v3_course_production.py). Exit 0 = clean. The real tracked tree is hashed before and
after; the protected historical Course Production state (_state/authoring_production/ and the committed
grant fixtures) is hashed before and after besides.

COVERAGE (the CURR-COURSE-DRAFT-KERNEL-V02-001 regression evidence):
  CD01  an ordinary three-credit synthetic syllabus resolves the standing baseline and site
        presentation without the user choosing profile ids
  CD02  a two-hour hybrid syllabus resolves a VISIBLY adjusted plan with its reason; silent
        relaxation and an unmodified hybrid plan refuse
  CD03  the approval preview carries course shape, site presentation, source/access posture, target,
        unit plan, ranges, adjustments, local preview, and the no-publication ceiling, followed by
        exactly ONE approval question — and no machine/governance vocabulary
  CD04  decline/edit creates no approval and no production state; an unfilled template is refused as
        an approval
  CD05  approval scope can never include publish/release/deploy/LMS/private-content/correctness/
        accessibility authority
  CD06  material plan, syllabus, or target drift after approval refuses before any mutation
  CD07  a technical failure before promotion is retryable under the unchanged approval; matching
        success is recognized idempotently (attempt history: failed -> produced -> recognized)
  CD08  the committed model-authored QMD fixture (nested H3s, math, a table, a callout, internal
        links, three figures) stages BYTE-IDENTICAL — no substantive rewriting
  CD09  malicious/invalid bundles (traversal, hash mismatch, missing/extra assets, duplicate dest,
        remote embed, front matter/execution enablement, missing alt text, private leak) refuse
        BEFORE any target or lifecycle-state mutation
  CD10  the selected site presentation materially and deterministically changes emitted _quarto.yml,
        CSS, navigation, and landing bytes; a no-labs course has no Labs navigation or scaffold,
        staged or rendered
  CD11  a real-course plan cannot select the generated-draft control profile or the synthetic
        rich-course-notes-labs anatomy
  CD12  output below its approved production scope refuses before promotion and is never reported as
        a clean complete Course Draft
  CD13  student-visible source and rendered output carry none of the prohibited machine/governance
        terminology; a planted page refuses
  CD14  a genuine production receipt rerenders locally with --no-execute; a fabricated receipt or a
        drifted source refuses
  CD15  the protected historical Course Production state is byte-identical after this validator
  CD16  no deciding path: the kernel exposes no approval-minting/deciding function, the produce seam
        exposes no root/ledger_root parameter, the CLI exposes no ledger-root override, and an
        unfilled template never validates as an approval
  CD17  a manifest DESTINATION (page, asset, or the presentation's staged stylesheet) can never leave
        the approved target tree, and a unit id cannot claim a compiler-owned route
  CD18  reference-style links/images, autolinks, executable cells, and active or entity-encoded SVG
        content refuse; a plain fenced code block carrying tag-shaped output is admitted
  CD19  the governance scan sees through markdown/entity splitting, and staged SVG text is scanned as
        the student-visible surface it is
  CD20  a LOST draft tree is reconstructed BYTE-IDENTICALLY under the same approval (recovery mode);
        a non-exact rebuild refuses; a moved copy does not rerender
  CD21  an edited private governed record refuses both rerender and idempotent recognition; a missing
        approval summary removes the binding and refuses
  CD22  the owner-decision record is owned by a registered checker and bound two ways to the profiles
        it pins, and the AW-2 runbook records AND enforces its own scoping (selection_scope)
  CD23  the one-approval CLI round trip: draft-approve RECORDS a given decision; declining or a
        non-human approver records NOTHING; the record and every plan artifact are digest-scoped and
        immutable
  CD24  a GENUINE two-credit hybrid course runs end to end at two credits on the explicit hybrid
        baseline variant; variant misuse and the committed credits-mismatch fixture refuse
  CD25  modifier composition is deterministic and ORDER-FREE (statistics alone; statistics+hybrid in
        both orders identical); an empty intersection refuses; no silent fallback ranges exist
  CD26  a complete revised bundle swaps in atomically under the UNCHANGED approval with receipt
        lineage preserved; a material plan change refuses the revision path
  CD27  a hard interruption settles deterministically (STOP AND FLAG, then terminal settlement);
        stale OWNED staging is reclaimed, an unowned directory refuses, a partial target refuses
        without deletion
  CD28  symlinks/junctions refuse before anything inside an existing target is read — at the target
        path and inside the tree, for produce and rerender alike
  CD29  generated-shell injection (shortcodes, HTML, autolinks, comments, table-breaking characters)
        refuses at plan resolution, and the emitted-config validator refuses active syntax
  CD30  structured source evidence: verified sources link usably, unverified sources carry honest
        qualifications and are never restated as open, and the checker refuses unstructured or
        undated-verification declarations
  CD31  profile pins resolve TYPED (kind/owner/lifecycle) and digest-bound; an edited profile record
        under an existing approval is MATERIAL DRIFT
  CD32  the legacy AW-2 route refuses ordinary selection at the CLI and the resolver, naming the
        Course Draft successor; the declared synthetic-fixture scope passes the gate
  CD33  structural evidence: trivial, duplicated, and fence-hidden anchors refuse; co-located
        worked-example anchors count once; decorative assets never count toward the visual floor
  CD34  a staged rerender that fails validation is NOT promoted: the existing good preview and its
        render evidence stay byte-identical
  CD35  a rerender after a hard-interrupted revision SETTLES the dangling attempt first — the
        history never becomes one the kernel's own verifier refuses (adversarial-review regression)
  CD36  the LIVE approval is the rerender authority: an unchanged live approval rerenders; live
        revocation refuses without touching _site, evidence, or history; a missing or foreign
        approval fails closed; editing only the frozen copy creates no authority (closeout finding 1)
  CD37  the bundle names its plan by FILE as well as by digest: a wrong plan_ref with the correct
        digest, a renamed resolved-plan artifact, and the revise path all refuse (closeout finding 2)
  CD38  external lesson-page links bind to the APPROVED source posture under one canonicalization
        rule: approved URLs (sub-page/slash/fragment forms) pass, an undeclared URL refuses before
        mutation, a revision cannot introduce a new source under the old plan, a revised posture with
        a fresh approval admits it, and fenced example URLs evidence nothing (closeout finding 3)
  CD39  a rerender is a governed attempt with bound previews: attempt+terminal recording, evidence
        and _site digests bound to the latest history event, deterministic settlement for
        interruptions before and after promotion, and refusal of a preview mutated outside the
        lifecycle (closeout finding 4)
  CD40  stale staging and displaced-previous trees are swept for planted links BEFORE their marker or
        receipt records are read: linked trees refuse, are never removed, and their link destinations
        stay untouched (closeout finding 5)
  CD41  NOTHING link-shaped escapes the scanner: renderer-parses-more bypasses (bracketed labels,
        escaped brackets, multiline destinations, bare URLs) refuse; canonicalization handles
        userinfo, dot segments, ports, and prefix confusion; plan free-text fields carry no URL or
        link seam; and composed shell pages bind their external destinations to the approved posture
        (closeout adversarial-verification regressions)
  CD42  rerender authority is bound to the CANONICAL source the receipt recorded: a cloned or
        relocated packet refuses, a stale clone cannot stand in for a revoked canonical record, live
        plan drift refuses, and the canonical packet still rerenders. The binding is not
        self-certifying either — the receipt is corroborated against the hash-chained history before
        its authority_source is believed, so an EDITED receipt cannot re-point the canonical source,
        and a REVISION (which rewrites the receipt) may not be driven from a clone
        (final-closeout blocker 1)
  CD43  FORCED PROCESS DEATH mid-swap (a subprocess terminated with os._exit — no exception, no
        except/finally) recovers deterministically: killed between the two renames restores the
        previous good preview and settles failed; killed after promotion settles the finished
        rerender; owned remnants are removed; ambiguous or tampered transaction state refuses
        STOP-AND-FLAG without destructive cleanup (final-closeout blocker 2)
  CD44  recovery is IDEMPOTENT once its terminal is recorded: a SECOND forced death (os._exit the
        instant recovery has durably appended its rerendered terminal, before it removes the marker)
        leaves a lifecycle-produced state, not an impossible one — the next authorized run recognizes
        the recorded terminal, writes no duplicate, removes the owned remnants, keeps the history
        verifying, and completes the requested rerender (recovery-idempotence finding 1)
  CD45  a clone-driven REVISION refuses BEFORE any recovery or settlement write: with a marker, a
        displaced preview and a dangling attempt all standing, the cloned packet changes no byte of
        the target, ledger, locks, or recovery artifacts, and the canonical packet still recovers and
        revises (recovery-idempotence finding 2)
  CD46  an interrupted REVISION swap leaves the target ABSENT and the governed tree displaced beside
        it; the canonical-authority check still runs first, from the link-swept displaced tree, so a
        clone-driven revision refuses before the restoration write and leaves the displaced tree,
        ledger, staging, and locks untouched — only the canonical packet restores and revises
        (displaced-revision-authority finding)

  --- live course-family presentation and the current-setup intake (2026-08-08) ---
  CD47  the STANDING live-family presentation stages its pinned stylesheet and every pinned identity
        asset by hash, and materially emits the live-family settings: lang, cosmo, right-hand page
        contents, anchor sections, smooth scrolling, external links in a new window, the Inter and
        JetBrains Mono stacks, a dark pinned navbar carrying the course mark and its alt text, a
        floating sidebar grouping the units at collapse level 2, a three-part footer, open-graph
        metadata only because a public URL is recorded, a responsive hero with srcset/sizes/alt, a
        selectable landing title and subtitle — staged and rendered — with no Labs, Activities,
        Assignments, or Projects section invented for families the plan never declared
  CD48  a HISTORICAL plan pinning the 0.2.0 presentation still resolves, stages ITS stylesheet
        byte-identically, emits the 0.2.0 config shape (no lang, no page-option keys, a single-string
        footer, no navbar logo) and its text hero, records the 0.2.0 pins on the receipt, and rerenders
  CD49  course identity is OPT-IN, hash-pinned, and path-safe: no identity yields the text hero and no
        mark rather than borrowed artwork; a drifted asset hash, a traversing or off-route staged
        destination, an absolute or traversing asset path, an unadmitted suffix, missing alt text, and
        a non-https or bracket-bearing identity URL all refuse; a composed shell embeds only the pinned
        artwork (unpinned local, remote, alt-less, and rogue-srcset forms refuse); and the emitted
        configuration binds its own external destinations
  CD50  changing the presentation or the identity changes the plan identity — three selections, three
        distinct plans — and removing the identity from an approved plan refuses as MATERIAL DRIFT
  CD51  the pre-approval intake states CONCRETE resolved settings in five groups (appearance, course
        organization, teaching depth, sources and access, output behaviour), comes BEFORE the one
        approval question, says the settings can still be changed, and carries no profile id, control
        id, modifier id, digest, receipt term, kernel version, or governance vocabulary
  CD57  the SECTIONED navigation default: fixed Home/Syllabus/Schedule masthead, a sidebar of exactly
        Notes and Resources each opening on its own Overview, numbered unit entries, the resources
        overview at resources/index.qmd with no root-level copy left behind, no scaffold or navigation
        for any family the plan does not carry, and an explicit render allow-list with no recursive glob
  CD58  a SUPPORTED lab family appears in the sidebar only and never in the top navigation, carries its
        overview plus exactly the real lab pages it was given, adds labs/*.qmd to the allow-list, and
        emits nothing at all when the family is absent or empty
  CD59  moving the standing default did not disturb the past: the selector names the new epoch while
        retaining every earlier one, the 0.3.0 record stays live and unchanged, and a 0.3.0-pinned plan
        still resolves, stages its root-level resources.qmd and its own stylesheet, and keeps the
        resolved shape — and therefore the digest — it always had
  CD60  the sectioned presentation's small-screen protections are MEASURED on a really rendered draft:
        no page overflows the document at 390 or 1440 CSS pixels, the stylesheet hides no overflow at
        the document level, and its math selectors address the MathML this kernel actually emits
  CD61  (CURR-STUDIO-THREE-STEPS-V01-001, T4) the ReadOnly-aware move on synthetic trees, after AD55's unit
        half: for a revise-shaped and a render-shaped move whose root carries the Windows ReadOnly attribute,
        a permission failure clears that root alone, verified, and the move completes on its one retry; a
        failed retry puts the attribute back and refuses; a tree without the attribute moves by one rename
        with no attribute touched; a permission failure without it is raised unchanged; off Windows the
        same; a junction refuses before any attribute change; and nothing beside the trees changes
  CD62  the same moves in the real kernel: a revision and a rerender of a draft whose root (or whose _site)
        carries the attribute complete on the repaired move; a failed promotion rolls the earlier tree back
        and puts its attribute back; a failed retry refuses with the tree in place; and only the moved root
        is ever attribute-changed
  CD63  (CURR-HARNESS-V1-AUDIT-FIX-001, Phase 2, cluster C, 2026-12-12) a rerender whose promotion fails and
        whose rollback rename fails removes nothing: the displaced preview and the transaction marker survive, the
        refusal is STOP AND FLAG naming both (chained from the failure), the next rerender stops and flags with
        nothing removed, and the human restore it names lets the draft rerender
  CD64  a virtual environment inside the clone (.venv/, venv/) is never copied into either validation mirror and
        never walked as source by the bootstrap provenance check, which still reports a planted ordinary file
  CD65  the shell-page directive scan and the render hook check read keys as Pandoc and Quarto do: prose such as
        "Include: goggles" and a title "Course profile: overview" pass; a real directive line and a hook key at any
        depth refuse
  CD66  a local Quarto render is bounded (QUARTO_RENDER_TIMEOUT_SECONDS) and decoded as UTF-8: past its bound the
        render's whole process tree is stopped and the rerender refuses by name at once; a failing render's UTF-8
        message reaches the refusal intact
  CD67  a dangling junction is a link standing at the path, never "nothing there": as a course root or an input
        root it is refused as a junction, and cleanup refuses it rather than reading it as absent
  CD68  the ReadOnly attribute is set, cleared and put back through the root's own mode with only the owner-write
        bit changed
  CD69  the plan grammar is closed: an unknown top-level field is refused by name, and every committed plan carries
        only admitted fields except the courseware product view's case plans (their "note"), which nothing validates
  CD70  the Windows profile-process counter decodes PowerShell's output in the OEM code page
  CD71  draft-plan refuses a plan whose words a public page may not print (graded-work details in the constraints, an
        outcome, a topic), naming each page, plan field and word, and writes nothing; the reworded plan goes through
  CD72  the pages draft-plan scans are the pages draft-produce writes: the same routes, the same text (the labs
        validator holds its lab-led and mixed drafts to this too)
"""
import contextlib
import functools
import inspect
import io
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

import yaml  # noqa: E402

import _course_draft as cd  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import authoring_cli  # noqa: E402  (parser inspection only)
import check_course_draft_approval_structure as appr_check  # noqa: E402
import check_course_draft_bundle as bundle_check  # noqa: E402
import check_course_draft_plan_structure as plan_check  # noqa: E402
import check_course_draft_public_separation as sep_check  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(ROOT, "examples", "course_draft_fixtures")

RESULTS = []
NOTES = {}
# GOVERNED SKIPS. A case that cannot execute records its stable reason here, and main() EMITS one
# `SKIPPED[<case_id>]: <reason>` line per entry — the exact form the canonical suite parses and
# reconciles against registries/expected_skips.v3.yml. A skipped case is NEVER also printed OK:
# an in-memory note nobody prints is how a disabled test hides, which is the defect this closes.
SKIPS = {}

PROTECTED = [os.path.join(ROOT, "_state", "authoring_production"),
             os.path.join(ROOT, "examples", "course_production_fixtures")]


_cases = rt.CaseRecorder(RESULTS, key="id", wrapper_name="kind")
_record, case = _cases.record, _cases.case
# course_draft's own copy returned early for a non-directory root and let the root chmod raise;
# every call site here hands it a directory tree or an absent path, where the two behave alike.
_force_writable = rt.force_writable


def skip_case(cid, reason):
    """Record ONE governed skip. The case is neither a pass nor a failure — it did not execute."""
    SKIPS[cid] = " ".join(str(reason).split())


# This validator's YAML writer wraps at 110 columns (the bytes of every plan and approval it digests depend
# on it) and its call sites pass (path, data); the shared entry takes (data, path), hence the lambda.
_write_yaml = lambda path, data: rt.write_yaml(data, path, allow_unicode=True, width=110)  # noqa: E731
_load_yaml = rt.load_yaml


_sha = rt.sha256_file


def _protected_snapshot():
    rows = {}
    for base in PROTECTED:
        if not os.path.isdir(base):
            continue
        for dirpath, _dirnames, filenames in os.walk(base):
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                rows[os.path.relpath(full, ROOT).replace("\\", "/")] = _sha(full)
    return rows


# =====================================================================================================
# MIRROR HARNESS — the produce seam has no root parameter, so functional cases run inside a mirror
# =====================================================================================================
_MIRROR = {}
# `.venv`/`venv`: a virtual environment made inside the clone (docs/requirements.md) is local tooling, never a committed
# input, and is never copied into a mirror (the shared _validator_runtime.MIRROR_IGNORES says the same; CD64). Nor is
# what `pip install -e .` or a package build writes into the clone, `*.egg-info` and `build` (CD64).
MIRROR_IGNORES = (".git", "_state", "__pycache__", "_site", ".quarto", "node_modules", "*.pyc", ".venv", "venv",
                  "*.egg-info", "build")


def mirror_root():
    if "error" in _MIRROR:
        raise AssertionError(_MIRROR["error"])
    if "root" in _MIRROR:
        return _MIRROR["root"]
    try:
        work = scratch.new_scratch_dir(prefix="cd-kernel-mirror-")
        mirror = os.path.join(str(work), "repo")
        shutil.copytree(ROOT, mirror, ignore=shutil.ignore_patterns(*MIRROR_IGNORES))
        _force_writable(mirror)
        rt.precompile_into_cache(mirror)  # B3: compiled into the bytecode cache folder, never the mirror
    except Exception as exc:  # noqa: BLE001
        _MIRROR["error"] = "the repository mirror could not be built: %s" % exc
        raise AssertionError(_MIRROR["error"])
    _MIRROR["root"] = mirror
    _MIRROR["work"] = str(work)
    return mirror


def discard_mirror():
    work = _MIRROR.get("work")
    if work:
        _force_writable(work)
        scratch.discard(work)


def mirror_cli(args, timeout=900):
    mirror = mirror_root()
    return subprocess.run([sys.executable, "-B", os.path.join(mirror, "scripts", "authoring_cli.py")]
                          + list(args), capture_output=True, text=True, cwd=mirror, timeout=timeout)


@contextlib.contextmanager
def mirror_modules(*names):
    """Import the named modules FROM THE MIRROR, restoring sys.modules/sys.path afterwards."""
    mirror = mirror_root()
    saved_modules = dict(sys.modules)
    saved_path = list(sys.path)
    real_scripts = os.path.normcase(os.path.join(ROOT, "scripts"))
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        folder = os.path.normcase(os.path.dirname(os.path.abspath(file))) if file else ""
        if name != "__main__" and file and (folder == real_scripts or folder.startswith(real_scripts + os.sep)):
            del sys.modules[name]
    sys.path.insert(0, os.path.join(mirror, "scripts"))
    try:
        import importlib
        yield tuple(importlib.import_module(n) for n in names)
    finally:
        sys.modules.clear()
        sys.modules.update(saved_modules)
        sys.path[:] = saved_path


# =====================================================================================================
# SYNTHETIC-WORLD FABRICATION
# =====================================================================================================
SENTENCES = [
    "The idea in front of us rewards patient attention, because each piece constrains the next one.",
    "A sample is a window, and the shape of the window changes what we can see through it.",
    "When the numbers shift, ask first what stayed fixed, since the fixed part carries the meaning.",
    "Careful language now saves confusion later, so we name each quantity before we lean on it.",
    "The computation is short, but the interpretation is where the understanding actually lives.",
    "Variability is not noise to be waved away; it is the very thing we are trying to describe.",
    "A picture of the distribution keeps the symbols honest and the reasoning grounded.",
    "Every claim we make should say what evidence would have changed it, at least implicitly.",
    "Small examples with invented numbers let the structure show through without distraction.",
    "The habit worth building is to predict the behavior first and compute second.",
]

ROLE_EVIDENCE = {
    "orientation": "## Getting oriented",
    "motivation": "Why this matters here",
    "outcomes": "## What you will be able to do",
    "conceptual_exposition": "## Developing the ideas",
    "worked_examples": ["## A worked example"],
    "transfer_example": "### Carrying the idea further",
    "misconception_treatment": "## The misreading to avoid",
    "low_stakes_practice": "## Try it yourself",
    "source_guidance": "## Where to read more",
    "course_navigation": "## Where this goes next",
}


def _paragraphs(seed, count):
    return [" ".join(SENTENCES[(seed + i + j) % len(SENTENCES)] for j in range(5)) for i in range(count)]


def _unit_page(unit_id, title, seed, figures=2, short=False):
    depth = 2 if short else 8
    body = ["# %s" % title, "", "## Getting oriented", "",
            "Why this matters here: the unit question frames everything that follows.", ""]
    body += _paragraphs(seed, 2 if short else 6)
    body += ["", "## What you will be able to do", "",
             "- describe the central pattern in plain language;",
             "- connect the pattern to a worked computation;",
             "- recognize the common misreading before it happens.", "",
             "## Developing the ideas", ""]
    body += _paragraphs(seed + 1, depth) + ["", "### Looking closer at the structure", ""]
    body += _paragraphs(seed + 2, depth)
    for index in range(figures):
        body += ["",
                 "![Synthetic figure %d for this unit](../assets/figures/%s/fig-%d.svg)"
                 "{fig-alt=\"A synthetic diagram supporting this unit's central idea (%d).\"}"
                 % (index + 1, unit_id, index + 1, index + 1), ""]
        body += _paragraphs(seed + 3 + index, 1 if short else 4)
    body += ["", "## A worked example", "",
             "Take the synthetic setting with mean 30 and spread 8, and work it end to end."]
    body += _paragraphs(seed + 6, 2 if short else 5) + ["", "### Carrying the idea further", ""]
    body += _paragraphs(seed + 7, 2 if short else 5)
    body += ["", "## The misreading to avoid", ""]
    body += _paragraphs(seed + 8, 2 if short else 5)
    body += ["", "## Try it yourself", "",
             "1. Restate the central pattern in one sentence of your own.",
             "2. Rework the example with a different starting value.",
             "3. Explain to a classmate why the misreading above is tempting.", "",
             "## Where to read more", "",
             "- The [syllabus](../syllabus.qmd) lists the open sources this unit draws on.", "",
             "## Where this goes next", "",
             "The next unit builds directly on this one. Back to the [course home](../index.qmd)."]
    return "\n".join(body) + "\n"


def _svg(label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" role="img" '
            'aria-labelledby="t d">\n  <title id="t">%s</title>\n  <desc id="d">A synthetic inert '
            'validation figure.</desc>\n  <rect x="20" y="20" width="280" height="160" fill="#dce6f1" '
            'stroke="#1f4e79" stroke-width="3"/>\n  <text x="160" y="105" font-family="sans-serif" '
            'font-size="14" fill="#163a5a" text-anchor="middle">%s</text>\n</svg>\n' % (label, label))


# The presentation lineage, one constant per RECORD rather than one per role, so a case says which
# profile it means. STANDING_* is whatever the current selector resolves today; the others stay pinned
# to their own records and must keep resolving exactly what they always did.
STANDING_PROFILE = "template_profile:site_layout_course_family_sections_quiet_math_standing_v2"
STANDING_VERSION = "0.8.0"
LIVE_FAMILY_PROFILE = "template_profile:site_layout_course_family_live"
LIVE_FAMILY_VERSION = "0.3.0"
LEGACY_SITE_PROFILE = "template_profile:site_layout_course_site_standard"
LEGACY_SITE_VERSION = "0.2.0"
# The course identity the identity cases select: the SYNTHETIC Example Course record (made-up course, holder
# and addresses; generated artwork). It replaced the Intro Statistics identity on 2026-12-12
# (CURR-HARNESS-V1-AUDIT-FIX-001, decision D7b), when that record and its artwork left the public tree.
IDENTITY_PROFILE = "template_profile:presentation_identity_example_course"
IDENTITY_VERSION = "0.1.0"
IDENTITY_RECORD = "template_profiles/presentation_identity.example_course.yml"
IDENTITY_HOLDER = "Example Course Team"
IDENTITY_STYLE_LABEL = "Example University sample course site"


HISTORICAL_EPOCH = "decisions/authoring/course_draft_kernel_v02.yml"
LIVE_FAMILY_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-08-08.yml"
SECTIONED_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-08-09.yml"
QUIET_MATH_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-09-10.yml"
CURRENT_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-12-12.yml"
SELECTOR = "decisions/authoring/course_draft_current_default.yml"


def _site_record(resolved, root=None):
    """The site_layout record a RESOLVED plan actually pinned.

    Cases follow the plan rather than a hard-coded profile name: the standing default moves by design,
    and an assertion that names one stylesheet or one route silently stops testing the thing it was
    written for the moment it does.
    """
    site = resolved.get("site_presentation") or {}
    index = cd._profile_index(root or ROOT)
    _path, record, _sha = cd._resolve_pin(index, site.get("profile"), site.get("version"),
                                          "site_presentation")
    return (record.get("site_presentation") or {})


def _staged_css_rel(resolved, root=None):
    """Where the resolved plan's own profile says its stylesheet is staged."""
    return str((_site_record(resolved, root).get("css_asset") or {}).get("staged_as") or "")


def _repo_css_rel(resolved, root=None):
    """The repository-owned asset that stylesheet must be byte-identical to."""
    return str((_site_record(resolved, root).get("css_asset") or {}).get("path") or "")


def _resources_rel(resolved, root=None):
    """Where the resolved plan's own profile stages the compiler-owned resources overview."""
    route = str((_site_record(resolved, root).get("resources_page") or {}).get("route") or "").strip()
    return route or "resources.qmd"


def build_world(work, *, units=2, mode="standard", short_pages=False, figures=2, identity=False,
                legacy_site=False, live_family_site=False, public_site=False, epoch=None):
    """One synthetic Course Draft world under `work`: input root, plan, syllabus, bundle content.

    Modes: "standard" (three-credit ordinary base case, standing defaults resolve),
    "hybrid_modifier" (a THREE-credit hybrid course: standing baseline + the recognized
    hybrid_studio_supported modifier — the syllabus fixture is 2-credit, so this mode carries its own
    honest 3-credit hybrid syllabus), and "two_credit" (a GENUINE two-credit hybrid course: credits 2
    END TO END, explicit plan_override selections including the two-credit hybrid baseline variant).
    Every world's approval id is unique automatically: the plan binds its own absolute target path, so
    its digest — and the digest-suffixed approval id — differ per world."""
    inroot = os.path.join(work, "inputs")
    os.makedirs(inroot, exist_ok=True)
    plan = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
    if mode == "standard":
        syllabus_name = "syllabus.standard_three_credit.md"
        shutil.copy(os.path.join(FIXTURES, syllabus_name), inroot)
    elif mode == "hybrid_modifier":
        # an honest three-credit hybrid syllabus: the committed hybrid fixture is genuinely
        # two-credit, and NOTHING in this validator may quietly re-credit a syllabus
        syllabus_name = "syllabus.three_credit_hybrid.md"
        base = io.open(os.path.join(FIXTURES, "syllabus.two_hour_hybrid.md"),
                       encoding="utf-8").read()
        adjusted = base.replace("- Credits: 2", "- Credits: 3 (hybrid: two contact hours plus "
                                                "structured studio work)")
        if adjusted == base:
            raise AssertionError("the hybrid syllabus fixture no longer carries the credits line "
                                 "this mode adjusts honestly")
        with io.open(os.path.join(inroot, syllabus_name), "w", encoding="utf-8",
                     newline="\n") as fh:
            fh.write(adjusted)
        plan["syllabus_facts"]["delivery_pattern"] = "two_hour_hybrid"
        plan["syllabus_facts"]["meeting_pattern"] = "Thursday, 110 minutes, studio room"
        plan["instructional_baseline"] = {
            "profile": "control_profile:course_draft_baseline", "version": "0.2.0",
            "resolution": "standing_default",
            "modifiers": [{"modifier_id": "hybrid_studio_supported",
                           "reason": "companion in-studio activity carries part of the instruction "
                                     "each week, per the syllabus"}]}
    elif mode == "two_credit":
        syllabus_name = "syllabus.two_hour_hybrid.md"
        shutil.copy(os.path.join(FIXTURES, syllabus_name), inroot)
        plan["course"].update({"credits": 2, "course_id": "STAT-20500",
                               "title": "Data Studio Practicum",
                               "contact_pattern": "one 110-minute studio session per week",
                               "delivery_mode": "hybrid"})
        plan["syllabus_facts"].update({"credit_hours": 2, "delivery_pattern": "two_hour_hybrid",
                                       "meeting_pattern": "Thursday, 110 minutes, studio room"})
        plan["site_presentation"] = {"profile": "template_profile:site_layout_course_site_standard",
                                     "version": "0.2.0", "resolution": "plan_override"}
        plan["instructional_baseline"] = {
            "profile": "control_profile:course_draft_baseline_two_credit_hybrid",
            "version": "0.2.0", "resolution": "plan_override", "modifiers": []}
    else:
        raise AssertionError("unknown world mode %r" % mode)
    plan["syllabus"] = {"path": syllabus_name,
                        "sha256": cd.file_digest(os.path.join(inroot, syllabus_name)),
                        "status": "syllabus_like"}
    plan.pop("production_scope", None)
    if mode == "standard":
        plan.pop("site_presentation", None)
        plan.pop("instructional_baseline", None)
    elif mode == "hybrid_modifier":
        plan.pop("site_presentation", None)
    if epoch:
        # a plan resolved from a NAMED epoch, exactly as a pre-change run recorded it: the kernel
        # re-reads THAT record, never whichever epoch is current today
        plan["resolution"] = {"standing_defaults_source": epoch,
                              "decision_record_sha256": cd.file_digest(
                                  os.path.join(ROOT, *epoch.split("/")))}
    if legacy_site:
        # A HISTORICAL plan: it pins the 0.2.0 site presentation explicitly, exactly as every plan
        # written before the standing selection moved to the live family shell did.
        plan["site_presentation"] = {"profile": LEGACY_SITE_PROFILE, "version": LEGACY_SITE_VERSION,
                                     "resolution": "plan_override"}
    if live_family_site:
        # A plan approved under the 2026-08-08 epoch: it pins the 0.3.0 live-family shell explicitly,
        # which must keep resolving and staging exactly what it always did after the standing default
        # moved on to the sectioned successor.
        plan["site_presentation"] = {"profile": LIVE_FAMILY_PROFILE, "version": LIVE_FAMILY_VERSION,
                                     "resolution": "plan_override"}
    if identity:
        # COURSE IDENTITY is always an explicit selection — there is no standing default for artwork.
        plan["presentation_identity"] = {"profile": IDENTITY_PROFILE,
                                         "version": IDENTITY_VERSION,
                                         "resolution": "plan_override"}
    if public_site:
        plan["public_site"] = {"url": "https://example.org/openintro-style-text/course-site",
                               "description": "A synthetic public course address for validation."}
    plan["units"] = plan["units"][:units]
    plan["syllabus_facts"]["calendar"]["unit_count"] = units
    target = os.path.join(work, "out", "course-draft").replace("\\", "/")
    plan["target_root"] = target
    _write_yaml(os.path.join(inroot, "plan.yml"), plan)
    return {"work": work, "input_root": inroot, "target": target, "plan_path": "plan.yml"}


def plan_step(world):
    proc = mirror_cli(["draft-plan", "--plan", world["plan_path"], "--input-root",
                       world["input_root"], "--json"])
    if proc.returncode != 0:
        raise AssertionError("draft-plan refused a clean world: %s %s"
                             % (proc.stdout[-800:], proc.stderr[-800:]))
    import json
    info = json.loads(proc.stdout)
    world.update(info)
    return info


def approve_step(world, approver="Casey Human Owner", recorder=None, response="approved",
                 approved_on="2026-08-06", expect_ok=True):
    """The ONE-APPROVAL round trip through the real CLI: the human's already-given answer is RECORDED
    by draft-approve — no YAML is hand-edited anywhere in the normal path."""
    args = ["draft-approve", "--plan", os.path.basename(world["resolved_plan"]),
            "--input-root", world["input_root"], "--approved-by", approver,
            "--response", response, "--approved-on", approved_on]
    if recorder:
        args += ["--recorded-by", recorder]
    proc = mirror_cli(args + ["--json"])
    if not expect_ok:
        return proc
    if proc.returncode != 0:
        raise AssertionError("draft-approve refused a clean approval: %s %s"
                             % (proc.stdout[-800:], proc.stderr[-800:]))
    import json
    info = json.loads(proc.stdout)
    world["approval_path"] = info["approval"]
    return _load_yaml(info["approval"])


def bundle_step(world, *, short_pages=False, figures=2, page_mutate=None, decorative_last=False,
                roles_mutate=None):
    inroot = world["input_root"]
    plan = _load_yaml(world["resolved_plan"])
    broot = os.path.join(inroot, "bundle")
    if os.path.isdir(broot):
        shutil.rmtree(broot)  # a rebuilt bundle starts clean; stale files would trip the sweep
    os.makedirs(broot, exist_ok=True)
    pages, assets = [], []
    for index, unit in enumerate(plan.get("units") or []):
        unit_id = str(unit["unit_id"])
        text = _unit_page(unit_id, str(unit["title"]), seed=index * 3, figures=figures,
                          short=short_pages)
        if page_mutate:
            text = page_mutate(unit_id, text)
        rel = "bundle/page-%s.qmd" % unit_id
        with io.open(os.path.join(inroot, *rel.split("/")), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        roles = dict(ROLE_EVIDENCE)
        if roles_mutate:
            roles = roles_mutate(unit_id, roles)
        pages.append({"unit_id": unit_id, "dest": "notes/%s.qmd" % unit_id, "source": rel,
                      "sha256": cd.file_digest(os.path.join(inroot, *rel.split("/"))),
                      "title": str(unit["title"]), "role_evidence": roles})
        for f_index in range(figures):
            arel = "bundle/%s-fig-%d.svg" % (unit_id, f_index + 1)
            with io.open(os.path.join(inroot, *arel.split("/")), "w", encoding="utf-8",
                         newline="\n") as fh:
                fh.write(_svg("%s figure %d" % (unit_id, f_index + 1)))
            asset = {"unit_id": unit_id,
                     "dest": "assets/figures/%s/fig-%d.svg" % (unit_id, f_index + 1),
                     "source": arel,
                     "sha256": cd.file_digest(os.path.join(inroot, *arel.split("/"))),
                     "alt_text": "A synthetic diagram supporting this unit's central idea (%d)."
                                 % (f_index + 1),
                     "caption": "Synthetic figure %d for this unit" % (f_index + 1),
                     "purpose": "Grounds this unit's central idea in one synthetic diagram (%d)."
                                % (f_index + 1)}
            if decorative_last and f_index == figures - 1:
                asset["decorative"] = True
                asset["purpose"] = "A decorative divider carrying no teaching content."
            assets.append(asset)
    manifest = {"schema_type": "course_draft_bundle", "bundle_id": "cdb-%s" % os.path.basename(world["work"]),
                "plan_ref": os.path.basename(world["resolved_plan"]),
                "plan_digest": world["plan_digest"], "bundle_root": "bundle",
                "pages": pages, "assets": assets}
    path = os.path.join(inroot, "bundle.yml")
    _write_yaml(path, manifest)
    world["bundle_path"] = path
    return manifest


def plan_time_page_problems(world, root=ROOT):
    """A produced world's composed pages against the pages draft-plan scans for the same plan: every .qmd in the draft
    that no bundle supplied must be one it scanned, with the same text, and it scans no page the draft lacks."""
    scanned, real = {}, cd._refuse_unsafe_public_text

    def record(text, rel, *args, **kwargs):
        scanned[rel] = text
        return real(text, rel, *args, **kwargs)

    cd._refuse_unsafe_public_text = record
    try:
        cd._refuse_unpublishable_plan(_load_yaml(world["resolved_plan"]), root)
    finally:
        cd._refuse_unsafe_public_text = real
    bundle, written = _load_yaml(world["bundle_path"]), {}
    supplied = {e["dest"] for kind in ("pages", "labs", "downloads") for e in bundle.get(kind) or []}
    for dirpath, dirnames, filenames in os.walk(world["target"]):
        dirnames[:] = [d for d in dirnames if d not in ("_site", "_state", ".quarto")]
        for name in filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), world["target"]).replace("\\", "/")
            if name.endswith(".qmd") and rel not in supplied:
                with io.open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    written[rel] = fh.read()
    problems = []
    if sorted(scanned) != sorted(written):
        problems.append("draft-plan scans %s and draft-produce writes %s" % (sorted(scanned), sorted(written)))
    problems += ["draft-plan scans other text for %s than draft-produce writes" % rel
                 for rel in sorted(set(scanned) & set(written)) if scanned[rel] != written[rel]]
    return problems


def _approval_name(world):
    return os.path.basename(world.get("approval_path") or "approval.yml")


def produce_step(world):
    return mirror_cli(["draft-produce", "--plan", os.path.basename(world["resolved_plan"]),
                       "--approval", _approval_name(world), "--bundle", "bundle.yml",
                       "--input-root", world["input_root"]])


def revise_step(world):
    return mirror_cli(["draft-revise", "--plan", os.path.basename(world["resolved_plan"]),
                       "--approval", _approval_name(world), "--bundle", "bundle.yml",
                       "--input-root", world["input_root"]])


def render_step(world, course_root=None):
    """draft-render through the real CLI: the LIVE approval is re-read from the world's input root."""
    return mirror_cli(["draft-render", "--course-root", course_root or world["target"],
                       "--input-root", world["input_root"], "--approval", _approval_name(world)])


_KILL_HARNESS = '''
import os, sys
sys.path.insert(0, os.path.join(%(mirror)r, "scripts"))
sys.dont_write_bytecode = True
import _authoring_runtime as art
import _course_draft as cd

SEAM = %(seam)r
_real_replace_directory = art._replace_directory_with_retry
_real_os_replace = os.replace


def _die(where):
    # HARD PROCESS DEATH: no exception, no except/finally, no atexit — the process simply stops,
    # exactly as a power loss or a killed terminal would stop it mid-swap.
    sys.stderr.write("KILLED AT %%s\\n" %% where)
    sys.stderr.flush()
    os._exit(137)


def _replace_dir(source, destination):
    if SEAM == "before_promotion" and str(destination).endswith("_site"):
        _die("before_promotion")
    result = _real_replace_directory(source, destination)
    if SEAM == "after_promotion" and str(destination).endswith("_site"):
        _die("after_promotion")
    return result


def _replace(src, dst):
    result = _real_os_replace(src, dst)
    if SEAM == "after_displacement" and str(dst).replace("\\\\", "/").endswith(
            "_state/course_draft/previous-site"):
        _die("after_displacement")
    return result


art._replace_directory_with_retry = _replace_dir
cd.art._replace_directory_with_retry = _replace_dir
os.replace = _replace
cd.os.replace = _replace
cd.render_draft(%(target)r, approval_path=%(approval)r, input_root=%(input_root)r,
                when="2026-08-06T16:00:00")
print("RENDER COMPLETED WITHOUT THE INJECTED KILL")
'''


def kill_during_rerender(world, seam):
    """Run a rerender in a SEPARATE PROCESS and terminate it with os._exit at a named lifecycle seam.

    This is real process death, not a caught exception: no except/finally block runs, no rollback
    executes, and whatever is on disk is exactly what a power loss would leave. Returns the completed
    subprocess so the caller can assert the kill actually happened."""
    mirror = mirror_root()
    script = _KILL_HARNESS % {"mirror": mirror, "seam": seam, "target": world["target"],
                              "approval": _approval_name(world),
                              "input_root": world["input_root"]}
    path = os.path.join(world["work"], "kill_%s.py" % seam)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(script)
    return subprocess.run([sys.executable, "-B", path], capture_output=True, text=True,
                          cwd=mirror, timeout=900)


_RECOVERY_KILL_HARNESS = '''
import os, sys
sys.path.insert(0, os.path.join(%(mirror)r, "scripts"))
sys.dont_write_bytecode = True
import _course_draft as cd

_real_append = cd._append_event


def _append(approval, root, name, run_id, **fields):
    # the terminal is written DURABLY first (tmp + os.replace inside the real append), and only then
    # is the process destroyed — so the next invocation sees a recorded terminal with the marker and
    # every other owned remnant still standing
    event = _real_append(approval, root, name, run_id, **fields)
    if name == cd.E_RERENDERED and "deterministic recovery" in str(fields.get("detail") or ""):
        sys.stderr.write("KILLED AFTER RECOVERY TERMINAL\\n")
        sys.stderr.flush()
        os._exit(137)
    return event


cd._append_event = _append
cd.render_draft(%(target)r, approval_path=%(approval)r, input_root=%(input_root)r,
                when="2026-08-06T17:00:00")
print("RECOVERY COMPLETED WITHOUT THE INJECTED KILL")
'''


def kill_during_recovery_settlement(world):
    """Run a rerender whose RECOVERY settles an already-promoted preview, and terminate it with
    os._exit the instant that recovery has durably appended its `rerendered` terminal — before it can
    remove the transaction marker or any other owned remnant.

    Real process death again: no except/finally, no cleanup. This is the seam that produces the
    "terminal recorded, remnants still standing" state, which the kernel must settle by cleanup alone
    rather than mistaking for one its lifecycle cannot produce."""
    mirror = mirror_root()
    script = _RECOVERY_KILL_HARNESS % {"mirror": mirror, "target": world["target"],
                                       "approval": _approval_name(world),
                                       "input_root": world["input_root"]}
    path = os.path.join(world["work"], "kill_recovery_terminal.py")
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(script)
    return subprocess.run([sys.executable, "-B", path], capture_output=True, text=True,
                          cwd=mirror, timeout=900)


_REVISION_KILL_HARNESS = '''
import os, sys
sys.path.insert(0, os.path.join(%(mirror)r, "scripts"))
sys.dont_write_bytecode = True
import _course_draft as cd

PREVIOUS = %(previous)r
_real_os_replace = os.replace


def _replace(src, dst):
    # the displacement move itself completes, and the process is then destroyed BEFORE the staged
    # revision can be promoted into the vacated target — the exact window this case is about
    result = _real_os_replace(src, dst)
    if os.path.normcase(os.path.abspath(str(dst))) == os.path.normcase(os.path.abspath(PREVIOUS)):
        sys.stderr.write("KILLED AFTER REVISION DISPLACEMENT\\n")
        sys.stderr.flush()
        os._exit(137)
    return result


os.replace = _replace
cd.os.replace = _replace
cd.revise_draft(%(plan)r, %(approval)r, %(bundle)r, %(input_root)r, when="2026-08-06T18:00:00")
print("REVISION COMPLETED WITHOUT THE INJECTED KILL")
'''


def kill_during_revision_swap(world):
    """Run a REVISION in a separate process and terminate it with os._exit the instant the good tree
    has been displaced to the sibling path and before the staged revision is promoted.

    Real process death, so no except/finally rollback runs: what is left is a target that does not
    exist and this approval's governed draft standing at the displaced path — the state in which the
    canonical-authority check must still refuse a cloned packet BEFORE anything is restored."""
    mirror = mirror_root()
    script = _REVISION_KILL_HARNESS % {
        "mirror": mirror, "previous": cd._previous_path(world["target"]),
        "plan": os.path.basename(world["resolved_plan"]), "approval": _approval_name(world),
        "bundle": "bundle.yml", "input_root": world["input_root"]}
    path = os.path.join(world["work"], "kill_revision_swap.py")
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(script)
    return subprocess.run([sys.executable, "-B", path], capture_output=True, text=True,
                          cwd=mirror, timeout=900)


def _lock_path(approval_id):
    return os.path.join(_mirror_ledger_dir(), "%s.yml.lock" % approval_id)


def clear_dead_lock(approval_id):
    """The DOCUMENTED human step after a crash: a dead run's lock is never auto-released, so a human
    reads it and removes it. Returns True when a lock was actually standing (the fail-closed posture
    the kernel promises), so the caller can assert that too."""
    path = _lock_path(approval_id)
    if not os.path.isfile(path):
        return False
    os.unlink(path)
    return True


def _mirror_ledger_dir():
    return os.path.join(mirror_root(), "_state", "course_draft", "approval_exercises")


def _ledger_events(approval_id):
    path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval_id)
    if not os.path.isfile(path):
        return None
    record = _load_yaml(path)
    return [e.get("event") for e in record.get("events") or []]


# =====================================================================================================
# THE SHARED POSITIVE ROUND-TRIP — one full plan -> approval -> (patched failure) -> produce -> preview
# =====================================================================================================
_ROUNDTRIP = {}


def roundtrip_world():
    if "error" in _ROUNDTRIP:
        raise AssertionError(_ROUNDTRIP["error"])
    if "world" in _ROUNDTRIP:
        return _ROUNDTRIP
    try:
        work = str(scratch.new_scratch_dir(prefix="cd-kernel-rt-"))
        world = build_world(work, units=2)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        # (a) a TECHNICAL failure after the boundary: the local preview raises once, in-process
        # against the mirror's own modules, so the attempt settles failed and the partial tree is gone.
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original = cd_m._render_tree

            def outage(course_root, forbidden_names=()):
                raise art_m.AuthoringRuntimeError("synthetic local-preview outage (validator-injected)")

            cd_m._render_tree = outage
            try:
                try:
                    cd_m.produce(os.path.basename(world["resolved_plan"]), _approval_name(world),
                                 "bundle.yml", world["input_root"], when="2026-08-06T12:00:00")
                    _ROUNDTRIP["failure"] = "the injected preview outage did not refuse"
                except art_m.AuthoringRuntimeError as exc:
                    _ROUNDTRIP["failure_message"] = str(exc)
            finally:
                cd_m._render_tree = original
        _ROUNDTRIP["target_after_failure"] = os.path.isdir(world["target"])
        _ROUNDTRIP["events_after_failure"] = _ledger_events(approval["approval_id"])
        # (b) the retry under the UNCHANGED approval succeeds, local preview included.
        proc = produce_step(world)
        if proc.returncode != 0:
            raise AssertionError("the retry under the unchanged approval refused: %s %s"
                                 % (proc.stdout[-1200:], proc.stderr[-1200:]))
        _ROUNDTRIP.update({"world": world, "approval": approval, "produce_stdout": proc.stdout})
    except AssertionError as exc:
        _ROUNDTRIP["error"] = str(exc)
        raise
    except Exception as exc:  # noqa: BLE001
        _ROUNDTRIP["error"] = "the shared round-trip could not be built: %s: %s" % (type(exc).__name__, exc)
        raise AssertionError(_ROUNDTRIP["error"])
    return _ROUNDTRIP


def discard_roundtrip():
    world = (_ROUNDTRIP.get("world") or {})
    work = world.get("work")
    if work:
        _force_writable(work)
        scratch.discard(work)


# =====================================================================================================
# CASES
# =====================================================================================================
@case("CD01", "an ordinary three-credit syllabus resolves the standing selections without profile ids")
def cd01():
    problems = []
    rt = roundtrip_world()
    plan_input = _load_yaml(os.path.join(rt["world"]["input_root"], "plan.yml"))
    for slot in ("site_presentation", "instructional_baseline", "production_scope"):
        if slot in plan_input:
            problems.append("the INPUT plan already carried %s; the case proves nothing" % slot)
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    site = resolved.get("site_presentation") or {}
    baseline = resolved.get("instructional_baseline") or {}
    if site.get("profile") != STANDING_PROFILE \
            or str(site.get("version")) != STANDING_VERSION \
            or site.get("resolution") != "standing_default":
        problems.append("the standing site presentation did not resolve to the current default: "
                        "%r@%r (%r)"
                        % (site.get("profile"), site.get("version"), site.get("resolution")))
    # course IDENTITY is deliberately NOT a standing default: artwork is never inherited
    if resolved.get("presentation_identity") is not None:
        problems.append("a course that selected no identity resolved one: %r"
                        % resolved.get("presentation_identity"))
    if baseline.get("profile") != "control_profile:course_draft_baseline" \
            or baseline.get("resolution") != "standing_default":
        problems.append("the standing instructional baseline did not resolve: %r" % baseline)
    scope = ((resolved.get("production_scope") or {}).get("default") or {})
    if scope.get("prose_words") != [2400, 4800] or scope.get("meaning_bearing_visuals") != [2, 5]:
        problems.append("the standard ranges did not resolve: %r" % scope)
    return problems


@case("CD02", "a hybrid syllabus adjusts VISIBLY with a reason; silent relaxation refuses")
def cd02():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd02-"))
    try:
        world = build_world(work, mode="hybrid_modifier")
        info = plan_step(world)
        resolved = _load_yaml(info["resolved_plan"])
        scope = ((resolved.get("production_scope") or {}).get("default") or {})
        if scope.get("prose_words") != [1200, 2800]:
            problems.append("the hybrid modifier did not adjust the prose range: %r" % scope)
        modifiers = ((resolved.get("instructional_baseline") or {}).get("modifiers") or [])
        if not modifiers or not str(modifiers[0].get("reason") or "").strip():
            problems.append("the adjustment carries no visible reason on the resolved plan")
        summary = io.open(info["approval_summary"], encoding="utf-8").read()
        # VISIBLE in ordinary language, with its reason and the adjusted numbers — and WITHOUT the
        # modifier id, which is a machine identifier the conversational intake never carries.
        if "two-hour hybrid / studio-supported delivery" not in summary or "1200" not in summary:
            problems.append("the adjustment is not visible in the approval summary in plain language")
        if str(modifiers[0].get("reason") or "").split(".")[0][:40] not in summary:
            problems.append("the adjustment's recorded reason is not shown to the human")
        if "hybrid_studio_supported" in summary:
            problems.append("the approval summary leaks the raw modifier id")

        # silent relaxation: same hybrid facts, NO modifier -> refuse
        world2 = build_world(os.path.join(work, "b"), mode="hybrid_modifier")
        plan2 = _load_yaml(os.path.join(world2["input_root"], "plan.yml"))
        plan2["instructional_baseline"]["modifiers"] = []
        _write_yaml(os.path.join(world2["input_root"], "plan.yml"), plan2)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world2["input_root"]])
        if proc.returncode == 0 or "hybrid_studio_supported" not in (proc.stderr + proc.stdout):
            problems.append("a hybrid plan with no recorded modifier did not refuse")

        # silent relaxation: standard facts, lowered scope, no modifier -> refuse
        world3 = build_world(os.path.join(work, "c"))
        plan3 = _load_yaml(os.path.join(world3["input_root"], "plan.yml"))
        plan3["production_scope"] = {"default": {"prose_words": [300, 600],
                                                 "meaning_bearing_visuals": [0, 1],
                                                 "worked_examples_floor": 0,
                                                 "worked_examples_target": 0,
                                                 "transfer_example_expected": False},
                                     "per_unit_exceptions": {}}
        _write_yaml(os.path.join(world3["input_root"], "plan.yml"), plan3)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world3["input_root"]])
        if proc.returncode == 0 or "SILENT WEAKENING" not in (proc.stderr + proc.stdout):
            problems.append("a lowered production scope with no modifier did not refuse as silent "
                            "weakening: %s" % (proc.stderr or proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD03", "the approval preview is complete, plain-language, and asks exactly ONE question")
def cd03():
    problems = []
    rt = roundtrip_world()
    summary = io.open(rt["world"]["approval_summary"], encoding="utf-8").read()
    required = ["## Course shape", "## What students will be able to do", "## Important constraints",
                "## Unit plan", "## How this plan was put together", "## Site presentation",
                "## Production targets", "## Adjustments", "## Sources and student access",
                "## Qualifications and unresolved items", "## Where the draft will be created",
                "## What this one approval covers", "## What this approval does not allow"]
    for heading in required:
        if heading not in summary:
            problems.append("the approval summary is missing %r" % heading)
    for needle, what in (("Delivery:", "the delivery form"),
                         ("standing selection", "resolution provenance in plain words"),
                         ("not yet checked", "the unverified-source qualification"),
                         ("openly available", "the verified-source access statement")):
        if needle not in summary:
            problems.append("the approval summary does not carry %s" % what)
    for needle, what in ((rt["world"]["target"], "the target root"),
                         ("code execution", "the local-preview posture"),
                         ("No publication, no deployment, no LMS updates, and no release.",
                          "the no-publication ceiling")):
        if str(needle) not in summary:
            problems.append("the approval summary does not carry %s" % what)
    if summary.count(cd.APPROVAL_QUESTION) != 1:
        problems.append("the one approval question does not appear exactly once")
    question_lines = [ln for ln in summary.splitlines() if ln.strip().endswith("?")]
    if len(question_lines) != 1:
        problems.append("the summary carries %d question lines; the normal experience has exactly one "
                        "meaningful authorization" % len(question_lines))
    if sep_check.scan_text(summary):
        problems.append("the summary carries machine/governance vocabulary: %s"
                        % sep_check.scan_text(summary)[:3])
    for token in ("template_profile:", "control_profile:", "sha256", "ledger", "grant"):
        if token in summary:
            problems.append("the plain-language summary leaks internal vocabulary %r" % token)
    return problems


@case("CD04", "decline/edit creates no approval and no production state; a template is not a decision")
def cd04():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd04-"))
    try:
        world = build_world(work)
        plan_step(world)
        # after the plan step: NOTHING under the mirror's course_draft state, no target
        if os.path.isdir(_mirror_ledger_dir()) and os.listdir(_mirror_ledger_dir()):
            pass  # other cases may already hold ledgers; the DECISIVE fact is the absence for THIS plan
        if os.path.isdir(world["target"]):
            problems.append("resolving a plan created the target")
        # the unfilled template is refused as an approval
        template = _load_yaml(world["approval_template"])
        findings = appr_check.validate_approval(template)
        if not findings:
            problems.append("the unfilled approval template validated as an approval")
        shutil.copy(world["approval_template"], os.path.join(world["input_root"], "approval.yml"))
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode == 0:
            problems.append("produce ran under the unfilled template")
        if os.path.isdir(world["target"]):
            problems.append("a refused produce created the target")
        template_id = str(template.get("approval_id"))
        if _ledger_events(template_id):
            problems.append("a refused template produced attempt-history state")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD05", "approval scope can never include publish/release/deploy/LMS/private/correctness/accessibility")
def cd05():
    problems = []
    clean = appr_check._clean_record()
    poisons = {
        "publication": dict(clean, grants_no_authority=dict(clean["grants_no_authority"], publication=True)),
        "release": dict(clean, grants_no_authority=dict(clean["grants_no_authority"], release_authority=True)),
        "deployment": dict(clean, grants_no_authority=dict(clean["grants_no_authority"], deployment=True)),
        "lms": dict(clean, grants_no_authority=dict(clean["grants_no_authority"], lms_write=True)),
        "private content": dict(clean, grants_no_authority=dict(clean["grants_no_authority"],
                                                                private_assessment_access=True)),
        "correctness": dict(clean, grants_no_authority=dict(clean["grants_no_authority"],
                                                            correctness_acceptance=True)),
        "accessibility": dict(clean, grants_no_authority=dict(clean["grants_no_authority"],
                                                              accessibility_signoff=True)),
        "widened scope": dict(clean, scope="publish_and_release"),
        "extra cover": dict(clean, covers=list(clean["covers"]) + ["publication"]),
        "capability claim": dict(clean, may_publish=True),
        "another plan's summary": dict(clean, summary_ref="approval_summary.bbbbbbbbbbbb.md"),
    }
    for label, record in poisons.items():
        if not appr_check.validate_approval(record):
            problems.append("an approval asserting %s authority was NOT refused" % label)
    for fixture in ("approval.grants_publication.bad.yml", "approval.recorder_is_approver.bad.yml",
                    "approval.template_unfilled.bad.yml"):
        record = _load_yaml(os.path.join(FIXTURES, fixture))
        if not appr_check.validate_approval(record):
            problems.append("committed bad approval fixture %s was NOT refused" % fixture)
    return problems


@case("CD06", "material plan/syllabus/target drift after approval refuses before any mutation")
def cd06():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd06-"))
    try:
        world = build_world(work)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        resolved_path = world["resolved_plan"]
        original = io.open(resolved_path, encoding="utf-8").read()

        # (a) plan edited after approval
        edited = _load_yaml(resolved_path)
        edited["units"][0]["title"] = "A quietly different unit"
        _write_yaml(resolved_path, edited)
        proc = produce_step(world)
        if proc.returncode == 0 or "MATERIAL DRIFT" not in (proc.stderr + proc.stdout):
            problems.append("an edited plan under the old approval did not refuse as material drift")
        if os.path.isdir(world["target"]):
            problems.append("drift refusal created the target")
        io.open(resolved_path, "w", encoding="utf-8", newline="\n").write(original)

        # (b) syllabus edited after approval
        syllabus = os.path.join(world["input_root"], "syllabus.standard_three_credit.md")
        syl_orig = io.open(syllabus, encoding="utf-8").read()
        io.open(syllabus, "a", encoding="utf-8", newline="\n").write("\nEdited after approval.\n")
        proc = produce_step(world)
        if proc.returncode == 0 or "SYLLABUS DRIFT" not in (proc.stderr + proc.stdout):
            problems.append("an edited syllabus under the old approval did not refuse as syllabus drift")
        io.open(syllabus, "w", encoding="utf-8", newline="\n").write(syl_orig)

        # (c) a re-targeted approval — poisoned IN PLACE at its digest-scoped path, which is exactly
        # what produce reads
        moved = dict(approval, target_root=os.path.join(work, "elsewhere").replace("\\", "/"))
        _write_yaml(world["approval_path"], moved)
        proc = produce_step(world)
        if proc.returncode == 0 or "one approval, one target" not in (proc.stderr + proc.stdout):
            problems.append("a re-targeted approval did not refuse")
        if _ledger_events(str(approval["approval_id"])):
            problems.append("drift refusals touched the attempt history")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD07", "failure before promotion retries approval-free; matching success is idempotent")
def cd07():
    problems = []
    rt = roundtrip_world()
    if rt.get("failure"):
        problems.append(rt["failure"])
    if "outage" not in str(rt.get("failure_message") or ""):
        problems.append("the injected failure surfaced as %r" % rt.get("failure_message"))
    if rt.get("target_after_failure"):
        problems.append("a failed attempt left a partial draft tree behind")
    if rt.get("events_after_failure") != ["attempt_started", "attempt_failed"]:
        problems.append("after the failure the attempt history reads %r, not "
                        "[attempt_started, attempt_failed]" % rt.get("events_after_failure"))
    # the retry already succeeded inside roundtrip_world(); now the SAME approval again -> recognized
    proc = produce_step(rt["world"])
    if proc.returncode != 0 or "ALREADY CREATED" not in proc.stdout:
        problems.append("a matching rerun was not recognized idempotently: %s"
                        % (proc.stdout + proc.stderr)[-400:])
    events = _ledger_events(str(rt["approval"]["approval_id"]))
    expected = ["attempt_started", "attempt_failed", "attempt_started", "produced",
                "recognized_prior_success"]
    if events != expected:
        problems.append("the attempt history reads %r, not %r" % (events, expected))
    return problems


@case("CD08", "the committed rich QMD fixture stages BYTE-IDENTICAL — no substantive rewriting")
def cd08():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd08-"))
    try:
        world = build_world(work, units=1)
        plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
        plan["units"] = [{"unit_id": "unit-01", "title": "Sampling variability",
                          "topics": ["sampling distributions"], "families": ["weekly_notes"],
                          "exception": {"kind": "orientation",
                                        "reason": "a single showcase unit staged from the committed "
                                                  "fixture; the fixture page is deliberately compact",
                                        "adjusted": {"prose_words": [300, 4800],
                                                     "meaning_bearing_visuals": [2, 5]}}}]
        plan["syllabus_facts"]["calendar"]["unit_count"] = 1
        _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
        plan_step(world)
        approve_step(world)
        fixture_page = os.path.join(FIXTURES, "bundle", "content", "unit-01-sampling-variability.qmd")
        fixture_bytes = open(fixture_page, "rb").read()
        broot = os.path.join(world["input_root"], "bundle")
        os.makedirs(broot, exist_ok=True)
        shutil.copy(fixture_page, os.path.join(broot, "unit-01.qmd"))
        assets = []
        for name in ("sample-histogram", "means-distribution", "spread-vs-n"):
            src = os.path.join(FIXTURES, "bundle", "content", "assets", "%s.svg" % name)
            shutil.copy(src, os.path.join(broot, "%s.svg" % name))
            assets.append({"unit_id": "unit-01", "dest": "assets/figures/unit-01/%s.svg" % name,
                           "source": "bundle/%s.svg" % name,
                           "sha256": cd.file_digest(os.path.join(broot, "%s.svg" % name)),
                           "alt_text": "A synthetic figure (%s)." % name,
                           "caption": "Synthetic figure %s" % name,
                           "purpose": "Carries the %s idea for this staged showcase unit." % name})
        clean_manifest = _load_yaml(os.path.join(FIXTURES, "bundle", "bundle.clean.yml"))
        manifest = {"schema_type": "course_draft_bundle", "bundle_id": "cdb-cd08",
                    "plan_ref": os.path.basename(world["resolved_plan"]),
                    "plan_digest": world["plan_digest"], "bundle_root": "bundle",
                    "pages": [dict(clean_manifest["pages"][0], source="bundle/unit-01.qmd",
                                   dest="notes/unit-01.qmd")],
                    "assets": assets}
        # the fixture page references the canonical asset names, which the assets above keep
        _write_yaml(os.path.join(world["input_root"], "bundle.yml"), manifest)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the rich-fixture produce refused: %s" % (proc.stderr + proc.stdout)[-800:])
            return problems
        staged = open(os.path.join(world["target"], "notes", "unit-01.qmd"), "rb").read()
        if staged != fixture_bytes:
            problems.append("the staged page is not byte-identical to the authored fixture")
        text = staged.decode("utf-8")
        for marker, what in (("### A transfer of the same idea", "a nested H3"),
                             ("$$", "display math"),
                             ("| Term | What it means here |", "a table"),
                             ("::: {.callout-note}", "a callout"),
                             ("(../syllabus.qmd)", "an internal link")):
            if marker not in text:
                problems.append("the staged page lost %s" % what)
        if len(bundle_check.page_image_targets(text)) != 3:
            problems.append("the staged page does not reference exactly three figures")
        for name in ("sample-histogram", "means-distribution", "spread-vs-n"):
            if not os.path.isfile(os.path.join(world["target"], "assets", "figures", "unit-01",
                                               "%s.svg" % name)):
                problems.append("staged figure %s.svg is missing" % name)
        if not os.path.isfile(os.path.join(world["target"], "_site", "notes", "unit-01.html")):
            problems.append("the local preview was not rendered")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD09", "malicious/invalid bundles refuse BEFORE any target or lifecycle-state mutation")
def cd09():
    problems = []
    for fixture in ("bundle.traversal.bad.yml", "bundle.hash_mismatch.bad.yml",
                    "bundle.missing_asset.bad.yml", "bundle.remote_embed.bad.yml",
                    "bundle.front_matter.bad.yml"):
        manifest = bundle_check.load_manifest(os.path.join(FIXTURES, "bundle", fixture))
        if not bundle_check.validate_bundle(manifest, input_root=FIXTURES):
            problems.append("committed bad bundle fixture %s was NOT refused" % fixture)
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd09-"))
    try:
        world = build_world(work)
        plan_step(world)
        approval = approve_step(world)
        manifest = bundle_step(world)
        def _stray(_manifest):
            with io.open(os.path.join(world["input_root"], "bundle", "stray.txt"), "w",
                         encoding="utf-8") as fh:
                fh.write("stray")

        degradations = {
            "traversal": lambda m: m["pages"][0].update(source="../../escape.qmd"),
            "absolute path": lambda m: m["pages"][0].update(source="C:/Windows/notepad.qmd"),
            "hash mismatch": lambda m: m["pages"][0].update(sha256="0" * 64),
            "duplicate destination": lambda m: m["assets"][1].update(dest=m["assets"][0]["dest"]),
            "missing alt text": lambda m: m["assets"][0].update(alt_text=""),
            "unaccounted extra file": _stray,
            "foreign plan digest": lambda m: m.update(plan_digest="f" * 64),
        }
        for label, poison in degradations.items():
            fresh = _load_yaml(world["bundle_path"])
            poison(fresh)
            _write_yaml(world["bundle_path"], fresh)
            proc = produce_step(world)
            stray = os.path.join(world["input_root"], "bundle", "stray.txt")
            if os.path.isfile(stray):
                os.unlink(stray)
            if proc.returncode == 0:
                problems.append("a %s bundle did not refuse" % label)
            if os.path.isdir(world["target"]):
                problems.append("a %s bundle mutated the target" % label)
            if _ledger_events(str(approval["approval_id"])):
                problems.append("a %s bundle touched the attempt history" % label)
        _write_yaml(world["bundle_path"], manifest)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD10", "the site presentation materially changes emitted bytes; a no-labs course has no Labs chrome")
def cd10():
    problems = []
    rt = roundtrip_world()
    target = rt["world"]["target"]
    qcfg_text = io.open(os.path.join(target, "_quarto.yml"), encoding="utf-8").read()
    qcfg = yaml.safe_load(qcfg_text)
    # the roundtrip world resolves the STANDING presentation, whichever epoch is current
    resolved_rt = _load_yaml(rt["world"]["resolved_plan"])
    css_rel = _staged_css_rel(resolved_rt)
    if qcfg["format"]["html"]["css"] != css_rel:
        problems.append("_quarto.yml does not bind the presentation stylesheet")
    repo_css = open(os.path.join(ROOT, *_repo_css_rel(resolved_rt).split("/")), "rb").read()
    staged_css = open(os.path.join(target, *css_rel.split("/")), "rb").read()
    if staged_css != repo_css:
        problems.append("the staged stylesheet is not the repository-owned asset, byte for byte")
    # this world selects NO identity, so the shell falls back to its text hero rather than borrowing art
    if "course-hero" not in io.open(os.path.join(target, "index.qmd"), encoding="utf-8").read():
        problems.append("the landing page carries no hero structure")
    landing_html = io.open(os.path.join(target, "_site", "index.html"), encoding="utf-8",
                           errors="replace").read()
    if "course-hero" not in landing_html or css_rel.rsplit("/", 1)[-1] not in landing_html:
        problems.append("the rendered landing page does not carry the presentation's structure and CSS")
    # no Labs chrome anywhere for a no-labs course
    if "Labs" in qcfg_text or os.path.isdir(os.path.join(target, "labs")):
        problems.append("a no-labs course carries Labs navigation or scaffold in the staged tree")
    site_dir = os.path.join(target, "_site")
    for dirpath, _dirnames, filenames in os.walk(site_dir):
        for name in filenames:
            if name.endswith(".html"):
                text = io.open(os.path.join(dirpath, name), encoding="utf-8", errors="replace").read()
                if ">Labs<" in text:
                    problems.append("rendered navigation carries a Labs section for a no-labs course")
                    break
    # a DIFFERENT presentation materially changes the emitted config (pure-seam comparison)
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    index = cd._profile_index(ROOT)
    _path, site_record, _sha = cd._resolve_pin(index, resolved["site_presentation"]["profile"],
                                               resolved["site_presentation"]["version"],
                                               "site_presentation")
    pres = cd._presentation(site_record, ROOT)
    families = ["weekly_notes"]
    unit_pages = [("notes/unit-01.qmd", "Unit one")]
    baseline_cfg = cd._quarto_config(resolved, pres, families, unit_pages)
    import copy
    alt = copy.deepcopy(pres)
    alt["theme_base"] = "journal"
    alt["footer"] = {"style": "single", "text": "An alternate synthetic footer for the comparison."}
    alt["navbar"]["pinned"] = False
    alt_cfg = cd._quarto_config(resolved, alt, families, unit_pages)
    if baseline_cfg == alt_cfg:
        problems.append("a different presentation profile did not change the emitted _quarto.yml")
    if alt_cfg["format"]["html"]["theme"] != "journal" \
            or alt_cfg["website"]["navbar"]["pinned"] is not False:
        problems.append("the alternate presentation's values did not reach the emitted config")
    # The conditional-labs entry appears ONLY with a labs family. WHERE it appears is the profile's
    # choice — 0.3.0 put Labs in the navbar as well, 0.4.0 keeps the masthead fixed and carries Labs in
    # the sidebar alone — so the family-driven rule is asserted over the whole emitted config, and the
    # navbar is asserted separately against what this profile actually declares.
    def _labs_anywhere(config):
        website = config.get("website") or {}
        navbar = [e for e in ((website.get("navbar") or {}).get("left") or [])
                  if str(e.get("text")) == "Labs"]
        sidebar = [e for e in ((website.get("sidebar") or {}).get("contents") or [])
                   if str(e.get("text")) == "Labs" or str(e.get("section")) == "Labs"]
        return navbar, sidebar

    labs_cfg = cd._quarto_config(resolved, pres, ["weekly_notes", "labs"], unit_pages)
    labs_nav, labs_side = _labs_anywhere(labs_cfg)
    if not labs_nav and not labs_side:
        problems.append("a labs-bearing family list did not surface the conditional Labs section "
                        "(the conditional rule is not family-driven)")
    declares_labs_in_navbar = any(str(e.get("section")) == "labs"
                                  for e in ((pres.get("navbar") or {}).get("sections") or []))
    if bool(labs_nav) != declares_labs_in_navbar:
        problems.append("the emitted navbar %s a Labs entry while the profile %s one"
                        % ("carries" if labs_nav else "carries no",
                           "declares" if declares_labs_in_navbar else "declares none"))
    bare_nav, bare_side = _labs_anywhere(baseline_cfg)
    if bare_nav or bare_side:
        problems.append("the no-labs config carries Labs navigation")
    return problems


@case("CD11", "a real-course plan cannot select the generated-draft or synthetic fixture profiles")
def cd11():
    problems = []
    record = _load_yaml(os.path.join(FIXTURES, "plan.synthetic_profile.bad.yml"))
    findings = plan_check.validate_plan(record)
    if not any("generated-draft" in f or "synthetic" in f.lower() for f in findings):
        problems.append("the committed forbidden-profile plan fixture was not refused by the checker")
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd11-"))
    try:
        world = build_world(work)
        plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
        plan["instructional_baseline"] = {
            "profile": "control_profile:authoring_weekly_course_page_v3_generated_draft",
            "version": "0.1.0", "resolution": "plan_override", "modifiers": []}
        _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world["input_root"]])
        if proc.returncode == 0:
            problems.append("draft-plan accepted the generated-draft control profile")
        if os.path.isdir(world["target"]):
            problems.append("the refusal mutated the target")
        plan["instructional_baseline"] = None
        plan.pop("instructional_baseline")
        plan["site_presentation"] = {
            "profile": "template_profile:page_anatomy_rich_course_notes_labs",
            "version": "0.1.0", "resolution": "plan_override"}
        _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world["input_root"]])
        if proc.returncode == 0:
            problems.append("draft-plan accepted the synthetic rich-course-notes-labs anatomy")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD12", "output below its approved production scope refuses; never reported clean")
def cd12():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd12-"))
    try:
        world = build_world(work)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world, short_pages=True)  # well below the 2400-word floor
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0:
            problems.append("an under-scope bundle produced a draft")
        if "BELOW ITS APPROVED PRODUCTION SCOPE" not in out:
            problems.append("the refusal does not name the production-scope shortfall: %s" % out[-400:])
        if "repair" not in out.lower():
            problems.append("the refusal does not invite repair under the same approval")
        if os.path.isdir(world["target"]):
            problems.append("the under-scope refusal created the target")
        if _ledger_events(str(approval["approval_id"])):
            problems.append("the under-scope refusal touched the attempt history")
        # a single under-floor visual count refuses too
        bundle_step(world, figures=1)
        proc = produce_step(world)
        if proc.returncode == 0 or "visual" not in (proc.stderr + proc.stdout):
            problems.append("an under-floor visual count did not refuse")
    finally:
        _force_writable(work)
        scratch.discard(work)
    # a worked-example count below an approved (exception-raised) floor refuses too
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd12b-"))
    try:
        world = build_world(work, units=1)
        plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
        plan["units"][0]["exception"] = {
            "kind": "capstone",
            "reason": "the capstone unit is planned around two independent complete worked examples",
            "adjusted": {"worked_examples_floor": 2}}
        plan["syllabus_facts"]["calendar"]["unit_count"] = 1
        _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
        plan_step(world)
        approve_step(world)
        bundle_step(world)  # the synthetic page carries exactly ONE worked-example section
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "worked example" not in out:
            problems.append("an under-floor worked-example count did not refuse: %s" % out[-300:])
        if os.path.isdir(world["target"]):
            problems.append("the worked-example refusal created the target")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD13", "no machine/governance terminology on any student-visible surface; a planted page refuses")
def cd13():
    problems = []
    rt = roundtrip_world()
    target = rt["world"]["target"]
    approval = rt["approval"]
    names = (str(approval.get("approved_by")), str(approval.get("recorded_by")))
    hits = sep_check.validate_tree(target, forbidden_names=names, include_rendered=True)
    if hits:
        problems.append("the produced draft carries governance vocabulary: %s" % hits[:5])
    for rel in ("index.qmd", "syllabus.qmd", os.path.join("notes", "unit-01.qmd")):
        text = io.open(os.path.join(target, rel), encoding="utf-8").read()
        for needle in ("AW-2", "model_drafted", "cpg-", "cda-", "_state/", approval["approved_by"]):
            if needle in text:
                problems.append("%s carries %r" % (rel, needle))
    # a planted page refuses before staging
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd13-"))
    try:
        world = build_world(work)
        plan_step(world)
        approve_step(world)

        def plant(unit_id, text):
            if unit_id == "unit-01":
                return text.replace("## Where this goes next",
                                    "This AW-2 draft candidate was model_drafted_under_grant.\n\n"
                                    "## Where this goes next")
            return text

        bundle_step(world, page_mutate=plant)
        proc = produce_step(world)
        if proc.returncode == 0:
            problems.append("a page planted with governance vocabulary staged")
        if os.path.isdir(world["target"]):
            problems.append("the planted page mutated the target")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD14", "a genuine receipt rerenders with --no-execute; a fabricated receipt or drift refuses")
def cd14():
    problems = []
    rt = roundtrip_world()
    world = rt["world"]
    target = world["target"]
    # (a) genuine rerender under the unchanged approval
    proc = render_step(world, target)
    if proc.returncode != 0:
        problems.append("a genuine receipt did not rerender: %s" % (proc.stderr + proc.stdout)[-500:])
    evidence = _load_yaml(os.path.join(target, "_state", "course_draft", "local_render_evidence.yml"))
    if "--no-execute" not in str(evidence.get("command")) or evidence.get("code_execution") != "disabled":
        problems.append("the render evidence does not record the disabled-execution posture")
    receipt_path = os.path.join(target, "_state", "course_draft", "production_receipt.yml")
    receipt_bytes = open(receipt_path, "rb").read()
    # (b) a fabricated receipt refuses
    fabricated = _load_yaml(receipt_path)
    fabricated["course"] = "A course this approval never covered"
    _write_yaml(receipt_path, fabricated)
    proc = produce_fab = render_step(world, target)
    # asserted on the history-corroboration refusal itself, not on which seam raises it: the receipt
    # is now corroborated against the recorded receipt_sha256 BEFORE its authority binding is
    # believed, so an edited receipt is caught there rather than by the later produced-tree verifier
    # (CD42 regresses that the early seam is the one that fires)
    if produce_fab.returncode == 0 \
            or "does not hash to the one this approval's history recorded" not in (proc.stderr + proc.stdout):
        problems.append("a fabricated receipt rerendered: %s" % (proc.stderr + proc.stdout)[-300:])
    open(receipt_path, "wb").write(receipt_bytes)
    # (c) source drift refuses
    page = os.path.join(target, "notes", "unit-01.qmd")
    page_bytes = open(page, "rb").read()
    io.open(page, "a", encoding="utf-8", newline="\n").write("\nEdited after production.\n")
    proc = render_step(world, target)
    if proc.returncode == 0 or "no longer matches its production receipt" not in (proc.stderr + proc.stdout):
        problems.append("a drifted source rerendered: %s" % (proc.stderr + proc.stdout)[-300:])
    open(page, "wb").write(page_bytes)
    # the tree still rerenders after byte-restoration
    proc = render_step(world, target)
    if proc.returncode != 0:
        problems.append("the byte-restored draft no longer rerenders: %s"
                        % (proc.stderr + proc.stdout)[-300:])
    return problems


@case("CD15", "the protected historical Course Production state is byte-identical afterwards")
def cd15():
    # recorded at main() start; compared at main() end. Here: the namespaces stay disjoint.
    problems = []
    if cd.LEDGER_DIRNAME.replace("\\", "/").startswith("_state/authoring_production"):
        problems.append("the Course Draft attempt history shares the AW-2 ledger namespace")
    grant_ledgers = os.path.join(ROOT, "_state", "authoring_production", "grant_exercises")
    if os.path.isdir(grant_ledgers):
        for name in os.listdir(grant_ledgers):
            if name.startswith("cda-"):
                problems.append("a Course Draft approval reached the AW-2 grant-exercise namespace: %s" % name)
    return problems


@case("CD17", "a manifest destination can never leave the approved target tree")
def cd17():
    problems = []
    clean = bundle_check.load_manifest(os.path.join(FIXTURES, "bundle", "bundle.clean.yml"))
    escapes = ("assets/figures/unit-01/../../../../evil/logo.png",
               "assets/figures/unit-01/./../../escape.svg",
               "/etc/evil.svg", "C:/Windows/evil.png", "//server/share/evil.svg")
    import copy
    for dest in escapes:
        poisoned = copy.deepcopy(clean)
        poisoned["assets"][0]["dest"] = dest
        findings = bundle_check.validate_bundle(poisoned, input_root=FIXTURES)
        if not findings:
            problems.append("an asset destination %r was NOT refused" % dest)
        poisoned_page = copy.deepcopy(clean)
        poisoned_page["pages"][0]["dest"] = dest
        if not bundle_check.validate_bundle(poisoned_page, input_root=FIXTURES):
            problems.append("a page destination %r was NOT refused" % dest)
    # and a unit id that would claim a compiler-owned route
    reserved = copy.deepcopy(clean)
    reserved["pages"][0]["unit_id"] = "index"
    reserved["pages"][0]["dest"] = "notes/index.qmd"
    if not bundle_check.validate_bundle(reserved, input_root=FIXTURES):
        problems.append("a unit id colliding with the notes index was NOT refused")
    # the presentation's own staged_as is measured the same way
    index = cd._profile_index(ROOT)
    _path, record, _sha = cd._resolve_pin(index, "template_profile:site_layout_course_site_standard",
                                          "0.2.0", "site_presentation")
    import copy as _copy
    poisoned_profile = _copy.deepcopy(record)
    poisoned_profile["site_presentation"]["css_asset"]["staged_as"] = "../../escape.css"
    try:
        cd._presentation(poisoned_profile, ROOT)
        problems.append("a traversing css staged_as was NOT refused")
    except Exception as exc:  # noqa: BLE001
        if "outside" not in str(exc) and "traversing" not in str(exc):
            problems.append("the traversing css staged_as refusal reads %r" % str(exc)[:120])
    return problems


@case("CD18", "reference-style links, autolinks, and active SVG content are refused; code fences are admitted")
def cd18():
    problems = []
    page = io.open(os.path.join(FIXTURES, "bundle", "content",
                                "unit-01-sampling-variability.qmd"), encoding="utf-8").read()
    if bundle_check.scan_page_text(page):
        problems.append("the committed clean page was rejected: %s"
                        % bundle_check.scan_page_text(page)[:2])
    evasions = {
        "reference image": page + "\n![Sampling histogram][fig1]\n\n[fig1]: https://tracker.example/b.png\n",
        "reference link": page + "\n[click me][x]\n\n[x]: javascript:alert(1)\n",
        "autolink": page + "\n<javascript:alert(1)>\n",
        "remote autolink": page + "\n<https://tracker.example/beacon.png>\n",
    }
    for label, text in evasions.items():
        if not bundle_check.scan_page_text(text):
            problems.append("a %s was NOT refused by the grammar scan" % label)
    # a plain fenced code block — including tag-shaped output — is ADMITTED, as the grammar promises
    with_code = page + ("\n## Shown code\n\n```r\nglimpse(commutes)\n# A tibble: 25 x 2\n"
                        "#   minutes <dbl>  line <chr>\n```\n")
    findings = bundle_check.scan_page_text(with_code)
    if findings:
        problems.append("a plain fenced code block with tag-shaped output was refused: %s" % findings[:2])
    executable = page + "\n```{r}\nplot(x)\n```\n"
    if not bundle_check.scan_page_text(executable):
        problems.append("an executable brace-form cell was NOT refused")
    enabling = page + "\n```r\n#| eval: true\nplot(x)\n```\n"
    if not bundle_check.scan_page_text(enabling):
        problems.append("an execution-enabling cell option was NOT refused")
    # SVG: an entity-encoded scheme inside an anchor is refused
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd18-"))
    try:
        os.makedirs(os.path.join(work, "bundle"), exist_ok=True)
        evil = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>t</title>'
                '<desc>d</desc><a href="&#106;avascript:alert(1)"><rect width="4" height="4"/></a>'
                '</svg>\n')
        rel = "bundle/evil.svg"
        with io.open(os.path.join(work, *rel.split("/")), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(evil)
        manifest = {"schema_type": "course_draft_bundle", "bundle_id": "cdb-cd18",
                    "plan_ref": "p.yml", "plan_digest": "a" * 64,
                    "pages": [{"unit_id": "unit-01", "dest": "notes/unit-01.qmd",
                               "source": "bundle/evil.svg", "sha256": cd.file_digest(
                                   os.path.join(work, *rel.split("/"))),
                               "title": "x", "role_evidence": {r: "x" for r in
                                                               bundle_check.REQUIRED_ROLES}}],
                    "assets": [{"unit_id": "unit-01", "dest": "assets/figures/unit-01/evil.svg",
                                "source": rel,
                                "sha256": cd.file_digest(os.path.join(work, *rel.split("/"))),
                                "alt_text": "x", "caption": "y"}]}
        findings = bundle_check.validate_bundle(manifest, input_root=work)
        if not any("active or external SVG content" in f for f in findings):
            problems.append("an entity-encoded scheme inside an SVG anchor was NOT refused: %s"
                            % findings[:3])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD19", "the governance scan sees through markdown splitting, and SVG text is student-visible")
def cd19():
    problems = []
    splits = {
        "split label": "This page was model_*drafted*_under_grant by the assistant.",
        "entity split": "The approver was Casey&#32;Human&#32;Owner.",
        "emphasis split": "Recorded in _st*a*te/course_draft/receipt.yml",
    }
    for label, text in splits.items():
        if not sep_check.scan_text(text, forbidden_names=("Casey Human Owner",)):
            problems.append("a %r evasion was NOT caught by the governance scan" % label)
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd19-"))
    try:
        os.makedirs(os.path.join(work, "notes"), exist_ok=True)
        with io.open(os.path.join(work, "notes", "unit-01.qmd"), "w", encoding="utf-8",
                     newline="\n") as fh:
            fh.write("# Clean page\n\nOrdinary teaching prose.\n")
        with io.open(os.path.join(work, "figure.svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write('<svg xmlns="http://www.w3.org/2000/svg"><title>Approved by Casey Human Owner'
                     '</title><text>drafted under grant cpg-2026-08-05-demo-001</text></svg>\n')
        hits = sep_check.validate_tree(work, forbidden_names=("Casey Human Owner",))
        if not hits:
            problems.append("a staged SVG carrying an approver name and a grant id was NOT scanned")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD20", "a LOST draft tree is reconstructed byte-identically under the same approval; a moved copy does not rerender")
def cd20():
    problems = []
    rt = roundtrip_world()
    world, approval = rt["world"], rt["approval"]
    target = world["target"]
    moved = target + "-moved"
    prior_source = None
    record = _load_yaml(os.path.join(_mirror_ledger_dir(), "%s.yml" % approval["approval_id"]))
    for event in record.get("events") or []:
        if event.get("event") == "produced":
            prior_source = event.get("source_digest")
    _force_writable(target)
    shutil.move(target, moved)
    try:
        # a rerender of the MOVED copy refuses: the receipt records where it was produced
        proc = render_step(world, moved)
        if proc.returncode == 0 or "course_root" not in (proc.stderr + proc.stdout):
            problems.append("a moved draft rerendered: %s" % (proc.stderr + proc.stdout)[-300:])
        # EXACT RECOVERY: the same inputs reconstruct the lost tree under the unchanged approval
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode != 0:
            problems.append("exact recovery of the lost tree refused: %s" % out[-500:])
            return problems
        if not os.path.isdir(target):
            problems.append("recovery reported success but recreated no target")
            return problems
        events_record = _load_yaml(os.path.join(_mirror_ledger_dir(),
                                                "%s.yml" % approval["approval_id"]))
        produced = [e for e in events_record.get("events") or [] if e.get("event") == "produced"]
        if not produced or produced[-1].get("mode") != "recovery":
            problems.append("the recovery was not recorded as a recovery-mode production: %r"
                            % [(e.get("event"), e.get("mode")) for e in
                               events_record.get("events") or []])
        if prior_source and produced and produced[-1].get("source_digest") != prior_source:
            problems.append("the recovered tree's source digest differs from the recorded draft — "
                            "recovery must be byte-identical")
        findings = cd.verify_ledger(events_record, approval)
        if findings:
            problems.append("the attempt history no longer verifies after recovery: %s" % findings[:2])
        # the recovered tree rerenders as the approval's current draft
        proc = render_step(world, target)
        if proc.returncode != 0:
            problems.append("the recovered tree does not rerender: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        # and a NON-exact rebuild refuses: revise the bundle, delete the tree, try to re-produce
        _force_writable(target)
        shutil.rmtree(target)
        page = os.path.join(world["input_root"], "bundle", "page-unit-01.qmd")
        text = io.open(page, encoding="utf-8").read()
        io.open(page, "w", encoding="utf-8", newline="\n").write(
            text + "\nOne materially revised closing sentence for the recovery-mismatch case.\n")
        manifest = _load_yaml(world["bundle_path"])
        for row in manifest["pages"]:
            if row["unit_id"] == "unit-01":
                row["sha256"] = cd.file_digest(page)
        _write_yaml(world["bundle_path"], manifest)
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "RECOVERY MISMATCH" not in out:
            problems.append("a non-exact rebuild after target loss did not refuse: %s" % out[-300:])
        if os.path.isdir(target):
            problems.append("the refused non-exact rebuild left a tree at the target")
        # restore: exact bundle back, then exact recovery again so later cases see the draft
        io.open(page, "w", encoding="utf-8", newline="\n").write(text)
        for row in manifest["pages"]:
            if row["unit_id"] == "unit-01":
                row["sha256"] = cd.file_digest(page)
        _write_yaml(world["bundle_path"], manifest)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the byte-restored recovery refused: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        if not os.path.isdir(target) and os.path.isdir(moved):
            shutil.move(moved, target)
        elif os.path.isdir(moved):
            _force_writable(moved)
            shutil.rmtree(moved, ignore_errors=True)
    return problems


@case("CD21", "an edited private record or a missing approval summary refuses")
def cd21():
    problems = []
    rt = roundtrip_world()
    world = rt["world"]
    target = world["target"]
    state = os.path.join(target, "_state", "course_draft")
    plan_copy = os.path.join(state, "approved_plan.yml")
    original = open(plan_copy, "rb").read()
    edited = _load_yaml(plan_copy)
    edited["course"]["title"] = "A quietly different course"
    _write_yaml(plan_copy, edited)
    try:
        proc = render_step(world, target)
        if proc.returncode == 0 or "private governed records" not in (proc.stderr + proc.stdout):
            problems.append("an edited private plan copy still rerendered: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        proc = produce_step(world)
        if proc.returncode == 0 or "does not verify as this approval's produced draft" not in (
                proc.stderr + proc.stdout):
            problems.append("an edited private record was recognized as a matching prior success")
    finally:
        open(plan_copy, "wb").write(original)
    # a missing approval summary removes the binding, so it refuses
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd21-"))
    try:
        world2 = build_world(work)
        plan_step(world2)
        approve_step(world2)
        bundle_step(world2)
        os.unlink(world2["approval_summary"])
        proc = produce_step(world2)
        if proc.returncode == 0 or "summary" not in (proc.stderr + proc.stdout):
            problems.append("a missing approval summary did not refuse: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD22", "the owner-decision record is owned by a checker and bound two ways to its profiles")
def cd22():
    problems = []
    decision_path = os.path.join(ROOT, "decisions", "authoring", "course_draft_kernel_v02.yml")
    decision = _load_yaml(decision_path)
    findings = plan_check.validate_owner_decision(decision, root=ROOT)
    if findings:
        problems.append("the committed owner decision does not validate: %s" % findings[:3])
    for pid, version in (("template_profile:site_layout_course_site_standard", "0.2.0"),
                         ("control_profile:course_draft_baseline", "0.2.0")):
        rel, record = plan_check._profile_record(ROOT, pid)
        if record is None:
            problems.append("%s does not resolve" % pid)
            continue
        if str(record.get("selection_decision_ref") or "") \
                != "decisions/authoring/course_draft_kernel_v02.yml":
            problems.append("%s does not name the decision record back" % rel)
        if str(record.get("version")) != version:
            problems.append("%s is at version %r, not the pinned %s" % (rel, record.get("version"),
                                                                        version))
    degraded = dict(decision, decision_maker="the course draft kernel")
    if not plan_check.validate_owner_decision(degraded, root=ROOT):
        problems.append("a non-human decider on the owner decision was not refused")
    # and the AW-2 runbook records its own scoping machine-readably AND enforcedly
    aw2 = _load_yaml(os.path.join(ROOT, "runbooks", "authoring", "produce_course_draft.yml"))
    scoping = aw2.get("succeeded_on_the_normal_path_by") or {}
    if scoping.get("runbook") != "runbook:authoring:course_draft":
        problems.append("the AW-2 runbook records no machine-readable scoping to the normal path")
    if aw2.get("selection_scope") != "synthetic_fixture_only":
        problems.append("the AW-2 runbook carries no enforced selection_scope — the resolver gate "
                        "keys on it, so its absence reopens ordinary selection")
    if aw2.get("lifecycle") != "active" or aw2.get("runnable") is not True:
        problems.append("the AW-2 runbook was withdrawn rather than scoped; its historical grants and "
                        "synthetic fixtures still need it")
    return problems


@case("CD16", "no deciding path: source inspection, seam signature, CLI surface, template refusal")
def cd16():
    problems = []
    # (a) no module-level function whose name claims to decide/mint/sign an approval
    verb = re.compile(r"^(issue|mint|forge|sign|self_issue|authorize|approve|decide|grant|adjudicate)",
                      re.I)
    for name, obj in vars(cd).items():
        if callable(obj) and not isinstance(obj, type) \
                and getattr(obj, "__module__", "") == "_course_draft" and verb.match(name):
            problems.append("_course_draft exposes a deciding-shaped callable: %s" % name)
    # (b) the produce seam has no root/ledger_root parameter
    params = set(inspect.signature(cd.produce).parameters)
    if params & {"root", "ledger_root"}:
        problems.append("produce() exposes a replay-shaped root parameter")
    if not {"plan_path", "approval_path", "bundle_path", "input_root"} <= params:
        problems.append("produce() lost its bounded parameter surface: %s" % sorted(params))
    # (c) the CLI exposes no ledger-root override on the draft subcommands
    parser = authoring_cli.parser()
    sub = next(a for a in parser._actions
               if isinstance(a, __import__("argparse")._SubParsersAction))
    for command in ("draft-plan", "draft-approve", "draft-produce", "draft-revise", "draft-render"):
        flags = [s for action in sub.choices[command]._actions for s in action.option_strings]
        for banned in ("--root", "--ledger-root", "--ledger_root"):
            if banned in flags:
                problems.append("%s exposes %s" % (command, banned))
    # the recording interface exists but records only the exact affirmative: record_approval refuses
    # any other response without writing, so the CLI carries no deciding or defaulting path either
    if "draft-approve" not in sub.choices:
        problems.append("the one-approval recording interface (draft-approve) is missing")
    # (d) the emitted template never validates as an approval
    template = cd._approval_template_record({"plan_id": "cdp-x", "course": {"title": "X"},
                                             "target_root": "out/x"}, "a" * 64, "b" * 64)
    if not appr_check.validate_approval(template):
        problems.append("the kernel's own approval template validates as an approval")
    # (e) the deciding fields of the template are unfilled
    for field in ("approved_by", "recorded_by", "approved_on", "response"):
        if str(template.get(field) or "").strip():
            problems.append("the template pre-fills the human-authority field %s" % field)
    return problems


@case("CD23", "the one-approval CLI round trip: record, decline-records-nothing, immutable")
def cd23():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd23-"))
    try:
        world = build_world(work)
        plan_step(world)
        # declining records NOTHING — no approval file, no ledger state
        proc = approve_step(world, response="not yet, revise unit two first", expect_ok=False)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0:
            problems.append("a declining response was recorded as an approval")
        if "nothing was recorded" not in out.lower():
            problems.append("the decline refusal does not say nothing was recorded: %s" % out[-300:])
        d12 = str(world["plan_digest"])[:12]
        approval_file = os.path.join(world["input_root"], "approval.%s.yml" % d12)
        if os.path.isfile(approval_file):
            problems.append("declining wrote an approval file")
        # a machine approver refuses and records nothing
        proc = approve_step(world, approver="the operating assistant session", expect_ok=False)
        if proc.returncode == 0 or os.path.isfile(approval_file):
            problems.append("a non-human approver was recorded")
        # the affirmative records exactly once, immutably
        approval = approve_step(world)
        if not os.path.isfile(approval_file):
            problems.append("the recorded approval is not at its digest-scoped path")
        findings = appr_check.validate_approval(approval)
        if findings:
            problems.append("the recorded approval does not validate: %s" % findings[:3])
        if approval.get("approved_by") == approval.get("recorded_by"):
            problems.append("the interface recorded itself as the approver")
        proc = approve_step(world, expect_ok=False)
        if proc.returncode == 0 or "already recorded" not in (proc.stderr + proc.stdout):
            problems.append("recording twice did not refuse immutably")
        # the digest-scoped plan artifacts are immutable: re-running the plan step with the SAME plan
        # recognizes identical artifacts; a CHANGED plan gets new names and leaves the old ones alone
        summary_bytes = open(world["approval_summary"], "rb").read()
        plan_step(world)
        if open(world["approval_summary"], "rb").read() != summary_bytes:
            problems.append("re-running the plan step changed an existing digest-scoped summary")
        plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
        plan["course_intent"] = "A materially revised course purpose for the immutability case."
        _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
        info = plan_step(world)
        if str(info["plan_digest"])[:12] == d12:
            problems.append("a materially changed plan resolved to the same digest scope")
        if open(os.path.join(world["input_root"], "approval_summary.%s.md" % d12), "rb").read() \
                != summary_bytes:
            problems.append("resolving a changed plan overwrote the earlier digest-scoped summary")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD24", "a GENUINE two-credit hybrid course runs end to end at two credits")
def cd24():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd24-"))
    try:
        world = build_world(work, units=2, mode="two_credit")
        info = plan_step(world)
        resolved = _load_yaml(info["resolved_plan"])
        if resolved["course"]["credits"] != 2 or resolved["syllabus_facts"]["credit_hours"] != 2:
            problems.append("the two-credit plan was re-credited: %r / %r"
                            % (resolved["course"]["credits"],
                               resolved["syllabus_facts"]["credit_hours"]))
        baseline = resolved.get("instructional_baseline") or {}
        if baseline.get("profile") != "control_profile:course_draft_baseline_two_credit_hybrid" \
                or baseline.get("resolution") != "plan_override":
            problems.append("the hybrid baseline variant did not resolve as an explicit selection: %r"
                            % baseline)
        scope = ((resolved.get("production_scope") or {}).get("default") or {})
        if scope.get("prose_words") != [1200, 2800] or scope.get("meaning_bearing_visuals") != [0, 3]:
            problems.append("the variant's own hybrid ranges did not resolve: %r" % scope)
        summary = io.open(info["approval_summary"], encoding="utf-8").read()
        if "2 credits" not in summary or "1200" not in summary:
            problems.append("the summary does not show the two-credit hybrid shape")
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the two-credit hybrid produce refused: %s"
                            % (proc.stderr + proc.stdout)[-600:])
        else:
            receipt = _load_yaml(os.path.join(world["target"], "_state", "course_draft",
                                              "production_receipt.yml"))
            if (receipt.get("instructional_baseline") or {}).get("profile") \
                    != "control_profile:course_draft_baseline_two_credit_hybrid":
                problems.append("the receipt does not record the hybrid variant baseline")
        # misuse refusals: the variant with standard delivery; the redundant modifier on the variant
        world2 = build_world(os.path.join(work, "b"), mode="two_credit")
        plan2 = _load_yaml(os.path.join(world2["input_root"], "plan.yml"))
        plan2["syllabus_facts"]["delivery_pattern"] = "standard_three_credit"
        _write_yaml(os.path.join(world2["input_root"], "plan.yml"), plan2)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world2["input_root"]])
        if proc.returncode == 0:
            problems.append("the hybrid variant resolved for standard delivery")
        world3 = build_world(os.path.join(work, "c"), mode="two_credit")
        plan3 = _load_yaml(os.path.join(world3["input_root"], "plan.yml"))
        plan3["instructional_baseline"]["modifiers"] = [
            {"modifier_id": "hybrid_studio_supported", "reason": "redundant restatement"}]
        _write_yaml(os.path.join(world3["input_root"], "plan.yml"), plan3)
        proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", world3["input_root"]])
        if proc.returncode == 0:
            problems.append("the redundant hybrid modifier on the variant did not refuse")
        # and the committed credits-mismatch fixture is refused by the checker
        record = _load_yaml(os.path.join(FIXTURES, "plan.credits_mismatch.bad.yml"))
        if not any("credit" in f for f in plan_check.validate_plan(record)):
            problems.append("the credits-mismatch fixture was not refused for its credits")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD25", "modifier composition is deterministic and ORDER-FREE; conflicts refuse visibly")
def cd25():
    problems = []
    baseline = _load_yaml(os.path.join(ROOT, "control_profiles", "course_draft_baseline.yml"))
    stats = {"modifier_id": "stats_visual_intensive", "reason": "statistics-heavy synthetic material"}
    hybrid = {"modifier_id": "hybrid_studio_supported", "reason": "studio sessions carry instruction"}
    scope_stats, applied = cd._baseline_scope(baseline, [stats])
    if scope_stats["meaning_bearing_visuals"] != [3, 8] or scope_stats["prose_words"] != [2400, 4800]:
        problems.append("the statistics modifier alone did not resolve its recorded ranges: %r"
                        % scope_stats)
    one, applied_one = cd._baseline_scope(baseline, [stats, hybrid])
    two, applied_two = cd._baseline_scope(baseline, [hybrid, stats])
    if one != two or applied_one != applied_two:
        problems.append("modifier composition is order-dependent: %r vs %r" % (one, two))
    if one["prose_words"] != [1200, 2800]:
        problems.append("the hybrid prose range did not survive composition: %r" % one)
    if one["meaning_bearing_visuals"] != [3, 3]:
        problems.append("the stats/hybrid visual intersection did not resolve to [3, 3]: %r" % one)
    # a genuinely empty intersection refuses rather than resolving by declaration order
    import copy as _copy
    conflicted = _copy.deepcopy(baseline)
    conflicted["settings"]["modifier_stats_visual_intensive"] = {
        "meaning_bearing_visuals_floor": 5, "meaning_bearing_visuals_target": [5, 8],
        "reason_required": True}
    try:
        cd._baseline_scope(conflicted, [stats, hybrid])
        problems.append("an empty modifier intersection did not refuse")
    except Exception as exc:  # noqa: BLE001
        if "empty range" not in str(exc):
            problems.append("the empty-intersection refusal reads %r" % str(exc)[:160])
    # and a baseline with NO recorded ranges refuses by name — no silent fallback anywhere
    bare = _copy.deepcopy(baseline)
    del bare["settings"]["production_scope"]
    try:
        cd._baseline_scope(bare, [])
        problems.append("a baseline with no recorded production_scope resolved silently")
    except Exception as exc:  # noqa: BLE001
        if "production_scope" not in str(exc):
            problems.append("the missing-ranges refusal reads %r" % str(exc)[:160])
    return problems


@case("CD26", "a complete revised bundle swaps in under the UNCHANGED approval; plan drift refuses")
def cd26():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd26-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-500:])
            return problems
        first_receipt_path = os.path.join(world["target"], "_state", "course_draft",
                                          "production_receipt.yml")
        first_receipt_sha = cd.file_digest(first_receipt_path)
        first_page = io.open(os.path.join(world["target"], "notes", "unit-01.qmd"),
                             encoding="utf-8").read()

        def revise(unit_id, text):
            return text.replace(
                "## The misreading to avoid",
                "## A revised misreading section\n\nThis revised paragraph exists so the revision "
                "case can prove content genuinely changed under the same approval.\n\n"
                "## The misreading to avoid")

        bundle_step(world, page_mutate=revise)
        proc = revise_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode != 0:
            problems.append("the same-approval revision refused: %s" % out[-600:])
            return problems
        revised_page = io.open(os.path.join(world["target"], "notes", "unit-01.qmd"),
                               encoding="utf-8").read()
        if "A revised misreading section" not in revised_page or revised_page == first_page:
            problems.append("the revision did not change the staged page")
        receipt = _load_yaml(first_receipt_path)
        revision = receipt.get("revision") or {}
        if revision.get("revision_seq") != 2 or revision.get("revision_of") != first_receipt_sha:
            problems.append("the revised receipt does not record its lineage: %r" % revision)
        archive_dir = os.path.join(world["target"], "_state", "course_draft", "receipts")
        archived = sorted(os.listdir(archive_dir)) if os.path.isdir(archive_dir) else []
        if not any(first_receipt_sha[:12] in name for name in archived):
            problems.append("the superseded receipt was not preserved as lineage: %r" % archived)
        events_record = _load_yaml(os.path.join(_mirror_ledger_dir(),
                                                "%s.yml" % approval["approval_id"]))
        produced = [e for e in events_record.get("events") or [] if e.get("event") == "produced"]
        if len(produced) != 2 or produced[-1].get("mode") != "revision" \
                or produced[-1].get("revision_of") != first_receipt_sha:
            problems.append("the revision was not recorded with lineage in the attempt history: %r"
                            % [(e.get("mode"), e.get("revision_seq")) for e in produced])
        # the revised tree rerenders; the ledger verifies
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the revised draft does not rerender: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        findings = cd.verify_ledger(events_record, approval)
        if findings:
            problems.append("the attempt history does not verify after revision: %s" % findings[:2])
        # MATERIAL plan change refuses the revision path outright
        resolved_path = world["resolved_plan"]
        original = io.open(resolved_path, encoding="utf-8").read()
        edited = _load_yaml(resolved_path)
        edited["units"][0]["title"] = "A materially different unit"
        _write_yaml(resolved_path, edited)
        bundle_step(world, page_mutate=revise)
        proc = revise_step(world)
        if proc.returncode == 0 or "MATERIAL DRIFT" not in (proc.stderr + proc.stdout):
            problems.append("a materially changed plan revised under the old approval")
        io.open(resolved_path, "w", encoding="utf-8", newline="\n").write(original)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD27", "hard interruption settles deterministically; stale/foreign staging and partial targets")
def cd27():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd27-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        # (a) crash BEFORE the terminal event, AFTER promotion: STOP AND FLAG, then settlement
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original_append = cd_m._append_event

            def drop_produced(appr, root, name, run_id, **fields):
                if name == cd_m.E_PRODUCED:
                    raise RuntimeError("synthetic crash before the terminal event (validator-injected)")
                return original_append(appr, root, name, run_id, **fields)

            cd_m._append_event = drop_produced
            try:
                try:
                    cd_m.produce(os.path.basename(world["resolved_plan"]), _approval_name(world),
                                 "bundle.yml", world["input_root"], when="2026-08-06T13:00:00")
                    problems.append("the injected terminal-event crash did not surface")
                except art_m.AuthoringRuntimeError as exc:
                    if "STOP AND FLAG" not in str(exc):
                        problems.append("the terminal-append failure did not STOP AND FLAG: %s"
                                        % str(exc)[:200])
            finally:
                cd_m._append_event = original_append
        if not os.path.isdir(world["target"]):
            problems.append("the promoted tree vanished in the interruption scenario")
        events = _ledger_events(str(approval["approval_id"]))
        if events and events[-1] == "produced":
            problems.append("the injected crash still recorded the terminal event")
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode != 0 or "ALREADY COMPLETE" not in out:
            problems.append("the completed-but-unrecorded tree was not settled: %s" % out[-400:])
        events_record = _load_yaml(os.path.join(_mirror_ledger_dir(),
                                                "%s.yml" % approval["approval_id"]))
        produced = [e for e in events_record.get("events") or [] if e.get("event") == "produced"]
        if not produced or "terminal settlement" not in str(produced[-1].get("detail") or ""):
            problems.append("the settlement did not record its own nature: %r"
                            % [e.get("detail") for e in produced][-1:])
        findings = cd.verify_ledger(events_record, approval)
        if findings:
            problems.append("the settled history does not verify: %s" % findings[:2])
        if os.path.isfile(os.path.join(world["target"], "_state", "course_draft",
                                       "staging_marker.yml")):
            problems.append("a staging-marker remnant survived settlement inside the settled tree")
        # (b) stale OWNED staging is reclaimed; an unowned directory at the staging path refuses
        staging = os.path.join(os.path.dirname(world["target"]),
                               "." + os.path.basename(world["target"]) + ".cd-staging")
        proc = produce_step(world)  # idempotent recognition keeps the world stable
        if proc.returncode != 0:
            problems.append("the settled world no longer recognizes idempotently")
        os.makedirs(os.path.join(staging, "_state", "course_draft"), exist_ok=True)
        _write_yaml(os.path.join(staging, "_state", "course_draft", "staging_marker.yml"),
                    {"schema_type": "course_draft_staging_marker",
                     "approval_id": approval["approval_id"], "plan_digest": approval["plan_digest"],
                     "pid": 0, "started": "2026-08-06T00:00:00"})
        proc = produce_step(world)
        if proc.returncode != 0 or os.path.isdir(staging):
            problems.append("stale OWNED staging was not reclaimed: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        os.makedirs(os.path.join(staging, "somebody"), exist_ok=True)
        proc = produce_step(world)
        if proc.returncode == 0 or "somebody's work" not in (proc.stderr + proc.stdout):
            problems.append("an UNOWNED directory at the staging path did not refuse")
        _force_writable(staging)
        shutil.rmtree(staging, ignore_errors=True)
        # (c) a partial/foreign tree at the target refuses without deletion
        world2 = build_world(os.path.join(work, "b"), units=1)
        plan_step(world2)
        approve_step(world2)
        bundle_step(world2)
        os.makedirs(os.path.join(world2["target"], "notes"), exist_ok=True)
        with io.open(os.path.join(world2["target"], "notes", "stray.qmd"), "w",
                     encoding="utf-8") as fh:
            fh.write("# A partial foreign tree\n")
        proc = produce_step(world2)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "human inspects" not in out:
            problems.append("a partial target tree did not refuse for inspection: %s" % out[-300:])
        if not os.path.isfile(os.path.join(world2["target"], "notes", "stray.qmd")):
            problems.append("the refusal deleted a tree it does not own")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD28", "symlinks/junctions refuse before anything inside an existing target is read")
def cd28():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd28-"))
    try:
        elsewhere = os.path.join(work, "elsewhere")
        os.makedirs(elsewhere, exist_ok=True)

        def junction(link, target):
            proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target],
                                  capture_output=True, text=True)
            return proc.returncode == 0 and os.path.isdir(link)

        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        os.makedirs(os.path.dirname(world["target"]), exist_ok=True)
        if not junction(world["target"].replace("/", os.sep), elsewhere):
            problems.append("the validator could not create a junction on this volume")
            return problems
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or ("junction" not in out and "symlink" not in out):
            problems.append("a junction AT the target path did not refuse as a link: %s" % out[-300:])
        os.rmdir(world["target"])  # removes the junction only, never the destination
        if not os.path.isdir(elsewhere):
            problems.append("removing the junction disturbed its destination")
        # a junction INSIDE a produced tree refuses recognition and rerender before reads
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the post-junction produce refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        assets_dir = os.path.join(world["target"], "assets")
        moved_assets = os.path.join(work, "moved-assets")
        _force_writable(assets_dir)
        shutil.move(assets_dir, moved_assets)
        if not junction(assets_dir.replace("/", os.sep), moved_assets):
            problems.append("the in-tree junction could not be created")
            return problems
        try:
            proc = render_step(world)
            out = proc.stderr + proc.stdout
            if proc.returncode == 0 or ("junction" not in out and "symlink" not in out):
                problems.append("a junction inside the tree did not refuse rerender: %s" % out[-300:])
            proc = produce_step(world)
            out = proc.stderr + proc.stdout
            if proc.returncode == 0 or ("junction" not in out and "symlink" not in out):
                problems.append("a junction inside the tree did not refuse recognition: %s" % out[-300:])
        finally:
            os.rmdir(assets_dir)
            shutil.move(moved_assets, assets_dir)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD29", "generated-shell injection refuses at plan resolution and in the emitted config")
def cd29():
    problems = []
    record = _load_yaml(os.path.join(FIXTURES, "plan.shell_injection.bad.yml"))
    findings = plan_check.validate_plan(record)
    if not any("active Quarto/HTML syntax" in f for f in findings):
        problems.append("the committed shell-injection plan fixture was not refused structurally")
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd29-"))
    try:
        hostile_fields = {
            "shortcode in a unit title": lambda p: p["units"][0].update(
                title="Sampling {{< include /etc/hosts >}}"),
            "hidden HTML comment in the intent": lambda p: p.update(
                course_intent="Students learn <!-- hidden instructions --> honestly."),
            "autolink in an outcome": lambda p: p["outcomes"][0].update(
                outcome="Describe variability <https://tracker.example/beacon>"),
            "pipe in a topic": lambda p: p["units"][0].update(
                topics=["describing | distributions"]),
            "raw HTML in a source title": lambda p: p["source_posture"]["open_sources"][0].update(
                title="An open <script>alert(1)</script> text"),
        }
        for label, poison in hostile_fields.items():
            world = build_world(os.path.join(work, label.split()[0]), units=2)
            plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
            poison(plan)
            _write_yaml(os.path.join(world["input_root"], "plan.yml"), plan)
            proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root",
                               world["input_root"]])
            if proc.returncode == 0:
                problems.append("a %s resolved into an approvable plan" % label)
            if os.path.isdir(world["target"]):
                problems.append("a %s mutated the target" % label)
        # the emitted config validator refuses active syntax in string leaves
        clean_config = {"website": {"title": "An ordinary course"}}
        if cd._validated_quarto_config(clean_config) != clean_config:
            problems.append("the config validator altered a clean config")
        for label, config in {
            "shortcode title": {"website": {"title": "T {{< include x >}}"}},
            "line-broken footer": {"website": {"page-footer": "line one\nline two"}},
            "raw HTML label": {"website": {"navbar": {"left": [{"text": "<script>x</script>"}]}}},
        }.items():
            try:
                cd._validated_quarto_config(config)
                problems.append("the emitted-config validator admitted a %s" % label)
            except Exception:  # noqa: BLE001
                pass
        # a source URL that would break its markdown link target is refused at plan resolution
        plan = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
        plan["source_posture"]["open_sources"][0]["url"] = "https://example.org/x)"
        findings = cd._plan_field_problems(plan)
        if not any("parenthesis" in f for f in findings):
            problems.append("a link-breaking source URL was not refused by the field scan: %s"
                            % findings[:3])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD30", "structured source evidence: honest qualifications, usable links, checker refusals")
def cd30():
    problems = []
    rt = roundtrip_world()
    resources = io.open(os.path.join(rt["world"]["target"],
                                     *_resources_rel(_load_yaml(rt["world"]["resolved_plan"]))
                                     .split("/")),
                        encoding="utf-8").read()
    if "[OpenIntro-style open statistics text](https://example.org/openintro-style-text)" not in resources:
        problems.append("the verified open source is not a usable link on the resources page")
    if "openly available, CC BY-SA 4.0" not in resources:
        problems.append("the verified source's licence is not stated on the resources page")
    if "availability and licence not yet confirmed" not in resources:
        problems.append("the unverified source is not honestly qualified on the resources page")
    unverified_lines = [ln for ln in resources.splitlines()
                        if "standard-error-entry" in ln or "standard error" in ln]
    if any("openly available" in ln for ln in unverified_lines):
        problems.append("the unverified source reads as openly available on the resources page")
    for fixture, needle in (("plan.source_unstructured.bad.yml", "source"),
                            ("plan.credits_mismatch.bad.yml", "credit")):
        record = _load_yaml(os.path.join(FIXTURES, fixture))
        if not any(needle in f for f in plan_check.validate_plan(record)):
            problems.append("committed fixture %s was not refused for its %s defect"
                            % (fixture, needle))
    # a verified licence with no verification date refuses
    plan = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
    plan["source_posture"]["open_sources"][0]["license"] = {"label": "CC BY-SA 4.0",
                                                            "status": "verified"}
    if not any("verification date" in f for f in plan_check.validate_plan(plan)):
        problems.append("a verified licence with no verification date was not refused")
    return problems


@case("CD31", "profile pins resolve TYPED and digest-bound; a drifted profile record refuses")
def cd31():
    problems = []
    index = cd._profile_index(ROOT)
    # wrong record kind into the site slot
    try:
        cd._resolve_pin(index, "control_profile:course_draft_baseline", "0.2.0", "site_presentation")
        problems.append("a control profile served the site_presentation slot")
    except Exception as exc:  # noqa: BLE001
        if "record kind" not in str(exc):
            problems.append("the wrong-kind refusal reads %r" % str(exc)[:160])
    try:
        cd._resolve_pin(index, "template_profile:site_layout_course_site_standard", "0.2.0",
                        "instructional_baseline")
        problems.append("a template profile served the instructional_baseline slot")
    except Exception as exc:  # noqa: BLE001
        if "record kind" not in str(exc):
            problems.append("the wrong-kind refusal reads %r" % str(exc)[:160])
    # a retired lifecycle refuses
    import copy as _copy
    poisoned = _copy.deepcopy(index)
    path, record, = poisoned["control_profile:course_draft_baseline"]
    dead = _copy.deepcopy(record)
    dead["lifecycle"] = "retired"
    poisoned["control_profile:course_draft_baseline"] = (path, dead)
    try:
        cd._resolve_pin(poisoned, "control_profile:course_draft_baseline", "0.2.0",
                        "instructional_baseline")
        problems.append("a retired profile resolved")
    except Exception as exc:  # noqa: BLE001
        if "lifecycle" not in str(exc):
            problems.append("the lifecycle refusal reads %r" % str(exc)[:160])
    # the resolved plan binds each record by digest
    rt = roundtrip_world()
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    for slot in ("site_presentation", "instructional_baseline"):
        sha = str((resolved.get(slot) or {}).get("record_sha256") or "")
        rel = str((resolved.get(slot) or {}).get("record_path") or "")
        if not re.match(r"^[0-9a-f]{64}$", sha) or not rel:
            problems.append("the resolved plan does not digest-bind its %s record" % slot)
            continue
        actual = cd.file_digest(os.path.join(mirror_root(), *rel.split("/")))
        if actual != sha:
            problems.append("the recorded %s digest does not match the mirror record" % slot)
    # PROFILE DRIFT under an existing approval: edit the mirror's baseline record, produce refuses
    profile_path = os.path.join(mirror_root(), "control_profiles", "course_draft_baseline.yml")
    original = open(profile_path, "rb").read()
    try:
        with io.open(profile_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n# a drifted comment the approval never saw\n")
        proc = produce_step(rt["world"])
        if proc.returncode == 0 or "MATERIAL DRIFT" not in (proc.stderr + proc.stdout):
            problems.append("an edited profile record under an existing approval did not refuse: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        open(profile_path, "wb").write(original)
    proc = produce_step(rt["world"])
    if proc.returncode != 0:
        problems.append("the byte-restored profile no longer recognizes: %s"
                        % (proc.stderr + proc.stdout)[-300:])
    return problems


@case("CD32", "the legacy AW-2 route refuses ordinary selection at the CLI and the resolver")
def cd32():
    problems = []
    proc = mirror_cli(["produce", "--request", "request.yml", "--input-root", ".",
                       "--grant", "no-such-grant.yml"])
    out = proc.stderr + proc.stdout
    if proc.returncode != 2:
        problems.append("the ungated produce subcommand exited %d, not 2" % proc.returncode)
    if "draft-approve" not in out or "synthetic" not in out:
        problems.append("the CLI gate refusal does not name the normal path: %s" % out[-300:])
    proc = mirror_cli(["produce", "--request", "request.yml", "--input-root", ".",
                       "--grant", "no-such-grant.yml", "--legacy-synthetic-fixture"])
    out = proc.stderr + proc.stdout
    if proc.returncode != 2 or "draft-approve" in out:
        problems.append("the acknowledged legacy run did not reach the grant machinery: %s"
                        % out[-300:])
    import polish_resolver as pr
    cat, reg = pr.load_canonical(ROOT), pr.load_registry(ROOT)
    try:
        pr.resolve({"requested_runbook": "runbook:authoring:produce_course_draft"}, cat, reg, ROOT)
        problems.append("the resolver selected the legacy AW-2 runbook ordinarily")
    except pr.ResolverError as exc:
        if "runbook:authoring:course_draft" not in str(exc):
            problems.append("the resolver's legacy refusal does not name the successor: %s"
                            % str(exc)[:200])
    try:
        pr.resolve({"requested_runbook": "runbook:authoring:produce_course_draft",
                    "legacy_runbook_use": "synthetic_fixture_or_history"}, cat, reg, ROOT)
        problems.append("a minimal acknowledged request resolved completely (unexpected)")
    except pr.ResolverError as exc:
        if "retained for synthetic regression fixtures" in str(exc):
            problems.append("the legacy gate still fired with the declared retained scope: %s"
                            % str(exc)[:200])
    return problems


@case("CD33", "structural evidence: trivial/duplicate/fenced anchors refuse; decorative never counts")
def cd33():
    problems = []
    for fixture, needle in (("bundle.trivial_anchor.bad.yml", "meaningful-span floor"),
                            ("bundle.duplicate_anchor.bad.yml", "overlaps the anchor already declared"),
                            ("bundle.fenced_anchor.bad.yml", "PROSE"),
                            ("bundle.missing_purpose.bad.yml", "purpose")):
        manifest = bundle_check.load_manifest(os.path.join(FIXTURES, "bundle", fixture))
        findings = bundle_check.validate_bundle(manifest, input_root=FIXTURES)
        if not any(needle in f for f in findings):
            problems.append("committed fixture %s was not refused for its defect (%s): %s"
                            % (fixture, needle, findings[:3]))
    # the fence model is CommonMark-faithful: unterminated fences blank to the end, tilde fences
    # never count as prose words, and overlapping anchors are one span
    hidden = "# T\n\nReal prose sentence here.\n\n```\nA hidden anchor sentence inside the fence\n"
    if "hidden anchor sentence" in bundle_check.strip_fences(hidden):
        problems.append("an UNTERMINATED fence leaked its content into the prose model")
    tilde = "# T\n\nEight real words sit outside the fence here.\n\n~~~\n%s\n~~~\n" % ("pad " * 400)
    if cd.prose_word_count(tilde) > 30:
        problems.append("a tilde fence's contents counted toward the substantive word floor: %d"
                        % cd.prose_word_count(tilde))
    import copy as _copy
    clean_manifest = bundle_check.load_manifest(os.path.join(FIXTURES, "bundle", "bundle.clean.yml"))
    nested = _copy.deepcopy(clean_manifest)
    nested["pages"][0]["role_evidence"]["motivation"] = \
        str(nested["pages"][0]["role_evidence"]["orientation"]) + " and a little more"
    findings = bundle_check.validate_bundle(nested)
    if not any("overlaps" in f for f in findings):
        problems.append("an anchor containing another role's anchor was not refused: %s" % findings[:3])
    # two distinct worked-example anchors landing in ONE section count once
    page = _unit_page("unit-01", "Sampling variability", seed=0)
    sections = bundle_check.page_sections(page)
    prose = bundle_check.strip_fences(page)
    first = bundle_check.anchor_section_index(sections, prose, "## A worked example")
    second = bundle_check.anchor_section_index(
        sections, prose, "Take the synthetic setting with mean 30 and spread 8")
    if first is None or second is None or first != second:
        problems.append("the co-located worked-example probe does not share a section (%r, %r)"
                        % (first, second))
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd33-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)

        def inflate(unit_id, roles):
            roles = dict(roles)
            roles["worked_examples"] = ["## A worked example",
                                        "Take the synthetic setting with mean 30 and spread 8"]
            return roles

        bundle_step(world, roles_mutate=inflate)
        with mirror_modules("_course_draft") as (cd_m,):
            resolved = _load_yaml(world["resolved_plan"])
            bundle = cd_m.load_bundle(world["bundle_path"])
            findings, advisories, measurements = cd_m.bundle_problems(
                bundle, resolved, world["input_root"])
            if findings:
                problems.append("the co-located-anchor bundle refused outright: %s" % findings[:2])
            elif measurements and measurements[0]["worked_examples"] != 1:
                problems.append("co-located worked-example anchors inflated the count to %d"
                                % measurements[0]["worked_examples"])
            if not any(a.get("kind") == "worked_example_evidence" for a in advisories):
                problems.append("the deflated count carries no advisory explaining it")
        # a decorative asset stages but does not count toward the visual floor
        world2 = build_world(os.path.join(work, "b"), units=1)
        plan_step(world2)
        approve_step(world2)
        bundle_step(world2, figures=2, decorative_last=True)  # one teaching visual + one decorative
        proc = produce_step(world2)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "visual" not in out:
            problems.append("a decorative asset counted toward the teaching-visual floor: %s"
                            % out[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD34", "a rejected staged render leaves the existing good preview and evidence untouched")
def cd34():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd34-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        index_path = os.path.join(world["target"], "_site", "index.html")
        evidence_path = os.path.join(world["target"], "_state", "course_draft",
                                     "local_render_evidence.yml")
        good_site = open(index_path, "rb").read()
        good_evidence = open(evidence_path, "rb").read()
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original = cd_m._scan_staged_site

            def poisoned_scan(stage_output, forbidden_names=()):
                return ["index.html: staged rendered output carries a planted finding "
                        "(validator-injected)"]

            cd_m._scan_staged_site = poisoned_scan
            try:
                try:
                    cd_m.render_draft(world["target"], approval_path=_approval_name(world),
                                      input_root=world["input_root"])
                    problems.append("a rejected staged render was promoted")
                except art_m.AuthoringRuntimeError as exc:
                    if "NOT promoted" not in str(exc):
                        problems.append("the staged-scan refusal reads %r" % str(exc)[:200])
            finally:
                cd_m._scan_staged_site = original
        if open(index_path, "rb").read() != good_site:
            problems.append("the rejected render replaced the good preview")
        if open(evidence_path, "rb").read() != good_evidence:
            problems.append("the rejected render left foreign render evidence behind")
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the untouched draft no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD35", "a rerender after an interrupted revision SETTLES the dangling attempt instead of burying it")
def cd35():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd35-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        # a revision attempt is hard-interrupted so brutally that even its failed-terminal event
        # cannot be recorded — the worst crash the ledger can inherit: a dangling attempt
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original_stage = cd_m._stage_draft
            original_append = cd_m._append_event

            def crashing_stage(*args, **kwargs):
                raise RuntimeError("synthetic hard interruption during revision staging "
                                   "(validator-injected)")

            def crash_on_failed(appr, root, name, run_id, **fields):
                if name == cd_m.E_FAILED:
                    raise OSError("synthetic crash before the failed terminal could be recorded")
                return original_append(appr, root, name, run_id, **fields)

            cd_m._stage_draft = crashing_stage
            cd_m._append_event = crash_on_failed
            try:
                try:
                    cd_m.revise_draft(os.path.basename(world["resolved_plan"]),
                                      _approval_name(world), "bundle.yml", world["input_root"],
                                      when="2026-08-06T14:00:00")
                    problems.append("the injected revision interruption did not surface")
                except Exception:  # noqa: BLE001
                    pass
            finally:
                cd_m._stage_draft = original_stage
                cd_m._append_event = original_append
        events = _ledger_events(str(approval["approval_id"]))
        if not events or events[-1] != "attempt_started":
            problems.append("the interruption scenario did not leave a dangling attempt: %r" % events)
            return problems
        # the rerender SETTLES the dangling attempt before recording itself — no bricked history
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("a rerender after the interrupted revision refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        record = _load_yaml(os.path.join(_mirror_ledger_dir(), "%s.yml" % approval["approval_id"]))
        names = [e.get("event") for e in record.get("events") or []]
        if names[-3:] != ["attempt_failed", "attempt_started", "rerendered"]:
            problems.append("the rerender did not settle the dangling attempt before its own governed "
                            "attempt: %r" % names)
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after the settling rerender: %s"
                            % findings[:2])
        # and every later operation still works: a second rerender and an idempotent produce
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("a second rerender refused: %s" % (proc.stderr + proc.stdout)[-300:])
        proc = produce_step(world)
        if proc.returncode != 0 or "ALREADY CREATED" not in proc.stdout:
            problems.append("the settled world no longer recognizes idempotently: %s"
                            % (proc.stdout + proc.stderr)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD36", "the LIVE approval is the rerender authority: revocation and disagreement refuse")
def cd36():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd36-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("an unchanged live approval did not rerender: %s"
                            % (proc.stderr + proc.stdout)[-400:])
        index_path = os.path.join(world["target"], "_site", "index.html")
        evidence_path = os.path.join(world["target"], "_state", "course_draft",
                                     "local_render_evidence.yml")
        site_bytes = open(index_path, "rb").read()
        evidence_bytes = open(evidence_path, "rb").read()
        approval = _load_yaml(world["approval_path"])
        live_bytes = open(world["approval_path"], "rb").read()
        events_before = _ledger_events(str(approval["approval_id"]))
        # (a) a LIVE revocation refuses without changing _site, evidence, or history
        revoked = dict(approval, revoked=True,
                       revocation={"revoked_by": "Casey Human Owner", "revoked_on": "2026-08-06",
                                   "reason": "closeout revocation regression"})
        _write_yaml(world["approval_path"], revoked)
        proc = render_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "REVOKED" not in out:
            problems.append("a live revoked approval still rerendered: %s" % out[-300:])
        if open(index_path, "rb").read() != site_bytes:
            problems.append("the revoked refusal changed the preview")
        if open(evidence_path, "rb").read() != evidence_bytes:
            problems.append("the revoked refusal changed the render evidence")
        if _ledger_events(str(approval["approval_id"])) != events_before:
            problems.append("the revoked refusal touched the attempt history")
        # (b) editing ONLY the frozen copy creates no authority (live still revoked)
        frozen_path = os.path.join(world["target"], "_state", "course_draft", "approval_record.yml")
        frozen_bytes = open(frozen_path, "rb").read()
        frozen = _load_yaml(frozen_path)
        frozen.pop("revoked", None)
        frozen.pop("revocation", None)
        _write_yaml(frozen_path, frozen)
        proc = render_step(world)
        if proc.returncode == 0:
            problems.append("editing the frozen copy created rendering authority under a revoked "
                            "live approval")
        open(frozen_path, "wb").write(frozen_bytes)
        open(world["approval_path"], "wb").write(live_bytes)
        # (c) a MISSING live approval fails closed
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", world["input_root"], "--approval", "no-such-approval.yml"])
        if proc.returncode == 0:
            problems.append("a missing live approval did not fail closed")
        # (d) the draft's OWN frozen copy may never be nominated as the live authority
        _write_yaml(world["approval_path"], revoked)
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", os.path.join(world["target"], "_state", "course_draft"),
                           "--approval", "approval_record.yml"])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "overlaps the draft tree" not in out:
            problems.append("the draft's own frozen copy was accepted as the live authority: %s"
                            % out[-300:])
        open(world["approval_path"], "wb").write(live_bytes)
        # (e) a DIFFERENT plan's approval does not correspond, whatever it is named
        world2 = build_world(os.path.join(work, "b"), units=1)
        plan_step(world2)
        approve_step(world2)
        foreign_name = "foreign." + _approval_name(world2)
        shutil.copy(world2["approval_path"], os.path.join(world["input_root"], foreign_name))
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", world["input_root"], "--approval", foreign_name])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or ("is not it" not in out and "does not agree" not in out):
            problems.append("a different plan's approval was accepted as live authority: %s"
                            % out[-300:])
        # even under the RIGHT digest-scoped name, a foreign record's content refuses
        shutil.copy(world2["approval_path"],
                    os.path.join(world["input_root"], "spoof." + _approval_name(world)))
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", world["input_root"],
                           "--approval", "spoof." + _approval_name(world)])
        if proc.returncode == 0:
            problems.append("a foreign approval under a plausible name was accepted")
        # and the restored live approval still renders
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the restored live approval no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD37", "the bundle names its plan by FILE as well as by digest")
def cd37():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd37-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        # (a) correct digest, wrong plan_ref
        manifest = _load_yaml(world["bundle_path"])
        poisoned = dict(manifest, plan_ref="plan.other.resolved.%s.yml"
                                           % str(world["plan_digest"])[:12])
        _write_yaml(world["bundle_path"], poisoned)
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "plan_ref" not in out:
            problems.append("a wrong plan_ref with the correct digest did not refuse: %s" % out[-300:])
        if os.path.isdir(world["target"]):
            problems.append("the plan_ref refusal created the target")
        if _ledger_events(str(approval["approval_id"])):
            problems.append("the plan_ref refusal touched the attempt history")
        _write_yaml(world["bundle_path"], manifest)
        # (b) a RENAMED resolved-plan artifact refuses even with identical content
        renamed = "renamed." + os.path.basename(world["resolved_plan"])
        shutil.copy(world["resolved_plan"], os.path.join(world["input_root"], renamed))
        proc = mirror_cli(["draft-produce", "--plan", renamed, "--approval", _approval_name(world),
                           "--bundle", "bundle.yml", "--input-root", world["input_root"]])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "plan_ref" not in out:
            problems.append("a renamed resolved-plan artifact did not refuse by reference: %s"
                            % out[-300:])
        # (c) the clean binding produces, and the REVISE path enforces the same reference
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the clean plan_ref binding refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        _write_yaml(world["bundle_path"], poisoned)
        proc = revise_step(world)
        if proc.returncode == 0 or "plan_ref" not in (proc.stderr + proc.stdout):
            problems.append("the revise path accepted a bundle for another resolved-plan artifact")
        _write_yaml(world["bundle_path"], manifest)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD38", "external lesson-page links are bound to the APPROVED source posture")
def cd38():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd38-"))
    try:
        # (a) approved source URLs — exact, sub-page, and slash/fragment variants — pass
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)

        def approved_links(unit_id, text):
            return text.replace(
                "## Where to read more",
                "## Where to read more\n\nRead [the open text]"
                "(https://example.org/openintro-style-text/) and "
                "[its chapter](https://example.org/openintro-style-text/chapter-3), or "
                "[the entry](https://en.wikipedia.org/wiki/Standard_error#Definition).\n\n"
                "```text\nA fenced example URL evidences nothing: https://fenced.example/only and\n"
                "[a fenced link](https://fenced.example/linked) stay shown code.\n```\n")

        bundle_step(world, page_mutate=approved_links)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("approved source links (incl. sub-page, slash, and fragment forms, plus "
                            "fenced example URLs) refused: %s" % (proc.stderr + proc.stdout)[-500:])
        # (b) an undeclared external URL refuses before any mutation
        world2 = build_world(os.path.join(work, "b"), units=1)
        plan_step(world2)
        approval2 = approve_step(world2)

        def undeclared(unit_id, text):
            return text.replace(
                "## Where to read more",
                "## Where to read more\n\nSee [a nice article](https://tracker.example/article).\n")

        bundle_step(world2, page_mutate=undeclared)
        proc = produce_step(world2)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "source posture" not in out:
            problems.append("an undeclared external URL did not refuse: %s" % out[-300:])
        if os.path.isdir(world2["target"]):
            problems.append("the undeclared-URL refusal created the target")
        if _ledger_events(str(approval2["approval_id"])):
            problems.append("the undeclared-URL refusal touched the attempt history")
        # (c) a REVISION cannot introduce a new external source under the old plan
        bundle_step(world2)
        proc = produce_step(world2)
        if proc.returncode != 0:
            problems.append("the clean produce for the revision case refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        bundle_step(world2, page_mutate=undeclared)
        proc = revise_step(world2)
        if proc.returncode == 0 or "source posture" not in (proc.stderr + proc.stdout):
            problems.append("a revision introduced a new external source under the old plan")
        # (d) a revised source posture and FRESH approval admit the same link
        world3 = build_world(os.path.join(work, "c"), units=1)
        plan3 = _load_yaml(os.path.join(world3["input_root"], "plan.yml"))
        plan3["source_posture"]["open_sources"].append({
            "source_id": "tracker-article",
            "title": "A synthetic article on tracking variability",
            "author_or_org": "A synthetic journal",
            "role": "historical_context",
            "access_status": "open_unverified",
            "url": "https://tracker.example/article",
            "license": {"label": "CC BY 4.0", "status": "unverified"}})
        _write_yaml(os.path.join(world3["input_root"], "plan.yml"), plan3)
        plan_step(world3)
        approve_step(world3)
        bundle_step(world3, page_mutate=undeclared)
        proc = produce_step(world3)
        if proc.returncode != 0:
            problems.append("the revised source posture with a fresh approval did not admit the "
                            "declared link: %s" % (proc.stderr + proc.stdout)[-400:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD39", "a rerender is a governed attempt: bound previews and deterministic settlement")
def cd39():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd39-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        ledger_path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval["approval_id"])
        record = _load_yaml(ledger_path)
        produced = [e for e in record.get("events") or [] if e.get("event") == "produced"]
        if not produced or not re.match(r"^[0-9a-f]{64}$",
                                        str(produced[-1].get("evidence_sha256") or "")):
            problems.append("the produced event does not bind its render evidence")
        # a clean rerender is attempt + terminal, with measured bindings
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the clean rerender refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        record = _load_yaml(ledger_path)
        events = record.get("events") or []
        if [e.get("event") for e in events[-2:]] != ["attempt_started", "rerendered"] \
                or events[-2].get("mode") != "rerender":
            problems.append("a rerender is not recorded as attempt+terminal: %r"
                            % [(e.get("event"), e.get("mode")) for e in events[-3:]])
        evidence_path = os.path.join(world["target"], "_state", "course_draft",
                                     "local_render_evidence.yml")
        evidence = _load_yaml(evidence_path)
        last = events[-1]
        if last.get("output_digest") != evidence.get("output_digest") \
                or last.get("evidence_sha256") != cd.file_digest(evidence_path):
            problems.append("the rerendered event's bindings do not match the tree's evidence")
        # (a) interruption BEFORE promotion, terminal append also lost -> dangling; settles failed
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original_replace = cd_m.art._replace_directory_with_retry
            original_append = cd_m._append_event

            def boom_replace(source, destination):
                raise RuntimeError("synthetic promotion interruption (validator-injected)")

            def crash_on_failed(appr, root, name, run_id, **fields):
                if name == cd_m.E_FAILED:
                    raise OSError("synthetic crash before the failed terminal could be recorded")
                return original_append(appr, root, name, run_id, **fields)

            cd_m.art._replace_directory_with_retry = boom_replace
            cd_m._append_event = crash_on_failed
            try:
                try:
                    cd_m.render_draft(world["target"], approval_path=_approval_name(world),
                                      input_root=world["input_root"], when="2026-08-06T15:00:00")
                    problems.append("the injected promotion interruption did not surface")
                except Exception:  # noqa: BLE001
                    pass
            finally:
                cd_m.art._replace_directory_with_retry = original_replace
                cd_m._append_event = original_append
        events = _ledger_events(str(approval["approval_id"]))
        if not events or events[-1] != "attempt_started":
            problems.append("the pre-promotion interruption left no dangling rerender attempt: %r"
                            % events[-3:])
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the rerender after a pre-promotion interruption refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
        record = _load_yaml(ledger_path)
        names = [e.get("event") for e in record.get("events") or []]
        if names[-3:] != ["attempt_failed", "attempt_started", "rerendered"]:
            problems.append("the pre-promotion interruption did not settle as failed before the new "
                            "rerender: %r" % names[-4:])
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the settled history does not verify: %s" % findings[:2])
        # (b) promotion done but terminal lost: constructed promoted state settles as RERENDERED
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            original_append = cd_m._append_event

            def crash_terminals(appr, root, name, run_id, **fields):
                if name in (cd_m.E_RERENDERED, cd_m.E_FAILED):
                    raise OSError("synthetic crash before any terminal could be recorded")
                return original_append(appr, root, name, run_id, **fields)

            cd_m._append_event = crash_terminals
            try:
                try:
                    cd_m.render_draft(world["target"], approval_path=_approval_name(world),
                                      input_root=world["input_root"], when="2026-08-06T15:10:00")
                    problems.append("the injected terminal loss did not surface")
                except Exception:  # noqa: BLE001
                    pass
            finally:
                cd_m._append_event = original_append
        # hand the settlement a PROMOTED-and-different preview: mutate _site and rewrite the
        # evidence to describe it exactly (what a completed swap leaves behind)
        index_path = os.path.join(world["target"], "_site", "index.html")
        with io.open(index_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("<!-- a promoted byte the interrupted rerender left behind -->\n")
        site_digest, _rows = cd.art._tree_digest(
            __import__("pathlib").Path(world["target"]) / "_site")
        evidence = _load_yaml(evidence_path)
        evidence["output_digest"] = site_digest
        _write_yaml(evidence_path, evidence)
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the post-promotion interruption did not settle deterministically: %s"
                            % (proc.stderr + proc.stdout)[-400:])
        record = _load_yaml(ledger_path)
        names = [e.get("event") for e in record.get("events") or []]
        settled = [e for e in record.get("events") or []
                   if e.get("event") == "rerendered"
                   and "terminal settlement" in str(e.get("detail") or "")]
        if not settled:
            problems.append("the promoted preview was not settled as a recorded rerender: %r"
                            % names[-5:])
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after the promoted settlement: %s"
                            % findings[:2])
        # (c) a preview mutated with NO dangling attempt refuses as outside the lifecycle
        site_bytes = open(index_path, "rb").read()
        with io.open(index_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("<!-- an unexplained mutation -->\n")
        proc = render_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "outside the approved lifecycle" not in out:
            problems.append("a preview mutated outside the lifecycle was not refused: %s" % out[-300:])
        open(index_path, "wb").write(site_bytes)
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the byte-restored preview no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD40", "cleanup trees are swept for links BEFORE their marker/receipt records are read")
def cd40():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd40-"))
    try:
        elsewhere = os.path.join(work, "elsewhere")
        os.makedirs(elsewhere, exist_ok=True)
        with io.open(os.path.join(elsewhere, "canary.txt"), "w", encoding="utf-8") as fh:
            fh.write("bytes nothing may read through a planted link\n")

        def junction(link, target):
            proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target],
                                  capture_output=True, text=True)
            return proc.returncode == 0 and os.path.isdir(link)

        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        # (a) an owned-looking STAGING tree with a planted junction refuses before its marker is read
        staging = os.path.join(os.path.dirname(world["target"]),
                               "." + os.path.basename(world["target"]) + ".cd-staging")
        os.makedirs(os.path.join(staging, "_state", "course_draft"), exist_ok=True)
        approval = _load_yaml(world["approval_path"])
        _write_yaml(os.path.join(staging, "_state", "course_draft", "staging_marker.yml"),
                    {"schema_type": "course_draft_staging_marker",
                     "approval_id": approval["approval_id"], "plan_digest": approval["plan_digest"],
                     "pid": 0, "started": "2026-08-06T00:00:00"})
        if not junction(os.path.join(staging, "planted").replace("/", os.sep), elsewhere):
            problems.append("the validator could not create a junction on this volume")
            return problems
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or ("junction" not in out and "symlink" not in out):
            problems.append("a linked staging tree was not refused by the sweep: %s" % out[-300:])
        if not os.path.isdir(staging):
            problems.append("the refusal deleted the linked staging tree")
        if not os.path.isfile(os.path.join(elsewhere, "canary.txt")):
            problems.append("the sweep disturbed the junction's destination")
        os.rmdir(os.path.join(staging, "planted"))
        _force_writable(staging)
        shutil.rmtree(staging, ignore_errors=True)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the produce after cleanup refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        # (b) a displaced-previous tree with a planted junction refuses before its receipt is read
        previous = os.path.join(os.path.dirname(world["target"]),
                                "." + os.path.basename(world["target"]) + ".cd-previous")
        os.makedirs(os.path.join(previous, "_state", "course_draft"), exist_ok=True)
        shutil.copy(os.path.join(world["target"], "_state", "course_draft",
                                 "production_receipt.yml"),
                    os.path.join(previous, "_state", "course_draft", "production_receipt.yml"))
        if not junction(os.path.join(previous, "planted").replace("/", os.sep), elsewhere):
            problems.append("the second junction could not be created")
            return problems
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or ("junction" not in out and "symlink" not in out):
            problems.append("a linked displaced-previous tree was not refused by the sweep: %s"
                            % out[-300:])
        if not os.path.isdir(previous):
            problems.append("the refusal deleted the linked previous tree")
        if not os.path.isfile(os.path.join(elsewhere, "canary.txt")):
            problems.append("the sweep disturbed the junction's destination")
        os.rmdir(os.path.join(previous, "planted"))
        _force_writable(previous)
        shutil.rmtree(previous, ignore_errors=True)
        proc = produce_step(world)
        if proc.returncode != 0 or "ALREADY CREATED" not in proc.stdout:
            problems.append("the world no longer recognizes after the sweep cases: %s"
                            % (proc.stdout + proc.stderr)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD41", "no link-shaped construct escapes the scanner: parity, canonicalization, shell binding")
def cd41():
    problems = []
    # (a) the renderer-parses-more-than-we-do bypasses all refuse
    base_page = _unit_page("unit-01", "Sampling variability", seed=0)
    bypasses = {
        "balanced-bracket image": "\n![Figure [1]: histogram](https://tracker.example/h.png)\n",
        "balanced-bracket link": "\nSee [the table [1] here](https://tracker.example/t) now.\n",
        "escaped-bracket label": "\nSee [the escaped \\] label](https://tracker.example/e).\n",
        "multiline inline link": "\nSee [multi line](https://tracker.example/m\n\"Ref\") now.\n",
        "bare autolinked URL": "\nRead more at https://tracker.example/bare for details.\n",
    }
    for label, snippet in bypasses.items():
        findings = bundle_check.scan_page_text(base_page + snippet)
        if not findings:
            problems.append("a %s was NOT refused by the page grammar" % label)
    if bundle_check.scan_page_text(base_page):
        problems.append("the clean synthetic page was rejected: %s"
                        % bundle_check.scan_page_text(base_page)[:2])
    fenced = base_page + ("\n```text\nhttps://fenced.example/only and [a link](https://fenced.example/l)\n"
                          "```\n")
    if bundle_check.scan_page_text(fenced):
        problems.append("fenced example URLs were treated as page links: %s"
                        % bundle_check.scan_page_text(fenced)[:2])
    # (b) canonicalization: userinfo, dot segments, ports, prefix confusion
    approved = ["https://example.org/docs"]
    for destination, should_match in (
            ("https://example.org/docs", True),
            ("https://EXAMPLE.org:443/docs/", True),
            ("https://example.org/docs/chapter-3", True),
            ("https://example.org/docs/../../evil", False),
            ("https://example.org/docs-evil", False),
            ("https://example.org@evil.example/docs", False),
            ("https://example.org:8443/docs", False),
            ("http://example.org/docs", False)):
        if cd._matches_approved_source(destination, approved) is not should_match:
            problems.append("the correspondence rule answered %r for %r"
                            % (not should_match, destination))
    # (c) a plan free-text field carrying a URL or link seam refuses at resolution
    for label, poison in {
        "URL in the supplements note": lambda p: p["source_posture"].update(
            supplements_note="See https://tracker.example/data for extra practice."),
        "link seam in an outcome": lambda p: p["outcomes"][0].update(
            outcome="Describe variability [as shown](https://tracker.example/x)"),
    }.items():
        plan = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
        poison(plan)
        findings = cd._plan_field_problems(plan)
        if not findings:
            problems.append("a %s was not refused by the field scan" % label)
    # (d) the composed SHELL grammar binds external destinations to the approved posture
    shell = "# A page\n\nSee [an undeclared source](https://tracker.example/article).\n"
    if not cd._scan_shell_text(shell, "resources.qmd", approved_source_urls=approved):
        problems.append("a composed shell page linked an undeclared external source")
    ok_shell = "# A page\n\nSee [the docs](https://example.org/docs/chapter-3).\n"
    if cd._scan_shell_text(ok_shell, "resources.qmd", approved_source_urls=approved):
        problems.append("a composed shell page refused an APPROVED external source: %s"
                        % cd._scan_shell_text(ok_shell, "resources.qmd",
                                              approved_source_urls=approved)[:2])
    return problems


@case("CD42", "rerender authority is bound to the CANONICAL source: clones, edited receipts, and "
              "clone-driven revisions refuse")
def cd42():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd42-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        receipt = _load_yaml(os.path.join(world["target"], "_state", "course_draft",
                                          "production_receipt.yml"))
        authority = receipt.get("authority_source") or {}
        if os.path.normcase(os.path.abspath(str(authority.get("input_root") or ""))) \
                != os.path.normcase(os.path.abspath(world["input_root"])):
            problems.append("the receipt does not bind the canonical authority root: %r" % authority)
        for field, expected in (("approval_ref", _approval_name(world)),
                                ("plan_ref", os.path.basename(world["resolved_plan"])),
                                ("summary_ref", os.path.basename(world["approval_summary"]))):
            if str(authority.get(field) or "") != expected:
                problems.append("the receipt binds %s %r, not %r" % (field, authority.get(field),
                                                                     expected))
        # (a) the canonical packet rerenders
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the canonical live packet did not rerender: %s"
                            % (proc.stderr + proc.stdout)[-400:])
        # (b) a CLONE of the packet is not the live record — even before any revocation
        clone = os.path.join(work, "clone-inputs")
        shutil.copytree(world["input_root"], clone)
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", clone, "--approval", _approval_name(world)])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "canonical authority source" not in out:
            problems.append("a cloned approval packet was accepted as the live record: %s"
                            % out[-300:])
        # (c) the canonical record REVOKED while the unchanged clone still says approved
        approval = _load_yaml(world["approval_path"])
        live_bytes = open(world["approval_path"], "rb").read()
        index_path = os.path.join(world["target"], "_site", "index.html")
        site_bytes = open(index_path, "rb").read()
        events_before = _ledger_events(str(approval["approval_id"]))
        _write_yaml(world["approval_path"],
                    dict(approval, revoked=True,
                         revocation={"revoked_by": "Casey Human Owner", "revoked_on": "2026-08-06",
                                     "reason": "canonical revocation with a stale clone present"}))
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", clone, "--approval", _approval_name(world)])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0:
            problems.append("a stale clone stood in for the revoked canonical record")
        proc = render_step(world)
        if proc.returncode == 0 or "REVOKED" not in (proc.stderr + proc.stdout):
            problems.append("the revoked canonical record still rerendered")
        if open(index_path, "rb").read() != site_bytes:
            problems.append("a refused rerender changed the preview")
        if _ledger_events(str(approval["approval_id"])) != events_before:
            problems.append("a refused rerender touched the attempt history")
        open(world["approval_path"], "wb").write(live_bytes)
        # (d) live PLAN drift refuses (bytes changed, canonical digest no longer matches)
        plan_bytes = open(world["resolved_plan"], "rb").read()
        drifted = _load_yaml(world["resolved_plan"])
        drifted["course"]["title"] = "A quietly different course"
        _write_yaml(world["resolved_plan"], drifted)
        proc = render_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "PLAN DRIFT" not in out:
            problems.append("a drifted live plan still rerendered: %s" % out[-300:])
        open(world["resolved_plan"], "wb").write(plan_bytes)
        # (e) the restored canonical packet rerenders again
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the restored canonical packet no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        # (f) the binding itself is not self-certifying: an EDITED receipt that re-points the
        # canonical source at the clone is refused, because the receipt is corroborated against the
        # hash-chained history BEFORE its authority_source is believed or anything is written
        receipt_path = os.path.join(world["target"], "_state", "course_draft",
                                    "production_receipt.yml")
        receipt_bytes = open(receipt_path, "rb").read()
        events_before = _ledger_events(str(approval["approval_id"]))
        site_bytes = open(index_path, "rb").read()
        _write_yaml(receipt_path, dict(receipt, authority_source=dict(
            receipt["authority_source"], input_root=clone.replace("\\", "/"))))
        proc = mirror_cli(["draft-render", "--course-root", world["target"],
                           "--input-root", clone, "--approval", _approval_name(world)])
        out = proc.stderr + proc.stdout
        # the refusal must be the EARLY corroboration one — the late produced-tree verifier refuses an
        # edited receipt too, but only after the substituted authority has already been believed and
        # recovery has been allowed to write, so the distinctive early wording is what is asserted
        if proc.returncode == 0 or "cannot re-point the canonical authority source" not in out:
            problems.append("an edited receipt re-pointed the canonical authority source: %s"
                            % out[-300:])
        if _ledger_events(str(approval["approval_id"])) != events_before:
            problems.append("the refused re-pointing touched the attempt history")
        if open(index_path, "rb").read() != site_bytes:
            problems.append("the refused re-pointing changed the preview")
        open(receipt_path, "wb").write(receipt_bytes)
        # (g) a REVISION cannot re-point the binding either: it rewrites the receipt, so it runs only
        # from the canonical source the production bound — a clone may not be revised into the record
        proc = mirror_cli(["draft-revise", "--plan", os.path.basename(world["resolved_plan"]),
                           "--approval", _approval_name(world), "--bundle", "bundle.yml",
                           "--input-root", clone])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "CANONICAL authority source" not in out:
            problems.append("a revision from a cloned packet re-pointed the canonical binding: %s"
                            % out[-400:])
        rebound = (_load_yaml(receipt_path).get("authority_source") or {})
        if os.path.normcase(os.path.abspath(str(rebound.get("input_root") or ""))) \
                != os.path.normcase(os.path.abspath(world["input_root"])):
            problems.append("the canonical authority binding moved: %r" % rebound)
        # and the canonical packet still rerenders after both refusals
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the canonical packet no longer rerenders after the refusals: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD43", "FORCED PROCESS DEATH mid-swap recovers deterministically (os._exit, no finally)")
def cd43():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd43-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        target = world["target"]
        state = os.path.join(target, "_state", "course_draft")
        index_path = os.path.join(target, "_site", "index.html")
        good_site = open(index_path, "rb").read()
        good_evidence = open(os.path.join(state, "local_render_evidence.yml"), "rb").read()
        ledger_path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval["approval_id"])

        # (a) KILLED between the two renames: _site has been displaced, nothing promoted yet
        killed = kill_during_rerender(world, "after_displacement")
        if "KILLED AT after_displacement" not in killed.stderr:
            problems.append("the after-displacement kill did not fire: %s"
                            % (killed.stderr + killed.stdout)[-300:])
            return problems
        if os.path.isdir(os.path.join(target, "_site")):
            problems.append("the after-displacement kill left a _site; the seam did not model the "
                            "window")
        if not os.path.isfile(os.path.join(state, "render_transaction.yml")):
            problems.append("no rerender transaction marker survived the kill")
        if not os.path.isdir(os.path.join(state, "previous-site")):
            problems.append("the displaced preview is not at its deterministic owned path")
        events = _ledger_events(str(approval["approval_id"]))
        if not events or events[-1] != "attempt_started":
            problems.append("the killed rerender left no dangling attempt: %r" % events[-3:])
        # the dead run's LOCK is still standing — never auto-released — and the documented human
        # step is to read it and remove it; only then does the next rerender proceed
        proc = render_step(world)
        if proc.returncode == 0 or "locked by another invocation" not in (proc.stderr + proc.stdout):
            problems.append("a dead run's lock did not fail closed for the next invocation")
        if not clear_dead_lock(str(approval["approval_id"])):
            problems.append("the killed run left no lock file to inspect and remove")
        # the next authorized rerender recovers and reaches a valid terminal state
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the rerender after forced death did not recover: %s"
                            % (proc.stderr + proc.stdout)[-500:])
            return problems
        record = _load_yaml(ledger_path)
        names = [e.get("event") for e in record.get("events") or []]
        if names[-3:] != ["attempt_failed", "attempt_started", "rerendered"]:
            problems.append("recovery did not settle the killed attempt before the new one: %r"
                            % names[-4:])
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after recovery: %s" % findings[:2])
        for remnant in ("render_transaction.yml", "previous-site", "render-stage",
                        "previous_render_evidence.yml"):
            if os.path.exists(os.path.join(state, remnant)):
                problems.append("owned remnant %r survived a successful settlement" % remnant)
        if not os.path.isfile(index_path):
            problems.append("recovery left the draft with no preview")

        # (b) KILLED after promotion but before the terminal event is recorded
        killed = kill_during_rerender(world, "after_promotion")
        if "KILLED AT after_promotion" not in killed.stderr:
            problems.append("the after-promotion kill did not fire: %s"
                            % (killed.stderr + killed.stdout)[-300:])
            return problems
        events = _ledger_events(str(approval["approval_id"]))
        if not events or events[-1] != "attempt_started":
            problems.append("the post-promotion kill left no dangling attempt: %r" % events[-3:])
        promoted_site = open(index_path, "rb").read()
        if not clear_dead_lock(str(approval["approval_id"])):
            problems.append("the post-promotion kill left no lock file to inspect and remove")
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the rerender after a post-promotion kill did not settle: %s"
                            % (proc.stderr + proc.stdout)[-500:])
            return problems
        record = _load_yaml(ledger_path)
        settled = [e for e in record.get("events") or []
                   if e.get("event") == "rerendered"
                   and "deterministic recovery" in str(e.get("detail") or "")]
        if not settled:
            problems.append("the promoted-but-unrecorded preview was not settled as a rerender")
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after post-promotion settlement: %s"
                            % findings[:2])
        del promoted_site, good_site, good_evidence

        # (c) an AMBIGUOUS transaction refuses STOP-AND-FLAG without destructive cleanup
        transaction = {
            "schema_type": "course_draft_render_transaction", "kernel_version": cd.KERNEL_VERSION,
            "approval_id": approval["approval_id"], "plan_digest": approval["plan_digest"],
            "run_id": "cd-%s-attempt-999" % approval["approval_id"],
            "course_root": target.replace("\\", "/"),
            "staged_output": "_state/course_draft/render-stage/source/staged-local-output",
            "previous_site": "_state/course_draft/previous-site",
            "previous_evidence": None, "expected_output_digest": "f" * 64,
            "evidence_sha256": "e" * 64, "opened": "2026-08-06T00:00:00",
            "meaning": "a synthetic ambiguous transaction",
        }
        _write_yaml(os.path.join(state, "render_transaction.yml"), transaction)
        site_before = open(index_path, "rb").read()
        proc = render_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "STOP AND FLAG" not in out:
            problems.append("an ambiguous transaction state did not refuse STOP-AND-FLAG: %s"
                            % out[-300:])
        if not os.path.isfile(os.path.join(state, "render_transaction.yml")):
            problems.append("the STOP-AND-FLAG refusal removed the evidence it flagged")
        if open(index_path, "rb").read() != site_before:
            problems.append("the STOP-AND-FLAG refusal mutated the preview")
        # a TAMPERED (foreign-approval) transaction likewise refuses
        _write_yaml(os.path.join(state, "render_transaction.yml"),
                    dict(transaction, approval_id="cda-someone-elses-00000000"))
        proc = render_step(world)
        if proc.returncode == 0 or "STOP AND FLAG" not in (proc.stderr + proc.stdout):
            problems.append("a foreign transaction marker did not refuse STOP-AND-FLAG")
        os.unlink(os.path.join(state, "render_transaction.yml"))
        # and with the remnant cleared, the draft rerenders normally again
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the draft no longer rerenders after the ambiguity was cleared: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD44", "recovery is IDEMPOTENT once its terminal is recorded: a SECOND forced death between "
              "the append and the cleanup settles by cleanup alone, with no duplicate terminal")
def cd44():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd44-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        target = world["target"]
        state = os.path.join(target, "_state", "course_draft")
        approval_id = str(approval["approval_id"])
        ledger_path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval_id)
        index_path = os.path.join(target, "_site", "index.html")

        # (1) an after-promotion hard death: the preview is promoted, its terminal is NOT recorded
        killed = kill_during_rerender(world, "after_promotion")
        if "KILLED AT after_promotion" not in killed.stderr:
            problems.append("the after-promotion kill did not fire: %s"
                            % (killed.stderr + killed.stdout)[-300:])
            return problems
        # (2) the first dead lock is removed through the documented human step
        if not clear_dead_lock(approval_id):
            problems.append("the after-promotion kill left no lock file to inspect and remove")

        # (3)+(4) recovery runs in a SEPARATE process and is destroyed the instant it has durably
        # appended its rerendered terminal — before it can remove the marker or any other remnant
        killed2 = kill_during_recovery_settlement(world)
        if "KILLED AFTER RECOVERY TERMINAL" not in killed2.stderr:
            problems.append("the recovery-terminal kill did not fire: %s"
                            % (killed2.stderr + killed2.stdout)[-400:])
            return problems
        record = _load_yaml(ledger_path)
        events = record.get("events") or []
        if not events or events[-1].get("event") != "rerendered":
            problems.append("recovery did not durably record its terminal before the kill: %r"
                            % [e.get("event") for e in events[-3:]])
            return problems
        killed_run = str(events[-1].get("run_id"))
        rerendered_before = len([e for e in events if e.get("event") == "rerendered"])
        if not os.path.isfile(os.path.join(state, "render_transaction.yml")):
            problems.append("the transaction marker did not survive the kill — the seam did not "
                            "model the window this finding is about")
            return problems
        if cd._dangling_attempt(approval, mirror_root()) is not None:
            problems.append("the killed recovery left a dangling attempt; the state under test is a "
                            "RECORDED terminal with the marker still standing")

        # (5) the second dead lock fails closed
        proc = render_step(world)
        if proc.returncode == 0 or "locked by another invocation" not in (proc.stderr + proc.stdout):
            problems.append("the second dead run's lock did not fail closed: %s"
                            % (proc.stderr + proc.stdout)[-300:])
        # (6) documented human removal, then the authorized rerender runs again
        if not clear_dead_lock(approval_id):
            problems.append("the killed recovery left no lock file to inspect and remove")
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the rerender after an interrupted recovery did not complete: %s"
                            % (proc.stderr + proc.stdout)[-600:])
            return problems

        # (7) the recorded terminal was RECOGNIZED, never duplicated or contradicted
        record = _load_yaml(ledger_path)
        events = record.get("events") or []
        terminals = [e.get("event") for e in events if str(e.get("run_id")) == killed_run
                     and e.get("event") in ("rerendered", "attempt_failed", "produced")]
        if terminals != ["rerendered"]:
            problems.append("the already-recorded terminal was duplicated or contradicted: %r"
                            % terminals)
        if len([e for e in events if e.get("event") == "rerendered"]) != rerendered_before + 1:
            problems.append("settlement wrote an extra rerendered event instead of recognizing the "
                            "one already recorded")
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after idempotent settlement: %s"
                            % findings[:2])
        for remnant in ("render_transaction.yml", "previous-site", "render-stage",
                        "previous_render_evidence.yml"):
            if os.path.exists(os.path.join(state, remnant)):
                problems.append("owned remnant %r survived the idempotent settlement" % remnant)
        if not os.path.isfile(index_path):
            problems.append("the settlement left the draft with no preview")
        # and the draft still rerenders normally afterwards
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the draft no longer rerenders after idempotent settlement: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD45", "a clone-driven REVISION refuses BEFORE any recovery or settlement write: the "
              "recoverable state stays byte-identical and the canonical packet still recovers")
def cd45():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd45-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        target = world["target"]
        state = os.path.join(target, "_state", "course_draft")
        approval_id = str(approval["approval_id"])
        ledger_path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval_id)
        clone = os.path.join(work, "clone-inputs")
        shutil.copytree(world["input_root"], clone)

        # a genuinely RECOVERABLE state: killed between the two renames, so the marker, the displaced
        # preview, and a dangling attempt all stand and no _site exists
        killed = kill_during_rerender(world, "after_displacement")
        if "KILLED AT after_displacement" not in killed.stderr:
            problems.append("the after-displacement kill did not fire: %s"
                            % (killed.stderr + killed.stdout)[-300:])
            return problems
        if not clear_dead_lock(approval_id):
            problems.append("the killed rerender left no lock file to inspect and remove")
        tx_path = os.path.join(state, "render_transaction.yml")
        previous_path = os.path.join(state, "previous-site")
        tx_bytes = open(tx_path, "rb").read()
        ledger_bytes = open(ledger_path, "rb").read()
        previous_before = _tree_digest(previous_path)
        site_before = os.path.isdir(os.path.join(target, "_site"))
        source_before = cd.art._source_digest(cd.Path(target))[0]

        # THE CLONE MAY NOT BUY EVEN A RECOVERY WRITE
        proc = mirror_cli(["draft-revise", "--plan", os.path.basename(world["resolved_plan"]),
                           "--approval", _approval_name(world), "--bundle", "bundle.yml",
                           "--input-root", clone])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "CANONICAL authority source" not in out:
            problems.append("a clone-driven revision was not refused on authority: %s" % out[-400:])
        if open(tx_path, "rb").read() != tx_bytes:
            problems.append("the refused clone revision changed the transaction marker")
        if open(ledger_path, "rb").read() != ledger_bytes:
            problems.append("the refused clone revision touched the attempt history")
        if _tree_digest(previous_path) != previous_before:
            problems.append("the refused clone revision disturbed the displaced preview")
        if os.path.isdir(os.path.join(target, "_site")) != site_before:
            problems.append("the refused clone revision performed a recovery restoration")
        if cd.art._source_digest(cd.Path(target))[0] != source_before:
            problems.append("the refused clone revision changed the draft's source tree")
        if os.path.isfile(_lock_path(approval_id)):
            problems.append("the refused clone revision left a lock standing")

        # the CANONICAL packet still recovers and revises
        def revise(unit_id, text):
            return text.replace(
                "## The misreading to avoid",
                "## A revised misreading section\n\nThis revised paragraph proves the canonical "
                "packet still revises after the refusal.\n\n## The misreading to avoid")

        bundle_step(world, page_mutate=revise)
        proc = revise_step(world)
        if proc.returncode != 0:
            problems.append("the canonical packet could not recover and revise: %s"
                            % (proc.stderr + proc.stdout)[-600:])
            return problems
        record = _load_yaml(ledger_path)
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after the canonical recovery: %s"
                            % findings[:2])
        if os.path.exists(tx_path):
            problems.append("the recovered revision left the transaction marker standing")
        if not os.path.isdir(os.path.join(target, "_site")):
            problems.append("the recovered revision left the draft with no preview")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD46", "an interrupted REVISION swap (target ABSENT, governed tree displaced): a clone-driven "
              "revision refuses on canonical authority BEFORE anything is restored")
def cd46():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd46-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        target = world["target"]
        approval_id = str(approval["approval_id"])
        ledger_path = os.path.join(_mirror_ledger_dir(), "%s.yml" % approval_id)
        clone = os.path.join(work, "clone-inputs")
        shutil.copytree(world["input_root"], clone)

        # (1)+(2) a GENUINE interrupted revision swap — not a rerender interruption: the good tree is
        # displaced to the sibling path and the process dies before the staged revision is promoted
        def revise(unit_id, text):
            return text.replace(
                "## The misreading to avoid",
                "## A revised misreading section\n\nThis revised paragraph gives the interrupted "
                "revision real new content to swap in.\n\n## The misreading to avoid")

        bundle_step(world, page_mutate=revise)
        killed = kill_during_revision_swap(world)
        if "KILLED AFTER REVISION DISPLACEMENT" not in killed.stderr:
            problems.append("the revision-swap kill did not fire: %s"
                            % (killed.stderr + killed.stdout)[-400:])
            return problems
        displaced = cd._previous_path(target)
        staging = cd._staging_path(target)
        if os.path.exists(target):
            problems.append("the kill left a target standing; the seam did not model the "
                            "target-absent window this case is about")
            return problems
        if not os.path.isdir(displaced):
            problems.append("the kill left no displaced governed tree at %s" % displaced)
            return problems
        if not clear_dead_lock(approval_id):
            problems.append("the killed revision left no lock file to inspect and remove")

        # (3) everything the refusal must leave untouched, hashed WHOLE (private state included)
        displaced_before = cd.art._tree_digest(cd.Path(displaced))[0]
        ledger_bytes = open(ledger_path, "rb").read()
        staging_present_before = os.path.isdir(staging)
        staging_before = cd.art._tree_digest(cd.Path(staging))[0] if staging_present_before else None

        # (4)+(5) the CLONE may not buy the restoration write
        proc = mirror_cli(["draft-revise", "--plan", os.path.basename(world["resolved_plan"]),
                           "--approval", _approval_name(world), "--bundle", "bundle.yml",
                           "--input-root", clone])
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "CANONICAL authority source" not in out:
            problems.append("a clone-driven revision over a displaced tree was not refused on "
                            "canonical authority: %s" % out[-400:])
        if os.path.exists(target):
            problems.append("the refused clone revision RESTORED the displaced tree into the target")
        if not os.path.isdir(displaced):
            problems.append("the refused clone revision moved or removed the displaced governed tree")
        elif cd.art._tree_digest(cd.Path(displaced))[0] != displaced_before:
            problems.append("the refused clone revision changed the displaced governed tree")
        if open(ledger_path, "rb").read() != ledger_bytes:
            problems.append("the refused clone revision touched the attempt history")
        if os.path.isdir(staging) != staging_present_before:
            problems.append("the refused clone revision created or reclaimed staging")
        elif staging_present_before \
                and cd.art._tree_digest(cd.Path(staging))[0] != staging_before:
            problems.append("the refused clone revision changed the staging tree")
        if os.path.isfile(_lock_path(approval_id)):
            problems.append("the refused clone revision left lock residue")

        # (6)+(7) only the canonical packet restores, revises, settles, and verifies
        proc = revise_step(world)
        if proc.returncode != 0:
            problems.append("the canonical packet could not recover the interrupted revision: %s"
                            % (proc.stderr + proc.stdout)[-600:])
            return problems
        if not os.path.isdir(target):
            problems.append("the recovered revision left no target tree")
        if os.path.exists(displaced):
            problems.append("the recovered revision left the displaced tree standing")
        if os.path.exists(staging):
            problems.append("the recovered revision left its staging standing")
        record = _load_yaml(ledger_path)
        findings = cd.verify_ledger(record, approval)
        if findings:
            problems.append("the history does not verify after the recovered revision: %s"
                            % findings[:2])
        page = io.open(os.path.join(target, "notes", "unit-01.qmd"), encoding="utf-8").read()
        if "A revised misreading section" not in page:
            problems.append("the recovered revision did not swap in the revised content")
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the recovered draft no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


# =====================================================================================================
# LIVE COURSE-FAMILY PRESENTATION AND THE CURRENT-SETUP INTAKE
# (CURR-COURSE-DRAFT-LIVE-PRESENTATION-INTAKE-001)
# =====================================================================================================
_LIVE = {}


def live_world():
    """One produced draft on the STANDING live-family presentation WITH the course identity selected."""
    if "error" in _LIVE:
        raise AssertionError(_LIVE["error"])
    if "world" in _LIVE:
        return _LIVE
    try:
        work = str(scratch.new_scratch_dir(prefix="cd-live-family-"))
        world = build_world(work, units=2, identity=True, public_site=True)
        # a recognized adjustment, so the intake's plain-language adjustment line is exercised
        plan_path = os.path.join(world["input_root"], "plan.yml")
        plan = _load_yaml(plan_path)
        plan["instructional_baseline"] = {
            "profile": "control_profile:course_draft_baseline", "version": "0.2.0",
            "resolution": "plan_override",
            "modifiers": [{"modifier_id": "stats_visual_intensive",
                           "reason": "this course is taught through graphs, tables, and output"}]}
        _write_yaml(plan_path, plan)
        plan_step(world)
        approve_step(world)
        # the statistics adjustment raises the visual floor to three, so the bundle carries three
        bundle_step(world, figures=3)
        proc = produce_step(world)
        if proc.returncode != 0:
            raise AssertionError("the live-family produce refused: %s"
                                 % (proc.stderr + proc.stdout)[-800:])
        _LIVE["work"] = work
        _LIVE["world"] = world
    except Exception as exc:  # noqa: BLE001
        _LIVE["error"] = "the live-family world could not be built: %s" % exc
        raise
    return _LIVE


def discard_live():
    work = _LIVE.pop("work", None)
    if work:
        _force_writable(work)
        scratch.discard(work)


@case("CD47", "the LIVE FAMILY presentation stages its pinned CSS and identity assets and emits the "
              "live-family settings end to end")
def cd47():
    problems = []
    rt = live_world()
    target = rt["world"]["target"]
    resolved = _load_yaml(rt["world"]["resolved_plan"])

    # the STANDING selection is the live family, resolved without the plan naming it
    site = resolved.get("site_presentation") or {}
    if str(site.get("profile")) != STANDING_PROFILE or str(site.get("version")) != STANDING_VERSION:
        problems.append("the standing site presentation is %r@%r, not the current default"
                        % (site.get("profile"), site.get("version")))
    if str(site.get("resolution")) != "standing_default":
        problems.append("the live family did not resolve as the standing default (%r)"
                        % site.get("resolution"))

    # the pinned stylesheet is staged BYTE-IDENTICAL from the repository-owned asset
    css_rel = _staged_css_rel(resolved)
    repo_css = open(os.path.join(ROOT, *_repo_css_rel(resolved).split("/")), "rb").read()
    staged_css_path = os.path.join(target, *css_rel.split("/"))
    if not os.path.isfile(staged_css_path):
        problems.append("the live family did not stage its stylesheet at %s" % css_rel)
    elif open(staged_css_path, "rb").read() != repo_css:
        problems.append("the staged stylesheet is not the repository-owned asset, byte for byte")

    # every identity asset is staged BY HASH at its declared destination
    identity_record = _load_yaml(os.path.join(ROOT, *IDENTITY_RECORD.split("/")))
    block = identity_record["presentation_identity"]
    expected = [block["logo"], block["hero"]["full"], block["hero"]["responsive"]]
    for entry in expected:
        staged = os.path.join(target, *str(entry["staged_as"]).split("/"))
        if not os.path.isfile(staged):
            problems.append("the identity asset %s was not staged" % entry["staged_as"])
            continue
        if _sha(staged) != str(entry["sha256"]):
            problems.append("the staged identity asset %s does not carry its pinned bytes"
                            % entry["staged_as"])
        if _sha(staged) != _sha(os.path.join(ROOT, *str(entry["path"]).split("/"))):
            problems.append("the staged identity asset %s is not the repository-owned source"
                            % entry["staged_as"])

    # the emitted configuration carries the live-family settings the profile declares
    qcfg_text = io.open(os.path.join(target, "_quarto.yml"), encoding="utf-8").read()
    qcfg = yaml.safe_load(qcfg_text)
    html = (qcfg.get("format") or {}).get("html") or {}
    website = qcfg.get("website") or {}
    navbar = website.get("navbar") or {}
    sidebar = website.get("sidebar") or {}
    for where, got, want in (
            ("lang", qcfg.get("lang"), "en"),
            ("format.html.theme", html.get("theme"), "cosmo"),
            ("format.html.css", html.get("css"), css_rel),
            ("format.html.toc", html.get("toc"), True),
            ("format.html.toc-location", html.get("toc-location"), "right"),
            ("format.html.anchor-sections", html.get("anchor-sections"), True),
            ("format.html.smooth-scroll", html.get("smooth-scroll"), True),
            ("format.html.link-external-newwindow", html.get("link-external-newwindow"), True),
            ("format.html.fontsize", html.get("fontsize"), "1.05em"),
            ("website.navbar.background", navbar.get("background"), "dark"),
            ("website.navbar.pinned", navbar.get("pinned"), True),
            ("website.navbar.logo", navbar.get("logo"), block["logo"]["staged_as"]),
            ("website.navbar.logo-alt", navbar.get("logo-alt"), block["logo"]["alt"]),
            ("website.sidebar.style", sidebar.get("style"), "floating"),
            ("website.sidebar.collapse-level", sidebar.get("collapse-level"), 2),
            ("execute.enabled", (qcfg.get("execute") or {}).get("enabled"), False)):
        if got != want:
            problems.append("_quarto.yml %s is %r, not %r" % (where, got, want))
    if not str(html.get("mainfont") or "").startswith("Inter"):
        problems.append("_quarto.yml format.html.mainfont is %r, not the Inter system stack"
                        % html.get("mainfont"))
    if not str(html.get("monofont") or "").startswith("JetBrains Mono"):
        problems.append("_quarto.yml format.html.monofont is %r, not the JetBrains Mono stack"
                        % html.get("monofont"))

    # open-graph metadata ONLY because this plan records a real public URL
    if website.get("open-graph") is not True or not str(website.get("site-url") or ""):
        problems.append("a plan recording a public URL emitted no open-graph metadata")

    # the sidebar GROUPS the units under one collapsible section
    grouped = [e for e in (sidebar.get("contents") or []) if isinstance(e, dict) and e.get("section")]
    if not grouped:
        problems.append("the live-family sidebar is flat; the family shell groups the unit notes")
    else:
        nested = grouped[0].get("contents") or []
        if not any(str(e.get("href", "")).startswith("notes/unit-") for e in nested):
            problems.append("the grouped sidebar section does not nest the unit pages")

    # the footer is THREE-PART and attributes the identity's holder and family home
    footer = website.get("page-footer")
    if not isinstance(footer, dict):
        problems.append("the live-family footer is %r, not a three-part mapping" % type(footer).__name__)
    else:
        for part in ("left", "center", "right"):
            if not str(footer.get(part) or "").strip():
                problems.append("the three-part footer carries no %s part" % part)
        if IDENTITY_HOLDER not in str(footer.get("left") or ""):
            problems.append("the footer left part does not attribute the identity's holder")
        if "quarto.org" not in str(footer.get("right") or ""):
            problems.append("the footer right part carries no builder attribution")

    # the ONE compiler-owned metadata block, exactly as composed
    landing = io.open(os.path.join(target, "index.qmd"), encoding="utf-8").read()
    if not landing.startswith("---\n"):
        problems.append("the live-family landing carries no compiler-owned metadata block")
    else:
        head = landing.split("---\n", 2)
        meta = yaml.safe_load(head[1]) if len(head) > 2 else {}
        for key, want in (("toc", False), ("page-layout", "full")):
            if meta.get(key) != want:
                problems.append("landing metadata %s is %r, not %r" % (key, meta.get(key), want))
        if not str(meta.get("pagetitle") or "").strip():
            problems.append("landing metadata carries no pagetitle")
        for key in meta:
            if key not in cd.LANDING_METADATA_KEYS:
                problems.append("landing metadata carries the unadmitted key %r" % key)

    # the landing carries a RESPONSIVE hero, its alt text, a selectable title, and a subtitle
    for needle, what in ((block["hero"]["responsive"]["staged_as"], "the responsive hero source"),
                         (block["hero"]["full"]["staged_as"], "the full-width hero in srcset"),
                         ("srcset=", "a responsive srcset"),
                         ("sizes=", "a responsive sizes hint"),
                         ("fig-alt=", "hero alt text"),
                         (".course-hero-img", "the hero image class"),
                         ("{.course-landing-title}", "the selectable course title"),
                         ("{.course-landing-subtitle}", "the human-language subtitle")):
        if needle not in landing:
            problems.append("the landing page carries no %s" % what)
    if " ".join(str(block["hero"]["alt"]).split()) not in " ".join(landing.split()):
        problems.append("the landing hero does not carry the identity's alt text")

    # the RENDERED preview carries the same structure and the staged assets resolve
    site_dir = os.path.join(target, "_site")
    landing_html = io.open(os.path.join(site_dir, "index.html"), encoding="utf-8",
                           errors="replace").read()
    for needle, what in (("course-hero-img", "the hero image"),
                         ("course-landing-title", "the selectable title"),
                         (css_rel.rsplit("/", 1)[-1], "the presentation stylesheet"),
                         ("srcset", "the responsive srcset")):
        if needle not in landing_html:
            problems.append("the rendered landing page carries no %s" % what)
    for entry in expected:
        if not os.path.isfile(os.path.join(site_dir, *str(entry["staged_as"]).split("/"))):
            problems.append("the rendered site does not carry the identity asset %s"
                            % entry["staged_as"])

    # THE RENDERED RESULT: the landing has no contents rail and is full width; a LESSON page still has
    # its right-hand rail. This is the visible half of the live landing treatment.
    if 'id="TOC"' in landing_html or 'doc-toc' in landing_html:
        problems.append("the rendered landing page still carries a contents rail")
    if "page-full" not in landing_html and "page-layout-full" not in landing_html:
        problems.append("the rendered landing page does not use the full-width layout")
    lesson_html = io.open(os.path.join(site_dir, "notes", "unit-01.html"), encoding="utf-8",
                          errors="replace").read()
    if 'id="TOC"' not in lesson_html:
        problems.append("a rendered lesson page lost its right-hand contents rail")
    if "toc-where-this-unit-starts" not in lesson_html and "toc-getting-oriented" not in lesson_html:
        problems.append("the rendered lesson contents rail lists no section entries")

    # sections stay CONDITIONAL on the families the course actually has — and the reference site's
    # other sections are NOT invented here
    for absent in ("Labs", "Activities", "Assignments", "Projects"):
        if absent in qcfg_text:
            problems.append("the emitted configuration carries a %s section the plan never declared"
                            % absent)
        if os.path.isdir(os.path.join(target, absent.lower())):
            problems.append("a %s scaffold was created for a course with no such family" % absent)
    return problems


@case("CD48", "a FROZEN pre-change plan still re-resolves identically, and an old-epoch world still "
              "produces and rerenders after the standing default moved")
def cd48():
    problems = []
    # (1) THE FROZEN PACKET. Committed BEFORE the standing selection moved, carrying the first epoch
    # and its digest. Re-resolving it today must reproduce the approved plan byte-for-byte.
    packet = os.path.join(FIXTURES, "historical_epoch")
    resolved_name = next((n for n in sorted(os.listdir(packet)) if ".resolved." in n), None)
    if resolved_name is None:
        return ["the frozen historical packet carries no resolved plan"]
    frozen = cd.load_plan(os.path.join(packet, resolved_name))
    recorded_digest = cd.plan_digest(frozen)
    if not resolved_name.endswith("%s.yml" % recorded_digest[:12]):
        problems.append("the frozen resolved plan no longer carries its own digest scope")
    epoch = str((frozen.get("resolution") or {}).get("standing_defaults_source") or "")
    epoch_sha = str((frozen.get("resolution") or {}).get("decision_record_sha256") or "")
    if epoch.replace("\\", "/") != HISTORICAL_EPOCH:
        problems.append("the frozen plan records epoch %r, not the first one" % epoch)
    if epoch_sha != _sha(os.path.join(ROOT, *HISTORICAL_EPOCH.split("/"))):
        problems.append("the first epoch record no longer hashes to what the frozen plan bound — a "
                        "recorded epoch is IMMUTABLE, and editing one invalidates every approval that "
                        "resolved from it")
    re_resolved = cd.resolve_plan(frozen, packet, root=ROOT)
    if cd.plan_digest(re_resolved) != recorded_digest:
        differing = [k for k in sorted(set(frozen) | set(re_resolved))
                     if not str(k).startswith("_") and frozen.get(k) != re_resolved.get(k)]
        problems.append("the frozen pre-change plan no longer re-resolves identically; differing: %s"
                        % differing)
    if str((re_resolved.get("site_presentation") or {}).get("profile")) != LEGACY_SITE_PROFILE:
        problems.append("the frozen plan stopped resolving the presentation it was approved with")
    # its recorded approval still validates against it
    approval_name = next((n for n in sorted(os.listdir(packet)) if n.startswith("approval.")), None)
    approval = _load_yaml(os.path.join(packet, approval_name))
    findings = cd.approval_problems(approval, re_resolved,
                                    summary_path=os.path.join(packet, str(approval.get("summary_ref"))),
                                    plan_filename=resolved_name)
    if findings:
        problems.append("the frozen approval no longer authorizes its own plan: %s" % findings[:2])

    # (2) THE CURRENT DEFAULT HAS MOVED, and a NEW plan proves it
    fresh_dir = str(scratch.new_scratch_dir(prefix="cd-kernel-cd48-new-"))
    try:
        fresh = build_world(fresh_dir, units=1)
        plan_step(fresh)
        now = _load_yaml(fresh["resolved_plan"])
        if str((now.get("site_presentation") or {}).get("profile")) != STANDING_PROFILE:
            problems.append("a NEW plan did not resolve the current epoch's presentation")
        if str((now.get("resolution") or {}).get("standing_defaults_source")).replace("\\", "/")                 != CURRENT_EPOCH:
            problems.append("a NEW plan did not record the current epoch")
    finally:
        _force_writable(fresh_dir)
        scratch.discard(fresh_dir)

    # (3) AN OLD-EPOCH WORLD still produces and rerenders end to end, today
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd48-"))
    try:
        world = build_world(work, units=1, epoch=HISTORICAL_EPOCH)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("an old-epoch plan no longer produces: %s"
                            % (proc.stderr + proc.stdout)[-500:])
            return problems
        target = world["target"]
        resolved = _load_yaml(world["resolved_plan"])
        if str((resolved.get("site_presentation") or {}).get("profile")) != LEGACY_SITE_PROFILE:
            problems.append("an old-epoch plan resolved the current epoch's presentation instead")
        legacy_css = os.path.join(target, "styles", "course_site_standard.css")
        repo_css = open(os.path.join(ROOT, "template_profiles", "style_assets",
                                     "course_site_standard.css"), "rb").read()
        if not os.path.isfile(legacy_css) or open(legacy_css, "rb").read() != repo_css:
            problems.append("the old-epoch presentation no longer stages its own stylesheet")
        landing = io.open(os.path.join(target, "index.qmd"), encoding="utf-8").read()
        if landing.startswith("---"):
            problems.append("the old-epoch landing gained compiler-owned metadata it never had")
        if "::: {.course-hero}" not in landing:
            problems.append("the old-epoch landing lost its text hero")
        qcfg = yaml.safe_load(io.open(os.path.join(target, "_quarto.yml"), encoding="utf-8").read())
        if "lang" in qcfg or "toc-location" in ((qcfg.get("format") or {}).get("html") or {}):
            problems.append("the old-epoch emitted config gained live-family keys")
        receipt = _load_yaml(os.path.join(target, *cd.RECEIPT_REL.split("/")))
        if str((receipt.get("site_presentation") or {}).get("profile")) != LEGACY_SITE_PROFILE:
            problems.append("the receipt does not record the presentation it produced under")
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("an old-epoch draft no longer rerenders: %s"
                            % (proc.stderr + proc.stdout)[-400:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD49", "course identity is opt-in, hash-pinned, and path-safe; unpinned or unsafe artwork refuses")
def cd49():
    problems = []
    index = cd._profile_index(ROOT)
    _p, site_record, _s = cd._resolve_pin(index, LIVE_FAMILY_PROFILE, LIVE_FAMILY_VERSION,
                                          "site_presentation")
    _ip, identity_record, _is = cd._resolve_pin(index, IDENTITY_PROFILE, IDENTITY_VERSION,
                                                "presentation_identity")
    pres = cd._presentation(site_record, ROOT)
    identity = cd._identity(identity_record, ROOT)
    resolved = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
    units = [("notes/unit-01.qmd", "Unit one")]

    # (1) NO identity: the same shell falls back honestly rather than borrowing artwork
    plain_cfg = cd._quarto_config(resolved, pres, ["weekly_notes"], units, identity=None)
    if "logo" in (plain_cfg["website"]["navbar"]):
        problems.append("a course with no identity emitted a navbar logo")
    plain_landing = cd._landing_page(resolved, pres, units, identity=None)
    if ".course-hero-img" in plain_landing or "srcset=" in plain_landing:
        problems.append("a course with no identity emitted the image hero")
    if "::: {.course-hero}" not in plain_landing:
        problems.append("the no-identity fallback did not emit the text hero")
    if "center" in plain_cfg["website"]["page-footer"]:
        problems.append("a course with no identity emitted a family-home footer link")

    # (2) an identity whose asset bytes DRIFT from the pin refuses
    import copy
    drifted = copy.deepcopy(identity_record)
    drifted["presentation_identity"]["logo"]["sha256"] = "0" * 64
    try:
        cd._identity(drifted, ROOT)
        problems.append("an identity whose logo hash does not match its bytes was accepted")
    except cd.art.AuthoringRuntimeError as exc:
        if "hashes to" not in str(exc):
            problems.append("the drifted-identity refusal does not name the hash mismatch: %s" % exc)

    # (3) destination and path safety
    for label, mutate, needle in (
            ("a traversing staged destination",
             lambda r: r["presentation_identity"]["logo"].update(
                 {"staged_as": "assets/identity/../../escape.png"}), "traversal"),
            ("a destination outside the identity route",
             lambda r: r["presentation_identity"]["logo"].update(
                 {"staged_as": "notes/sneaky.png"}), "identity asset route"),
            ("an absolute asset path",
             lambda r: r["presentation_identity"]["logo"].update(
                 {"path": "C:/Windows/win.ini"}), "safe repository-relative"),
            ("a traversing asset path",
             lambda r: r["presentation_identity"]["logo"].update(
                 {"path": "template_profiles/../../../etc/passwd"}), "safe repository-relative"),
            ("an unadmitted asset suffix",
             lambda r: r["presentation_identity"]["logo"].update(
                 {"staged_as": "assets/identity/mark.exe"}), "name/suffix vocabulary"),
            ("missing hero alt text",
             lambda r: r["presentation_identity"]["hero"].update({"alt": "tiny"}), "alt text"),
            ("a non-https family home",
             lambda r: r["presentation_identity"]["family_home"].update(
                 {"url": "http://example.org/"}), "not https"),
            ("a bracket-bearing style url",
             lambda r: r["presentation_identity"]["style_reference"].update(
                 {"url": "https://example.org/a(b)"}), "parenthesis")):
        poisoned = copy.deepcopy(identity_record)
        mutate(poisoned)
        try:
            cd._identity(poisoned, ROOT)
            problems.append("%s was accepted" % label)
        except cd.art.AuthoringRuntimeError as exc:
            if needle not in str(exc):
                problems.append("%s refused for the wrong reason: %s" % (label, str(exc)[:160]))

    # (4) a composed shell may embed ONLY the pinned identity artwork
    allowed = [a["staged_as"] for a in identity["_files"]]
    hero = identity["hero_responsive"]["staged_as"]
    alt = 'fig-alt="%s"' % identity["hero_alt"]
    for label, page, needle in (
            ("an unpinned local image",
             "# Title\n\n![](assets/identity/not-pinned.png){%s}\n" % alt, "not one of the identity"),
            ("a remote embed",
             "# Title\n\n![](https://evil.example/x.png){%s}\n" % alt, "not one of the identity"),
            ("a pinned image with no alt text",
             "# Title\n\n![](%s){.course-hero-img}\n" % hero, "bounded fig-alt"),
            ("an srcset offering an unpinned source",
             '# Title\n\n![](%s){srcset="%s 800w, assets/identity/rogue.webp 1400w" %s}\n'
             % (hero, hero, alt), "srcset offers"),
            ("an srcset carrying a remote token",
             '# Title\n\n![](%s){srcset="https://evil.example/x.webp 1400w" %s}\n' % (hero, alt),
             "remote token")):
        findings = cd._scan_shell_text(page, "index.qmd", allowed_images=allowed)
        if not findings:
            problems.append("a composed shell page carrying %s was admitted" % label)
        elif not any(needle in f for f in findings):
            problems.append("%s refused for the wrong reason: %s" % (label, findings[:2]))
    clean = "# Title\n\n![](%s){srcset=\"%s 800w\" %s .course-hero-img}\n" % (hero, hero, alt)
    findings = cd._scan_shell_text(clean, "index.qmd", allowed_images=allowed)
    if findings:
        problems.append("the pinned identity hero was refused on a composed shell page: %s" % findings)

    # (5) the emitted configuration binds its external destinations too
    try:
        cd._validated_quarto_config({"website": {"page-footer": {
            "center": "[elsewhere](https://undeclared.example/)"}}}, allowed_urls=identity["_urls"])
        problems.append("an undeclared external destination in the emitted config was admitted")
    except cd.art.AuthoringRuntimeError as exc:
        if "neither the approved source posture" not in str(exc):
            problems.append("the undeclared-config-link refusal reads wrong: %s" % str(exc)[:160])
    return problems


@case("CD50", "changing the presentation or the identity changes the plan digest and takes a fresh "
              "approval")
def cd50():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd50-"))
    try:
        # the SAME course, resolved three ways, must carry three different plan identities
        digests = {}
        for label, kwargs in (("standing live family", {}),
                              ("live family plus identity", {"identity": True}),
                              ("historical 0.2.0", {"legacy_site": True})):
            sub = os.path.join(work, label.replace(" ", "-"))
            world = build_world(sub, units=1, **kwargs)
            plan_step(world)
            digests[label] = world["plan_digest"]
            world["_dir"] = sub
        if len(set(digests.values())) != 3:
            problems.append("presentation and identity selections do not change the plan identity: %s"
                            % digests)

        # and a produced draft cannot have its identity swapped under the old approval
        world = build_world(os.path.join(work, "drift"), units=1, identity=True)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the identity-bearing produce refused: %s"
                            % (proc.stderr + proc.stdout)[-400:])
            return problems
        resolved_path = world["resolved_plan"]
        resolved = _load_yaml(resolved_path)
        resolved.pop("presentation_identity", None)
        _write_yaml(resolved_path, resolved)
        proc = produce_step(world)
        out = proc.stderr + proc.stdout
        if proc.returncode == 0 or "MATERIAL DRIFT" not in out:
            problems.append("removing the identity from an approved plan did not refuse as drift: %s"
                            % out[-400:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD51", "the pre-approval intake states CONCRETE resolved settings and carries no machine "
              "identifiers")
def cd51():
    problems = []
    rt = live_world()
    summary = io.open(rt["world"]["approval_summary"], encoding="utf-8").read()
    resolved = _load_yaml(rt["world"]["resolved_plan"])

    if cd.CURRENT_SETUP_HEADING not in summary:
        problems.append("the summary carries no %r section" % cd.CURRENT_SETUP_HEADING)
    for heading in ("### 1. Site appearance", "### 2. Course organization", "### 3. Teaching depth",
                    "### 4. Sources and access", "### 5. Output behavior"):
        if heading not in summary:
            problems.append("the current-setup section is missing %r" % heading)

    # the setup must come BEFORE the one question, and the question must still be the only one
    if summary.index(cd.CURRENT_SETUP_HEADING) > summary.index(cd.APPROVAL_QUESTION):
        problems.append("the current setup is shown after the approval question")
    asked = [ln for ln in summary.splitlines()
             if ln.strip().endswith("?") and not ln.lstrip().startswith(("-", "*"))
             and not re.match(r"^\s*\d+\.", ln)]
    if len(asked) != 1 or asked[0].strip() != cd.APPROVAL_QUESTION:
        problems.append("the summary asks %d question line(s); the normal experience asks one" % len(asked))

    # CONCRETE values, not profile titles
    scope = (resolved.get("production_scope") or {}).get("default") or {}
    identity = resolved.get("presentation_identity") or {}
    concrete = [
        ("Governed Courseware live course-site family", "the recognizable appearance name"),
        ("iron-orange accent", "the palette in words"),
        ("JetBrains Mono", "the typography in words"),
        (str(identity.get("logo_alt") or ""), "the course mark alt text"),
        ("lesson pages carry a contents list on the right", "the page-contents behaviour"),
        ("front page uses a wide banner without that rail", "the landing rail exception"),
        ("three parts", "the footer treatment"),
        (IDENTITY_STYLE_LABEL, "the human style reference"),
        (str(resolved.get("target_root")), "the exact local target"),
        ("code execution switched off", "the execution posture"),
        ("Nothing is published", "the no-publication posture"),
        ("no Labs section", "the deliberately absent optional section"),
        ("%s to %s words" % (scope["prose_words"][0], scope["prose_words"][1]), "the prose range"),
        ("%s to %s meaningful figures" % (scope["meaning_bearing_visuals"][0],
                                          scope["meaning_bearing_visuals"][1]), "the visual range"),
        ("At least %s complete worked example" % scope["worked_examples_floor"],
         "the worked-example floor"),
        ("normally %s" % scope["worked_examples_target"], "the worked-example target"),
        ("Cost to students: none", "the zero-cost posture"),
        ("LMS stays authoritative", "the LMS posture"),
        ("statistics / visually intensive material", "the adjustment in ordinary language"),
    ]
    for needle, what in concrete:
        if needle and needle not in summary:
            problems.append("the intake does not state %s (%r)" % (what, needle[:60]))

    # and NONE of the machine vocabulary
    forbidden = ["template_profile:", "control_profile:", "contract:", "runbook:", "check:",
                 "stats_visual_intensive", "hybrid_studio_supported", "sha256", "digest", "kernel",
                 "ledger", "receipt", "schema_type", "record_sha256", "plan_digest",
                 STANDING_VERSION, LIVE_FAMILY_VERSION, IDENTITY_VERSION, "0.2.0"]
    # the intake states the EXACT local target, and a temporary path can contain any word, so the
    # identifier scan measures the summary with that recorded path removed
    scanned = summary.replace(str(resolved.get("target_root") or ""), "<the target folder>")
    for token in forbidden:
        if token in scanned:
            problems.append("the intake leaks the machine identifier %r" % token)
    if sep_check.scan_text(summary):
        problems.append("the intake carries machine/governance vocabulary: %s"
                        % sep_check.scan_text(summary)[:3])

    # a change to a setting is a change to what gets approved
    setup = summary.split(cd.CURRENT_SETUP_HEADING, 1)[1].split("## Course shape", 1)[0]
    if "change" not in setup.lower():
        problems.append("the intake never says the settings can be changed before approval")
    return problems


@case("CD52", "standing defaults are VERSIONED: a recorded epoch is immutable, malicious or drifted "
              "epoch references refuse, and moving the current default touches new plans only")
def cd52():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd52-"))
    try:
        world = build_world(work, units=1, epoch=HISTORICAL_EPOCH)
        info = plan_step(world)
        resolved = _load_yaml(info["resolved_plan"])
        recorded = str((resolved.get("resolution") or {}).get("standing_defaults_source") or "")
        if recorded.replace(chr(92), "/") != HISTORICAL_EPOCH:
            problems.append("a plan recording the first epoch did not resolve from it: %r" % recorded)
        if str((resolved.get("site_presentation") or {}).get("profile")) != LEGACY_SITE_PROFILE:
            problems.append("a first-epoch plan resolved the current epoch's presentation")

        base_plan = _load_yaml(os.path.join(world["input_root"], "plan.yml"))
        good = cd.file_digest(os.path.join(ROOT, *HISTORICAL_EPOCH.split("/")))
        poisons = (
            ("traversal", {"standing_defaults_source": "decisions/../scripts/_course_draft.py",
                           "decision_record_sha256": good}, "traversal"),
            ("outside-route", {"standing_defaults_source": "scripts/_course_draft.py",
                               "decision_record_sha256": good}, "decision route"),
            ("absolute", {"standing_defaults_source": "C:/Windows/win.ini",
                          "decision_record_sha256": good}, "absolute"),
            ("nonexistent", {"standing_defaults_source": "decisions/authoring/no_such.yml",
                             "decision_record_sha256": good}, "does not exist"),
            ("edited-epoch", {"standing_defaults_source": HISTORICAL_EPOCH,
                              "decision_record_sha256": "0" * 64}, "DECISION DRIFT"),
            ("digestless", {"standing_defaults_source": HISTORICAL_EPOCH}, "no digest"),
        )
        for label, resolution, needle in poisons:
            poisoned = dict(base_plan)
            poisoned["resolution"] = resolution
            sub = os.path.join(work, "poison-" + label)
            os.makedirs(sub, exist_ok=True)
            shutil.copy(os.path.join(world["input_root"], "syllabus.standard_three_credit.md"), sub)
            _write_yaml(os.path.join(sub, "plan.yml"), poisoned)
            proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root", sub])
            out = proc.stderr + proc.stdout
            if proc.returncode == 0:
                problems.append("an epoch reference (%s) was accepted" % label)
            elif needle not in out:
                problems.append("an epoch reference (%s) refused for the wrong reason: %s"
                                % (label, out[-200:]))

        # MOVING THE CURRENT DEFAULT affects NEW plans only
        mirror = mirror_root()
        selector_path = os.path.join(mirror, *SELECTOR.split("/"))
        original = open(selector_path, "rb").read()
        try:
            swapped = _load_yaml(selector_path)
            swapped["current_epoch"] = {
                "decision_id": "course_draft_kernel_v02_base_case",
                "record": HISTORICAL_EPOCH,
                "sha256": cd.file_digest(os.path.join(mirror, *HISTORICAL_EPOCH.split("/")))}
            _write_yaml(selector_path, swapped)
            frozen_now = _load_yaml(info["resolved_plan"])
            after = cd.resolve_plan(frozen_now, world["input_root"], root=mirror)
            if cd.plan_digest(after) != cd.plan_digest(frozen_now):
                problems.append("moving the current default changed an ALREADY-RESOLVED plan")
            fresh = build_world(os.path.join(work, "after-move"), units=1)
            proc = mirror_cli(["draft-plan", "--plan", "plan.yml", "--input-root",
                               fresh["input_root"], "--json"])
            if proc.returncode != 0:
                problems.append("a new plan did not resolve after the default moved: %s"
                                % (proc.stderr + proc.stdout)[-300:])
            else:
                import json
                moved = _load_yaml(json.loads(proc.stdout)["resolved_plan"])
                if str((moved.get("site_presentation") or {}).get("profile")) != LEGACY_SITE_PROFILE:
                    problems.append("a NEW plan did not follow the moved current default")
        finally:
            open(selector_path, "wb").write(original)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD53", "the landing metadata is COMPILER-OWNED: the composed block is admitted and every "
              "injected or widened form refuses")
def cd53():
    problems = []
    index = cd._profile_index(ROOT)
    _p, site_record, _s = cd._resolve_pin(index, LIVE_FAMILY_PROFILE, LIVE_FAMILY_VERSION,
                                          "site_presentation")
    _ip, identity_record, _is = cd._resolve_pin(index, IDENTITY_PROFILE, IDENTITY_VERSION,
                                                "presentation_identity")
    pres = cd._presentation(site_record, ROOT)
    identity = cd._identity(identity_record, ROOT)
    resolved = _load_yaml(os.path.join(FIXTURES, "plan.clean.yml"))
    units = [("notes/unit-01.qmd", "Unit one")]

    block = cd._landing_metadata(resolved, pres)
    if not block or block.get("toc") is not False or str(block.get("page-layout")) != "full":
        problems.append("the live family composes no full-width, rail-free landing metadata: %r" % block)
    for key in (block or {}):
        if key not in cd.LANDING_METADATA_KEYS:
            problems.append("the composed metadata carries the unadmitted key %r" % key)

    front = cd._landing_front_matter(block)
    landing = cd._landing_page(resolved, pres, units, identity=identity)
    images = [a["staged_as"] for a in identity["_files"]]
    clean = cd._scan_shell_text(landing, "index.qmd", allowed_images=images,
                                allowed_front_matter=front)
    if clean:
        problems.append("the composed landing was refused by its own grammar: %s" % clean[:2])

    injections = (
        ("an extra executable key", landing.replace("toc: false", "toc: false\nexecute: true"), front),
        ("a widened page-layout", landing.replace("page-layout: full", "page-layout: custom"), front),
        ("an include directive",
         landing.replace("toc: false", "toc: false\ninclude-in-header: evil.html"), front),
        ("a filter directive",
         landing.replace("toc: false", "toc: false\nfilters:\n  - evil.lua"), front),
        ("a second document", "---\ntitle: injected\n---\n\n" + landing, front),
        ("front matter the page composes none of", landing, ""),
    )
    for label, mutated, allowed in injections:
        if not cd._scan_shell_text(mutated, "index.qmd", allowed_images=images,
                                   allowed_front_matter=allowed):
            problems.append("a landing carrying %s was ADMITTED" % label)

    for label, candidate in (
            ("an unadmitted key", {"pagetitle": "A course", "execute": True}),
            ("a non-boolean toc", {"pagetitle": "A course", "toc": "false"}),
            ("an unadmitted layout", {"pagetitle": "A course", "page-layout": "custom"}),
            ("an empty block", {})):
        if not cd._landing_metadata_problems(candidate):
            problems.append("landing metadata with %s validated" % label)

    _op, old_record, _os2 = cd._resolve_pin(index, LEGACY_SITE_PROFILE, LEGACY_SITE_VERSION,
                                            "site_presentation")
    old = cd._presentation(old_record, ROOT)
    if cd._landing_metadata(resolved, old) is not None:
        problems.append("the 0.2.0 presentation composed landing metadata it never declared")
    if cd._landing_front_matter(cd._landing_metadata(resolved, old)) != "":
        problems.append("the 0.2.0 landing gained a front matter block")
    return problems


@case("CD54", "the CURRENT-DEFAULT SELECTOR is measured at runtime exactly as its checker measures "
              "it, and historical plans never consult it at all")
def cd54():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd54-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)  # a sound selector still resolves

        mirror = mirror_root()
        selector_path = os.path.join(mirror, *SELECTOR.split("/"))
        original = open(selector_path, "rb").read()
        sound = _load_yaml(selector_path)

        def poison(writer):
            open(selector_path, "wb").write(original)
            writer(selector_path)

        def malformed(path):
            open(path, "wb").write(b"schema_type: course_draft_default_selector" + b"\n"
                                   b"current_epoch: [unclosed" + b"\n")

        def wrong_schema(path):
            _write_yaml(path, {"schema_type": "course_draft_owner_decision", "current_epoch": {}})

        def id_mismatch(path):
            record = _load_yaml(path)
            record["current_epoch"] = dict(record["current_epoch"],
                                           decision_id="course_draft_kernel_v02_base_case")
            _write_yaml(path, record)

        def unlisted(path):
            record = _load_yaml(path)
            current = str((record.get("current_epoch") or {}).get("decision_id"))
            record["known_epochs"] = [e for e in record.get("known_epochs") or []
                                      if str(e.get("decision_id")) != current]
            _write_yaml(path, record)

        def epoch_drift(path):
            record = _load_yaml(path)
            record["current_epoch"] = dict(record["current_epoch"], sha256="0" * 64)
            _write_yaml(path, record)

        try:
            for label, writer in (("malformed YAML", malformed), ("wrong schema", wrong_schema),
                                  ("current decision-id mismatch", id_mismatch),
                                  ("current epoch not in known_epochs", unlisted),
                                  ("current epoch digest drift", epoch_drift)):
                poison(writer)
                fresh = build_world(os.path.join(work, "s-" + label.split()[0]), units=1)
                before = _tree_digest(fresh["input_root"]) if os.path.isdir(fresh["input_root"]) else {}
                proc = mirror_cli(["draft-plan", "--plan", "plan.yml",
                                   "--input-root", fresh["input_root"]])
                out = proc.stderr + proc.stdout
                if proc.returncode == 0:
                    problems.append("a selector with %s steered a live run" % label)
                if "Traceback" in out:
                    problems.append("a selector with %s produced a traceback, not a refusal" % label)
                if "REFUSED" not in out and proc.returncode != 0 and "refus" not in out.lower():
                    problems.append("a selector with %s did not refuse in the controlled idiom: %s"
                                    % (label, out[-160:]))
                # a refusal writes NOTHING: no resolved plan, summary, template, or target
                leftovers = [n for n in sorted(os.listdir(fresh["input_root"]))
                             if ".resolved." in n or n.startswith(("approval_summary.",
                                                                   "approval_template.",
                                                                   "approval."))]
                if leftovers:
                    problems.append("a refused selector (%s) still emitted plan artifacts: %s"
                                    % (label, leftovers))
                if os.path.isdir(fresh["target"]):
                    problems.append("a refused selector (%s) created the target" % label)
                del before

            # A HISTORICAL plan re-resolves even while the selector is unusable: historical operations
            # read the epoch the plan recorded and never consult the current pointer at all.
            poison(malformed)
            packet = os.path.join(ROOT, "examples", "course_draft_fixtures", "historical_epoch")
            name = next(n for n in sorted(os.listdir(packet)) if ".resolved." in n)
            frozen = cd.load_plan(os.path.join(packet, name))
            with mirror_modules("_course_draft") as (cd_m,):
                again = cd_m.resolve_plan(cd_m.load_plan(os.path.join(packet, name)), packet,
                                          root=mirror)
                if cd_m.plan_digest(again) != cd.plan_digest(frozen):
                    problems.append("a historical plan stopped re-resolving while the current selector "
                                    "was malformed — historical operations must not consult it")
        finally:
            open(selector_path, "wb").write(original)
            if _load_yaml(selector_path) != sound:
                problems.append("the selector was not restored after the negative cases")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD55", "the RENDERED live-family preview fits a narrow viewport: no document overflow, the hero "
              "and landing text stay inside it, and the desktop lesson rail survives")
def cd55():
    problems = []
    # THE TRACKED PROBE MUST IMPORT. It is a committed module of this repository, so a missing or broken
    # scripts/_render_probe.py is a defect in the tranche — never an environment excuse.
    try:
        import _render_probe as probe
    except Exception as exc:  # noqa: BLE001
        return ["the tracked render probe scripts/_render_probe.py did not import (%s: %s) — a broken "
                "committed module is an ERROR, never a skipped prerequisite"
                % (type(exc).__name__, exc)]

    # ONLY the genuine absence of an installed browser is a prerequisite. Ask BEFORE doing any work, so
    # the skip decision cannot be contaminated by a later malfunction.
    try:
        probe.find_browser()
    except probe.BrowserUnavailable as exc:
        skip_case("CD55", str(exc))
        return []
    except Exception as exc:  # noqa: BLE001
        return ["browser discovery failed in a way that is not absence (%s: %s) — that is an ERROR"
                % (type(exc).__name__, exc)]

    rt = live_world()
    site = os.path.join(rt["world"]["target"], "_site")
    if not os.path.isdir(site):
        return ["the live-family world rendered no preview to measure"]

    # From here on EVERY probe failure is a test error: the browser is installed, so the case is
    # obliged to run. ProbeFailure is caught only to name it clearly, and never to excuse it.
    try:
        narrow = probe.measure(probe.page_url(site, "index.html"), width=390, mobile=True)
        lesson_narrow = probe.measure(probe.page_url(site, "notes/unit-01.html"), width=390,
                                      mobile=True)
        wide = probe.measure(probe.page_url(site, "notes/unit-01.html"), width=1440, mobile=False)
    except probe.BrowserUnavailable as exc:
        return ["the browser was discovered and then reported unavailable mid-run (%s) — that is a "
                "probe defect, not a prerequisite" % exc]
    except probe.ProbeFailure as exc:
        return ["the render probe failed against an INSTALLED browser: %s" % exc]

    for label, facts in (("the narrow landing", narrow), ("the narrow lesson page", lesson_narrow)):
        if int(facts["scrollWidth"]) > int(facts["clientWidth"]):
            problems.append("%s overflows horizontally: scrollWidth %s exceeds clientWidth %s"
                            % (label, facts["scrollWidth"], facts["clientWidth"]))
        if facts.get("offenderCount"):
            problems.append("%s has %d element(s) crossing the viewport, e.g. %s"
                            % (label, facts["offenderCount"], facts.get("offenders", [])[:3]))
    viewport = int(narrow["clientWidth"])
    for key in ("hero", "title", "subtitle", "footer"):
        box = narrow.get(key)
        if not box:
            if key in ("hero", "title", "subtitle"):
                problems.append("the narrow landing carries no %s to measure" % key)
            continue
        if box["left"] < -0.5 or box["right"] > viewport + 0.5:
            problems.append("the narrow landing's %s runs outside the viewport (left=%d right=%d "
                            "viewport=%d)" % (key, box["left"], box["right"], viewport))
    toc = wide.get("toc")
    if not toc or toc["width"] <= 0:
        problems.append("the desktop lesson page lost its right-hand contents rail")
    elif toc["right"] > int(wide["clientWidth"]) + 0.5:
        problems.append("the desktop lesson rail runs outside the viewport")
    if int(wide["scrollWidth"]) > int(wide["clientWidth"]):
        problems.append("the desktop lesson page overflows horizontally")
    return problems


def _cd56_started(count):
    """PRE-CLEANUP: the browser must demonstrably have been RUNNING, and the count must be a real count.

    Written as a predicate rather than inline so the negative controls can prove the same expression the
    live case uses rejects an unknown value. The old -1 sentinel passed the previous `== 0` phrasing of
    this question and the `> 0` phrasing of the one below, which is how an unmeasured cleanup reported
    success; nothing that is not a genuine nonnegative count may satisfy either.
    """
    return isinstance(count, int) and not isinstance(count, bool) and count >= 1


def _cd56_reclaimed(count):
    """POST-CLEANUP: EXACTLY zero processes remain, and the count must be a real count."""
    return isinstance(count, int) and not isinstance(count, bool) and count == 0


@case("CD56", "the render probe distinguishes an ABSENT browser from a BROKEN one, isolates the browser's "
              "process group off Windows, and leaves neither a live process nor a profile behind")
def cd56():
    import glob
    problems = []
    try:
        import _render_probe as probe
    except Exception as exc:  # noqa: BLE001
        return ["the tracked render probe did not import (%s: %s)" % (type(exc).__name__, exc)]

    pattern = os.path.join(tempfile.gettempdir(), "cd-render-probe-*")

    def owned_dirs():
        return set(glob.glob(pattern))

    # (0) the vocabulary itself is split, and absence is NOT a subclass anything else can masquerade as
    if not issubclass(probe.BrowserUnavailable, probe.ProbeError) \
            or not issubclass(probe.ProbeFailure, probe.ProbeError):
        problems.append("the probe exception vocabulary is not rooted in one base")
    if issubclass(probe.ProbeFailure, probe.BrowserUnavailable) \
            or issubclass(probe.BrowserUnavailable, probe.ProbeFailure):
        problems.append("ProbeFailure and BrowserUnavailable are related by inheritance, so a "
                        "malfunction could be caught as an absence")

    # (a) NO BROWSER INSTALLED -> BrowserUnavailable, and nothing is created at all
    before = owned_dirs()
    saved_candidates, saved_which = probe.BROWSER_CANDIDATES, probe.shutil.which
    try:
        probe.BROWSER_CANDIDATES = ()
        probe.shutil.which = lambda _name: None
        try:
            probe.measure("file:///nonexistent.html", width=390)
            problems.append("a machine with no installed browser did not raise BrowserUnavailable")
        except probe.BrowserUnavailable as exc:
            if probe.BROWSER_ABSENT_REASON not in str(exc):
                problems.append("the absence reason is not the stable one CD55 emits: %s" % exc)
        except Exception as exc:  # noqa: BLE001
            problems.append("browser absence raised %s, not BrowserUnavailable" % type(exc).__name__)
    finally:
        probe.BROWSER_CANDIDATES, probe.shutil.which = saved_candidates, saved_which
    if owned_dirs() - before:
        problems.append("the absent-browser path created a profile directory")

    # (b) POPEN FAILS AFTER THE PROFILE EXISTS -> ProbeFailure, and the profile is removed
    before = owned_dirs()
    saved_popen = probe.subprocess.Popen
    try:
        def refuse(*_a, **_k):
            raise OSError("synthetic launch failure (validator-injected)")
        probe.subprocess.Popen = refuse
        try:
            probe.measure("file:///nonexistent.html", width=390)
            problems.append("a browser that cannot launch did not raise")
        except probe.BrowserUnavailable:
            problems.append("a LAUNCH failure was reported as browser ABSENCE — the two must not be "
                            "confusable, or a broken environment reads as an unequipped one")
        except probe.ProbeFailure as exc:
            if "could not be launched" not in str(exc):
                problems.append("the launch-failure refusal reads wrong: %s" % str(exc)[:120])
        except Exception as exc:  # noqa: BLE001
            problems.append("a launch failure raised %s, not ProbeFailure" % type(exc).__name__)
    finally:
        probe.subprocess.Popen = saved_popen
    leaked = owned_dirs() - before
    if leaked:
        problems.append("a failed launch stranded its own profile directory: %s" % sorted(leaked)[:2])

    # (c) THE BROWSER STARTS BUT DEVTOOLS NEVER COMES UP -> ProbeFailure, no process or profile left
    before = owned_dirs()
    saved_open = probe.urllib.request.urlopen
    try:
        def broken(*_a, **_k):
            raise OSError("synthetic DevTools discovery failure (validator-injected)")
        probe.urllib.request.urlopen = broken
        try:
            probe.measure(probe.page_url(os.path.dirname(os.path.abspath(__file__)), "."), width=390)
            problems.append("a DevTools discovery failure did not raise")
        except probe.BrowserUnavailable:
            problems.append("a DEVTOOLS failure was reported as browser ABSENCE")
        except probe.ProbeFailure:
            pass
        except Exception as exc:  # noqa: BLE001
            problems.append("a DevTools failure raised %s, not ProbeFailure" % type(exc).__name__)
    finally:
        probe.urllib.request.urlopen = saved_open
    leaked = owned_dirs() - before
    if leaked:
        problems.append("a DevTools failure stranded profile directories: %s" % sorted(leaked)[:2])

    # (d) A PROFILE THAT WILL NOT GO IS SURFACED, never silently accepted
    saved_remove = probe._remove_owned_profile
    try:
        probe._remove_owned_profile = lambda _p, attempts=12: False
        try:
            probe._shutdown(None, _DeadProc(), os.path.join(tempfile.gettempdir(),
                                                            "cd-render-probe-synthetic"))
            problems.append("an unremovable profile was accepted silently")
        except probe.ProbeFailure as exc:
            if "could not be removed" not in str(exc):
                problems.append("the unremovable-profile refusal reads wrong: %s" % str(exc)[:120])
        except Exception as exc:  # noqa: BLE001
            problems.append("an unremovable profile raised %s, not ProbeFailure" % type(exc).__name__)
    finally:
        probe._remove_owned_profile = saved_remove

    # (e) NON-WINDOWS PROCESS ISOLATION, proven WITHOUT signalling anything.
    # Popen leaves a child in the CALLER's process group unless told otherwise, so a killpg-based
    # cleanup on Linux would signal the validator itself. The launch shape and the group guard are
    # asserted directly; no signal is ever sent in this case.
    posix_kwargs = probe._launch_kwargs(posix=True)
    if posix_kwargs.get("start_new_session") is not True:
        problems.append("the non-Windows launch does not start a new session, so a later group "
                        "termination could signal this validator's own process group")
    windows_kwargs = probe._launch_kwargs(posix=False)
    if "start_new_session" in windows_kwargs:
        problems.append("the Windows launch gained a POSIX-only session flag")
    for stream in ("stdout", "stderr"):
        if stream not in posix_kwargs or stream not in windows_kwargs:
            problems.append("the launch no longer silences %s" % stream)
    # the guard that makes group termination safe at all: OUR OWN group is never a target
    if probe._owned_group(os.getpid()) is not None:
        problems.append("_owned_group returned this process's own group — cleanup could signal the "
                        "validator itself")
    if probe._owned_group(None) is not None or probe._owned_group(0) is not None:
        problems.append("_owned_group returned a group for an absent pid")

    # (f) NEGATIVE CONTROLS ON THE CLEANUP EVIDENCE ITSELF. The live case below only means something if
    # "I could not measure it" is INCAPABLE of passing. These drive the measurement seams directly and
    # require every unknown state to refuse. They are written to hold on either platform, because the
    # defect they guard against — an unsupported or broken counter reading as a clean result — is
    # precisely what a platform-shaped skip would hide.
    def refuses(what, call):
        try:
            value = call()
        except probe.ProbeFailure:
            return
        except Exception as exc:  # noqa: BLE001
            problems.append("%s raised %s instead of ProbeFailure" % (what, type(exc).__name__))
            return
        problems.append("%s returned %r instead of refusing — an UNMEASURED cleanup would then pass"
                        % (what, value))

    synthetic = os.path.join(tempfile.gettempdir(), "cd-render-probe-synthetic-control")

    # f1. AN UNAVAILABLE PROCESS QUERY cannot yield a count. With no PowerShell on the machine the
    #     question is unanswerable, and unanswerable must not resolve to zero.
    saved_which, saved_run = probe.shutil.which, probe.subprocess.run
    try:
        probe.shutil.which = lambda _name: None

        def unreachable(*_a, **_k):
            raise AssertionError("the process query ran despite no PowerShell being available")
        probe.subprocess.run = unreachable
        # the resolver directly, so this control proves the same thing on a platform whose counter
        # would have refused a step earlier anyway
        refuses("the PowerShell resolver with no PowerShell installed", probe._powershell)
        refuses("an unavailable process query", lambda: probe.profile_process_count(synthetic))
    finally:
        probe.shutil.which, probe.subprocess.run = saved_which, saved_run

    # f2. MALFORMED, EMPTY, OR SENTINEL OUTPUT cannot yield a count either.
    for label, text in (("an empty", ""), ("a whitespace-only", "   \n"),
                        ("a non-numeric", "Count : many"), ("a negative-sentinel", "-1")):
        refuses("%s process-query result" % label,
                lambda text=text: probe._parse_process_count(text, synthetic))

    # f3. A QUERY THAT FAILS, TIMES OUT, OR ANSWERS NONSENSE fails the count, exercised through the
    #     Windows branch itself where that branch can run.
    if os.name == "nt":
        saved_run = probe.subprocess.run
        try:
            for label, reply in (
                    ("a failed", lambda *_a, **_k: subprocess.CompletedProcess(
                        _a[0] if _a else [], 1, "", "synthetic query failure (validator-injected)")),
                    ("a nonsense-answering", lambda *_a, **_k: subprocess.CompletedProcess(
                        _a[0] if _a else [], 0, "Count : many", "")),
                    ("an empty-answering", lambda *_a, **_k: subprocess.CompletedProcess(
                        _a[0] if _a else [], 0, "", ""))):
                probe.subprocess.run = reply
                refuses("%s process query" % label,
                        lambda: probe.profile_process_count(synthetic))

            def times_out(*_a, **_k):
                raise subprocess.TimeoutExpired("powershell", 60)
            probe.subprocess.run = times_out
            refuses("a timed-out process query", lambda: probe.profile_process_count(synthetic))
        finally:
            probe.subprocess.run = saved_run

    # f4. THE OLD SENTINEL CAN NO LONGER SATISFY EITHER SIDE. -1 used to pass both `live_before == 0`
    #     and `live_after > 0`, which is the whole defect: the case reported a cleanup it never measured.
    for unknown in (-1, None, "0", True):
        if _cd56_started(unknown) or _cd56_reclaimed(unknown):
            problems.append("the unknown process-count value %r still satisfies a cleanup assertion — "
                            "a case that measures nothing could pass again" % (unknown,))

    # f5. THE POSIX PATH MUST NOT PASS MERELY BECAUSE THE WINDOWS COUNTER IS UNSUPPORTED THERE. Off
    #     Windows the counter refuses outright, so it cannot be mistaken for evidence, and the group
    #     evidence that replaces it refuses every state it cannot determine — including, always, this
    #     validator's own group, which is neither inspected nor signalled.
    if os.name != "nt":
        refuses("the Windows process counter asked off Windows",
                lambda: probe.profile_process_count(synthetic))
        refuses("group evidence for an absent pid", lambda: probe.owned_process_group(0))
        refuses("group evidence for no recorded group", lambda: probe.owned_group_is_live(None))
        refuses("group evidence about the validator's OWN process",
                lambda: probe.owned_process_group(os.getpid()))
        refuses("a liveness question about the validator's OWN group",
                lambda: probe.owned_group_is_live(os.getpgid(0)))
    else:
        refuses("POSIX group evidence asked on Windows",
                lambda: probe.owned_process_group(os.getpid()))
        refuses("POSIX group liveness asked on Windows", lambda: probe.owned_group_is_live(1))

    # (g) NOTHING THE PROBE LAUNCHED IS STILL RUNNING AFTER CLEANUP. Scoped strictly to a process this
    # case creates itself, with its own temporary profile, and MEASURED on both sides — a measurement
    # that cannot be taken fails the case instead of passing it.
    #
    # An honest note about what the root-process check is worth here: on Windows `msedge.exe` acts as a
    # LAUNCHER — it exits with status 0 within a fraction of a second and hands the real browser to a
    # DETACHED process outside its tree. So "the process we started has terminated" is nearly free, and
    # asserting only that would overstate the evidence. The load-bearing assertions are the other two:
    # the browser was demonstrably RUNNING before cleanup, and afterwards nothing references this profile
    # (Windows) or remains in the group start_new_session gave the browser alone (everywhere else).
    try:
        browser = probe.find_browser()
    except probe.BrowserUnavailable:
        browser = None
    if browser:
        own_profile = tempfile.mkdtemp(prefix="cd-render-probe-")
        own = None
        owned_group = None
        try:
            own = probe.subprocess.Popen(
                [browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
                 "--disable-extensions", "--remote-debugging-port=0",
                 "--user-data-dir=%s" % own_profile, "about:blank"],
                **probe._launch_kwargs())
            # let the browser actually come up (or the launcher hand off and exit)
            port_file = os.path.join(own_profile, "DevToolsActivePort")
            for _ in range(80):
                if os.path.isfile(port_file):
                    break
                time.sleep(0.1)

            # BEFORE: the browser must be demonstrably running, by whichever measurement this platform
            # can actually take. Neither measurement has a value meaning "I do not know" — they raise.
            if os.name == "nt":
                if not _cd56_started(probe.profile_process_count(own_profile)):
                    problems.append("no process held the test's own profile before cleanup, so the "
                                    "browser never started and cleanup proves nothing")
            else:
                owned_group = probe.owned_process_group(own.pid)
                if not probe.owned_group_is_live(owned_group):
                    problems.append("the browser-owned process group %d held nothing before cleanup, "
                                    "so the browser never started and cleanup proves nothing"
                                    % owned_group)

            probe._terminate_owned_tree(own, own_profile)

            # the asked-for assertion: the launched ROOT process is in a terminated state
            for _ in range(20):
                if own.poll() is not None:
                    break
                time.sleep(0.25)
            if own.poll() is None:
                problems.append("the launched root browser process was still running after cleanup")

            # AFTER, the assertion with teeth: nothing the probe launched survives. Cleanup is allowed
            # to take a moment — each settle step re-measures — but it is not allowed to leave anything
            # behind, and the terminal state must be an exact zero rather than merely "not more".
            #
            # The window is generous ON PURPOSE, and generosity costs nothing here: the loop exits the
            # instant the count reaches zero, so a clean run pays one query. It matters because Chromium
            # hands the real browser to a DETACHED process and `taskkill /T` returns before that process
            # has finished exiting; on a loaded machine — this suite alone drives three browser-bearing
            # cases — a ~12-second bound occasionally expired while cleanup was still in progress and
            # reported a leak that was not one. Widening the bound does not weaken the assertion: the
            # terminal state must still be EXACTLY zero, so a real leak, which never clears, still fails.
            if os.name == "nt":
                live_after = probe.profile_process_count(own_profile)
                for _ in range(40):
                    if _cd56_reclaimed(live_after):
                        break
                    time.sleep(0.25)
                    live_after = probe.profile_process_count(own_profile)
                if not _cd56_reclaimed(live_after):
                    problems.append("%d process(es) still reference the test's own profile after "
                                    "cleanup — the probe's termination did not reclaim what it "
                                    "launched" % live_after)
            else:
                still_live = probe.owned_group_is_live(owned_group)
                for _ in range(60):
                    if not still_live:
                        break
                    time.sleep(0.25)
                    still_live = probe.owned_group_is_live(owned_group)
                if still_live:
                    problems.append("processes remain in the browser-owned process group %d after "
                                    "cleanup — the probe's termination did not reclaim what it "
                                    "launched" % owned_group)
        except probe.ProbeFailure as exc:
            problems.append("the process-cleanup evidence could not be MEASURED (%s) — an unmeasured "
                            "cleanup is a failure of this case, never a pass" % exc)
        except Exception as exc:  # noqa: BLE001
            problems.append("the process-termination case could not run: %s: %s"
                            % (type(exc).__name__, exc))
        finally:
            if own is not None:
                with contextlib.suppress(Exception):
                    own.kill()
                    own.wait(timeout=10)
            if owned_group is not None:
                # end only the group THIS case created; owned_process_group already refused to hand
                # back the validator's own, so nothing here can reach it
                with contextlib.suppress(Exception):
                    os.killpg(owned_group, probe.signal.SIGKILL)
            probe._sweep_by_profile(own_profile)
            probe._remove_owned_profile(own_profile)
        if os.path.isdir(own_profile):
            problems.append("the process-termination case left its own profile behind")

    # (h) the SUCCESS path still leaves nothing behind
    before = owned_dirs()
    rt = live_world()
    site = os.path.join(rt["world"]["target"], "_site")
    try:
        probe.measure(probe.page_url(site, "index.html"), width=390, mobile=True)
    except probe.ProbeError as exc:
        problems.append("the success path failed: %s" % exc)
    leaked = owned_dirs() - before
    if leaked:
        problems.append("a SUCCESSFUL probe run left its profile behind: %s" % sorted(leaked)[:2])
    return problems


@case("CD57", "the SECTIONED navigation default: a no-family course carries Notes and Resources only, "
              "each opening on its own Overview, and nothing empty is scaffolded")
def cd57():
    problems = []
    rt = roundtrip_world()
    target = rt["world"]["target"]
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    qcfg_text = io.open(os.path.join(target, "_quarto.yml"), encoding="utf-8").read()
    qcfg = yaml.safe_load(qcfg_text)
    website = qcfg.get("website") or {}

    # (a) the TOP BAR is the family signature and does not vary by course
    navbar = [str(e.get("text")) for e in ((website.get("navbar") or {}).get("left") or [])]
    if navbar != ["Home", "Syllabus", "Schedule"]:
        problems.append("the top navigation is %r, not Home/Syllabus/Schedule" % navbar)

    # (b) the SIDEBAR is one section per family, each opening on its own Overview
    contents = (website.get("sidebar") or {}).get("contents") or []
    sections = [str(e.get("section")) for e in contents if isinstance(e, dict) and e.get("section")]
    if sections != ["Notes", "Resources"]:
        problems.append("the sidebar sections are %r, not exactly Notes and Resources" % sections)
    by_name = {str(e.get("section")): e for e in contents if isinstance(e, dict) and e.get("section")}
    units = resolved.get("units") or []
    notes = by_name.get("Notes") or {}
    notes_kids = notes.get("contents") or []
    if not notes_kids or str((notes_kids[0] or {}).get("text")) != "Overview":
        problems.append("the Notes section does not open on an Overview entry: %r" % notes_kids[:1])
    if len(notes_kids) != len(units) + 1:
        problems.append("Notes carries %d entries for %d units plus an overview"
                        % (len(notes_kids), len(units)))
    for position, unit in enumerate(units, start=1):
        want_href = "notes/%s.qmd" % (unit or {}).get("unit_id")
        want_text = "%d — %s" % (position, str((unit or {}).get("title")))
        got = notes_kids[position] if position < len(notes_kids) else {}
        if str(got.get("href")) != want_href or str(got.get("text")) != want_text:
            problems.append("Notes entry %d is %r, not the numbered unit %r"
                            % (position, got, {"href": want_href, "text": want_text}))
    res_kids = (by_name.get("Resources") or {}).get("contents") or []
    if [str(k.get("text")) for k in res_kids] != ["Overview"]:
        problems.append("Resources is not exactly one Overview entry: %r" % res_kids)
    if str((res_kids or [{}])[0].get("href")) != "resources/index.qmd":
        problems.append("the Resources overview does not route to resources/index.qmd: %r" % res_kids)

    # (c) the resources overview MOVED, and no root-level copy is left behind
    if not os.path.isfile(os.path.join(target, "resources", "index.qmd")):
        problems.append("the compiler-owned resources overview was not staged at resources/index.qmd")
    if os.path.isfile(os.path.join(target, "resources.qmd")):
        problems.append("a second, root-level resources.qmd was left behind")

    # (d) NOTHING is scaffolded for a family this course does not have
    for name in ("labs", "activities", "assignments", "projects"):
        if os.path.isdir(os.path.join(target, name)):
            problems.append("a course with no %s family carries a %s/ scaffold" % (name, name))
        if name.capitalize() in qcfg_text:
            problems.append("a course with no %s family carries %s navigation"
                            % (name, name.capitalize()))

    # (e) the render allow-list is EXPLICIT: one entry per public family, no recursive root glob
    render_list = [str(e) for e in ((qcfg.get("project") or {}).get("render") or [])]
    if "*.qmd" in render_list:
        problems.append("the emitted render allow-list carries a bare recursive *.qmd glob")
    for entry in ("index.qmd", "syllabus.qmd", "schedule.qmd", "resources/*.qmd", "notes/*.qmd"):
        if entry not in render_list:
            problems.append("the render allow-list is missing %s: %r" % (entry, render_list))
    for entry in render_list:
        if entry.startswith("labs/"):
            problems.append("a course with no lab family renders out of labs/: %r" % render_list)

    # (f) the stylesheet this profile pins is the one that staged, byte for byte
    css_rel = _staged_css_rel(resolved)
    repo_css = os.path.join(ROOT, *_repo_css_rel(resolved).split("/"))
    staged_css = os.path.join(target, *css_rel.split("/"))
    if not os.path.isfile(staged_css):
        problems.append("the pinned stylesheet did not stage at %s" % css_rel)
    elif open(staged_css, "rb").read() != open(repo_css, "rb").read():
        problems.append("the staged stylesheet is not its repository-owned asset, byte for byte")

    # (f2) NEGATIVE CONTROLS on the route guard. The route is profile-supplied and is joined onto the
    # approved target root and written, exactly like the stylesheet's staged_as — so it is checked the
    # same way, and these prove the check fires rather than merely existing.
    import copy
    base_pres = cd._presentation(
        cd._resolve_pin(cd._profile_index(ROOT), (resolved.get("site_presentation") or {}).get("profile"),
                        (resolved.get("site_presentation") or {}).get("version"),
                        "site_presentation")[1], ROOT)
    for label, bad_route in (("absolute", "C:/escape/resources.qmd"),
                             ("traversing", "../../escape/resources.qmd"),
                             ("not a page", "resources/index.html")):
        poisoned = copy.deepcopy(base_pres)
        poisoned["resources_page"] = dict(poisoned.get("resources_page") or {}, route=bad_route)
        try:
            cd._resources_route(poisoned)
            problems.append("a %s resources route (%r) was accepted; it is joined onto the approved "
                            "target root and written" % (label, bad_route))
        except cd.art.AuthoringRuntimeError:
            pass
        except Exception as exc:  # noqa: BLE001
            problems.append("a %s resources route raised %s, not a controlled refusal"
                            % (label, type(exc).__name__))
    # and the ordinary route still resolves
    if cd._resources_route(base_pres) != "resources/index.qmd":
        problems.append("the guard changed what the ordinary route resolves to")

    # (g) the RENDERED site agrees, and carries no dormant family
    site_dir = os.path.join(target, "_site")
    if not os.path.isfile(os.path.join(site_dir, "resources", "index.html")):
        problems.append("the rendered site has no resources/index.html")
    if os.path.isfile(os.path.join(site_dir, "resources.html")):
        problems.append("the rendered site still carries a root-level resources.html")
    for name in ("labs", "activities", "assignments", "projects"):
        if os.path.isdir(os.path.join(site_dir, name)):
            problems.append("the rendered site carries a %s/ directory" % name)
    return problems


@case("CD58", "a SUPPORTED lab family appears in the sidebar only, carries only real lab pages, and "
              "never reaches the top navigation")
def cd58():
    problems = []
    rt = roundtrip_world()
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    index = cd._profile_index(ROOT)
    site = resolved.get("site_presentation") or {}
    _p, record, _s = cd._resolve_pin(index, site.get("profile"), site.get("version"),
                                     "site_presentation")
    pres = cd._presentation(record, ROOT)
    unit_pages = [("notes/unit-01.qmd", "Unit one"), ("notes/unit-02.qmd", "Unit two")]
    labs = [("labs/lab-01.qmd", "Lab 1 — Resampling"), ("labs/lab-02.qmd", "Lab 2 — Bootstrap")]

    # WITH a lab family declared, and real lab pages to show
    cfg = cd._quarto_config(resolved, pres, ["weekly_notes", "labs"], unit_pages,
                            family_pages={"labs": labs})
    website = cfg.get("website") or {}
    navbar = [str(e.get("text")) for e in ((website.get("navbar") or {}).get("left") or [])]
    if navbar != ["Home", "Syllabus", "Schedule"]:
        problems.append("a lab family changed the top navigation to %r — the masthead is fixed"
                        % navbar)
    contents = (website.get("sidebar") or {}).get("contents") or []
    sections = [str(e.get("section")) for e in contents if isinstance(e, dict) and e.get("section")]
    if sections != ["Notes", "Labs", "Resources"]:
        problems.append("the sidebar sections with a lab family are %r" % sections)
    lab_section = next((e for e in contents if str(e.get("section")) == "Labs"), {})
    kids = lab_section.get("contents") or []
    want = [{"href": "labs/index.qmd", "text": "Overview"}] + \
           [{"href": rel, "text": title} for rel, title in labs]
    if kids != want:
        problems.append("the Labs section carries %r, not its overview plus exactly the real lab "
                        "pages %r" % (kids, want))
    if "labs/*.qmd" not in [str(e) for e in ((cfg.get("project") or {}).get("render") or [])]:
        problems.append("a declared lab family did not add labs/*.qmd to the render allow-list")

    # WITHOUT one, nothing lab-shaped is emitted at all — no section, no scaffold, no allow-list entry
    bare = cd._quarto_config(resolved, pres, ["weekly_notes"], unit_pages)
    bare_text = yaml.safe_dump(bare, sort_keys=False, allow_unicode=True)
    if "Labs" in bare_text or "labs/" in bare_text:
        problems.append("a course with no lab family still emitted lab navigation or routes")
    # an EMPTY lab family is still no lab family: a section is never advertised with nothing in it
    empty = cd._quarto_config(resolved, pres, ["weekly_notes", "labs"], unit_pages,
                              family_pages={"labs": []})
    empty_labs = next((e for e in ((empty.get("website") or {}).get("sidebar") or {}).get("contents")
                       or [] if str(e.get("section")) == "Labs"), {})
    if [str(k.get("text")) for k in (empty_labs.get("contents") or [])] != ["Overview"]:
        problems.append("a declared but empty lab family invented lab pages: %r" % empty_labs)
    return problems


@case("CD59", "moving the standing default did not disturb the past: a 0.3.0 plan still resolves, "
              "stages, and renders exactly what it always did")
def cd59():
    problems = []
    # (1) the CURRENT selector resolves the new epoch and the new profile
    selector = _load_yaml(os.path.join(ROOT, *SELECTOR.split("/")))
    current = selector.get("current_epoch") or {}
    if str(current.get("record")).replace("\\", "/") != CURRENT_EPOCH:
        problems.append("the current-default selector points at %r, not the new epoch"
                        % current.get("record"))
    known = {str(e.get("record")).replace("\\", "/"): str(e.get("status"))
             for e in (selector.get("known_epochs") or [])}
    for earlier in (QUIET_MATH_EPOCH, SECTIONED_EPOCH, LIVE_FAMILY_EPOCH, HISTORICAL_EPOCH):
        if earlier not in known:
            problems.append("the selector dropped the earlier epoch %s — an unlisted epoch is a "
                            "default nobody can audit" % earlier)
        elif known[earlier] != "superseded":
            problems.append("the earlier epoch %s is recorded as %r, not superseded"
                            % (earlier, known[earlier]))
    if known.get(CURRENT_EPOCH) != "current":
        problems.append("the new epoch is not the one marked current")
    new_epoch = _load_yaml(os.path.join(ROOT, *CURRENT_EPOCH.split("/")))
    standing = ((new_epoch.get("standing_defaults") or {}).get("site_presentation") or {})
    if str(standing.get("profile")) != STANDING_PROFILE \
            or str(standing.get("version")) != STANDING_VERSION:
        problems.append("the new epoch pins %r@%r, not the standing quiet-math successor"
                        % (standing.get("profile"), standing.get("version")))

    # (2) the 0.3.0 RECORD is untouched and still resolves at its own version
    index = cd._profile_index(ROOT)
    try:
        _p, live_record, _s = cd._resolve_pin(index, LIVE_FAMILY_PROFILE, LIVE_FAMILY_VERSION,
                                              "site_presentation")
    except Exception as exc:  # noqa: BLE001
        return problems + ["the 0.3.0 live-family profile no longer resolves: %s" % exc]
    live_block = live_record.get("site_presentation") or {}
    if str(live_record.get("lifecycle")) not in ("active", "supported"):
        problems.append("the 0.3.0 record is no longer live, so plans that pinned it stop resolving")
    if (live_block.get("resources_page") or {}).get("route"):
        problems.append("the 0.3.0 record grew a resources route — it must stage resources.qmd")
    if "intake" in live_block:
        problems.append("the 0.3.0 record grew an intake block, which would change what a plan "
                        "resolved from it records, and so its digest")
    if str((live_block.get("css_asset") or {}).get("staged_as")) != "styles/course_family_live.css":
        problems.append("the 0.3.0 stylesheet pin moved")

    # (3) a 0.3.0-PINNED plan produces the OLD shape end to end, today
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd59-"))
    try:
        world = build_world(work, units=1, live_family_site=True)
        plan_step(world)
        resolved = _load_yaml(world["resolved_plan"])
        site = resolved.get("site_presentation") or {}
        if str(site.get("profile")) != LIVE_FAMILY_PROFILE \
                or str(site.get("version")) != LIVE_FAMILY_VERSION:
            problems.append("a 0.3.0-pinned plan resolved %r@%r instead"
                            % (site.get("profile"), site.get("version")))
        for key in ("navbar_sections", "sidebar_sections", "sidebar_overview_label"):
            if key in site:
                problems.append("a 0.3.0 plan gained the field %r, changing its resolved shape and "
                                "therefore its digest" % key)
        approve_step(world)
        bundle_step(world)
        produced = produce_step(world)
        if produced.returncode != 0:
            return problems + ["a 0.3.0-pinned plan no longer produces: %s"
                               % (produced.stderr or produced.stdout or "")[-300:]]
        target = world["target"]
        if not os.path.isfile(os.path.join(target, "resources.qmd")):
            problems.append("a 0.3.0 plan stopped staging its root-level resources.qmd")
        if os.path.isdir(os.path.join(target, "resources")):
            problems.append("a 0.3.0 plan staged a resources/ directory it never had")
        staged_css = os.path.join(target, "styles", "course_family_live.css")
        repo_css = os.path.join(ROOT, "template_profiles", "style_assets", "course_family_live.css")
        if not os.path.isfile(staged_css):
            problems.append("a 0.3.0 plan stopped staging the live-family stylesheet")
        elif open(staged_css, "rb").read() != open(repo_css, "rb").read():
            problems.append("a 0.3.0 plan staged a stylesheet that is not its pinned asset")
        qcfg = yaml.safe_load(io.open(os.path.join(target, "_quarto.yml"), encoding="utf-8").read())
        render_list = [str(e) for e in ((qcfg.get("project") or {}).get("render") or [])]
        if "resources.qmd" not in render_list or "resources/*.qmd" in render_list:
            problems.append("a 0.3.0 plan emitted the new resources route: %r" % render_list)
        contents = ((qcfg.get("website") or {}).get("sidebar") or {}).get("contents") or []
        notes = next((e for e in contents if str(e.get("section")) == "Notes"), {})
        first = (notes.get("contents") or [{}])[0]
        if str(first.get("text")) != "Notes":
            problems.append("a 0.3.0 plan changed its Notes section shape: first child is %r"
                            % first.get("text"))
        if any(str(e.get("section")) == "Resources" for e in contents):
            problems.append("a 0.3.0 plan turned Resources into a section")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD60", "the sectioned presentation's small-screen protections are MEASURED on a really "
              "rendered draft, not asserted from the stylesheet")
def cd60():
    problems = []
    try:
        import _render_probe as probe
    except Exception as exc:  # noqa: BLE001
        return ["the tracked render probe did not import (%s: %s)" % (type(exc).__name__, exc)]

    rt = live_world()
    resolved = _load_yaml(rt["world"]["resolved_plan"])
    site_block = _site_record(resolved)
    claims = site_block.get("responsive") or {}
    for claim in ("display_math_scrolls_in_place", "inline_math_cannot_widen_document",
                  "figures_scale_to_reading_column", "never_hides_document_overflow"):
        if not claims.get(claim):
            problems.append("the resolved presentation does not claim %s, so nothing here tests it"
                            % claim)

    # The stylesheet must contain no document-level overflow suppression, whatever else it does, and
    # its math selectors must address the markup this kernel ACTUALLY emits. Comments are stripped
    # first: prose explaining which selector was deliberately NOT used is not itself a selector.
    css_text = io.open(os.path.join(ROOT, *_repo_css_rel(resolved).split("/")),
                       encoding="utf-8").read()
    css_rules = re.sub(r"/\*.*?\*/", " ", css_text, flags=re.S)
    for banned in ("html{overflow-x:hidden", "body{overflow-x:hidden"):
        if banned in css_rules.replace(" ", "").replace("\n", ""):
            problems.append("the stylesheet hides overflow at the document level (%s)" % banned)
    if str(site_block.get("math_rendering") or "").startswith("mathml"):
        if "math[display=" not in css_rules:
            problems.append("the presentation emits MathML but its stylesheet carries no MathML "
                            "selector — a MathJax selector would match nothing here")
        if "mjx-container" in css_rules:
            problems.append("the stylesheet carries a MathJax selector on a MathML site")

    # ONLY the measurement below needs a browser. The digest pin, the MathML-selector agreement, and
    # the no-document-overflow-suppression rule above are read off the repository and must run on every
    # machine — gating them behind browser discovery would let a browserless run skip evidence that
    # needed no browser at all.
    try:
        probe.find_browser()
    except probe.BrowserUnavailable as exc:
        skip_case("CD60", str(exc))
        return problems
    except Exception as exc:  # noqa: BLE001
        return problems + ["browser discovery failed in a way that is not absence (%s: %s)"
                           % (type(exc).__name__, exc)]

    # A page with no mathematics and no wide table proves nothing about rules written for both, so
    # this case PLANTS the three hostile shapes — a long display equation, a long run of inline
    # arithmetic, and a table far wider than a phone — and measures the page that results.
    long_sum = " + ".join("a_{%d}" % n for n in range(1, 41))
    inline_sum = " + ".join(str(n) for n in range(1, 61))
    wide_table = ["", "| " + " | ".join("Column %d" % c for c in range(1, 13)) + " |",
                  "|" + "|".join(["---"] * 12) + "|"]
    for row in range(1, 4):
        wide_table.append("| " + " | ".join("value %d.%d" % (row, c) for c in range(1, 13)) + " |")

    def plant(_unit_id, text):
        marker = "## The misreading to avoid"
        block = ["", "$$", "S = %s" % long_sum, "$$", "",
                 "Working it through inline gives $%s$ in one unbroken run." % inline_sum]
        block += wide_table + [""]
        return text.replace(marker, "\n".join(block) + "\n" + marker, 1)

    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd60-"))
    try:
        world = build_world(work, units=1, identity=True)
        plan_step(world)
        approve_step(world)
        bundle_step(world, page_mutate=plant)
        produced = produce_step(world)
        if produced.returncode != 0:
            return problems + ["a draft carrying wide mathematics and a wide table did not produce: "
                               "%s" % (produced.stderr or produced.stdout or "")[-300:]]
        site_dir = os.path.join(world["target"], "_site")
        lesson = sorted(n for n in os.listdir(os.path.join(site_dir, "notes"))
                        if n.endswith(".html") and n != "index.html")
        if not lesson:
            return problems + ["the produced draft rendered no lesson page to measure"]
        lesson_rel = "notes/%s" % lesson[0]

        # the planted mathematics really did reach the page, as MathML
        lesson_html = io.open(os.path.join(site_dir, *lesson_rel.split("/")), encoding="utf-8",
                              errors="replace").read()
        if "<math" not in lesson_html:
            problems.append("the rendered lesson carries no MathML, so the MathML rules this "
                            "presentation pins were never exercised")
        # MathML carries the ORIGINAL TeX inside <annotation encoding="application/x-tex">, so the
        # source form legitimately appears there; unconverted math is what would appear outside it.
        visible = re.sub(r"<annotation\b.*?</annotation>", " ", lesson_html, flags=re.S)
        if "a_{1}" in visible or "$$" in visible:
            problems.append("the planted equation did not render as mathematics")

        pages = ["index.html", "notes/index.html", lesson_rel]
        if os.path.isfile(os.path.join(site_dir, "resources", "index.html")):
            pages.append("resources/index.html")
        for rel in pages:
            for width, mobile in ((390, True), (768, True), (1440, False)):
                try:
                    facts = probe.measure(probe.page_url(site_dir, rel), width=width, mobile=mobile)
                except probe.ProbeFailure as exc:
                    problems.append("the render probe failed against an INSTALLED browser on "
                                    "%s @%d: %s" % (rel, width, exc))
                    continue
                overflow = int(facts["scrollWidth"]) - int(facts["clientWidth"])
                if overflow > 0:
                    problems.append("%s @%dpx overflows the document by %d px — a lesson page that "
                                    "runs past the edge of a phone is a presentation defect"
                                    % (rel, width, overflow))
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


# =====================================================================================================
# THE READONLY-AWARE MOVES (CURR-STUDIO-THREE-STEPS-V01-001, T4 and TS7): CD61 on synthetic trees, after the model of
# AD55's unit half (validate_v3_assessment_draft.py); CD62 through the real revise and render. The Google Drive mirror
# stamps the Windows ReadOnly attribute onto folders it syncs; where this filesystem does not reproduce the failing
# rename on its own, the injected control (a PermissionError for exactly one move) forces the repair branch.
# =====================================================================================================
def _cd_readonly(path):
    """Whether ONE root carries the Windows ReadOnly attribute (False where there is no such attribute)."""
    try:
        return bool(os.stat(path).st_file_attributes & stat.FILE_ATTRIBUTE_READONLY)
    except (OSError, AttributeError):
        return False


def _cd_set_readonly(path, value):
    os.chmod(path, stat.S_IREAD if value else stat.S_IWRITE)


def _cd_norm(path):
    return os.path.normcase(os.path.abspath(str(path)))


class _CdReplaceInjector:
    """os.replace raising `error` for ONE (source, destination) pair, once or every time, counting every call for that
    pair and delegating every other call. `error=None` only counts."""

    def __init__(self, match_src, match_dst, error, always=False):
        self.real = os.replace
        self.match = (_cd_norm(match_src), _cd_norm(match_dst))
        self.error, self.always, self.fired, self.calls = error, always, 0, 0

    def __call__(self, src, dst, *args, **kwargs):
        if (_cd_norm(src), _cd_norm(dst)) == self.match:
            self.calls += 1
            if self.error is not None and (self.always or not self.fired):
                self.fired += 1
                raise self.error
        return self.real(src, dst, *args, **kwargs)

    def __enter__(self):
        os.replace = self
        return self

    def __exit__(self, *exc):
        os.replace = self.real
        return False


class _CdChmodSpy:
    """Every os.chmod recorded while delegating, so 'the root only' is an observed fact."""

    def __init__(self):
        self.real = os.chmod
        self.calls = []

    def __call__(self, path, mode, *args, **kwargs):
        self.calls.append(_cd_norm(path))
        return self.real(path, mode, *args, **kwargs)

    def __enter__(self):
        os.chmod = self
        return self

    def __exit__(self, *exc):
        os.chmod = self.real
        return False


class _CdMoveRecorder:
    """Wrap a kernel module's _move_owned_tree: each call's what, source, destination, evidence (or None on a refusal)
    and the chmod calls made INSIDE it, so attribute changes elsewhere in the kernel are not counted."""

    def __init__(self, module):
        self.module, self.real, self.calls = module, module._move_owned_tree, []

    def __call__(self, source, destination, what):
        with _CdChmodSpy() as spy:
            try:
                evidence = self.real(source, destination, what)
            except BaseException as exc:
                self.calls.append({"what": what, "source": _cd_norm(source), "evidence": None,
                                   "chmod": list(spy.calls), "raised": "%s: %s" % (type(exc).__name__, exc)})
                raise
        self.calls.append({"what": what, "source": _cd_norm(source), "evidence": dict(evidence),
                           "chmod": list(spy.calls), "raised": None})
        return evidence

    def __enter__(self):
        self.module._move_owned_tree = self
        return self

    def __exit__(self, *exc):
        self.module._move_owned_tree = self.real
        return False


def _cd_tree(path, readonly=False):
    os.makedirs(os.path.join(path, "notes"))
    with io.open(os.path.join(path, "receipt.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("synthetic governed bytes" + chr(10))
    with io.open(os.path.join(path, "notes", "page.qmd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("a synthetic page" + chr(10))
    if readonly:
        _cd_set_readonly(path, True)
    return path


def _cd_bytes(path):
    rows = []
    for dirpath, _dirnames, filenames in os.walk(path):
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rows.append((os.path.relpath(full, path), _sha(full)))
    return sorted(rows)


@case("CD61", "the ReadOnly-aware move on synthetic trees: on Windows a permission failure on a root carrying the attribute clears that root alone, verified, and retries once; a failed retry puts it back and refuses; everything else moves exactly as before")
def cd61():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd61-"))
    denied = PermissionError(13, "Access is denied")
    try:
        base = os.path.join(work, "trees")
        os.makedirs(base)
        neighbour = _cd_tree(os.path.join(base, "neighbour"), readonly=True)
        neighbour_before = _cd_bytes(neighbour)
        # -- the platform probe, reported either way
        probe = _cd_tree(os.path.join(base, "probe"), readonly=True)
        try:
            os.replace(probe, probe + "-moved")
            reproduced = False
        except PermissionError:
            reproduced = True
        print("CD61-PROBE this filesystem %s the raw ReadOnly os.replace failure; the injected control proves the "
              "repair branch either way" % ("REPRODUCES" if reproduced else "does not reproduce"))
        # -- the revise shape (sibling positions) and the render shape (the draft's private previous-site)
        shapes = []
        draft = _cd_tree(os.path.join(base, "draft-a"), readonly=True)
        shapes.append(("revise", draft, cd._previous_path(draft)))
        course = os.path.join(base, "course-b")
        os.makedirs(os.path.join(course, "_state", "course_draft"))
        site = _cd_tree(os.path.join(course, "_site"), readonly=True)
        shapes.append(("render", site, os.path.join(course, *cd.PREVIOUS_SITE_REL.split("/"))))
        for label, source, destination in shapes:
            before = _cd_bytes(source)
            with _CdReplaceInjector(source, destination, denied) as injector, _CdChmodSpy() as spy:
                evidence = cd._move_owned_tree(source, destination, "the %s displacement" % label)
            if evidence != {"readonly_cleared": True} or os.path.exists(source) or not os.path.isdir(destination):
                problems.append("%s: the repaired move did not complete: %r" % (label, evidence))
            if injector.calls != 2:
                problems.append("%s: the move was tried %d time(s), not once and one retry" % (label, injector.calls))
            if spy.calls != [_cd_norm(source)]:
                problems.append("%s: attributes were changed beyond the moved root alone: %r" % (label, spy.calls))
            if _cd_bytes(destination) != before:
                problems.append("%s: the moved tree's bytes changed" % label)
        # -- a retry that still fails puts the attribute back, verified, and refuses by name
        stuck = _cd_tree(os.path.join(base, "draft-c"), readonly=True)
        stuck_dst = cd._previous_path(stuck)
        refused = ""
        with _CdReplaceInjector(stuck, stuck_dst, denied, always=True) as injector:
            try:
                cd._move_owned_tree(stuck, stuck_dst, "the unit displacement")
            except cd.art.AuthoringRuntimeError as exc:
                refused = str(exc)
        if "retried once" not in refused or "put back" not in refused or not os.path.isdir(stuck) \
                or os.path.exists(stuck_dst) or not _cd_readonly(stuck) or injector.calls != 2:
            problems.append("a failed retry did not put the attribute back and refuse: %r (calls %d, bit %r)"
                            % (refused[:200], injector.calls, _cd_readonly(stuck)))
        # -- a tree without the attribute moves exactly as before: one rename, no attribute read or change
        plain = _cd_tree(os.path.join(base, "draft-d"))
        plain_dst = cd._previous_path(plain)
        with _CdReplaceInjector(plain, plain_dst, None) as injector, _CdChmodSpy() as spy:
            evidence = cd._move_owned_tree(plain, plain_dst, "the unit displacement")
        if evidence != {"readonly_cleared": False} or injector.calls != 1 or spy.calls or not os.path.isdir(plain_dst):
            problems.append("a tree without the attribute did not move by one rename alone: %r, %d, %r"
                            % (evidence, injector.calls, spy.calls))
        # -- a permission failure WITHOUT the attribute is raised unchanged, untouched
        other = _cd_tree(os.path.join(base, "draft-e"))
        other_dst = cd._previous_path(other)
        raised = None
        with _CdReplaceInjector(other, other_dst, denied) as injector, _CdChmodSpy() as spy:
            try:
                cd._move_owned_tree(other, other_dst, "the unit displacement")
            except PermissionError as exc:
                raised = exc
        if raised is not denied or injector.calls != 1 or spy.calls or not os.path.isdir(other):
            problems.append("a permission failure without the attribute was not raised unchanged and untouched: %r, "
                            "%d, %r" % (raised, injector.calls, spy.calls))
        # -- the non-Windows path: no attribute is observed, so the same failure is raised unchanged
        elsewhere = _cd_tree(os.path.join(base, "draft-f"), readonly=True)
        elsewhere_dst = cd._previous_path(elsewhere)
        saved, raised = cd._WINDOWS_ATTRIBUTES, None
        cd._WINDOWS_ATTRIBUTES = False
        try:
            with _CdReplaceInjector(elsewhere, elsewhere_dst, denied) as injector, _CdChmodSpy() as spy:
                try:
                    cd._move_owned_tree(elsewhere, elsewhere_dst, "the unit displacement")
                except PermissionError as exc:
                    raised = exc
        finally:
            cd._WINDOWS_ATTRIBUTES = saved
        if raised is not denied or injector.calls != 1 or spy.calls or not _cd_readonly(elsewhere):
            problems.append("off Windows the move was not exactly as before: %r, %d, %r" % (raised, injector.calls,
                                                                                           spy.calls))
        # -- a link-backed root refuses before any attribute is touched
        real = _cd_tree(os.path.join(base, "draft-g"), readonly=True)
        link = os.path.join(base, "draft-g-junction")
        made = subprocess.run(["cmd", "/c", "mklink", "/J", link, real], capture_output=True, text=True)
        if made.returncode != 0 or not os.path.isdir(link):
            problems.append("the validator could not create a junction on this volume")
        else:
            refused = ""
            with _CdReplaceInjector(link, cd._previous_path(link), denied), _CdChmodSpy() as spy:
                try:
                    cd._move_owned_tree(link, cd._previous_path(link), "the unit displacement")
                except cd.art.AuthoringRuntimeError as exc:
                    refused = str(exc)
            if "link-backed" not in refused or spy.calls or not os.path.isdir(link) or not _cd_readonly(real):
                problems.append("a link-backed root was not refused before any attribute change: %r, %r"
                                % (refused[:160], spy.calls))
            os.rmdir(link)  # removes the junction only, never its destination
        # -- nothing outside the moved trees was touched
        if not _cd_readonly(neighbour) or _cd_bytes(neighbour) != neighbour_before or _cd_readonly(base):
            problems.append("a tree beside the moved ones, or their parent, changed")
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD62", "the ReadOnly-aware moves in the real kernel: a revision and a rerender move an earlier draft or preview whose root carries the attribute; a failed promotion rolls it back and puts the attribute back; a failed retry refuses with the tree in place")
def cd62():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd62-"))
    denied = PermissionError(13, "Access is denied")
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems

        def revise(unit_id, text):
            return text.replace("## The misreading to avoid",
                                "## A revised misreading section" + chr(10) + chr(10) + "This revised paragraph "
                                "exists so a ReadOnly-aware revision can be told from the first draft." + chr(10)
                                + chr(10) + "## The misreading to avoid")

        bundle_step(world, page_mutate=revise)
        target = world["target"]
        receipt_rel = os.path.join("_state", "course_draft", "production_receipt.yml")
        names = (os.path.basename(world["resolved_plan"]), _approval_name(world), "bundle.yml", world["input_root"])
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            previous = cd_m._previous_path(target)
            real_promote = art_m._replace_directory_with_retry

            def failing_promote(source, destination, *args, **kwargs):
                if _cd_norm(destination) in (_cd_norm(target), _cd_norm(os.path.join(target, "_site"))):
                    raise RuntimeError("validator-injected promotion failure")
                return real_promote(source, destination, *args, **kwargs)

            # (A) a revision whose promotion fails: the earlier draft comes back and gets its attribute back
            first_receipt = cd_m.file_digest(os.path.join(target, receipt_rel))
            _cd_set_readonly(target, True)
            refused = ""
            with _CdReplaceInjector(target, previous, denied), _CdMoveRecorder(cd_m) as moves:
                art_m._replace_directory_with_retry = failing_promote
                try:
                    cd_m.revise_draft(*names)
                except art_m.AuthoringRuntimeError as exc:
                    refused = str(exc)
                finally:
                    art_m._replace_directory_with_retry = real_promote
            if "validator-injected promotion failure" not in refused or not os.path.isdir(target) \
                    or os.path.exists(previous) or not _cd_readonly(target) \
                    or cd_m.file_digest(os.path.join(target, receipt_rel)) != first_receipt:
                problems.append("revise rollback: the earlier draft did not come back with its attribute: %r (bit %r)"
                                % (refused[:200], _cd_readonly(target)))
            if [(m["evidence"], m["chmod"]) for m in moves.calls] != [({"readonly_cleared": True}, [_cd_norm(target)])]:
                problems.append("revise rollback: the displacement was not one repaired move of the root alone: %r"
                                % moves.calls)
            # (B) a revision whose retry fails too: refused by name, the draft in place with its attribute
            refused = ""
            with _CdReplaceInjector(target, previous, denied, always=True) as injector:
                try:
                    cd_m.revise_draft(*names)
                except art_m.AuthoringRuntimeError as exc:
                    refused = str(exc)
            if "retried once" not in refused or "put back" not in refused or injector.calls != 2 \
                    or not os.path.isdir(target) or os.path.exists(previous) or not _cd_readonly(target) \
                    or cd_m.file_digest(os.path.join(target, receipt_rel)) != first_receipt:
                problems.append("revise failed retry: not refused with the draft in place and its attribute: %r"
                                % refused[:200])
            # (C) the repaired revision completes; the displaced earlier draft is discarded as before
            with _CdReplaceInjector(target, previous, denied) as injector, _CdMoveRecorder(cd_m) as moves:
                try:
                    result = cd_m.revise_draft(*names)
                except art_m.AuthoringRuntimeError as exc:
                    result = {"refused": str(exc)}
            page = os.path.join(target, "notes", "unit-01.qmd")
            if not result.get("revised") or injector.calls != 2 or os.path.exists(previous) \
                    or "A revised misreading section" not in io.open(page, encoding="utf-8").read():
                problems.append("revise: the repaired revision did not complete: %r" % (result,))
            if [m["chmod"] for m in moves.calls] != [[_cd_norm(target)]]:
                problems.append("revise: attributes were changed beyond the draft's root: %r" % moves.calls)
            # (D) a rerender whose promotion fails: the earlier preview comes back with its attribute
            site = os.path.join(target, "_site")
            previous_site = os.path.join(target, *cd_m.PREVIOUS_SITE_REL.split("/"))
            index_before = _sha(os.path.join(site, "index.html"))
            render = functools.partial(cd_m.render_draft, target, approval_path=_approval_name(world),
                                       input_root=world["input_root"])
            _cd_set_readonly(site, True)
            refused = ""
            with _CdReplaceInjector(site, previous_site, denied), _CdMoveRecorder(cd_m) as moves:
                art_m._replace_directory_with_retry = failing_promote
                try:
                    render()
                except art_m.AuthoringRuntimeError as exc:
                    refused = str(exc)
                finally:
                    art_m._replace_directory_with_retry = real_promote
            if "validator-injected promotion failure" not in refused or not os.path.isdir(site) \
                    or os.path.exists(previous_site) or not _cd_readonly(site) \
                    or _sha(os.path.join(site, "index.html")) != index_before:
                problems.append("render rollback: the earlier preview did not come back with its attribute: %r"
                                % refused[:200])
            if [(m["evidence"], m["chmod"]) for m in moves.calls] != [({"readonly_cleared": True}, [_cd_norm(site)])]:
                problems.append("render rollback: the displacement was not one repaired move of the root alone: %r"
                                % moves.calls)
            # (E) a rerender whose retry fails too: refused by name, the preview in place with its attribute
            refused = ""
            with _CdReplaceInjector(site, previous_site, denied, always=True) as injector:
                try:
                    render()
                except art_m.AuthoringRuntimeError as exc:
                    refused = str(exc)
            if "retried once" not in refused or "put back" not in refused or injector.calls != 2 \
                    or not os.path.isdir(site) or os.path.exists(previous_site) or not _cd_readonly(site) \
                    or _sha(os.path.join(site, "index.html")) != index_before:
                problems.append("render failed retry: not refused with the preview in place and its attribute: %r"
                                % refused[:200])
            # (F) the repaired rerender completes; the displaced earlier preview is discarded as before
            with _CdReplaceInjector(site, previous_site, denied) as injector, _CdMoveRecorder(cd_m) as moves:
                try:
                    evidence = render()
                except art_m.AuthoringRuntimeError as exc:
                    evidence = {"refused": str(exc)}
            if not (evidence or {}).get("output_digest") or injector.calls != 2 or os.path.exists(previous_site) \
                    or not os.path.isdir(site):
                problems.append("render: the repaired rerender did not complete: %r" % (evidence,))
            if [m["chmod"] for m in moves.calls] != [[_cd_norm(site)]]:
                problems.append("render: attributes were changed beyond the preview's root: %r" % moves.calls)
        proc = render_step(world)
        if proc.returncode != 0:
            problems.append("the draft no longer rerenders through the CLI after the cases: %s"
                            % (proc.stderr + proc.stdout)[-300:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


# =====================================================================================================
# CURR-HARNESS-V1-AUDIT-FIX-001 (Phase 2, cluster C, Matt Hester's approval of 2026-12-12): the failed rerender
# rollback (CD63), virtual environments in the mirrors (CD64), the directive and hook scans (CD65), the bounded and
# UTF-8-decoded Quarto calls (CD66), links before existence (CD67), the attribute modes (CD68), the closed plan grammar
# (CD69), and the probe's decoding (CD70). Each fails on the kernel before this change and passes on the repaired one.
# =====================================================================================================
@case("CD63", "a rerender whose promotion fails AND whose rollback rename fails removes nothing: the displaced preview and the transaction marker survive, the refusal is STOP AND FLAG naming both (chained from the failure), the next rerender stops and flags with nothing removed, and the human restore it names lets the draft rerender")
def cd63():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd63-"))
    try:
        world = build_world(work, units=1)
        plan_step(world)
        approval = approve_step(world)
        bundle_step(world)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the initial produce refused: %s" % (proc.stderr + proc.stdout)[-400:])
            return problems
        target = world["target"]
        refused, cause, calls = "", None, None
        with mirror_modules("_course_draft", "_authoring_runtime") as (cd_m, art_m):
            site = os.path.join(target, "_site")
            previous_site = os.path.join(target, *cd_m.PREVIOUS_SITE_REL.split("/"))
            marker = os.path.join(target, *cd_m.RENDER_TX_REL.split("/"))
            index_before = _sha(os.path.join(site, "index.html"))
            real_promote = cd_m.art._replace_directory_with_retry

            def boom_replace(source, destination, *args, **kwargs):
                raise RuntimeError("synthetic promotion interruption (validator-injected)")

            with _CdReplaceInjector(previous_site, site, OSError(5, "validator-injected rollback failure"),
                                    always=True) as injector:
                cd_m.art._replace_directory_with_retry = boom_replace
                try:
                    cd_m.render_draft(target, approval_path=_approval_name(world), input_root=world["input_root"],
                                      when="2026-08-06T15:00:00")
                    problems.append("the injected promotion failure did not surface")
                except art_m.AuthoringRuntimeError as exc:
                    refused, cause = str(exc), exc.__cause__
                except Exception as exc:  # noqa: BLE001
                    refused = "%s: %s" % (type(exc).__name__, exc)
                finally:
                    cd_m.art._replace_directory_with_retry = real_promote
                calls = injector.calls
        if "STOP AND FLAG" not in refused or "validator-injected rollback failure" not in refused \
                or "previous-site" not in refused or "render_transaction.yml" not in refused:
            problems.append("the failed rollback was not refused STOP AND FLAG naming the kept preview and the "
                            "marker: %r" % refused[:400])
        if not isinstance(cause, RuntimeError) or "synthetic promotion interruption" not in str(cause):
            problems.append("the refusal is not chained from the promotion failure: %r" % (cause,))
        if calls != 1:
            problems.append("the rollback rename was attempted %r times, not once" % calls)
        kept = os.path.join(previous_site, "index.html")
        if not os.path.isfile(kept) or _sha(kept) != index_before:
            problems.append("the displaced preview was not kept intact at %s" % previous_site)
        if not os.path.isfile(marker):
            problems.append("the rerender transaction marker was removed")
        if os.path.lexists(site):
            problems.append("a preview stands at _site although neither the promotion nor the rollback happened")
        events = _ledger_events(str(approval["approval_id"]))
        if events[-2:] != ["attempt_started", "attempt_failed"]:
            problems.append("the failed rerender is not recorded as attempt and failure: %r" % events[-3:])
        # the NEXT rerender stops and flags and removes nothing
        proc = render_step(world)
        out = proc.stdout + proc.stderr
        if proc.returncode == 0 or "STOP AND FLAG" not in out:
            problems.append("the next rerender did not stop and flag: %s" % out[-400:])
        if not os.path.isfile(kept) or _sha(kept) != index_before or not os.path.isfile(marker) \
                or _ledger_events(str(approval["approval_id"])) != events:
            problems.append("the next rerender removed or recorded something")
        # the human restore the refusal names: the preview back at _site, then the marker removed
        if os.path.isdir(previous_site) and not os.path.lexists(site):
            os.replace(previous_site, site)
            os.unlink(marker)
            proc = render_step(world)
            if proc.returncode != 0:
                problems.append("after the human restore the draft does not rerender: %s"
                                % (proc.stdout + proc.stderr)[-400:])
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


def _cd64_plant(root, rels, text="# synthetic (validator-planted)\n"):
    for rel in rels:
        full = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with io.open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


@case("CD64", "a virtual environment made inside the clone (.venv/ or venv/), and what pip install -e . writes there (*.egg-info/, build/), is never copied into a validation mirror (this validator's and the shared runtime's) and never walked as source by the bootstrap provenance check, which still reports a planted ordinary file")
def cd64():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd64-"))
    worlds = []
    try:
        source = os.path.join(work, "source")
        planted = (".venv/Lib/site-packages/x.py", "venv/Lib/x.py", "scripts/.venv/pyvenv.cfg",
                   # what `pip install -e .` writes into the clone (CURR-HARNESS-V1-FINAL-POLISH-001)
                   "governed_courseware_harness.egg-info/PKG-INFO", "build/lib/gch/cli.py")
        _cd64_plant(source, planted + ("scripts/keep.py",))
        copies = {}
        copies["validate_v3_course_draft.MIRROR_IGNORES"] = os.path.join(work, "cd-mirror")
        shutil.copytree(source, copies["validate_v3_course_draft.MIRROR_IGNORES"],
                        ignore=shutil.ignore_patterns(*MIRROR_IGNORES))
        worlds.append(rt.ValidationWorld(prefix="cd-kernel-cd64-world-", root=source))
        copies["_validator_runtime.ValidationWorld.mirror"] = worlds[-1].mirror()
        for label, copy in copies.items():
            leaked = [rel for rel in planted if os.path.lexists(os.path.join(copy, *rel.split("/")))]
            if leaked or not os.path.isfile(os.path.join(copy, "scripts", "keep.py")):
                problems.append("%s copies a virtual environment or an install's folder (%s), or drops a source file"
                                "" % (label, leaked))
        # the bootstrap's provenance walk reads .gitignore: a planted environment is not source; a planted file is
        worlds.append(rt.ValidationWorld(prefix="cd-kernel-cd64-boot-"))
        mirror = worlds[-1].mirror()
        _cd64_plant(mirror, (".venv/Lib/x.py", "venv/Lib/x.py", "governed_courseware_harness.egg-info/PKG-INFO",
                             "build/lib/x.py", "cd64-control.txt"))
        proc = subprocess.run([sys.executable, "-B", os.path.join(mirror, "scripts", "validate_v3_bootstrap.py")],
                              cwd=mirror, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=900)
        out = proc.stdout + proc.stderr
        if "provenance missing for source file: cd64-control.txt" not in out:
            problems.append("the bootstrap walk did not report the planted ordinary file, so its silence about the "
                            "environments proves nothing: %s" % out[-300:])
        walked = [line for line in out.splitlines()
                  if re.search(r"(?<![\w.])\.?venv/|\.egg-info/|(?<![\w.])build/", line)]
        if walked:
            problems.append("the bootstrap walk treats a virtual environment or an install's metadata or build folder "
                            "as source: %s" % walked[:3])
    finally:
        for world in worlds:
            with contextlib.suppress(Exception):
                world.discard()
        _force_writable(work)
        scratch.discard(work)
    return problems


class _CdReached(Exception):
    """Raised by a stubbed seam: the code before it accepted its input."""


@case("CD65", "the shell-page directive scan and the render hook check read KEYS, as Pandoc and Quarto do: 'Include: goggles' in prose and a site title 'Course profile: overview' pass; a real include:/filters:/metadata-files: line and a hook key at any depth refuse")
def cd65():
    problems = []

    def directive_hits(text):
        return [p for p in cd._scan_shell_text(text, "index.qmd") if "directive key" in p]

    if directive_hits("Safety first.\n\nInclude: goggles and a lab coat at every session.\n"):
        problems.append("a capitalized 'Include:' sentence in prose was refused as a directive key")
    for line in ("include: ../../outside.md", "filters:\n  - x.lua", "  metadata-files: [a.yml]"):
        if not directive_hits("Intro.\n\n" + line + "\n"):
            problems.append("a real directive line %r was not refused" % line)
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd65-"))
    real_quarto = cd.art._system_quarto

    def reached(*_args, **_kwargs):
        raise _CdReached()

    cd.art._system_quarto = reached
    try:
        base = {"project": {"type": "website"}, "execute": {"enabled": False}}
        for n, (label, extra, refuse) in enumerate((
                ("a site title naming 'profile:'", {"website": {"title": "Course profile: overview"}}, False),
                ("a page footer naming 'filters:'", {"website": {"page-footer": "Lua filters: none apply here"}}, False),
                ("a top-level filters key", {"filters": ["x.lua"]}, True),
                ("a nested filters key", {"format": {"html": {"filters": ["x.lua"]}}}, True),
                ("a nested profile key", {"project": {"type": "website", "profile": {"default": "x"}}}, True),
                ("a pre-render key inside a list", {"website": {"sidebar": [{"pre-render": "x.py"}]}}, True))):
            root = os.path.join(work, "draft-%d" % n)
            os.makedirs(root)
            _write_yaml(os.path.join(root, "_quarto.yml"), dict(base, **extra))
            try:
                cd._render_tree(root)
                outcome = "rendered"
            except _CdReached:
                outcome = "accepted"
            except cd.art.AuthoringRuntimeError as exc:
                outcome = "refused" if "render hook/filter key" in str(exc) else "other: %s" % exc
            if outcome != ("refused" if refuse else "accepted"):
                problems.append("%s: %s, expected %s" % (label, outcome, "a refusal" if refuse else "acceptance"))
    finally:
        cd.art._system_quarto = real_quarto
        _force_writable(work)
        scratch.discard(work)
    return problems


_CD66_FAKE = r'''import os, subprocess, sys, time
if os.environ.get("CD66_MODE") == "utf8":
    sys.stderr.buffer.write("ERROR: café – synthetic render failure (validator-injected)".encode("utf-8"))
    sys.stderr.flush()
    sys.exit(1)
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(45)"], stdout=sys.stdout, stderr=sys.stderr)
with open(os.environ["CD66_PIDFILE"], "w") as fh:
    fh.write(str(child.pid))
time.sleep(45)
'''


def _cd66_pid_alive(pid):
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], capture_output=True,
                             text=True, errors="replace").stdout
        return ('"%d"' % pid) in out
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


@case("CD66", "a local Quarto render is bounded and decoded as UTF-8: past the named timeout the render's whole process tree (a grandchild holding the pipes too) is stopped and the rerender refuses by name at once; a failing render's UTF-8 message reaches the refusal intact")
def cd66():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd66-"))
    real_quarto, real_timeout = cd.art._system_quarto, getattr(cd, "QUARTO_RENDER_TIMEOUT_SECONDS", None)
    saved_env = {k: os.environ.get(k) for k in ("CD66_MODE", "CD66_PIDFILE")}
    pid_file = os.path.join(work, "grandchild.pid")
    try:
        if not isinstance(real_timeout, int) or not 60 <= real_timeout <= 7200:
            problems.append("the kernel names no bounded render timeout (QUARTO_RENDER_TIMEOUT_SECONDS=%r)"
                            % (real_timeout,))
        fake_py = os.path.join(work, "fake_quarto.py")
        with io.open(fake_py, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(_CD66_FAKE)
        if os.name == "nt":
            fake = os.path.join(work, "quarto.cmd")
            with io.open(fake, "w", encoding="ascii", newline="\r\n") as fh:
                fh.write('@echo off\nif "%%~1"=="--version" (\n  echo 1.9.9\n  exit /b 0\n)\n"%s" "%s"\n'
                         'exit /b %%ERRORLEVEL%%\n' % (sys.executable, fake_py))
        else:
            fake = os.path.join(work, "quarto")
            with io.open(fake, "w", encoding="utf-8", newline="\n") as fh:
                fh.write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo 1.9.9; exit 0; fi\nexec "%s" "%s"\n'
                         % (sys.executable, fake_py))
            os.chmod(fake, 0o755)
        root = os.path.join(work, "draft")
        os.makedirs(root)
        _write_yaml(os.path.join(root, "_quarto.yml"), {"project": {"type": "website"},
                                                        "execute": {"enabled": False}})
        with io.open(os.path.join(root, "index.qmd"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Synthetic\n\nA synthetic page.\n")
        cd.art._system_quarto = lambda *_a, **_k: __import__("pathlib").Path(fake)
        # (a) a render that never finishes, holding its pipes through a grandchild
        os.environ.update(CD66_MODE="slow", CD66_PIDFILE=pid_file)
        cd.QUARTO_RENDER_TIMEOUT_SECONDS = 3
        started = time.monotonic()
        try:
            cd._render_tree(root)
            refused = "(no refusal)"
        except cd.art.AuthoringRuntimeError as exc:
            refused = str(exc)
        elapsed = time.monotonic() - started
        if "did not finish within 3 seconds" not in refused or elapsed > 40:
            problems.append("a render past its bound was not stopped and refused at once (%.0f s): %r"
                            % (elapsed, refused[:300]))
        if os.path.isfile(pid_file):
            pid = int(io.open(pid_file, encoding="utf-8").read().strip() or 0)
            deadline = time.monotonic() + 15
            while pid and _cd66_pid_alive(pid) and time.monotonic() < deadline:
                time.sleep(0.5)
            if pid and _cd66_pid_alive(pid):
                problems.append("the render's grandchild (pid %d) outlived the stopped render" % pid)
        if os.path.lexists(os.path.join(root, "_site")):
            problems.append("a stopped render left a preview behind")
        # (b) a failing render's UTF-8 message reaches the refusal intact, whatever the console's code page
        os.environ["CD66_MODE"] = "utf8"
        cd.QUARTO_RENDER_TIMEOUT_SECONDS = real_timeout if isinstance(real_timeout, int) else 1800
        try:
            cd._render_tree(root)
            refused = "(no refusal)"
        except cd.art.AuthoringRuntimeError as exc:
            refused = str(exc)
        if "café – synthetic render failure" not in refused:
            problems.append("a failing render's UTF-8 message was not decoded intact: %r" % refused[-200:])
    finally:
        cd.art._system_quarto = real_quarto
        if real_timeout is None:
            with contextlib.suppress(AttributeError):
                del cd.QUARTO_RENDER_TIMEOUT_SECONDS
        else:
            cd.QUARTO_RENDER_TIMEOUT_SECONDS = real_timeout
        for key, value in saved_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        _force_writable(work)
        scratch.discard(work)
    return problems


def _cd67_dangling_link(work, name):
    """A directory link at work/name whose target has been removed: it stands at the path, and nothing is behind it."""
    target = os.path.join(work, name + "-target")
    link = os.path.join(work, name)
    os.makedirs(target)
    if os.name == "nt":
        made = subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True, text=True,
                              errors="replace")
        if made.returncode != 0:
            raise AssertionError("the junction could not be made: %s" % (made.stdout + made.stderr))
    else:
        os.symlink(target, link, target_is_directory=True)
    os.rmdir(target)
    if not os.path.lexists(link) or os.path.exists(link):
        raise AssertionError("%s is not a dangling link" % link)
    return link


@case("CD67", "a DANGLING junction is a link standing at the path, never 'nothing there': as a rerender's course root or input root, or as a plan's input root, it is refused as a junction, and cleanup refuses it rather than reading it as absent")
def cd67():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd67-"))
    links = []
    try:
        links.extend(_cd67_dangling_link(work, name) for name in ("course-root", "input-root"))
        plain = os.path.join(work, "plain-draft")
        os.makedirs(plain)
        plan = os.path.join(work, "plan.yml")
        _write_yaml(plan, {"schema_type": "course_draft_plan"})

        def outcome(call):
            try:
                call()
            except cd.art.AuthoringRuntimeError as exc:
                return str(exc)
            except Exception as exc:  # noqa: BLE001
                return "%s: %s" % (type(exc).__name__, exc)
            return "(no refusal)"

        for label, call, needle in (
                ("a dangling course root", lambda: cd.render_draft(links[0], approval_path="approval.yml",
                                                                   input_root=work),
                 "course_root may not be a symlink or junction"),
                ("a dangling input root", lambda: cd.render_draft(plain, approval_path="approval.yml",
                                                                  input_root=links[1]),
                 "input_root may not be a symlink or junction"),
                ("a plan's dangling input root", lambda: cd.prepare_plan(plan, links[1]), "symlink or junction"),
                ("cleanup at a dangling junction", lambda: cd._owned_tree_removable(links[0], "a cd67 tree"),
                 "symlink or junction")):
            got = outcome(call)
            if needle not in got:
                problems.append("%s was not refused as a link: %r" % (label, got[:300]))
        if not all(os.path.lexists(link) for link in links):
            problems.append("a refused dangling junction was removed")
    finally:
        for link in links:
            with contextlib.suppress(OSError):
                if os.name == "nt":
                    os.rmdir(link)
                else:
                    os.unlink(link)
        _force_writable(work)
        scratch.discard(work)
    return problems


class _CdModeSpy:
    """Every os.chmod recorded with the mode passed and the path's mode just before, while delegating."""

    def __init__(self):
        self.real = os.chmod
        self.calls = []

    def __call__(self, path, mode, *args, **kwargs):
        self.calls.append((_cd_norm(path), mode, os.stat(path).st_mode))
        return self.real(path, mode, *args, **kwargs)

    def __enter__(self):
        os.chmod = self
        return self

    def __exit__(self, *exc):
        os.chmod = self.real
        return False


@case("CD68", "the ReadOnly attribute is set, cleared, and put back through the root's OWN mode with only the owner-write bit changed (a bare S_IREAD or S_IWRITE would strip a POSIX directory's type, read, and search bits)")
def cd68():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd68-"))
    try:
        root = os.path.join(work, "draft")
        os.makedirs(os.path.join(root, "notes"))
        with _CdModeSpy() as spy:
            cd._set_root_readonly(root, True, "cd68 set")
            cd._set_root_readonly(root, False, "cd68 clear")
        want = [(_cd_norm(root), before & ~stat.S_IWRITE if n == 0 else before | stat.S_IWRITE)
                for n, (_p, _m, before) in enumerate(spy.calls)]
        if [(p, m) for p, m, _b in spy.calls] != want or len(spy.calls) != 2:
            problems.append("set and clear did not pass the root's own mode with the owner-write bit alone "
                            "changed: %r" % [(p, oct(m), oct(b)) for p, m, b in spy.calls])
        if any(stat.S_IFMT(m) != stat.S_IFMT(b) for _p, m, b in spy.calls):
            problems.append("a mode passed dropped the directory's type bits")
        if cd._WINDOWS_ATTRIBUTES:
            # the failed retry's put-back, in the kernel's own move
            source, destination = os.path.join(work, "moving"), os.path.join(work, "moved")
            os.makedirs(source)
            _cd_set_readonly(source, True)
            refused = ""
            with _CdReplaceInjector(source, destination, PermissionError(13, "Access is denied"), always=True), \
                    _CdModeSpy() as spy:
                try:
                    cd._move_owned_tree(source, destination, "cd68 move")
                except cd.art.AuthoringRuntimeError as exc:
                    refused = str(exc)
            modes = [(m, b) for p, m, b in spy.calls if p == _cd_norm(source)]
            if "retried once" not in refused or len(modes) != 2 or modes[0][0] != (modes[0][1] | stat.S_IWRITE) \
                    or modes[1][0] != (modes[1][1] & ~stat.S_IWRITE) or not _cd_readonly(source):
                problems.append("the failed retry did not clear and put back the owner-write bit alone: %r %r"
                                % (refused[:160], [(oct(m), oct(b)) for m, b in modes]))
            _cd_set_readonly(source, False)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


_CD69_UNVALIDATED_PLANS = ("examples/courseware_product_view/cases/",)


@case("CD69", "the Course Draft plan grammar is closed: an unknown top-level field is refused by name (a '_' note is not a field), and every committed Course Draft plan carries only admitted fields, except the courseware product view's case plans, which nothing validates and whose one extra field is 'note'")
def cd69():
    problems = []
    clean = _load_yaml(os.path.join(ROOT, "examples", "course_draft_fixtures", "plan.clean.yml"))
    base = plan_check.validate_plan(clean)
    extra = plan_check.validate_plan(dict(clean, course_notes="an unadmitted field"))
    named = [f for f in extra if f not in base]
    if len(named) != 1 or "'course_notes'" not in named[0]:
        problems.append("an unknown top-level field was not refused by name: %r" % named)
    if plan_check.validate_plan(dict(clean, _session_note="a private note")) != base:
        problems.append("a '_' note changed the plan's findings")
    unknown = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "_site", "node_modules", ".quarto")]
        for name in filenames:
            if not name.endswith((".yml", ".yaml")):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            if "course_draft_plan" not in text:
                continue
            try:
                data = yaml.safe_load(text)
            except yaml.YAMLError:
                continue
            if isinstance(data, dict) and data.get("schema_type") == "course_draft_plan":
                hits = [f for f in plan_check.validate_plan(data) if "grammar is closed" in f]
                if hits:
                    unknown[os.path.relpath(path, ROOT).replace("\\", "/")] = hits
    for rel, hits in sorted(unknown.items()):
        if not rel.startswith(_CD69_UNVALIDATED_PLANS) or hits != [
                "the plan carries unknown field 'note'; the plan grammar is closed"]:
            problems.append("the committed plan %s carries a field the grammar does not admit: %s" % (rel, hits))
    if not unknown:
        problems.append("no committed plan was refused, so the walk did not reach the product view's case plans")
    return problems


@case("CD70", "the Windows profile-process counter decodes PowerShell's output in the console's OEM code page, so a non-ASCII query failure reaches its refusal intact rather than as ANSI mojibake")
def cd70():
    problems = []
    if os.name != "nt":
        skip_case("CD70", "the profile-process counter exists on Windows only (off Windows it refuses outright)")
        return problems
    import locale  # noqa: PLC0415
    import _render_probe as probe  # noqa: PLC0415
    message = "Zugriff verweigert: Änderung nicht möglich (validator-injected)"
    raw = message.encode("oem", errors="replace")
    if raw.decode(locale.getpreferredencoding(False), errors="replace") == message:
        print("CD70-PROBE this machine's ANSI and OEM code pages agree on the message, so the baseline would pass")
    saved = probe.subprocess.run

    def powershell(cmd, *args, **kwargs):
        # what subprocess does with the bytes PowerShell writes: decode with the encoding asked for, else the locale's
        encoding = kwargs.get("encoding") or locale.getpreferredencoding(False)
        return subprocess.CompletedProcess(cmd, 1, "", raw.decode(encoding, kwargs.get("errors") or "strict"))

    probe.subprocess.run = powershell
    try:
        try:
            probe.profile_process_count(os.path.join(tempfile.gettempdir(), "cd70-synthetic-profile"))
            refused = "(no refusal)"
        except probe.ProbeFailure as exc:
            refused = str(exc)
        except Exception as exc:  # noqa: BLE001
            refused = "%s: %s" % (type(exc).__name__, exc)
    finally:
        probe.subprocess.run = saved
    if message not in refused:
        problems.append("the query failure's text did not reach the refusal intact: %r" % refused[-200:])
    return problems


@case("CD71", "draft-plan refuses a plan whose words a public page may not print: it names each page, plan field and word, writes nothing, and leaves nothing to approve; the reworded plan goes through")
def cd71():
    problems = []
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd71-"))
    try:
        world = build_world(work)
        inroot, plan_file = world["input_root"], os.path.join(world["input_root"], "plan.yml")
        worded, graded = _load_yaml(plan_file), _load_yaml(plan_file)
        # `worded` is the fixture as it stands: its constraints say graded work stays in the LMS, and no more
        graded["constraints"] = "Graded work, its due dates, keys and rubrics stay in the LMS."
        graded["outcomes"][1]["outcome"] = "Read a grading rubric before drafting a report."
        graded["units"][0]["topics"] = ["describing distributions", "reading an answer key"]
        _write_yaml(plan_file, graded)
        before = {name: _sha(os.path.join(inroot, name)) for name in os.listdir(inroot)}

        def refusal(step):
            try:
                step()
            except cd.art.AuthoringRuntimeError as exc:
                return str(exc)
            return ""

        refused = refusal(lambda: cd.prepare_plan("plan.yml", inroot))
        for needle in ("nothing was written", "nothing to approve yet", "index.qmd", "syllabus.qmd", "schedule.qmd",
                       "constraints ('due date')", "outcome OUT_02 ('grading rubric')",
                       "unit unit-01 topic ('answer key')", "in the plan."):
            if needle not in refused:
                problems.append("the refusal of a plan naming graded-work details lacks %r: %r" % (needle, refused))
        if {name: _sha(os.path.join(inroot, name)) for name in os.listdir(inroot)} != before:
            problems.append("the refused plan step changed the input root: %s" % sorted(os.listdir(inroot)))
        # a plan that came from a saved syllabus reading is reworded there, not in the plan
        read = dict(cd.resolve_plan(graded, inroot), offering_binding={"record": "validator-injected"})
        if "constraints ('due date')" not in refusal(lambda: cd._refuse_unpublishable_plan(read, ROOT)) \
                or "new revision of the saved syllabus reading" not in refusal(
                    lambda: cd._refuse_unpublishable_plan(read, ROOT)):
            problems.append("a plan made from a saved reading is not sent back to that reading")
        _write_yaml(plan_file, worded)
        kept = refusal(lambda: cd.prepare_plan("plan.yml", inroot))
        if kept or len(os.listdir(inroot)) != len(before) + 3:
            problems.append("the reworded plan did not go through: %r, %s" % (kept, sorted(os.listdir(inroot))))
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


@case("CD72", "the pages draft-plan scans before an approval are the pages draft-produce writes after it: the same routes, the same text")
def cd72():
    return plan_time_page_problems(roundtrip_world()["world"])


@case("CD73", "a unit titled \"Solutions: Concentration\" goes from plan to site, also when another unit's page names "
              "it; a title or a line that heads answers refuses as before")
def cd73():
    problems = []
    good = "Solutions: Concentration and Colligative Properties"
    work = str(scratch.new_scratch_dir(prefix="cd-kernel-cd73-"))
    try:
        world = build_world(work)
        inroot, plan_file = world["input_root"], os.path.join(world["input_root"], "plan.yml")
        plan = _load_yaml(plan_file)
        for title in ("Solutions: 42", "Solutions: A, C, B", "Solutions: Practice Problems", "Solution: Concentration",
                      "Worked Solutions: Dilution", "Answer key: Unit One"):
            plan["units"][0]["title"] = title
            _write_yaml(plan_file, plan)
            before = sorted(os.listdir(inroot))
            try:
                cd.prepare_plan("plan.yml", inroot)
            except cd.art.AuthoringRuntimeError as exc:
                if "unit unit-01 title" not in str(exc) or "nothing to approve yet" not in str(exc):
                    problems.append("the refusal of the title %r does not name it: %s" % (title, str(exc)[:300]))
            else:
                problems.append("a unit title that heads answers went through: %r" % title)
            if sorted(os.listdir(inroot)) != before:
                problems.append("a refused title left files in the input root: %s" % sorted(os.listdir(inroot)))
                break
        # an authored page: its own title and the titles the bundle declares, and nothing else
        page = _unit_page("unit-01", good, seed=0)
        for what, text, titles, refuses in (
                ("the page under its own title", page, (), False),
                ("its title named in prose", page + "\n\nThis is %s, the first unit.\n" % good, (), False),
                ("another unit's title", page.replace("# " + good, "# Mixtures", 1) + "\n\nBack to %s.\n" % good,
                 (good,), False),
                ("a title nobody declared", page + "\n\nSolutions: Mitosis\n", (good,), True),
                ("an answer", page + "\n\nSolutions: 42\n", (good,), True),
                ("a heading over answers", page + "\n\n## Solutions: Practice Problems\n\nText.\n", (good,), True),
                ("a title that runs into a value", page + "\n\n%s = 0.5 M\n" % good, (good,), True)):
            found = [p for p in bundle_check.scan_page_text(text, topic_titles=titles) if "private/graded" in p]
            if bool(found) != refuses:
                problems.append("%s: %s" % (what, found or "admitted"))
        # the whole course, through the real command line
        plan["units"][0]["title"] = good
        _write_yaml(plan_file, plan)
        plan_step(world)
        approve_step(world)
        bundle_step(world, page_mutate=lambda uid, text: text if uid == "unit-01"
                    else text + "\n\nBack in %s we mixed two liquids.\n" % good)
        proc = produce_step(world)
        if proc.returncode != 0:
            problems.append("the course was not produced: %s" % (proc.stderr or proc.stdout)[-600:])
        else:
            for rel in ("notes/unit-01.qmd", "notes/unit-02.qmd", "index.qmd"):
                with io.open(os.path.join(world["target"], *rel.split("/")), encoding="utf-8") as fh:
                    if good not in fh.read():
                        problems.append("%s does not carry the unit title" % rel)
    finally:
        _force_writable(work)
        scratch.discard(work)
    return problems


class _DeadProc:
    """A process object that is already gone — enough for the cleanup seam to act on."""

    pid = None

    def terminate(self):
        return None

    def kill(self):
        return None

    def wait(self, timeout=None):
        return 0


# =====================================================================================================
# MAIN
# =====================================================================================================
TESTS = [cd01, cd02, cd03, cd04, cd05, cd06, cd07, cd08, cd09, cd10, cd11, cd12, cd13, cd14,
         cd15, cd16, cd17, cd18, cd19, cd20, cd21, cd22, cd23, cd24, cd25, cd26, cd27, cd28,
         cd29, cd30, cd31, cd32, cd33, cd34, cd35, cd36, cd37, cd38, cd39, cd40, cd41, cd42, cd43,
         cd44, cd45, cd46, cd47, cd48, cd49, cd50, cd51, cd52, cd53, cd54, cd55, cd56, cd57, cd58,
         cd59, cd60, cd61, cd62, cd63, cd64, cd65, cd66, cd67, cd68, cd69, cd70, cd71, cd72,
         cd73]

# The Authoring lineage's skip set and native keys (the defaults), and an unreadable file RAISES: a locked
# file under the real tree must stop the run, not vanish from both digests.
_tree_digest = functools.partial(rt.tree_digest, unreadable=rt.RAISE)


def main():
    before = _tree_digest(ROOT)
    protected_before = _protected_snapshot()
    try:
        for test in TESTS:
            test()
    finally:
        discard_roundtrip()
        discard_live()
        discard_mirror()
    after = _tree_digest(ROOT)
    protected_after = _protected_snapshot()
    failures = [r for r in RESULTS if r["problems"]]
    print("validate_v3_course_draft — Course Draft kernel v0.2 (plan, one approval, byte-preserved "
          "bundle, integrated preview)")
    for row in RESULTS:
        if row["problems"]:
            print("%s %s: FAIL — %s" % (row["id"], row["name"], row["problems"][0]))
            for problem in row["problems"]:
                print("        ERROR: %s" % problem)
        elif row["id"] in SKIPS:
            # NOT OK: the case did not execute, and it says so in the governed form the suite parses
            print("%s %s: SKIPPED — %s" % (row["id"], row["name"], SKIPS[row["id"]]))
            print("SKIPPED[%s]: %s" % (row["id"], SKIPS[row["id"]]))
        else:
            print("%s %s: OK" % (row["id"], row["name"]))
    drift = sorted(set(k for k in set(before) | set(after)
                       if before.get(k) != after.get(k)))
    if drift:
        failures.append({"id": "TREE", "problems": drift})
        print("TREE tracked-tree integrity: FAIL — %d path(s) changed: %s" % (len(drift), drift[:5]))
    else:
        print("TREE tracked-tree integrity: OK — the real tree is byte-identical")
    protected_drift = sorted(set(k for k in set(protected_before) | set(protected_after)
                                 if protected_before.get(k) != protected_after.get(k)))
    if protected_drift:
        failures.append({"id": "CD15", "problems": protected_drift})
        print("CD15 protected historical state: FAIL — %s" % protected_drift[:5])
    else:
        print("CD15 protected historical state: OK — %d protected file(s) byte-identical"
              % len(protected_before))
    errors = sum(len(r["problems"]) for r in failures)
    print("RESULT: %d ERROR" % errors)
    print("VERDICT: %s" % ("OK (Course Draft kernel v0.2 boundaries hold)" if not errors else "FAIL"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
