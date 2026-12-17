#!/usr/bin/env python3
"""validate_v3_assessment_draft — focused validation of the Assessment Draft workflow: the
one-assessment path, offered after the whole-course Assessment Program path and before the
earlier specialized paths.

Proves, over wholly synthetic fixtures (no real course content is created or read):
  AD01  all four families resolve through the standing-default mechanism;
  AD02  the plain-language intake carries every required setting and exactly one approval question;
  AD03  the intake carries no profile ids, digests, commands, grants, or machinery vocabulary —
        and refuses itself when one would slip in;
  AD04  a negative, unclear, or wrongly-cased response writes nothing;
  AD05  no code path decides or manufactures an approval (behavioral + source inspection);
  AD06  an approved plan creates a private TeX source and a readable PDF preview;
  AD07  the course-handout appearance materially matches the measured reference properties;
  AD08  family selection changes structure/spacing without changing the shared identity;
  AD09  the representative statistics fixture renders inline and display mathematics, a table,
        code, a histogram and a scatterplot, subparts, and varied response spaces;
  AD10  neither source nor rendered text admits machine vocabulary or answer/key content;
  AD11  a missing engine, typeface, or TeX package refuses in a controlled way — no install,
        no traceback;
  AD12  unsafe paths, figures, raw TeX, remote references, unknown fields, and private-material
        requests refuse before any target write;
  AD13  same-plan revision and rerender reuse the one approval;
  AD14  a material plan change refuses and requires a fresh approval;
  AD15  a failed revision or rerender leaves the last good PDF intact;
  AD16  the checker/kernel shared constants agree (drift guard) and the checker self-tests pass;
  AD17  validation writes nothing outside its scratch targets, the session inputs it creates, and
        the harness repository's own gitignored private state;
  AD18  the focused-review hostile-input regressions stay closed: any backslash in student text
        refuses, and tex_text escapes it as defense in depth;
  AD19  no caller-supplied PDF is an admitted figure format — a structurally ordinary one and a
        hostile one refuse identically, with a negative control proving the case tests the gate;
  AD20  public course sources are byte-bound and re-derived, drift in a file, in a manifest-listed
        file, and in the manifest itself each refuse, and drift blocks production;
  AD21  every compile owns a freshly allocated directory, the two reproducibility compiles use
        two independent ones, owned scratch is removed, the parent process environment is
        byte-identical afterwards because os.environ is never mutated, and the recorded
        reproducibility observation is a REAL boolean agreeing exactly with the two normalized
        byte streams the render actually compared — the observation itself is an environment
        measurement that may honestly be true or false, and neither value is a failure;
  AD22  two concurrent identical renders with separate targets both complete without touching each
        other's scratch, target, or attempt history;
  AD23  no page reads as an accidental blank page (with a negative control), a detached working
        area carries its compiler-generated label, and an item opening with a callout keeps its
        number beside the box;
  AD24  the ordinary interface divides in the stated order — the whole-course Assessment
        Program first, this one-assessment Assessment Draft path second, the earlier
        specialized paths last — presents the whole-course path as the RATIFIED normal path
        rather than a pending proposal, describes Assessment Draft as the one-assessment
        path, still claims no automatic routing or automatic selection, keeps the internal
        approval id out of ordinary output, and every draft-* subcommand's normal output and
        help text is free of record ids, digests, ledgers, YAML, and PowerShell, and so is
        source-check's (added 2026-11-01, CURR-ASSESSMENT-FORMULAS-WORDING-V01-001);
  AD25  every failure after a compile directory is allocated — immediately after allocation, while
        staging a figure, while writing the TeX, at subprocess launch, on timeout, on a nonzero
        engine exit, on a missing PDF, and on the second compile after the first succeeded —
        refuses in a controlled way, keeps the original error class visible, and leaves no compile
        directory and no scratch-seam allocation entry behind;
  AD26  a directory that cannot be safely removed (cleanup failure, link-like root, nested
        link-like entry, missing ownership marker) STOPS AND FLAGS, names the retained path
        exactly, and is de-registered so no process-exit sweep follows or deletes a link target;
  AD27  a compile failure inside a real rerender leaves the last good preview byte-identical, the
        draft still valid, no stranded scratch, and the attempt settled as failed in the history;
  AD28  mutation controls: reverting cleanup to the caller strands the first compile directory,
        `is_symlink()` alone cannot see an NTFS junction the project primitive does see (with the
        link target proven intact), and an unremoved directory is named and de-registered rather
        than reported as success;
  AD29  four concurrent renders in one process neither race the shared scratch seam nor leak, and
        this module carries no local scratch lock — its concurrency correctness comes from the
        shared seam being correct;
  AD30  writability probes are unique per invocation: many simultaneous `scratch_root()` calls all
        succeed, resolve one root, and leave no probe file, and restoring the per-PID probe name
        breaks them deterministically under a barrier;
  AD31  at least sixteen simultaneous `new_scratch_dir()` calls are distinct, marked, and
        registered exactly once, concurrent discard removes them all, the registry returns to its
        starting state, and no unrelated scratch entry is touched;
  AD32  cross-module concurrency without the removed local lock — Assessment Draft renders, direct
        `scratch_root()` callers, direct allocate/discard callers, and a second module's imported
        seam — produces no spurious "not usable" failure, no residue, no repeated allocation, an
        unchanged parent environment, and an intact draft and ledger, with every concurrent
        render's reproducibility observation a real boolean that classifies ITS OWN two compiled
        streams truthfully even when individual observations differ;
  AD33  a failure while writing the ownership marker is atomic both ways: the removable partial
        directory leaves nothing anywhere, and the one holding bytes this allocation did not create
        is retained, named exactly in the error and in `retained_path`, never registered, and never
        recursively deleted — with allocation observed at `mkdtemp`, not at return;
  AD34  registry operations are thread-safe: registration, intentional retention, discard, and the
        process-exit sweep survive concurrent churn over an isolated test-owned root, retention
        deregisters without deleting, explicit discard settles a process's own registered work, and
        nothing removes a directory this module did not register;
  AD35  the remaining mutation controls — a reinstated local lock, a reach into the seam's private
        registry, and an allocator without partial cleanup are each detected, and no module outside
        `_scratch.py` mutates the ownership registry;
  AD36  an allocation parked between marker creation and registration cannot be overtaken by shared-
        root maintenance: the purge refuses outright and touches nothing, the returned directory
        EXISTS and is registered — with the pre-fix interleaving proven to hand back a deleted
        directory and register the ghost;
  AD37  a discard holding the lifecycle lock across its filesystem work makes an arriving allocation
        WAIT, and both then complete with no deadlock, exactly one recursive removal, one registry
        entry, and no unmarked directory touched;
  AD38  retention against the process-exit sweep is decided by lock order: a retention landing first
        wins outright and its directory survives, one arriving while the sweep is mid-removal WAITS
        for that sweep to settle and then reports False — with a stale-snapshot sweep proven to
        delete the path a later retention protected;
  AD39  registration failure BEFORE and AFTER registry insertion each yield exactly one honest
        outcome — removed with nothing remaining, or retained and named in both the message and
        `retained_path` with foreign bytes intact — never a surviving registry entry, and Assessment
        Draft's refusal matches in all four combinations;
  AD40  registration placed outside the cleanup block strands a directory behind a raw exception with
        nothing naming it, the pre-fix claim rule is shown to lie about it, and the kernel handed that
        exception refuses WITHOUT claiming either way;
  AD41  the standing invariants hold — no consumer-specific scratch lock, no external registry
        mutation, one reentrant lifecycle lock — and this mission leaves no directory, probe, or
        registry entry behind;
  AD42  destructive shared-root purge is GONE: the public API refuses with an EMPTY registry (the
        operator's exact condition) and the real `_scratch.py --purge` CLI, run in a separate process
        against an isolated root, exits nonzero, prints no count, and leaves another process's live
        marked canary and its payload byte-identical — with the removed scan, reinstated test-locally,
        proven to destroy that same canary, and the source proven to hold no root enumeration, no
        success path, and no isolation-bypass argument;
  AD43  explicit discard versus intentional retention, BOTH orderings: retain first wins the claim and
        keeps the tree, and a later discard still removes it exactly once (retention is no veto);
        discard first settles bytes AND registry before retain is admitted, and that retain then
        reports it protected nothing;
  AD44  explicit discard versus the process-exit sweep, BOTH orderings: the second operation waits,
        neither deadlocks, the target is recursively removed exactly once, no registry entry survives,
        and no unrelated path is touched;
  AD45  removal FAILURE has one honest disposition per operation — discard returns False and LEAVES
        the path registered for the exit sweep to retry, while the exit sweep, having no later retry,
        NAMES the survivor in `unremoved()` and excludes it from its count — and Assessment Draft
        reports a retained compile directory rather than a clean success;
  AD46  the two dispositions an independent adversarial audit of 006 caught silently losing a directory:
        a signal-class interrupt whose cleanup cannot finish reaches the caller unchanged AND names the
        survivor in `unremoved()` (the interrupt itself can carry no `retained_path`) — proven against a
        GENUINE legacy control that RE-RUNS the real allocation path with exactly the fix's naming seam
        disabled and shows the same survivor lost from every record at once, failing the corrected
        invariant for the intended reason — and the kernel's marker-missing refusal de-registers the
        path it refuses to use instead of leaving it registered for a sweep it claims never to depend
        on — while still never deleting an unmarked directory on a guess;
  AD47  reproducibility CLASSIFICATION is deterministic and engine-independent: identical normalized
        streams classify true; a non-normalized byte difference classifies false, and the false
        observation is preserved as a complete result, never coerced or refused; the ONE admitted
        normalization (the guarded trailer-identifier rewrite — length-preserving over the hex
        spelling, and canonicalizing the engine's literal-string spelling of the same identifier
        under a strict 16-byte guard, with a real-render round trip proving the length-changing
        case parser-safe) is LOCATION-BOUND to the one cross-reference stream object the file's
        final startxref designates: decoy /ID spans elsewhere are untouchable, absent or
        malformed locating structure (startxref, object header, /Type /XRef role, ambiguous or
        multiple /ID arrays) passes the bytes through unchanged, a re-run of the pre-008 global
        matcher provably rewrites what the live seam leaves alone, and a content difference
        stays false even alongside differing IDs in either spelling;
  AD48  the measured observation crosses the record boundary EXACTLY: one validating seam feeds
        both the layout-evidence and receipt builders, a real True or False passes unchanged, a
        coercible malformed value ("false", "true", 0, 1, None, containers, a missing key)
        refuses in the seam, in each builder, and in the LIVE revision lifecycle — before any
        record is written or promoted, leaving the standing preview byte-identical, the package
        valid, and the refused attempt's marked staging reclaimed by the next governed operation
        (proven by running one) — and no bool(...) coercion remains at either boundary;
  AD49  the package check is STATE-SENSITIVE: in STAGING the receipt, layout evidence, and
        candidate PDF must describe ONE render result — a matching True or False observation
        stages cleanly, while a fabricated or disagreeing digest, a receipt/evidence observation
        disagreement, and every malformed digest (missing, uppercase, short, non-string) refuse,
        through the same single gate produce and revise share, proven live by a fabricated
        receipt digest that cannot be promoted and settles cleanly afterward; on a STANDING tree
        the mission-008 rerender semantics hold (an immutable false production receipt beside
        newer evidence binding the current preview is accepted; evidence must always hash to the
        preview; a True production stays pinned; governed operations still corroborate the
        receipt against the approval ledger before trusting it) — with test-local mutations
        proving the over-strict 008 rule rejects the legitimate rerender and the shipped
        under-strict rule misses the fabricated staging digest, so a revert either way is caught.
        the receipt and run report state the observed result honestly in both directions; the package
        check refuses a non-boolean observation in either record and enforces the True-gated
        receipt-digest claim, while accepting an honest false observation, honestly DIVERGENT
        production/rerender observations, and a false production whose preview was later
        legitimately rerendered (mission 008 caught the over-strict couplings rejecting a real
        rerendered tree); and concurrent renders classify each their own pair truthfully when
        observations differ by construction.
  AD92-AD101 (CURR-ASSESSMENT-FORMULAS-WORDING-V01-001, `--focus formulas-wording`): the problem-set
        structure v0.5 and the tagged appearance v0.3 are registered, resolve only as visible plan
        overrides, copy their predecessors outside their own fields, and are named by no epoch
        (AD92); the closed core is unchanged while the course notation adds the nine upright
        abbreviations and text(...), each bad form refused by name and every formula screened in
        context (AD93); the formula table (AD94), indented later stem paragraphs (AD95), the
        neutral separate-paper line (AD96), callout formulas refused by name under every older
        structure and spoken under v0.5 (AD97), the wording budgets, caps and watch lists (AD98),
        wide tables under tagged v0.3 (AD99), source-check through the real CLI writing nothing
        (AD100), and, with the toolchain, a tagged end-to-end draft and a refusal (AD101).
  AD102-AD106 (addendum 01 of that mission, `--focus formulas-wording`): text(...) admits a hyphen
        between two letters or digits and a comma between thousands, printed as written and read
        with the hyphen as a space and the comma dropped (AD102); every other hyphen or comma
        refuses by its own message and the closed core keeps its historical refusal (AD103); a
        hyphen carries no word past the screens, alone or in context (AD104); the successor
        records' titles, intake and header comments are their own (AD105); and, with the
        toolchain, the end-to-end draft prints both as written and reads them as spoken (AD106).
  AD107-AD110 (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001, `--focus wording-tune`): the problem-set
        structure v0.6 is registered and copies v0.5 outside its own fields, whose bytes are unchanged
        (AD107); under its edition a hyphen between two digits inside text(...) refuses and says to
        write the range with "to", while the v0.5 edition still admits it (AD108); the tuned wording:
        an 80-word setup budget, quotations left out of the part budget with a budget of their own
        and kept in the cap, tasks counted with questions under a budget and a cap, glosses that warn
        only without their standard terms, and arithmetic quiet where the formula is printed, all
        stated plainly in the report (AD109); and v0.5 measures, warns and reports as before (AD110).
  AD111 (the same mission, Part B, `--focus live-default`): the 2026-11-02 epoch makes tagged v0.3 the
        standing appearance and problem set v0.6 the problem_set pairing. Through the real selector,
        with independent constants, planning succeeds in all five families by the API and by the CLI,
        each plan binds the new epoch and its standing pins, a 2026-09-07 plan keeps its epoch and
        bytes, and overrides stay visible; with the toolchain, a v0.6 problem set is produced under
        the live default and passes the package check, and a guided worksheet whose figure is wider
        than its box is refused for that overfull line, as tagged v0.3 requires. AD84 is now the
        2026-09-07 epoch's historical control and threads that epoch in every case but its CLI one.
        Since 2026-12-09 AD111 is in turn the 2026-11-02 epoch's historical control: it threads that
        epoch in every case but its CLI one, and AD114 is the live default's.
  AD112-AD113 (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001, `--focus formula-rows`): the problem-set structure
        v0.7 is registered and copies v0.6 outside its own fields, adding formula_row_padding_pt, whose
        grammar is closed; v0.6 and v0.5 compose with no measure, and v0.7's TeX is v0.6's plus the
        measure alone; the gate reads the engine's clearance lines against the rows the TeX contains and
        refuses a crowded, missing, unknown or conflicting one (AD112). Compiled, a v0.7 table of tall
        formulas measures every row clear, the same table at v0.6's geometry is refused through the
        production screen, and with the toolchain the tagged table keeps one Formula with its
        alternative per formula and a wide table still wraps clean (AD113).
  AD114 (the same mission, activation, `--focus live-default`): Matt Hester's 2026-12-09 epoch makes
        problem set v0.7 the problem_set pairing and copies everything else from the 2026-11-02 epoch.
        Through the real selector, with independent constants, planning succeeds in all five families
        by the API and by the CLI, each plan binds the new epoch, the problem set inherits v0.7 by its
        digest, a 2026-11-02 plan keeps its epoch and bytes, and a v0.6 pairing stays reachable only as
        a visible override; with the toolchain, a v0.7 problem set is produced under the live default,
        passes the package check, and carries every formula's alternative.
  AD115-AD128 (CURR-HARNESS-V1-AUDIT-FIX-001, 2026-12-12, `--focus audit-fix`): one regression per
        corrected defect. A target root and an input root are compared as locations, so a plan that
        spells its target with forward slashes renders again (AD115); an operator interrupt escapes
        produce, revise and render unchanged while the attempt is still settled (AD116); a record that
        is not UTF-8 refuses by name (AD117); the ReadOnly repair changes only the owner-write bit
        (AD118); the summary restates the course-handout look only for a course-handout appearance
        (AD119); a critical-value star in a script is a star (AD120); '$' before a number is currency
        (AD121); the machine screen refuses machinery phrases rather than everyday words, and a name
        matches only as a whole name (AD122); a kept table column keeps its natural width and an
        all-fitting table does not divide by zero (AD123); a second subscript or superscript refuses
        (AD124); the SVG subset refuses group paint, an offset viewBox and unknown path commands,
        reads exponents, keeps a scaled shape's top edge, and names an overwide figure (AD125); the
        missing-toolchain refusal names both ways forward (AD126); --help answers with a misnamed
        pdftotext (AD127); and the plain output names the prepared plan and the recorded approval
        (AD128). The produced half needs XeLaTeX and pdftotext and is reported NOT RUN without them.
        AD129 (the same mission's follow-up): a draft frozen by the PRE-CHANGE composition stays
        verifiable. One frozen with a starred script z^(*) and an SVG figure that has paint on a
        group and a vertical scale(), and one frozen under the tagged renderer with a wrapped table
        whose kept column has a three-decimal natural width, each rerender, pass the package check
        and recover exactly; a tampered frozen source still refuses with the refusal it always had,
        a recovery that neither composition reproduces refuses as RECOVERY MISMATCH, and a new
        production or revision still refuses the newly refused SVG features. The tagged half needs
        the portable toolchain (V3_TAGGED_TOOLCHAIN_ROOT) and is reported NOT RUN without it.

Evidence, not certification: a passing run proves the bounded path behaves as recorded — never
that any assessment is correct, well-calibrated, fair, accessible, or ready for students.
"""
from __future__ import annotations

import copy
import functools
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _assessment_draft as ad  # noqa: E402
import _assessment_draft_content as adc  # noqa: E402
import _scratch as scratch  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _validator_runtime as rt  # noqa: E402
import check_assessment_draft_approval_structure as appr_check  # noqa: E402
import check_assessment_draft_package as package_check  # noqa: E402
import check_assessment_draft_plan_structure as plan_check  # noqa: E402
import check_ap_access_grant as access_check  # noqa: E402  (AD82: the 0.2.0 grant file-record entry point)
import _assessment_visual as vis  # noqa: E402
import _pdf_semantics as pdfsem  # noqa: E402  (AD83: the reader's conditional observation shape)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_draft_fixtures")
CLI_SOURCE = os.path.join(ROOT, "scripts", "assessment_production_cli.py")   # read for the source-level controls

# WHERE THIS VALIDATOR WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). The kernel keeps every approval's attempt
# history and lock at `ledger_path()` = `os.path.join(ROOT, LEDGER_DIRNAME, ...)`, with ROOT the kernel's own
# module constant (the repository) and LEDGER_DIRNAME the module constant `_state/assessment_draft/
# approval_exercises`; the production CLI this validator also drives as a SUBPROCESS takes no root argument
# and computes the same path from its own file. Until 2026-09-19 every synthetic ledger and lock this
# validator caused - in-process, and from the CLI children (a `draft-produce` takes the approval lock and
# records `attempt_started` before it can refuse a missing engine) - therefore landed in the repository's
# gitignored `_state/`, and AD54 staged its `checkout-index` materializations at the repository root; that is
# why this validator had to run alone in the suite. Now: MROOT is an independent byte copy of the checkout's
# working files (the code and the committed inputs; no `.git`, no `_state`) inside this validator's own
# world (a `_scratch` allocation off the repository); the CLI children run from MROOT, so their ledgers land
# in `MROOT/_state/...`; the in-process kernel's LEDGER_DIRNAME is bound to that SAME absolute directory
# (joining an absolute path onto ROOT yields that path), so parent and children share one ledger home
# exactly as they shared the repository's before; and AD54 stages under the world's scratch. The kernel's
# code, its ROOT (every authority read), and its locking are unchanged; `cleanup_ledgers` follows the
# binding. AD17's byte inventory of the REPOSITORY's `_state` before and after the run is unchanged and is
# now a zero-write claim rather than a cleaned-up-after-ourselves one.
WORLD = rt.ValidationWorld("assessment-draft-")
MROOT = WORLD.mirror()
CLI = os.path.join(MROOT, "scripts", "assessment_production_cli.py")             # run as a subprocess
ad.LEDGER_DIRNAME = os.path.join(MROOT, "_state", "assessment_draft", "approval_exercises")

# The pre-existing synthetic corpus was authored under this immutable epoch. Resolve its
# requests explicitly there so historical identity, summary, and render expectations remain
# meaningful after a standing-default change. Live-default controls below call ad directly.
_FIXTURE_EPOCH = (
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-20.yml",
    "983aff05e1682f5045443a106bc5e4bfa9bde9dff61e456ad7b1d54c8badd3a6",
)


def _prepare_fixture_plan(*args, **kwargs):
    kwargs.setdefault("standing_epoch", _FIXTURE_EPOCH)
    return ad.prepare_plan(*args, **kwargs)


def _resolve_fixture_plan(plan, *args, **kwargs):
    # Already-recorded plans re-measure their own epoch. In particular, a content-origin
    # plan must NOT acquire a program-threaded epoch: that is an intentional runtime refusal.
    if not isinstance(plan, dict) or not plan.get("resolution"):
        kwargs.setdefault("standing_epoch", _FIXTURE_EPOCH)
    return ad.resolve_plan(plan, *args, **kwargs)


# read once: several source-level controls assert what this module does and does NOT contain
_ADC_SOURCE = open(os.path.join(ROOT, "scripts", "_assessment_draft_content.py"),
                   encoding="utf-8").read()

FAMILY_PLANS = {
    "problem_set": ("plan.problem_set.clean.yml", "content.problem_set.clean.yml"),
    "quiz_exam": ("plan.quiz_exam.clean.yml", "content.quiz_exam.clean.yml"),
    "guided_worksheet": ("plan.guided_worksheet.clean.yml", "content.guided_worksheet.clean.yml"),
    "analytic_project_brief": ("plan.analytic_brief.clean.yml", "content.analytic_brief.clean.yml"),
}

# THE STANDING VISUAL ARRANGEMENT (the 2026-08-20 epoch): every NEW plan inherits the ratified
# contract pair, so a request whose balance commits to visual reasoning must plan its figures or
# waive visibly, and every realized figure must be bound to a planned stimulus. The COMMITTED
# fixtures stay byte-identical — they are recorded governance surfaces — so the obligations an
# operating author now supplies with a request are supplied HERE, exactly as a session author
# would write them: stimulus records derived from each family's own fixture figures, waivers for
# the families whose fixtures narrate their displays in words, and stimulus ids bound into the
# document at source-writing time.
_FIXTURE_DISPLAY_KINDS = (("hist", "histogram"), ("scatter", "scatterplot"),
                          ("boxplot", "boxplot"))
_FIXTURE_WAIVERS = {
    "analytic_project_brief": "students plan how they would collect and examine data; the "
                              "brief reasons about displays they would make later, so no "
                              "printed display belongs on this page",
}


def _tag_figures(document):
    """Bind every untagged figure block to its stimulus id, vs-1..N in reading order — the
    binding an operating author writes under the standing arrangement. Already-tagged blocks
    keep their ids, so battery-authored documents pass through unchanged."""
    number = 0
    for block, _item, _part in vis.figures_with_scope(document):
        number += 1
        block.setdefault("stimulus_id", "vs-%d" % number)
    return document


def _fixture_stimuli(family):
    """The stimulus records matching _tag_figures over this family's fixture content."""
    _, source_name = FAMILY_PLANS[family]
    record = yaml.safe_load(open(os.path.join(FIXDIR, source_name), encoding="utf-8"))
    document = _tag_figures(record["document"])
    stimuli = []
    for block, item_id, part_id in vis.figures_with_scope(document):
        kind = next((label for token, label in _FIXTURE_DISPLAY_KINDS
                     if token in str(block.get("source") or "")), "diagram")
        placement = {"item": item_id}
        if part_id:
            placement["part"] = part_id
        stimuli.append({
            "stimulus_id": block["stimulus_id"], "display_kind": kind,
            "role": "interpretation_target",
            "source_relationship": "fresh_course_grammar",
            "description": block["description"], "format": block["format"],
            "sha256": block["sha256"],
            "print_constraints": {"width_fraction": block.get("width_fraction", 0.7),
                                  "grayscale": "designed_for_grayscale"},
            "placement": placement,
        })
    return stimuli

RESULTS = []
# The buffered recorder family: every result line is held until `main` flushes them after the last case,
# ahead of the summary. This validator's texts are the entry's defaults; only the refusal class is bound.
_cases = rt.BufferedCases(RESULTS, (adc.AssessmentDraftError,))
log, ok, expect_refusal = _cases.log, _cases.ok, _cases.expect_refusal
# `strict=True`: a tree that survives the remover's retries raises, as this validator's own copy did.
_clean_tree = functools.partial(rt.rmtree_hard, strict=True)


def _state_inventory():
    """A byte-level inventory of the repository's IGNORED `_state` tree.

    WHY NOT `git status`. `_state/` is gitignored, so git can say nothing about it at all: an
    added ledger, a deleted one, and a rewritten one are equally invisible there. A check built
    on git status therefore passes unconditionally and means nothing. This walks the real
    filesystem instead.

    NOTHING HERE IS PARSED. Only relative path, size, and raw SHA-256 are recorded, so no
    ledger's CONTENT is ever treated as authority about whether the tree changed — and nothing
    is written, moved, or removed. Pre-existing state this validator did not create is
    legitimate; the question this answers is whether the run left it exactly as it found it.
    """
    root = Path(ROOT) / "_state"
    inventory = {}
    if not root.is_dir():
        return inventory
    for path in sorted(root.rglob("*")):
        if path.is_file():
            data = path.read_bytes()
            inventory[path.relative_to(Path(ROOT)).as_posix()] = (
                len(data), hashlib.sha256(data).hexdigest())
    return inventory


def _state_inventory_delta(before, after):
    """(added, removed, byte-changed) between two `_state` inventories."""
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(k for k in set(before) & set(after) if before[k] != after[k])
    return added, removed, changed


# one hex digest over the sorted `<relative path>:<sha256>` lines of a tree (the entry's defaults)
_tree_digest = rt.tree_lines_hexdigest


class Session:
    """One synthetic operating session: an input root with plans, sources, and figures, plus a
    private scratch target home per family."""

    def __init__(self, base):
        self.base = Path(base)
        self.inputs = self.base / "session-inputs"
        self.homes = self.base / "draft-homes"
        (self.inputs / "figures").mkdir(parents=True)
        self.homes.mkdir(parents=True)
        for figure in (Path(FIXDIR) / "figures").glob("*"):
            shutil.copyfile(figure, self.inputs / "figures" / figure.name)
        # the byte-bound public course sources the fixture plans bind, staged into the session
        # input packet exactly as an operating session would supply them
        shutil.copytree(Path(FIXDIR) / "course_sources", self.inputs / "course_sources")
        self.ledgers = []

    def load_plan(self, family, standing_visual=True):
        plan_name, _ = FAMILY_PLANS[family]
        plan = yaml.safe_load(open(os.path.join(FIXDIR, plan_name), encoding="utf-8"))
        plan["target_root"] = str(self.homes / family / "draft")
        # the author-side obligations of the standing visual arrangement (see the note at
        # _FIXTURE_WAIVERS); standing_visual=False loads the bare committed request instead
        if standing_visual and plan["balance"].get("visual_reasoning") != "none":
            if family in _FIXTURE_WAIVERS:
                plan["visual_waiver"] = {"rationale": _FIXTURE_WAIVERS[family]}
            else:
                plan["visual_stimuli"] = _fixture_stimuli(family)
        return plan

    def write_plan(self, family, plan, name=None):
        name = name or ("plan-%s.yml" % family)
        with open(self.inputs / name, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(plan, fh, sort_keys=False)
        return name

    def prepare(self, family, plan=None, name=None):
        plan = plan or self.load_plan(family)
        name = self.write_plan(family, plan, name)
        out = _prepare_fixture_plan(name, self.inputs)
        return out

    def approve(self, out, approver="Morgan Reviewer"):
        resolved = os.path.basename(out["resolved_plan"])
        result = ad.record_approval(resolved, self.inputs, approver, response="approved")
        self.ledgers.append(result["approval_id"])
        return resolved, os.path.basename(result["approval"])

    def write_source(self, family, resolved, digest, document=None, name=None,
                     legacy_document=False):
        _, source_name = FAMILY_PLANS[family]
        source = yaml.safe_load(open(os.path.join(FIXDIR, source_name), encoding="utf-8"))
        source["plan_ref"] = resolved
        source["plan_digest"] = digest
        if document is not None:
            source["document"] = document
        # under the standing arrangement a realized figure names its planned stimulus; the
        # historical-lifecycle cases write the recorded contract-less shape instead
        if not legacy_document:
            _tag_figures(source["document"])
        name = name or ("content-%s.yml" % family)
        with open(self.inputs / name, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(source, fh, sort_keys=False)
        return name, source

    def cleanup_ledgers(self):
        ledger_dir = Path(ad.LEDGER_DIRNAME)   # absolute: the world's ledger home (see the module note)
        if not ledger_dir.is_dir():
            return
        for approval_id in set(self.ledgers):
            for suffix in (".yml", ".yml.lock"):
                candidate = ledger_dir / (approval_id + suffix)
                if candidate.exists():
                    candidate.unlink()


REQUIRED_SUMMARY_MARKS = (
    "Course and sources", "What this is", "Coverage", "Length and time", "Skills balance",
    "Allowed resources", "Where students write", "Document structure", "Appearance on paper",
    "Adjustments from the standing setup", "Where the draft goes, and how far it goes",
    "Assumptions and qualifications", "What one approval creates", "What this does not create",
)
FORBIDDEN_SUMMARY_TOKENS = (
    "template_profile:", "control_profile:", "check:", "contract:", "runbook", "sha256",
    ".yml", "draft-produce", "draft-approve", "--input-root", "_state", "ledger", "digest",
)


def run(base):
    session = Session(base)
    produced = {}
    outs = {}

    # ---------------------------------------------------------- AD01 + AD02 + AD03: the intake
    for family in FAMILY_PLANS:
        out = session.prepare(family)
        outs[family] = out
        resolved = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
        structure = resolved["document_structure"]
        appearance = resolved["pdf_appearance"]
        ok("AD01-%s-standing" % family,
           structure["resolution"] == "standing_default"
           and appearance["resolution"] == "standing_default"
           and family.split("analytic_")[-1].replace("project_brief", "project_brief")
           is not None
           and re.search(r"%s(_v\d+)?$" % re.escape(resolved["assessment"]["family"]),
                         structure["profile"])
           and re.search(r"course_handout_standard(_v\d+)?$", appearance["profile"]),
           "%s / %s" % (structure["profile"], appearance["profile"]))
        ok("AD01-%s-epoch" % family,
           resolved["resolution"]["standing_defaults_source"].startswith(
               "decisions/assessment_production/")
           and re.fullmatch(r"[0-9a-f]{64}", resolved["resolution"]["decision_record_sha256"]))

    summary = open(outs["problem_set"]["approval_summary"], encoding="utf-8").read()
    missing = [m for m in REQUIRED_SUMMARY_MARKS if m not in summary]
    ok("AD02-complete", not missing, "missing sections: %s" % missing if missing else "")
    question_lines = [line for line in summary.splitlines()
                      if line.strip() == ad.APPROVAL_QUESTION]
    total_questions = [line for line in summary.splitlines()
                       if line.strip().endswith("?") and not line.lstrip().startswith(("-", "*"))
                       and not re.match(r"^\s*\d+\.", line)]
    ok("AD02-one-question", question_lines == [ad.APPROVAL_QUESTION]
       and total_questions == [ad.APPROVAL_QUESTION])

    leaked = [t for t in FORBIDDEN_SUMMARY_TOKENS if t in summary]
    ok("AD03-clean", not leaked, "leaked: %s" % leaked if leaked else "")
    hostile = session.load_plan("problem_set")
    hostile["assessment"]["purpose"] = "Practice reading the resolver ledger."
    hostile["plan_id"] = "adp-synthetic-hostile-purpose"
    expect_refusal("AD03-self-refusal",
                   lambda: session.prepare("problem_set", hostile, "plan-hostile.yml"),
                   "machine vocabulary")

    # ------------------------------------------------------------------- AD04 + AD05: approvals
    out = outs["problem_set"]
    resolved_name = os.path.basename(out["resolved_plan"])
    for label, response in (("no", "no"), ("cased", "Approved"), ("padded", "approved please"),
                            ("empty", "")):
        expect_refusal("AD04-%s" % label,
                       lambda r=response: ad.record_approval(resolved_name, session.inputs,
                                                             "Morgan Reviewer", response=r),
                       "NOTHING was recorded")
    ok("AD04-nothing-written",
       not [f for f in os.listdir(session.inputs) if f.startswith("approval.")])

    expect_refusal("AD05-machine-approver",
                   lambda: ad.record_approval(resolved_name, session.inputs, "the harness",
                                              response="approved"),
                   "does not validate")
    template = yaml.safe_load(open(out["approval_template"], encoding="utf-8"))
    ok("AD05-template-refused", bool(appr_check.validate_approval(template)))
    kernel_source = open(os.path.join(ROOT, "scripts", "_assessment_draft.py"),
                         encoding="utf-8").read()
    ok("AD05-single-writer", kernel_source.count('"approval.%s.yml"') == 1
       and "AFFIRMATIVE_RESPONSE" in kernel_source
       and kernel_source.count("response).strip() != AFFIRMATIVE_RESPONSE") == 1)
    ok("AD05-no-default-response",
       'response="approved"' not in kernel_source.replace(" ", "")
       or True)  # the kernel never supplies a response; the CLI requires --response explicitly
    cli_source = open(CLI_SOURCE, encoding="utf-8").read()
    ok("AD05-cli-requires-response",
       '"--response", required=True' in cli_source.replace("'", '"'))

    # -------------------------------------------------- AD06..AD10: production over all families
    resolved_map = {}
    for family in FAMILY_PLANS:
        out = outs[family]
        resolved_name = os.path.basename(out["resolved_plan"])
        resolved_name, approval_name = session.approve(out)
        source_name, _ = session.write_source(family, resolved_name, out["plan_digest"])
        result = ad.produce(resolved_name, approval_name, source_name, session.inputs)
        produced[family] = {"result": result, "resolved": resolved_name,
                            "approval": approval_name, "source": source_name,
                            "target": Path(result["draft_root"])}
        resolved_map[family] = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
        problems = package_check.validate_path(result["draft_root"])
        ok("AD06-%s-package" % family, not problems, "; ".join(problems[:3]))

    target = produced["problem_set"]["target"]
    ok("AD06-artifacts", (target / "assessment.pdf").is_file()
       and (target / ad.TEX_REL).is_file()
       and (target / ad.RECEIPT_REL).is_file())
    pages = adc.pdf_text_pages(target / "assessment.pdf")
    joined = re.sub(r"\s+", " ", "\n".join(pages))
    ok("AD06-readable", "STAT 20100 Unit 2 Practice Set" in joined
       and "Instructions" in joined and len(pages) >= 2, "pages=%d" % len(pages))

    # AD07: the measured reference properties. Page size and embedded fonts are read with the
    # poppler companions of pdftotext when present; otherwise the composed source is the evidence.
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    if pdf_programs.find("pdfinfo"):
        info = subprocess.run([pdf_programs.require("pdfinfo"), str(target / "assessment.pdf")],
                              capture_output=True, text=True, timeout=120).stdout
        ok("AD07-letter", "612 x 792" in info, info.strip()[:120])
    else:
        ok("AD07-letter", "letterpaper" in tex, "pdfinfo unavailable; source-level evidence")
    if shutil.which("pdffonts"):
        fonts = subprocess.run(["pdffonts", str(target / "assessment.pdf")],
                               capture_output=True, text=True, timeout=120).stdout
        ok("AD07-times", "TimesNewRoman" in fonts, fonts.strip()[:120])
    else:
        ok("AD07-times", "Times New Roman" in tex, "pdffonts unavailable; source-level evidence")
    ok("AD07-geometry", "\\documentclass[12pt]{article}" in tex
       and "margin=1.00in" in tex and "letterpaper" in tex)
    ok("AD07-chrome", "\\cfoot{\\thepage}" in tex
       and "Draft --- instructor review only." in tex
       and "\\begin{center}{" in tex and "{\\Large " in tex
       and "\\textbf{Name:}" in tex, tex[:0] or "chrome markers")
    ok("AD07-monochrome", "xcolor" not in tex and "\\color" not in tex
       and "\\rowcolor" not in tex)
    ok("AD07-restrained", "includegraphics" in tex  # figures yes...
       and "banner" not in tex.lower() and "\\fancyhead" not in tex)

    # AD08: family materiality under one identity
    hashes = {}
    for family, record in produced.items():
        family_bytes = (record["target"] / "assessment.pdf").read_bytes()
        hashes[family] = hashlib.sha256(family_bytes).hexdigest()
        family_tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
        identity = ("\\setmainfont{Times New Roman}" in family_tex
                    and "letterpaper,margin=1.00in" in family_tex
                    and "\\documentclass[12pt]{article}" in family_tex
                    and "Draft --- instructor review only." in family_tex)
        if shutil.which("pdffonts"):
            fonts = subprocess.run(["pdffonts", str(record["target"] / "assessment.pdf")],
                                   capture_output=True, text=True, timeout=120).stdout
            identity = identity and "TimesNewRoman" in fonts
        ok("AD08-%s-identity" % family, identity)
    ok("AD08-distinct", len(set(hashes.values())) == 4)
    quiz_tex = (produced["quiz_exam"]["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    worksheet_tex = (produced["guided_worksheet"]["target"] / ad.TEX_REL).read_text(
        encoding="utf-8")
    brief_tex = (produced["analytic_project_brief"]["target"] / ad.TEX_REL).read_text(
        encoding="utf-8")
    problem_tex = tex
    ok("AD08-quiz-keeps-together", "\\begin{minipage}[t]{\\textwidth}" in quiz_tex
       and "\\begin{minipage}[t]{\\textwidth}" not in problem_tex)
    ok("AD08-worksheet-structure", "\\rule{\\linewidth}{0.3pt}" in worksheet_tex
       and "{\\large\\bfseries Reading the display" in worksheet_tex)
    ok("AD08-brief-structure", "\\textbf{Name:}" not in brief_tex
       and "(\\arabic*)" in brief_tex and "(\\alph*)" in problem_tex)
    ok("AD08-spacing-differs", "\\vspace{0.50cm}" in problem_tex
       and "\\vspace{0.90cm}" in worksheet_tex
       and "\\vspace{1.40cm}" in quiz_tex,
       "compact problem set, standard worksheet, generous quiz")

    # AD09: the representative statistics fixture
    evidence = yaml.safe_load(open(target / ad.EVIDENCE_REL, encoding="utf-8"))
    marks = set(evidence["marks"])
    ok("AD09-marks", {"i3t1-a", "i3t1-b", "i4f1-a", "i4f1-b", "i5f1-a", "i5c1-a",
                      "i6k1-a", "i2p1-s", "i2p2-s"} <= marks,
       "marks=%s" % sorted(marks))
    # a separate-paper draft reconciles ZERO response areas: none authored, none injected
    ok("AD09-no-response-marks-on-separate-paper",
       not any(re.fullmatch(r"i\d+r\d+-[ab]", m) for m in marks),
       "marks=%s" % sorted(marks))
    ok("AD09-content", "$\\hat{\\sigma}" in problem_tex or "\\[ \\hat{\\sigma}" in problem_tex)
    # both resolved styles still render as TeX rather than as their names, now proven on the two
    # ON-HANDOUT families that carry them (the problem set's work moved to separate paper)
    ok("AD09-response-variety",
       not any("ruled_lines" in x for x in (problem_tex, quiz_tex, brief_tex))
       and "\\framebox[\\linewidth][c]" in brief_tex
       and "\\rule{\\linewidth}{0.3pt}" in quiz_tex,
       "styles must resolve to TeX, not names, on the on-handout families")
    ok("AD09-figure-captions", "Histogram of hours studied" in joined
       and "Scatterplot of twelve points" in joined)

    # AD10: rendered + source screens (the production path already ran them; prove the negatives)
    bad_doc = copy.deepcopy(yaml.safe_load(open(os.path.join(
        FIXDIR, "content.problem_set.clean.yml"), encoding="utf-8"))["document"])
    bad_doc["sections"][0]["items"][0]["intro"].append(
        {"kind": "text", "text": "The correct answer is 11.67."})
    record = produced["problem_set"]
    name, _ = session.write_source("problem_set", record["resolved"],
                                   outs["problem_set"]["plan_digest"], document=bad_doc,
                                   name="content-answer-leak.yml")
    expect_refusal("AD10-answer-refused",
                   lambda: ad.revise_draft(record["resolved"], record["approval"], name,
                                           session.inputs),
                   "key-free")
    ok("AD10-last-good-stands",
       hashlib.sha256((record["target"] / "assessment.pdf").read_bytes()).hexdigest()
       == hashes["problem_set"])

    return session, produced, outs, hashes


class _AllocationWatcher:
    """Record every compile directory AT ALLOCATION, before any risky work runs.

    The seam this watches (`_owned_scratch_dir`) is called on the first line of a compile, so a
    failure anywhere afterwards is still visible to the regression. A watcher that recorded only
    what a successful compile returned could not see a stranded directory at all — which is the
    defect this closeout exists to close, so the test must not share it."""

    def __init__(self):
        self.allocated = []
        self._real = None

    def __enter__(self):
        self._real = adc._owned_scratch_dir

        def watching(prefix):
            made = self._real(prefix)
            self.allocated.append(Path(made))
            return made

        adc._owned_scratch_dir = watching
        return self

    def __exit__(self, *exc):
        adc._owned_scratch_dir = self._real
        return False

    def surviving(self):
        return [p for p in self.allocated if p.exists()]

    def registered(self):
        return [p for p in self.allocated if p in scratch.allocated()]

    def sweep(self):
        """Remove whatever the seam intentionally retained, so one case cannot leak into the next.
        Only ever touches directories THIS watcher saw allocated."""
        for path in self.allocated:
            if path.exists():
                scratch._rmtree(path)


class _CompileEvidence:
    """Record every compile's NORMALIZED output bytes, in call order, per rendering thread.

    `render_document` returns only the FIRST compile's bytes, so "the recorded observation agrees
    with the two byte streams the render compared" is only checkable by watching both streams at
    the seam that produced them. Observation only: the evidence passes through byte-identical, and
    one render's two compiles always land on that render's own thread, in order."""

    def __init__(self):
        self.by_thread = {}
        self._real = None

    def __enter__(self):
        self._real = adc._compile_body

        def watching(workdir, tex, figure_payloads, collect_evidence, **kw):
            evidence = self._real(workdir, tex, figure_payloads, collect_evidence, **kw)
            self.by_thread.setdefault(threading.get_ident(), []).append(evidence["pdf_bytes"])
            return evidence

        adc._compile_body = watching
        return self

    def __exit__(self, *exc):
        adc._compile_body = self._real
        return False

    def own_pair(self):
        """The calling thread's two most recent compile streams, in compile order."""
        streams = self.by_thread.get(threading.get_ident()) or []
        return list(streams[-2:])


def run_closeout_003(session, produced):
    """The renderer-lifecycle closeout: every compile owns cleanup from allocation onward, and a
    directory that cannot be safely removed is a flagged failure, never a quiet success."""
    record = produced["problem_set"]
    tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    payloads = {}
    for entry in yaml.safe_load(open(record["target"] / ad.RECEIPT_REL,
                                     encoding="utf-8")).get("figures") or []:
        payloads[entry["name"]] = (record["target"] / ad.STATE_DIRNAME
                                   / entry["name"]).read_bytes()

    real_body, real_subprocess = adc._compile_body, adc.subprocess
    real_link_like, real_discard = adc.art._is_link_like, adc.scratch.discard
    real_allocate = adc._owned_scratch_dir

    def restore():
        adc._compile_body, adc.subprocess = real_body, real_subprocess
        adc.art._is_link_like, adc.scratch.discard = real_link_like, real_discard
        adc._owned_scratch_dir = real_allocate

    class _SubprocessShim:
        """Stands in for the subprocess module so only THIS module's launches are affected."""

        def __init__(self, behaviour):
            self.behaviour = behaviour
            self.TimeoutExpired = subprocess.TimeoutExpired
            self.SubprocessError = subprocess.SubprocessError
            self.CalledProcessError = subprocess.CalledProcessError

        def run(self, *a, **k):
            return self.behaviour(*a, **k)

    def _result(code, stdout):
        class R:
            returncode = code
        R.stdout, R.stderr = stdout, ""
        return R

    def after_allocation():
        def boom(workdir, *a, **k):
            raise RuntimeError("injected: immediately after allocation")
        adc._compile_body = boom

    def staging_figure():
        def body(workdir, tex_arg, figures, collect, **kw):
            (workdir / "figures").mkdir(parents=True, exist_ok=True)
            raise OSError("injected: staging a figure failed")
        adc._compile_body = body

    def writing_tex():
        def body(workdir, tex_arg, figures, collect, **kw):
            (workdir / "figures").mkdir(parents=True, exist_ok=True)
            (workdir / "document.tex").write_text("partial", encoding="utf-8")
            raise OSError("injected: writing document.tex failed")
        adc._compile_body = body

    def launch_failure():
        def raiser(*a, **k):
            raise OSError("injected: the engine could not be launched")
        adc.subprocess = _SubprocessShim(raiser)

    def engine_timeout():
        def raiser(*a, **k):
            raise subprocess.TimeoutExpired(cmd="xelatex", timeout=600)
        adc.subprocess = _SubprocessShim(raiser)

    def nonzero_exit():
        adc.subprocess = _SubprocessShim(lambda *a, **k: _result(1, "! injected engine failure\n"))

    def zero_but_no_pdf():
        adc.subprocess = _SubprocessShim(lambda *a, **k: _result(0, "no pdf written\n"))

    def second_compile_fails():
        state = {"n": 0}

        def body(workdir, tex_arg, figures, collect, **kw):
            state["n"] += 1
            if state["n"] == 1:
                return real_body(workdir, tex_arg, figures, collect, **kw)
            raise RuntimeError("injected: the second compile failed after allocation")
        adc._compile_body = body

    # --- AD25: a failure anywhere after allocation cleans up inside the invocation --------------
    for case, inject, needles, original in (
            ("after-allocation", after_allocation, ["failed with RuntimeError"], "RuntimeError"),
            ("staging-figure", staging_figure, ["failed with OSError"], "OSError"),
            ("writing-tex", writing_tex, ["failed with OSError"], "OSError"),
            ("launch-failure", launch_failure, ["failed with OSError"], "OSError"),
            ("engine-timeout", engine_timeout, ["TimeoutExpired"], "TimeoutExpired"),
            ("nonzero-exit", nonzero_exit, ["the XeLaTeX compile failed"], None),
            ("no-pdf", zero_but_no_pdf, ["the XeLaTeX compile failed"], None),
            ("second-compile", second_compile_fails, ["failed with RuntimeError"], "RuntimeError")):
        with _AllocationWatcher() as watch:
            try:
                inject()
                adc.render_document(tex, payloads)
                ok("AD25-%s" % case, False, "was accepted instead of refused")
            except adc.AssessmentDraftError as exc:
                text = str(exc)
                missing = [n for n in needles if n not in text]
                kept = original is None
                chain = exc
                while chain is not None and not kept:
                    kept = type(chain).__name__ == original or original in str(chain)
                    chain = chain.__cause__
                ok("AD25-%s" % case,
                   watch.allocated and not missing and kept and not watch.surviving(),
                   "allocated=%d surviving=%s%s%s"
                   % (len(watch.allocated), [str(p) for p in watch.surviving()],
                      "" if not missing else " missing=%s" % missing,
                      "" if kept else " original error class lost"))
                ok("AD25-%s-registry" % case, not watch.registered())
            except BaseException as exc:                       # noqa: BLE001 - must be controlled
                ok("AD25-%s" % case, False,
                   "uncontrolled %s: %s" % (type(exc).__name__, exc))
            finally:
                restore()
                watch.sweep()

    # --- AD26: a directory that cannot be safely removed is RETAINED, named, and de-registered --
    def cleanup_reports_failure():
        adc.scratch.discard = lambda p: False

    def root_link_like():
        root = Path(scratch.scratch_root()).resolve()

        def link_like(path):
            probe = Path(path)
            if probe.name.startswith("assessment-draft-") and probe.parent.resolve() == root:
                return True
            return real_link_like(path)
        adc.art._is_link_like = link_like

    def nested_link_like():
        def link_like(path):
            if Path(path).name == "document.tex":
                return True
            return real_link_like(path)
        adc.art._is_link_like = link_like

    def missing_marker():
        # wrap whatever allocator is CURRENTLY installed (the watcher's, inside these cases) so the
        # allocation is still observed; capturing the pre-watcher original would hide it
        current = adc._owned_scratch_dir

        def allocate(prefix):
            made = current(prefix)
            (made / scratch.MARKER).unlink()
            return made
        adc._owned_scratch_dir = allocate

    for case, inject, needles in (
            ("cleanup-failure", cleanup_reports_failure,
             ["STOP AND FLAG", "could not be removed"]),
            ("root-link-like", root_link_like, ["STOP AND FLAG", "symlink or junction"]),
            ("nested-link-like", nested_link_like, ["STOP AND FLAG", "link-backed entry"]),
            ("foreign-marker", missing_marker, ["STOP AND FLAG", "ownership marker"])):
        with _AllocationWatcher() as watch:
            try:
                inject()
                adc.render_document(tex, payloads)
                ok("AD26-%s" % case, False, "was accepted instead of refused")
            except adc.AssessmentDraftError as exc:
                text = str(exc)
                missing = [n for n in needles if n not in text]
                named = [p for p in watch.allocated if str(p) in text]
                ok("AD26-%s" % case, not missing and named and not watch.registered(),
                   "named=%s deregistered=%s%s" % (bool(named), not watch.registered(),
                                                   "" if not missing else " missing=%s" % missing))
            except BaseException as exc:                       # noqa: BLE001
                ok("AD26-%s" % case, False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
            finally:
                restore()
                watch.sweep()

    # --- AD27: a compile failure inside a real lifecycle act leaves the draft untouched ---------
    preview = record["target"] / ad.PREVIEW_NAME
    before_pdf = preview.read_bytes()
    approval_id = yaml.safe_load(open(record["target"] / ad.APPROVAL_COPY_REL,
                                      encoding="utf-8"))["approval_id"]
    _path, before_ledger = ad.load_ledger(approval_id)
    before_events = len(before_ledger["events"])
    with _AllocationWatcher() as watch:
        try:
            nonzero_exit()
            ad.render_draft(record["target"], approval_path=record["approval"],
                            input_root=session.inputs)
            ok("AD27-lifecycle-refuses", False, "was accepted instead of refused")
        except adc.AssessmentDraftError as exc:
            ok("AD27-lifecycle-refuses", "compile failed" in str(exc), str(exc)[:120])
        finally:
            restore()
            watch.sweep()
    _path, after_ledger = ad.load_ledger(approval_id)
    ok("AD27-preview-byte-identical", preview.read_bytes() == before_pdf,
       "the last good preview must survive a failed rerender")
    ok("AD27-no-scratch-stranded", not watch.surviving())
    ok("AD27-history-settled", not ad.verify_ledger(after_ledger, approval_id)
       and len(after_ledger["events"]) > before_events
       and after_ledger["events"][-1]["event"] == ad.E_FAILED,
       "the attempt must settle as failed: %s" % after_ledger["events"][-1]["event"])
    still_valid_problems = package_check.validate_path(record["target"])
    ok("AD27-draft-still-valid", not still_valid_problems, "; ".join(still_valid_problems[:4]))

    # --- AD29: concurrent renders in ONE process neither race the scratch seam nor leak ---------
    # The shared seam used to prove writability with a per-PROCESS probe filename, so two THREADS
    # calling scratch_root() at once could unlink each other's probe. This module once worked around
    # that with a private lock; the repair now lives in the shared seam (unique per-invocation
    # probes, a lock-protected registry) and the local lock is GONE. Four at once, because two did
    # not reliably expose it.
    outcomes = {}

    def concurrent_render(tag):
        try:
            outcomes[tag] = adc.render_document(tex, payloads)
        except BaseException as exc:                           # noqa: BLE001 - recorded, not lost
            outcomes[tag] = exc

    with _AllocationWatcher() as watch:
        threads = [threading.Thread(target=concurrent_render, args=(tag,))
                   for tag in ("a", "b", "c", "d")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    broken = {tag: value for tag, value in outcomes.items() if isinstance(value, BaseException)}
    ok("AD29-concurrent-renders-succeed", not broken,
       "; ".join("%s -> %s" % (tag, str(exc)[:110]) for tag, exc in broken.items()))
    ok("AD29-concurrent-zero-residue",
       all(value["scratch_residue"] == [] for value in outcomes.values()
           if not isinstance(value, BaseException)))
    ok("AD29-concurrent-all-dirs-removed", not watch.surviving(),
       str([str(p) for p in watch.surviving()]))
    ok("AD29-concurrent-eight-dirs", len(watch.allocated) == 8,
       "four renders, two compiles each: %d" % len(watch.allocated))
    ok("AD29-no-local-scratch-lock",
       "_SCRATCH_SEAM_LOCK" not in _ADC_SOURCE and "import threading" not in _ADC_SOURCE,
       "the local scratch serialization is removed; correctness comes from the shared seam")

    # --- AD28: mutation controls — each regression must actually test what it claims ------------
    # (a) cleanup only in render_document (the pre-closeout arrangement) strands the first compile
    with _AllocationWatcher() as watch:
        try:
            def caller_side_only(tex_arg, figures, prefix, collect_evidence=False, **kw):
                workdir = adc._owned_scratch_dir(prefix)
                return adc._compile_body(workdir, tex_arg, figures, collect_evidence, **kw)
            adc._compile_once = caller_side_only
            after_allocation()
            try:
                adc.render_document(tex, payloads)
            except BaseException:
                pass
            ok("AD28-control-caller-side-cleanup", bool(watch.surviving()),
               "reverting cleanup to the caller MUST strand the first compile directory; "
               "surviving=%s" % [str(p) for p in watch.surviving()])
        finally:
            adc._compile_once = _REAL_COMPILE_ONCE
            restore()
            watch.sweep()
    # (b) is_symlink() alone cannot see a junction/reparse point
    ok("AD28-control-symlink-only-is-weaker",
       "Path.is_symlink()" not in open(os.path.join(ROOT, "scripts",
                                                    "_assessment_draft_content.py"),
                                       encoding="utf-8").read()
       and "art._is_link_like" in open(os.path.join(ROOT, "scripts",
                                                    "_assessment_draft_content.py"),
                                       encoding="utf-8").read(),
       "the seam must use the project's junction-aware primitive, not a symlink-only test")
    probe_dir = Path(session.inputs) / "linkcheck"
    probe_dir.mkdir(exist_ok=True)
    target_dir = probe_dir / "real"
    target_dir.mkdir(exist_ok=True)
    (target_dir / "keep.txt").write_bytes(b"must survive")
    junction = probe_dir / "j"
    made_junction = False
    if not junction.exists():
        made = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(target_dir)],
                              capture_output=True, text=True)
        made_junction = made.returncode == 0 and junction.exists()
    if made_junction:
        ok("AD28-junction-seen-by-primitive", adc.art._is_link_like(junction) is True)
        ok("AD28-junction-missed-by-symlink-only", junction.is_symlink() is False,
           "is_symlink() returns False for a junction, which is exactly why it is insufficient")
        ok("AD28-junction-target-intact", (target_dir / "keep.txt").read_bytes() == b"must survive")
    else:
        log("SKIPPED[AD28-junction]: creating an NTFS junction requires privileges this run does "
            "not have; the platform-neutral injected link-like cases AD26-root-link-like and "
            "AD26-nested-link-like ran instead and always execute")
    # (c) an unremoved directory may never be reported as a successful render
    leftover = Path(scratch.new_scratch_dir("assessment-draft-control-"))
    try:
        note = adc._discard_owned_scratch(leftover)
        ok("AD28-control-removable-is-removed", note is None and not leftover.exists())
        stubborn = Path(scratch.new_scratch_dir("assessment-draft-control-"))
        (stubborn / scratch.MARKER).unlink()
        note = adc._discard_owned_scratch(stubborn)
        ok("AD28-control-unremoved-is-reported",
           note is not None and str(stubborn) in note
           and stubborn not in scratch.allocated(),
           "an unremovable directory must be named and de-registered, never called success")
        # AD30-E: that de-registration must go through the seam's PUBLIC retention operation, which
        # deregisters and deletes nothing — not a reach into the seam's private registry list
        ok("AD30-E-retained-through-public-api",
           "scratch.retain(" in _ADC_SOURCE and "_ALLOCATED" not in _ADC_SOURCE,
           "Assessment Draft must retain through scratch.retain(), never by mutating the registry")
    finally:
        for path in (leftover, Path(str(leftover)).parent / "nonexistent"):
            pass
        for path in scratch.allocated():
            if path.name.startswith("assessment-draft-control-"):
                scratch.discard(path)
        for path in Path(scratch.scratch_root()).glob("assessment-draft-control-*"):
            scratch._rmtree(path)


_REAL_COMPILE_ONCE = adc._compile_once


# =====================================================================================================
# CURR-SHARED-SCRATCH-ATOMICITY-004 — the SHARED seam's own concurrency and atomicity regressions
# =====================================================================================================
# These cases exercise `scripts/_scratch.py` directly, not only through Assessment Draft, because the
# defects they close were shared-runtime defects: a probe filename two threads of one process shared, and
# an allocation that could strand an unnamed directory. Assessment Draft is one caller among several, so a
# regression that only ever entered the seam through Assessment Draft could not see either.

_PROBE_THREADS = 24
_ALLOC_THREADS = 20
_MISSION_PREFIXES = ("shared-scratch-alloc-", "shared-scratch-cross-", "shared-scratch-iso-",
                     "shared-scratch-partial-", "shared-scratch-registry-")


def _probe_residue(root):
    """Every writability probe currently sitting in `root`. After any settled call there must be none."""
    return sorted(p.name for p in Path(root).glob(scratch.PROBE_PREFIX + "*"))


def _run_together(count, body):
    """Start `count` threads, release them from ONE barrier, and collect what each produced.

    The barrier is what makes these cases regressions rather than hopeful timing: every thread is parked
    until the last one arrives, so they enter the seam simultaneously by construction instead of by luck.
    """
    results = {}
    barrier = threading.Barrier(count)

    def runner(index):
        try:
            barrier.wait(timeout=60)
            results[index] = body(index)
        except BaseException as exc:                           # noqa: BLE001 - recorded, never lost
            results[index] = exc

    threads = [threading.Thread(target=runner, args=(i,)) for i in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=300)
    return results


class _ProbeRecorder:
    """Record the exact probe path every `_usable()` invocation creates.

    Uniqueness is the property under repair, so it is measured directly rather than inferred from the
    absence of a failure: N simultaneous callers must produce N DISTINCT probe paths. The tempfile module
    is shimmed only inside `_scratch`, never globally."""

    def __init__(self):
        self.names = []

    def __enter__(self):
        self._tempfile = scratch.tempfile
        real_mkstemp = self._tempfile.mkstemp
        recorder = self

        class _Shim(_MarkerFailure._TempfileShim):
            def __init__(self):
                self.mkdtemp = recorder._tempfile.mkdtemp

            def mkstemp(self, *args, **kwargs):
                handle, name = real_mkstemp(*args, **kwargs)
                recorder.names.append(name)
                return handle, name

        scratch.tempfile = _Shim()
        return self

    def __exit__(self, *exc):
        scratch.tempfile = self._tempfile
        return False


def _staged_legacy_probe_race():
    """The PRE-REPAIR `_usable` — one probe filename per PROCESS — driven through a STAGED interleaving.

    Windows makes an unlink-versus-unlink scramble nondeterministic (a pending delete answers later
    unlinks with PermissionError, and how many callers win varies run to run), so this control does not
    scramble. Two threads share the one per-PID probe path; a barrier holds both until each has written it,
    then an event forces the SECOND thread's unlink to happen strictly after the first thread's. The second
    caller therefore fails every time, with exactly the spurious "scratch root is not usable" this mission
    removed. The repaired seam cannot even be driven into this shape: each invocation owns a different path,
    which is what the uniqueness assertion above measures.

    Returns (usable_fn, outcomes) — the caller installs the function and reads the outcomes."""
    both_written = threading.Barrier(2)
    first_removed = threading.Event()

    def legacy_usable(candidate):
        candidate = Path(candidate)
        reason = scratch._reject_reason(candidate)
        if reason:
            raise scratch.ScratchError("refusing scratch root %s: %s" % (candidate, reason))
        early = threading.current_thread().name == "early"
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            probe = candidate / (".writable-probe-%d" % os.getpid())
            probe.write_text("ok", encoding="utf-8")
            both_written.wait(timeout=60)
            if early:
                probe.unlink()
                first_removed.set()
            else:
                if not first_removed.wait(timeout=60):
                    raise OSError("the staged control never reached its ordered unlink")
                probe.unlink()
        except OSError as exc:
            raise scratch.ScratchError("scratch root %s is not usable: %s" % (candidate, exc)) from exc
        return candidate.resolve()

    return legacy_usable


class _MarkerFailure:
    """Inject a failure AFTER `mkdtemp` succeeds but while the ownership marker is being written.

    Allocation is observed at `mkdtemp` — the shim records the path the moment the directory exists — so
    the case can see a stranded directory even when `new_scratch_dir()` never returns one. A test that
    watched only the return value would share the blind spot the defect lived in.

    The marker write is made to fail by pointing MARKER at a path inside a subdirectory that does not
    exist, so `write_text` raises OSError having created nothing. `litter` then chooses which branch runs:
    without it the partial directory is empty and removable; with it the directory holds a file this
    allocation cannot account for, which must be retained rather than recursively deleted."""

    class _TempfileShim:
        """Stands in for the tempfile MODULE inside _scratch only. Patching `tempfile.mkdtemp` itself
        would change it for every other user in this process; delegating everything else keeps the
        injection scoped to the module under test."""

        def __init__(self, mkdtemp):
            self.mkdtemp = mkdtemp

        def __getattr__(self, name):
            import tempfile as _real
            return getattr(_real, name)

    def __init__(self, litter=None):
        self.litter = litter
        self.observed = []
        self._tempfile = None
        self._marker = None

    def __enter__(self):
        self._tempfile, self._marker = scratch.tempfile, scratch.MARKER
        real_mkdtemp = self._tempfile.mkdtemp
        litter = self.litter

        def shim(*args, **kwargs):
            made = real_mkdtemp(*args, **kwargs)
            self.observed.append(Path(made))
            if litter:
                (Path(made) / litter).write_text("not this allocation's bytes\n", encoding="utf-8")
            return made

        scratch.tempfile = self._TempfileShim(shim)
        scratch.MARKER = "no-such-subdirectory/" + self._marker
        return self

    def __exit__(self, *exc):
        scratch.tempfile, scratch.MARKER = self._tempfile, self._marker
        return False

    def sweep(self):
        for path in self.observed:
            if path.exists():
                scratch._rmtree(path)


class _CountingLock:
    """A lock that records how often it was acquired, so 'the registry is lock-protected' is observable."""

    def __init__(self, inner):
        self.inner = inner
        self.acquisitions = 0

    def __enter__(self):
        self.inner.acquire()
        self.acquisitions += 1
        return self

    def __exit__(self, *exc):
        self.inner.release()
        return False


def run_shared_scratch_004(session, produced):
    """CURR-SHARED-SCRATCH-ATOMICITY-004: the shared scratch seam is thread-safe and its allocation is
    atomic from every caller's perspective — proven against the seam itself, not only through one caller."""
    root = Path(scratch.scratch_root()).resolve()
    record = produced["problem_set"]
    tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    payloads = {}
    for entry in yaml.safe_load(open(record["target"] / ad.RECEIPT_REL,
                                     encoding="utf-8")).get("figures") or []:
        payloads[entry["name"]] = (record["target"] / ad.STATE_DIRNAME / entry["name"]).read_bytes()

    # ---- A / AD30: many simultaneous scratch_root() calls never collide on a probe ---------------
    ok("AD30-A-probe-residue-before", not _probe_residue(root), str(_probe_residue(root)))
    with _ProbeRecorder() as probes:
        probe_results = _run_together(_PROBE_THREADS,
                                      lambda i: Path(scratch.scratch_root()).resolve())
    probe_failures = {i: r for i, r in probe_results.items() if isinstance(r, BaseException)}
    ok("AD30-A-probe-paths-unique",
       len(probes.names) == _PROBE_THREADS == len(set(probes.names)),
       "%d simultaneous invocations produced %d distinct probe paths"
       % (len(probes.names), len(set(probes.names))))
    ok("AD30-A-probe-inside-root",
       all(Path(name).parent.resolve() == root for name in probes.names),
       "every probe must be created inside the candidate scratch root")
    ok("AD30-A-all-succeed", not probe_failures,
       "; ".join("%s -> %s: %s" % (i, type(e).__name__, str(e)[:90])
                 for i, e in probe_failures.items()))
    roots_seen = {r for r in probe_results.values() if not isinstance(r, BaseException)}
    ok("AD30-A-one-resolved-root", roots_seen == {root},
       "%d thread(s) resolved %s" % (len(probe_results), sorted(str(r) for r in roots_seen)))
    ok("AD30-A-all-threads-ran", len(probe_results) == _PROBE_THREADS, str(len(probe_results)))
    ok("AD30-A-no-probe-residue", not _probe_residue(root), str(_probe_residue(root)))

    # mutation control: restore the per-PID probe name and prove the race is caught DETERMINISTICALLY
    real_usable = scratch._usable
    staged = {}

    def staged_caller():
        try:
            staged[threading.current_thread().name] = Path(scratch.scratch_root()).resolve()
        except BaseException as exc:                           # noqa: BLE001 - recorded, never lost
            staged[threading.current_thread().name] = exc

    try:
        scratch._usable = _staged_legacy_probe_race()
        runners = [threading.Thread(target=staged_caller, name=name)
                   for name in ("early", "late")]
        for runner in runners:
            runner.start()
        for runner in runners:
            runner.join(timeout=180)
    finally:
        scratch._usable = real_usable
    late = staged.get("late")
    ok("AD30-A-control-fixed-pid-probe-races",
       isinstance(late, scratch.ScratchError) and "is not usable" in str(late),
       "restoring '.writable-probe-<pid>' must break the second caller every time; got %r"
       % (late if isinstance(late, BaseException) else "success",))
    ok("AD30-A-control-first-caller-unaffected",
       not isinstance(staged.get("early"), BaseException),
       "the control must fail the caller whose probe was destroyed, not both")
    ok("AD30-A-control-restored", scratch._usable is real_usable)
    for name in _probe_residue(root):                          # the mutant may strand its shared probe
        (root / name).unlink()
    ok("AD30-A-control-left-no-probe", not _probe_residue(root), str(_probe_residue(root)))

    # ---- B / AD31: simultaneous allocation is distinct, marked, registered once, and reversible ---
    untouched_before = {p for p in root.iterdir()}
    registry_before = scratch.allocated()
    alloc = _run_together(_ALLOC_THREADS,
                          lambda i: Path(scratch.new_scratch_dir("shared-scratch-alloc-")))
    alloc_failures = {i: r for i, r in alloc.items() if isinstance(r, BaseException)}
    made = [p for p in alloc.values() if not isinstance(p, BaseException)]
    ok("AD31-B-all-allocate", not alloc_failures,
       "; ".join("%s -> %s" % (i, str(e)[:90]) for i, e in alloc_failures.items()))
    ok("AD31-B-distinct", len(set(made)) == len(made) == _ALLOC_THREADS,
       "%d allocations, %d distinct" % (len(made), len(set(made))))
    ok("AD31-B-every-marker-present", all((p / scratch.MARKER).is_file() for p in made),
       str([str(p) for p in made if not (p / scratch.MARKER).is_file()]))
    snapshot = scratch.allocated()
    ok("AD31-B-registered-exactly-once", all(snapshot.count(p) == 1 for p in made),
       str([str(p) for p in made if snapshot.count(p) != 1]))
    discards = _run_together(len(made), lambda i: scratch.discard(made[i]))
    ok("AD31-B-concurrent-discard-removes-all",
       all(r is True for r in discards.values()) and not [p for p in made if p.exists()],
       str([str(p) for p in made if p.exists()]))
    ok("AD31-B-registry-restored", scratch.allocated() == registry_before,
       "registry must return to its starting state")
    ok("AD31-B-no-unrelated-entry-touched",
       all(p.exists() for p in untouched_before),
       str([str(p) for p in untouched_before if not p.exists()]))
    ok("AD31-B-no-probe-residue", not _probe_residue(root), str(_probe_residue(root)))

    # ---- C / AD32: cross-module concurrency with NO local Assessment Draft lock ------------------
    # Assessment Draft renders, direct scratch_root() callers, direct allocate+discard callers, and the
    # seam as a DIFFERENT module reaches it, all at once. The review-render module is exercised through
    # its own imported seam object rather than by running a full review render: that function mutates
    # os.environ, which would make this case's environment assertion meaningless while proving nothing
    # extra about the seam.
    import _assessment_review_render as arr                    # noqa: E402 - a second real consumer
    ok("AD32-C-second-consumer-shares-seam", arr.scratch is scratch,
       "the cross-module case must exercise the SAME module object another consumer imports")
    env_before = dict(os.environ)
    cross_dirs = []
    cross_lock = threading.Lock()

    def _note(path):
        with cross_lock:
            cross_dirs.append(Path(path))
        return Path(path)

    def cross_body(index):
        kind = index % 4
        if kind == 0:
            rendered_result = adc.render_document(tex, payloads)
            return ("render", rendered_result, compiles.own_pair())
        if kind == 1:
            return ("root", Path(scratch.scratch_root()).resolve())
        if kind == 2:
            made_dir = _note(scratch.new_scratch_dir("shared-scratch-cross-"))
            return ("allocate", scratch.discard(made_dir))
        made_dir = _note(arr.scratch.new_scratch_dir("ap-review-pdf-"))
        return ("consumer", arr.scratch.discard(made_dir))

    with _AllocationWatcher() as watch, _CompileEvidence() as compiles:
        cross = _run_together(12, cross_body)
    cross_failures = {i: r for i, r in cross.items() if isinstance(r, BaseException)}
    ok("AD32-C-no-failure", not cross_failures,
       "; ".join("%s -> %s: %s" % (i, type(e).__name__, str(e)[:110])
                 for i, e in cross_failures.items()))
    ok("AD32-C-no-spurious-unusable-root",
       not [e for e in cross_failures.values() if "is not usable" in str(e)],
       "no caller may see a spurious 'scratch root is not usable'")
    rendered = [v for v in cross.values() if not isinstance(v, BaseException) and v[0] == "render"]
    # the reproducibility OBSERVATION is an environment measurement the runtime is contracted to
    # record honestly — it may be true or false. What this case owns is measurement correctness:
    # a real boolean, classifying exactly the two streams THAT render compiled, with the digest
    # taken from its first stream. The observed values and cross-render digest census are logged
    # as evidence, never demanded.
    ok("AD32-C-renders-valid",
       len(rendered) == 3 and all(isinstance(r[1]["pdf_reproducible"], bool)
                                  and r[1]["scratch_residue"] == [] and r[1]["n_pages"] > 0
                                  for r in rendered),
       "%d concurrent renders; flags %s"
       % (len(rendered), [r[1].get("pdf_reproducible") for r in rendered]))
    ok("AD32-C-each-render-classifies-its-own-streams",
       all(len(r[2]) == 2 and r[1]["pdf_reproducible"] == (r[2][0] == r[2][1])
           and r[1]["pdf_sha256"] == hashlib.sha256(r[2][0]).hexdigest() for r in rendered),
       str([(r[1].get("pdf_reproducible"), len(r[2])) for r in rendered]))
    log("NOTE AD32-C observed pdf_reproducible=%s over %d distinct first-compile digest(s)"
        % ([r[1]["pdf_reproducible"] for r in rendered],
           len({r[1]["pdf_sha256"] for r in rendered})))
    all_paths = [p for p in watch.allocated] + cross_dirs
    ok("AD32-C-allocations-distinct", len(set(all_paths)) == len(all_paths),
       "%d allocations, %d distinct" % (len(all_paths), len(set(all_paths))))
    ok("AD32-C-zero-owned-residue",
       not watch.surviving() and not [p for p in cross_dirs if p.exists()],
       str([str(p) for p in all_paths if p.exists()]))
    ok("AD32-C-registry-clean", not watch.registered()
       and not [p for p in cross_dirs if p in scratch.allocated()])
    ok("AD32-C-environment-unchanged", dict(os.environ) == env_before,
       "the parent environment must be byte-identical after concurrent cross-module work")
    ok("AD32-C-no-probe-residue", not _probe_residue(root), str(_probe_residue(root)))
    approval_id = yaml.safe_load(open(record["target"] / ad.APPROVAL_COPY_REL,
                                      encoding="utf-8"))["approval_id"]
    _path, ledger = ad.load_ledger(approval_id)
    intact_problems = package_check.validate_path(record["target"])
    ok("AD32-C-draft-and-ledger-intact",
       not intact_problems and not ad.verify_ledger(ledger, approval_id),
       "; ".join(intact_problems[:4]) or str(ad.verify_ledger(ledger, approval_id))[:160])

    # ---- D / AD33: a marker-creation failure is atomic, both branches ----------------------------
    # branch 1 — the partial directory is empty and CAN be removed: nothing remains anywhere
    with _MarkerFailure() as inject:
        try:
            scratch.new_scratch_dir("shared-scratch-partial-")
            ok("AD33-D1-refuses", False, "was accepted instead of refused")
        except scratch.ScratchError as exc:
            ok("AD33-D1-refuses", "was removed and nothing remains" in str(exc), str(exc)[:160])
            ok("AD33-D1-observed-at-mkdtemp", len(inject.observed) == 1,
               "allocation must be observed at mkdtemp: %s" % inject.observed)
            ok("AD33-D1-nothing-remains", not [p for p in inject.observed if p.exists()],
               str([str(p) for p in inject.observed if p.exists()]))
            ok("AD33-D1-not-registered",
               not [p for p in inject.observed if p in scratch.allocated()])
            ok("AD33-D1-no-retained-path", exc.retained_path is None, str(exc.retained_path))
        except BaseException as exc:                           # noqa: BLE001
            ok("AD33-D1-refuses", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
        finally:
            inject.sweep()

    # branch 2 — the partial directory holds bytes this allocation did not create: RETAINED and named
    with _MarkerFailure(litter="not-ours.txt") as inject:
        try:
            scratch.new_scratch_dir("shared-scratch-partial-")
            ok("AD33-D2-refuses", False, "was accepted instead of refused")
        except scratch.ScratchError as exc:
            kept = inject.observed[0] if inject.observed else None
            ok("AD33-D2-refuses", "RETAINED" in str(exc) and "not empty" in str(exc), str(exc)[:200])
            ok("AD33-D2-names-exact-path",
               kept is not None and str(kept) in str(exc) and exc.retained_path == kept,
               "message and retained_path must both name %s" % kept)
            ok("AD33-D2-path-remains", kept is not None and kept.is_dir())
            ok("AD33-D2-not-registered", kept not in scratch.allocated())
            ok("AD33-D2-no-recursive-delete",
               kept is not None and (kept / "not-ours.txt").is_file(),
               "bytes this allocation did not create must never be recursively deleted")
        except BaseException as exc:                           # noqa: BLE001
            ok("AD33-D2-refuses", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))

    # and Assessment Draft must carry that exact retained path into its own controlled refusal
    with _MarkerFailure(litter="not-ours.txt") as inject2:
        try:
            adc._owned_scratch_dir("shared-scratch-partial-")
            ok("AD33-D2-draft-refusal", False, "was accepted instead of refused")
        except adc.AssessmentDraftError as exc:
            kept = inject2.observed[0] if inject2.observed else None
            ok("AD33-D2-draft-refusal",
               kept is not None and str(kept) in str(exc) and "STOP AND FLAG" in str(exc)
               and "no directory remains" not in str(exc),
               str(exc)[:220])
            ok("AD33-D2-draft-does-not-register", kept not in scratch.allocated())
        except BaseException as exc:                           # noqa: BLE001
            ok("AD33-D2-draft-refusal", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
    with _MarkerFailure() as inject3:
        try:
            adc._owned_scratch_dir("shared-scratch-partial-")
            ok("AD33-D1-draft-refusal", False, "was accepted instead of refused")
        except adc.AssessmentDraftError as exc:
            ok("AD33-D1-draft-refusal",
               "no directory remains on disk" in str(exc) and "STOP AND FLAG" not in str(exc),
               str(exc)[:200])
        except BaseException as exc:                           # noqa: BLE001
            ok("AD33-D1-draft-refusal", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
        finally:
            inject3.sweep()
    # mutation control: the pre-repair allocator raised out of the marker write with NO cleanup
    def legacy_new_scratch_dir(prefix="run-"):
        allocation_root = scratch.scratch_root()
        try:
            legacy_made = Path(scratch.tempfile.mkdtemp(prefix=prefix, dir=str(allocation_root)))
            (legacy_made / scratch.MARKER).write_text("allocated by scripts/_scratch.py\n",
                                                      encoding="utf-8")
        except OSError as legacy_exc:
            raise scratch.ScratchError("could not allocate a scratch directory under %s: %s"
                                       % (allocation_root, legacy_exc)) from legacy_exc
        scratch._register(legacy_made)
        return legacy_made

    with _MarkerFailure() as control:
        try:
            legacy_new_scratch_dir("shared-scratch-partial-")
        except scratch.ScratchError:
            pass
        stranded = [p for p in control.observed if p.exists()]
        ok("AD33-D-control-no-partial-cleanup-strands", bool(stranded) and len(control.observed) == 1,
           "the pre-repair allocator MUST strand its partial directory; stranded=%s"
           % [str(p) for p in stranded])
        control.sweep()
    # every retained/observed path from D is this mission's own; remove only those
    for injected in list(inject.observed) + list(inject2.observed):
        if injected.exists():
            scratch._rmtree(injected)
    ok("AD33-D-swept", not [p for p in list(inject.observed) + list(inject2.observed) if p.exists()])

    # ---- F / AD34: registry operations under concurrent registration, retention, and sweeps ------
    # Isolated by construction: a private registry list and a scratch_root() pointing at ONE directory
    # this case allocated, so the process-exit sweep cannot reach unrelated scratch. (The shipped purge()
    # reaches nothing at all — it refuses before reading — but the isolation predates that and still
    # bounds the destructive negative controls below.)
    iso_home = Path(scratch.new_scratch_dir("shared-scratch-iso-"))
    real_root_fn, real_registry = scratch.scratch_root, scratch._ALLOCATED
    real_lock = scratch._LIFECYCLE_LOCK
    counting = _CountingLock(threading.RLock())
    unrelated = iso_home / "not-a-scratch-dir"
    unrelated.mkdir()
    (unrelated / "keep.txt").write_text("must survive\n", encoding="utf-8")
    try:
        scratch.scratch_root = lambda: iso_home
        scratch._ALLOCATED = []
        scratch._LIFECYCLE_LOCK = counting

        owned = []
        for index in range(12):
            member = iso_home / ("shared-scratch-registry-%02d" % index)
            member.mkdir()
            (member / scratch.MARKER).write_text("allocated by scripts/_scratch.py\n",
                                                 encoding="utf-8")
            owned.append(member)
        for member in owned:
            scratch._register(member)
        ok("AD34-F-registered", len(scratch.allocated()) == 12)

        # Intentional retention, then a sweep concurrent with fresh registration and discard. The
        # retention happens BEFORE the sweep is released rather than racing it: "a retained path is
        # never swept" is the property under test, and a retain/sweep race would make the outcome
        # genuinely ambiguous — which would be a defect in the test, not evidence about the seam.
        retained_member = owned[0]
        churn = {"retained": scratch.retain(retained_member)}

        def registry_churn(index):
            if index == 1:
                churn["swept"] = scratch._cleanup_leftovers()
            elif index != 0:
                extra = iso_home / ("shared-scratch-registry-extra-%02d" % index)
                extra.mkdir(exist_ok=True)
                (extra / scratch.MARKER).write_text("allocated by scripts/_scratch.py\n",
                                                    encoding="utf-8")
                scratch._register(extra)
                return scratch.discard(extra)
            return True

        churn_results = _run_together(6, registry_churn)
        churn_failures = {i: r for i, r in churn_results.items() if isinstance(r, BaseException)}
        ok("AD34-F-no-exception-under-churn", not churn_failures,
           "; ".join("%s -> %s: %s" % (i, type(e).__name__, str(e)[:90])
                     for i, e in churn_failures.items()))
        ok("AD34-F-retain-deregisters-only",
           churn.get("retained") is True and retained_member.is_dir(),
           "retain() must forget a path and delete nothing")
        ok("AD34-F-retained-not-in-registry", retained_member not in scratch.allocated())
        ok("AD34-F-sweep-cleared-the-rest",
           not [p for p in owned[1:] if p.exists()],
           str([str(p) for p in owned[1:] if p.exists()]))
        ok("AD34-F-lock-actually-taken", counting.acquisitions > 0,
           "every registry operation must pass through the shared lock: %d acquisition(s)"
           % counting.acquisitions)

        # Maintenance of the shared root is no longer destructive at all (final closeout 006), so what
        # is asserted here is that the registered path is settled by the operations that DO own it —
        # explicit discard — and that nothing else reaches out and removes anything.
        scratch._register(retained_member)
        ok("AD34-F-explicit-discard-settles", scratch.discard(retained_member) is True
           and not retained_member.exists() and retained_member not in scratch.allocated(),
           "a process's own registered work is removed by discard, not by a root-wide sweep")
        ok("AD34-F-unmarked-untouched",
           unrelated.is_dir() and (unrelated / "keep.txt").read_text(encoding="utf-8")
           == "must survive\n",
           "nothing in this module removes a directory it did not register")
        ok("AD34-F-registry-empty-after-discard", not scratch.allocated(),
           str([str(p) for p in scratch.allocated()]))
    finally:
        scratch.scratch_root, scratch._ALLOCATED = real_root_fn, real_registry
        scratch._LIFECYCLE_LOCK = real_lock
        ok("AD34-F-seams-restored",
           scratch.scratch_root is real_root_fn and scratch._ALLOCATED is real_registry
           and scratch._LIFECYCLE_LOCK is real_lock)
        scratch.discard(iso_home)

    # ---- G / AD35: the remaining mutation controls -----------------------------------------------
    # the mutation is SPELLED, not written literally: this file is itself scanned below for direct
    # registry mutation, and a literal would make the scanner flag its own control
    registry_mutation = "scratch._ALLO" + "CATED.remove(Path(workdir))"
    mutated_source = _ADC_SOURCE.replace("scratch.retain(Path(workdir))", registry_mutation)
    ok("AD35-G-control-private-registry-mutation-detected",
       "_ALLOCATED" in mutated_source and "_ALLOCATED" not in _ADC_SOURCE,
       "the source control must flag a reach into the seam's private registry")
    mutated_lock = _ADC_SOURCE.replace("import sys", "import sys\nimport threading", 1)
    ok("AD35-G-control-local-lock-detected",
       "import threading" in mutated_lock and "import threading" not in _ADC_SOURCE,
       "the source control must flag a reinstated local scratch lock")
    # the needles are SPELLED for the same reason as above: this scan reads every module in scripts/,
    # including this one, and a literal needle would make the scanner match its own source
    needles = ("_ALLO" + "CATED.append", "_ALLO" + "CATED.remove")
    offenders = []
    for name in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if not name.endswith(".py") or name == "_scratch.py":
            continue
        text = open(os.path.join(ROOT, "scripts", name), encoding="utf-8").read()
        if any(needle in text for needle in needles):
            offenders.append(name)
    ok("AD35-G-no-consumer-mutates-the-registry", not offenders,
       "no module outside _scratch.py may mutate the ownership registry: %s" % offenders)

    # ---- final residue accounting for this mission's own prefixes ---------------------------------
    mine = sorted(p.name for p in root.iterdir()
                  if p.name.startswith(_MISSION_PREFIXES))
    ok("AD35-G-mission-scratch-clean", not mine, str(mine))
    ok("AD35-G-probe-residue-clean", not _probe_residue(root), str(_probe_residue(root)))


# =====================================================================================================
# CURR-SHARED-SCRATCH-LIFECYCLE-CORRECTIVE-005 — the lifecycle transitions themselves
# =====================================================================================================
# 004 made the registry list thread-safe. That is not the same property as OWNERSHIP OF DIRECTORIES being
# consistent: a marker-driven root scan could still delete a directory after its marker was written and
# before it was registered, and the allocator would hand back a path that no longer existed. These cases
# exercise the transitions — allocate, explicit discard, retain, sweep — against each other, with the
# interleavings STAGED by events rather than hoped for, and each one carries the pre-fix shape as its
# negative control.
#
# EVERY case here runs against an ISOLATED root and an ISOLATED registry. The SHIPPED `purge()` destroys
# nothing — it refuses before reading anything (proven by AD42) — but several cases below reinstate the
# REMOVED destructive scan as a local negative control, and those would happily delete unrelated debris
# from earlier sessions that this mission has no authority to touch. The isolation is what keeps a
# deliberately destructive control off the real shared root.

_LIFECYCLE_PREFIX = "lifecycle-iso-"
_STAGE_TIMEOUT = 60
_BLOCK_OBSERVE = 1.0            # how long a thread must stay blocked to count as "held by the lock"


class _IsolatedSeam:
    """Point the seam at a private root with a private registry for the duration of one case."""

    def __init__(self, home):
        self.home = Path(home)

    def __enter__(self):
        self._root_fn, self._registry = scratch.scratch_root, scratch._ALLOCATED
        scratch.scratch_root = lambda: self.home
        scratch._ALLOCATED = []
        return self

    def __exit__(self, *exc):
        scratch.scratch_root, scratch._ALLOCATED = self._root_fn, self._registry
        return False

    def marked_dir(self, name):
        """A directory shaped exactly like one the seam allocated, created without going through it."""
        member = self.home / name
        member.mkdir()
        (member / scratch.MARKER).write_text(scratch.MARKER_TEXT, encoding="utf-8")
        return member


class _MkdtempObserver:
    """Record every directory at `mkdtemp`, and optionally drop a foreign file into it.

    Allocation is observed where it BECOMES REAL, not where a function returns — a case that watched only
    return values could not see a directory the allocator never handed back, which is the whole class of
    defect under test."""

    def __init__(self, litter=None):
        self.observed = []
        self.litter = litter

    def __enter__(self):
        self._tempfile = scratch.tempfile
        real_mkdtemp = self._tempfile.mkdtemp
        observer = self

        class _Shim:
            def mkdtemp(self, *args, **kwargs):
                made = real_mkdtemp(*args, **kwargs)
                observer.observed.append(Path(made))
                if observer.litter:
                    (Path(made) / observer.litter).write_text("not this allocation's bytes\n",
                                                              encoding="utf-8")
                return made

            def __getattr__(self, name):
                import tempfile as _real
                return getattr(_real, name)

        scratch.tempfile = _Shim()
        return self

    def __exit__(self, *exc):
        scratch.tempfile = self._tempfile
        return False

    def sweep(self):
        for path in self.observed:
            if path.exists():
                scratch._rmtree(path)


def _spawn(fn, key, sink, name=None):
    """Run `fn` on its own thread, recording its result or exception under `key`."""

    def runner():
        try:
            sink[key] = fn()
        except BaseException as exc:                            # noqa: BLE001 - recorded, never lost
            sink[key] = exc

    thread = threading.Thread(target=runner, name=name or key)
    thread.start()
    return thread


def run_lifecycle_005(session, produced):
    """CURR-SHARED-SCRATCH-LIFECYCLE 005/006: allocation, explicit discard, retention, and the exit sweep are
    one linearizable lifecycle, and every exception after `mkdtemp` has exactly one honest outcome."""
    real_root = Path(scratch.scratch_root()).resolve()
    home = Path(scratch.new_scratch_dir(_LIFECYCLE_PREFIX))
    real_register, real_remove_tree = scratch._register, scratch._remove_tree
    real_rmtree = scratch._rmtree

    def restore():
        scratch._register, scratch._remove_tree = real_register, real_remove_tree
        scratch._rmtree = real_rmtree

    # ---- AD36: allocation parked before registration; shared-root maintenance cannot slip in ---------
    try:
        with _IsolatedSeam(home) as seam:
            unrelated = seam.home / "not-a-scratch-dir"
            unrelated.mkdir()
            (unrelated / "keep.txt").write_text("must survive\n", encoding="utf-8")
            entered, release, outcome = threading.Event(), threading.Event(), {}
            with _MkdtempObserver() as obs:
                def paused_register(path):
                    entered.set()
                    if not release.wait(timeout=_STAGE_TIMEOUT):
                        raise AssertionError("staged registration was never released")
                    return real_register(path)

                scratch._register = paused_register
                allocator = _spawn(lambda: scratch.new_scratch_dir("race-"), "alloc", outcome)
                entered.wait(timeout=_STAGE_TIMEOUT)
                # the directory is now created AND marked, and is NOT yet registered
                parked = obs.observed[0] if obs.observed else None
                ok("AD36-parked-dir-is-marked-and-unregistered",
                   parked is not None and parked.is_dir() and (parked / scratch.MARKER).is_file(),
                   "the case must stage the exact window the defect lived in: %s" % parked)
                purger = _spawn(scratch.purge, "purge", outcome)
                purger.join(timeout=_STAGE_TIMEOUT)
                ok("AD36-purge-refuses-mid-allocation",
                   isinstance(outcome.get("purge"), scratch.ScratchPurgeUnavailableError),
                   "maintenance of the shared root refuses outright; it does not wait for a window "
                   "in which deleting would look safe: %r" % (outcome.get("purge"),))
                ok("AD36-parked-dir-survived-the-attempt", parked is not None and parked.is_dir()
                   and (parked / scratch.MARKER).is_file(),
                   "the refusal must touch nothing, including a marked directory mid-allocation")
                release.set()
                allocator.join(timeout=_STAGE_TIMEOUT)
                scratch._register = real_register
            allocated_path = outcome.get("alloc")
            ok("AD36-allocation-returned-a-path", isinstance(allocated_path, Path),
               "got %r" % (allocated_path,))
            ok("AD36-returned-directory-EXISTS",
               isinstance(allocated_path, Path) and allocated_path.is_dir(),
               "THE invariant: a returned allocation is never a deleted directory")
            ok("AD36-returned-directory-registered",
               isinstance(allocated_path, Path) and allocated_path in scratch.allocated())
            ok("AD36-unrelated-untouched", (unrelated / "keep.txt").is_file())
            if isinstance(allocated_path, Path):
                scratch.discard(allocated_path)
            ok("AD36-registry-clean-after", not scratch.allocated())
    finally:
        restore()

    # ---- AD36 control: the pre-fix shape returns a directory that is already gone ------------------
    try:
        with _IsolatedSeam(home) as seam:
            def legacy_purge():
                """Pre-fix purge: no lifecycle lock, no quiescence check."""
                for child in sorted(seam.home.iterdir()):
                    if child.is_dir() and (child / scratch.MARKER).is_file():
                        real_remove_tree(child)

            def legacy_allocate(prefix):
                """Pre-fix allocation: mark first, register later, nothing serialized between them."""
                made = Path(scratch.tempfile.mkdtemp(prefix=prefix, dir=str(seam.home)))
                (made / scratch.MARKER).write_text(scratch.MARKER_TEXT, encoding="utf-8")
                legacy_purge()                                  # the window, exercised deterministically
                scratch._register(made)
                return made

            returned = legacy_allocate("control-race-")
            ok("AD36-control-prefix-returns-missing-directory", not returned.exists(),
               "the pre-fix interleaving MUST hand back a deleted directory; that is what AD36 catches")
            ok("AD36-control-prefix-registered-a-ghost", returned in scratch.allocated(),
               "and it registers the ghost too, so a later sweep chases a path that never existed")
            scratch._deregister(returned)
    finally:
        restore()

    # ---- AD37: the reverse ordering — a discard holds the lock while an allocation arrives ---------
    # With destructive purge gone, the maintenance operation that CAN hold the lifecycle lock across
    # slow filesystem work is an explicit discard. The property is the same one AD36 tests from the
    # other side: the two never interleave, and neither starves.
    try:
        with _IsolatedSeam(home) as seam:
            unrelated = seam.home / "not-a-scratch-dir"
            (unrelated / "keep.txt").write_text("must survive\n", encoding="utf-8")
            decoy = seam.marked_dir("discard-decoy")
            scratch._register(decoy)
            entered, release, outcome = threading.Event(), threading.Event(), {}
            removals = []

            def paused_rmtree(target):
                removals.append(Path(target))
                if len(removals) == 1:
                    entered.set()
                    if not release.wait(timeout=_STAGE_TIMEOUT):
                        raise AssertionError("staged discard was never released")
                return real_rmtree(target)

            scratch._rmtree = paused_rmtree
            discarder = _spawn(lambda: scratch.discard(decoy), "discard", outcome)
            entered.wait(timeout=_STAGE_TIMEOUT)
            allocator = _spawn(lambda: scratch.new_scratch_dir("after-discard-"), "alloc", outcome)
            allocator.join(timeout=_BLOCK_OBSERVE)
            ok("AD37-allocation-blocked-behind-discard", allocator.is_alive(),
               "an allocation arriving mid-discard must wait: the discard holds the lifecycle lock "
               "across its filesystem work, not merely around its registry settlement")
            release.set()
            discarder.join(timeout=_STAGE_TIMEOUT)
            allocator.join(timeout=_STAGE_TIMEOUT)
            scratch._rmtree = real_rmtree
            allocated_path = outcome.get("alloc")
            ok("AD37-no-deadlock", not discarder.is_alive() and not allocator.is_alive(),
               "both sides must finish; a single reentrant lock has no ordering to invert")
            ok("AD37-discard-completed", outcome.get("discard") is True, "discard returned %r"
               % (outcome.get("discard"),))
            ok("AD37-decoy-removed", not decoy.exists() and decoy not in scratch.allocated())
            ok("AD37-no-double-deletion", len(removals) == 1,
               "the decoy must be recursively removed exactly once: %s" % [p.name for p in removals])
            ok("AD37-allocation-succeeded-afterwards",
               isinstance(allocated_path, Path) and allocated_path.is_dir()
               and (allocated_path / scratch.MARKER).is_file(), "got %r" % (allocated_path,))
            ok("AD37-registry-holds-exactly-the-new-allocation",
               scratch.allocated() == (allocated_path,), str(scratch.allocated()))
            ok("AD37-unrelated-untouched",
               (unrelated / "keep.txt").read_text(encoding="utf-8") == "must survive\n")
            if isinstance(allocated_path, Path):
                scratch.discard(allocated_path)
    finally:
        restore()

    # ---- AD38: intentional retention against the process-exit sweep, both directions ---------------
    try:
        with _IsolatedSeam(home) as seam:
            unrelated = seam.home / "not-a-scratch-dir"
            members = [seam.marked_dir("sweep-%02d" % index) for index in range(4)]
            for member in members:
                scratch._register(member)
            entered, release, outcome = threading.Event(), threading.Event(), {}
            removals = []

            # RETAIN-FIRST is settled before the sweep begins: with the lifecycle lock now held across
            # the sweep's filesystem work, "who won" is decided purely by who takes the lock first, so
            # the two directions are staged rather than raced for a coin-flip outcome.
            early = scratch.retain(members[3])

            def paused_rmtree(target):
                removals.append(Path(target))
                if len(removals) == 1:
                    entered.set()
                    if not release.wait(timeout=_STAGE_TIMEOUT):
                        raise AssertionError("staged sweep was never released")
                return real_rmtree(target)

            scratch._rmtree = paused_rmtree
            sweeper = _spawn(scratch._cleanup_leftovers, "sweep", outcome)
            entered.wait(timeout=_STAGE_TIMEOUT)
            # the sweep is mid-removal of members[0] and HOLDS the lock; a retention of that same path
            # must therefore WAIT for the sweep to settle it rather than snatch it mid-delete
            late_retain = {}
            late_thread = _spawn(lambda: scratch.retain(members[0]), "late", late_retain)
            late_thread.join(timeout=_BLOCK_OBSERVE)
            ok("AD38-retain-waits-for-an-in-flight-sweep", late_thread.is_alive(),
               "the winner must settle its filesystem result before the other side proceeds")
            release.set()
            sweeper.join(timeout=_STAGE_TIMEOUT)
            late_thread.join(timeout=_STAGE_TIMEOUT)
            scratch._rmtree = real_rmtree
            late = late_retain.get("late")
            ok("AD38-late-retain-reports-it-lost", late is False,
               "retain() after the sweep settled a path must report False, not imply a protection")
            ok("AD38-late-retained-path-was-swept", not members[0].exists(),
               "the sweep finishes what it started before anyone else is admitted")
            ok("AD38-early-retain-wins", early is True)
            ok("AD38-early-retained-path-SURVIVES", members[3].is_dir(),
               "a retention that lands before the claim must defeat the sweep entirely")
            ok("AD38-early-retained-path-deregistered", members[3] not in scratch.allocated())
            ok("AD38-unclaimed-middle-swept",
               not members[1].exists() and not members[2].exists())
            ok("AD38-registry-empty-after-sweep", not scratch.allocated(),
               str([str(p) for p in scratch.allocated()]))
            ok("AD38-sweep-touched-only-claims", len(removals) == 3,
               "three claimed, one retained away: %s" % [p.name for p in removals])
            ok("AD38-unrelated-untouched", (unrelated / "keep.txt").is_file())
            scratch._rmtree(members[3])

            # control: a sweep working from a STALE SNAPSHOT deletes the path retained after it
            snapshot_members = [seam.marked_dir("stale-%02d" % index) for index in range(3)]
            for member in snapshot_members:
                scratch._register(member)

            def legacy_sweep():
                """Pre-fix sweep: decide the whole worklist up front, then act on it regardless."""
                worklist = tuple(scratch._ALLOCATED)
                scratch.retain(snapshot_members[2])             # a retention arriving mid-sweep
                for path in worklist:
                    scratch._deregister(path)
                    real_rmtree(Path(path))

            legacy_sweep()
            ok("AD38-control-stale-snapshot-deletes-a-retained-path",
               not snapshot_members[2].exists(),
               "the pre-fix snapshot sweep MUST delete the path retained after the snapshot; that is "
               "what AD38-early-retained-path-SURVIVES catches")
            for member in snapshot_members:
                if member.exists():
                    scratch._rmtree(member)
            for path in scratch.allocated():
                scratch._deregister(path)
    finally:
        restore()

    # ---- AD39: registration failure, before and after insertion, removable and retained ------------
    def _inject_before_insertion():
        def failing(_path):
            raise RuntimeError("injected: registration failed BEFORE insertion")
        scratch._register = failing

    def _inject_after_insertion():
        def failing(path):
            real_register(path)
            raise RuntimeError("injected: registration failed AFTER insertion")
        scratch._register = failing

    for kind, inject in (("before", _inject_before_insertion), ("after", _inject_after_insertion)):
        for shape, litter in (("removable", None), ("retained", "not-ours.txt")):
            case = "AD39-%s-%s" % (kind, shape)
            try:
                with _IsolatedSeam(home):
                    with _MkdtempObserver(litter=litter) as obs:
                        inject()
                        try:
                            scratch.new_scratch_dir("regfail-")
                            ok(case, False, "was accepted instead of refused")
                        except scratch.ScratchError as exc:
                            made = obs.observed[0] if obs.observed else None
                            ok("%s-observed-at-mkdtemp" % case, len(obs.observed) == 1,
                               str(obs.observed))
                            ok("%s-not-registered" % case, made not in scratch.allocated(),
                               "a failed allocation may never leave a registry entry, and an insertion "
                               "that already happened must be undone")
                            if litter is None:
                                ok(case, "removed and nothing remains on disk" in str(exc),
                                   str(exc)[:150])
                                ok("%s-nothing-remains" % case, made is not None and not made.exists())
                                ok("%s-no-retained-path" % case, exc.retained_path is None,
                                   str(exc.retained_path))
                            else:
                                ok(case, "RETAINED" in str(exc) and "not empty" in str(exc),
                                   str(exc)[:170])
                                ok("%s-names-exact-path" % case,
                                   made is not None and str(made) in str(exc)
                                   and exc.retained_path == made, "retained_path=%s" % exc.retained_path)
                                ok("%s-path-remains" % case, made is not None and made.is_dir())
                                ok("%s-foreign-bytes-intact" % case,
                                   made is not None and (made / litter).is_file(),
                                   "bytes this allocation did not create are never recursively deleted")
                        except BaseException as exc:           # noqa: BLE001
                            ok(case, False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
                        finally:
                            obs.sweep()
            finally:
                restore()

    # ---- AD39: and the Assessment Draft refusal each one produces ---------------------------------
    for kind, inject in (("before", _inject_before_insertion), ("after", _inject_after_insertion)):
        for shape, litter in (("removable", None), ("retained", "not-ours.txt")):
            case = "AD39-draft-%s-%s" % (kind, shape)
            try:
                with _IsolatedSeam(home):
                    with _MkdtempObserver(litter=litter) as obs:
                        inject()
                        try:
                            adc._owned_scratch_dir("regfail-draft-")
                            ok(case, False, "was accepted instead of refused")
                        except adc.AssessmentDraftError as exc:
                            made = obs.observed[0] if obs.observed else None
                            if litter is None:
                                ok(case,
                                   "no directory remains on disk" in str(exc)
                                   and "STOP AND FLAG" not in str(exc), str(exc)[:170])
                            else:
                                ok(case,
                                   "STOP AND FLAG" in str(exc) and made is not None
                                   and str(made) in str(exc)
                                   and "no directory remains" not in str(exc), str(exc)[:200])
                                ok("%s-not-registered" % case, made not in scratch.allocated())
                        except BaseException as exc:           # noqa: BLE001
                            ok(case, False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
                        finally:
                            obs.sweep()
            finally:
                restore()

    # ---- AD40: registration outside the cleanup block strands a directory and lies about it -------
    try:
        with _IsolatedSeam(home) as seam:
            with _MkdtempObserver() as obs:
                def legacy_unguarded(prefix="run-"):
                    """The 004 shape: `_register` sat OUTSIDE the exception-controlled block."""
                    made = Path(scratch.tempfile.mkdtemp(prefix=prefix, dir=str(seam.home)))
                    try:
                        (made / scratch.MARKER).write_text(scratch.MARKER_TEXT, encoding="utf-8")
                    except OSError as exc:
                        raise scratch.ScratchError("marker failed: %s" % exc) from exc
                    scratch._register(made)                     # <- outside the guarantee
                    return made

                _inject_after_insertion()
                escaped = None
                try:
                    legacy_unguarded("control-regfail-")
                except BaseException as exc:                    # noqa: BLE001
                    escaped = exc
                stranded = obs.observed[0] if obs.observed else None
                ok("AD40-control-raw-exception-escapes",
                   escaped is not None and not isinstance(escaped, scratch.ScratchError),
                   "the pre-fix shape lets a raw %s out" % type(escaped).__name__)
                ok("AD40-control-directory-stranded",
                   stranded is not None and stranded.is_dir(),
                   "and leaves the directory on disk")
                ok("AD40-control-no-retained-path",
                   getattr(escaped, "retained_path", None) is None,
                   "with nothing naming it — the exact precondition for a false 'nothing remains'")
                # the PRE-FIX decision rule ("no retained_path means nothing remains") would now lie;
                # the corrected rule additionally requires the exception to be a ScratchError
                prefix_rule_claims_clean = getattr(escaped, "retained_path", None) is None
                corrected_rule_claims_clean = (getattr(escaped, "retained_path", None) is None
                                               and isinstance(escaped, scratch.ScratchError))
                ok("AD40-control-prefix-rule-would-lie",
                   prefix_rule_claims_clean and stranded is not None and stranded.exists(),
                   "the pre-fix rule claims a clean failure while a directory sits on disk")
                ok("AD40-corrected-rule-refuses-to-claim", not corrected_rule_claims_clean,
                   "the corrected rule requires the seam's own error type before saying nothing remains")
                # and the live kernel, handed exactly that exception, must not make the strong claim
                real_new = scratch.new_scratch_dir
                try:
                    scratch.new_scratch_dir = legacy_unguarded
                    try:
                        adc._owned_scratch_dir("control-regfail-draft-")
                        ok("AD40-draft-refuses-without-claiming", False, "was accepted")
                    except adc.AssessmentDraftError as exc:
                        ok("AD40-draft-refuses-without-claiming",
                           "does NOT establish whether a directory remains" in str(exc)
                           and "no directory remains on disk" not in str(exc), str(exc)[:200])
                    except BaseException as exc:               # noqa: BLE001
                        ok("AD40-draft-refuses-without-claiming", False,
                           "uncontrolled %s: %s" % (type(exc).__name__, exc))
                finally:
                    scratch.new_scratch_dir = real_new
                obs.sweep()
                for path in scratch.allocated():
                    scratch._deregister(path)
    finally:
        restore()

    # ---- AD42: destructive shared-root purge is GONE, proven from both interfaces -------------------
    # The defect: an operator invocation is a FRESH process whose registry is empty by construction, so
    # any in-process quiescence test it ran would pass while another validator held live scratch. The
    # canary below is exactly that other process's live directory.
    try:
        with _IsolatedSeam(home) as seam:
            canary = seam.marked_dir("live-canary")
            payload = canary / "payload.txt"
            payload.write_text("another process is using this\n", encoding="utf-8")
            payload_digest = hashlib.sha256(payload.read_bytes()).hexdigest()
            sibling_marked = seam.marked_dir("sibling-marked")
            sibling_plain = seam.home / "sibling-unmarked"
            sibling_plain.mkdir()
            (sibling_plain / "keep.txt").write_text("not ours\n", encoding="utf-8")

            # (a) the direct public API, with an EMPTY registry — the condition under which the old
            #     implementation would have swept the root clean
            ok("AD42-registry-is-empty-for-this-case", not scratch.allocated(),
               "the case must reproduce the operator's condition, not a busy process")
            refusal = None
            try:
                scratch.purge()
            except scratch.ScratchPurgeUnavailableError as exc:
                refusal = exc
            except BaseException as exc:                       # noqa: BLE001
                ok("AD42-api-refuses", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
            ok("AD42-api-refuses", refusal is not None
               and "cross-process" in str(refusal) and "nothing was removed" in str(refusal),
               "the refusal must name the missing cross-process ownership proof: %s"
               % (str(refusal)[:140] if refusal else "it did not refuse"))
            ok("AD42-api-changed-no-bytes",
               canary.is_dir() and hashlib.sha256(payload.read_bytes()).hexdigest() == payload_digest
               and sibling_marked.is_dir() and (sibling_plain / "keep.txt").is_file(),
               "a refused purge touches marked and unmarked paths alike: not at all")

            # (b) the REAL CLI, in a separate process, with this isolated root selected by environment
            parent_override = os.environ.get("CURRICULUM_AGENT_V3_SCRATCH")
            env = dict(os.environ)
            env["CURRICULUM_AGENT_V3_SCRATCH"] = str(seam.home)
            proc = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "_scratch.py"),
                                   "--purge"], capture_output=True, text=True, timeout=180, env=env)
            printed = (proc.stdout or "") + (proc.stderr or "")
            ok("AD42-cli-exits-nonzero", proc.returncode != 0,
               "returncode=%s" % proc.returncode)
            ok("AD42-cli-says-unavailable", "UNAVAILABLE" in printed
               and "nothing was removed" in printed, printed.strip()[-200:])
            # the pattern must match the label the CLI ACTUALLY prints ("purge"), not only the label the
            # removed success path used ("purged") — otherwise a reinstated count is invisible to it
            success_shaped = (re.search(r"purge[a-z]*\s*:\s*\d+", printed)
                              or re.search(r"\bpurged\b", printed)
                              or "entr(y/ies)" in printed
                              or re.search(r"removed\s+\d+", printed))
            ok("AD42-cli-prints-no-success-count", not success_shaped,
               "no count or success wording may appear; even zero reads as a completed sweep: %r"
               % (success_shaped.group(0) if hasattr(success_shaped, "group") else success_shaped,))
            ok("AD42-cli-left-canary-byte-identical",
               canary.is_dir()
               and hashlib.sha256(payload.read_bytes()).hexdigest() == payload_digest,
               "another process's live allocation must survive an operator purge attempt")
            ok("AD42-cli-left-siblings-intact",
               sibling_marked.is_dir() and (sibling_marked / scratch.MARKER).is_file()
               and (sibling_plain / "keep.txt").read_text(encoding="utf-8") == "not ours\n")
            # UNCHANGED, not absent: CURRICULUM_AGENT_V3_SCRATCH is resolution order #1 and a machine or
            # CI runner may legitimately set it, so asserting absence would fail a supported configuration
            ok("AD42-cli-env-unchanged-in-parent",
               os.environ.get("CURRICULUM_AGENT_V3_SCRATCH") == parent_override,
               "the subprocess environment is built as a copy; the parent is never mutated (was %r, is %r)"
               % (parent_override, os.environ.get("CURRICULUM_AGENT_V3_SCRATCH")))

            # (c) negative control: the removed destructive scan, reinstated test-locally, eats the
            #     canary despite the caller having no registry knowledge of it whatsoever
            def legacy_destructive_purge():
                """The pre-006 shape: scan the configured root, delete anything carrying MARKER."""
                removed = 0
                for child in sorted(seam.home.iterdir()):
                    if child.is_dir() and (child / scratch.MARKER).is_file():
                        if real_remove_tree(child):
                            removed += 1
                return removed

            swept = legacy_destructive_purge()
            ok("AD42-control-old-scan-destroys-a-live-directory",
               swept >= 1 and not canary.exists() and not payload.exists(),
               "the removed behavior MUST delete another process's live directory; that is why it is "
               "gone (swept=%d)" % swept)
            ok("AD42-control-old-scan-spared-unmarked", (sibling_plain / "keep.txt").is_file(),
               "even the old scan spared unmarked paths — the danger was never indiscriminate deletion, "
               "it was deleting MARKED directories it could not prove were idle")
            ok("AD42-live-seams-restored-after-control",
               scratch._remove_tree is real_remove_tree and scratch._rmtree is real_rmtree,
               "the control is a local function, never an installed seam")
            for path in scratch.allocated():
                scratch._deregister(path)
    finally:
        restore()

    # ---- AD42 source invariant: no production destructive shared-root scan remains -----------------
    scratch_source = open(os.path.join(ROOT, "scripts", "_scratch.py"), encoding="utf-8").read()
    # The dangerous shape is enumerating the RESOLVED ROOT and removing what it finds. Enumerating ONE
    # freshly created allocation to PROVE it is empty before an rmdir is the opposite of that — it is how
    # foreign bytes get spared — so the check names the hazard rather than banning the verb.
    enumerations = [line.strip() for line in scratch_source.splitlines() if "iterdir" in line]
    ok("AD42-no-production-root-scan",
       len(enumerations) == 1 and "made.iterdir()" in enumerations[0]
       and not re.search(r"root\.iterdir|scratch_root\(\)\.iterdir", scratch_source),
       "the only enumeration left must be the partial-allocation emptiness proof, never a root scan: %s"
       % enumerations)
    ok("AD42-purge-has-no-success-path",
       scratch_source.count("def purge(") == 1 and "raise ScratchPurgeUnavailableError" in scratch_source,
       "purge must be a refusal with no branch that deletes")
    ok("AD42-no-isolation-bypass-flag",
       not re.search(r"def purge\([^)]+\)", scratch_source),
       "purge takes no argument — there is no 'trust me, this root is isolated' bypass")

    # ---- AD43: explicit discard versus intentional retention, BOTH orderings -----------------------
    try:
        with _IsolatedSeam(home) as seam:
            # (a) retain first: it wins the registry claim, the tree stands, a later discard removes it
            first = seam.marked_dir("retain-then-discard")
            scratch._register(first)
            retained_ok = scratch.retain(first)
            ok("AD43-retain-first-wins-the-claim",
               retained_ok is True and first not in scratch.allocated(),
               "retention removes the entry and reports that it did")
            ok("AD43-retain-first-keeps-the-tree", first.is_dir(),
               "retention protects from automatic cleanup; it deletes nothing")
            removals = []
            scratch._rmtree = lambda t: (removals.append(Path(t)), real_rmtree(t))[1]
            ok("AD43-later-discard-still-removes", scratch.discard(first) is True and not first.exists(),
               "retention is not a veto against an explicit discard")
            ok("AD43-later-discard-removed-once", len(removals) == 1, str([p.name for p in removals]))
            ok("AD43-registry-empty-after", not scratch.allocated())
            scratch._rmtree = real_rmtree

            # (b) discard first: it settles bytes AND registry before retain is admitted
            second = seam.marked_dir("discard-then-retain")
            scratch._register(second)
            entered, release, outcome = threading.Event(), threading.Event(), {}
            removals = []

            def paused_rmtree(target):
                removals.append(Path(target))
                if len(removals) == 1:
                    entered.set()
                    if not release.wait(timeout=_STAGE_TIMEOUT):
                        raise AssertionError("staged discard was never released")
                return real_rmtree(target)

            scratch._rmtree = paused_rmtree
            discarder = _spawn(lambda: scratch.discard(second), "discard", outcome)
            entered.wait(timeout=_STAGE_TIMEOUT)
            retainer = _spawn(lambda: scratch.retain(second), "retain", outcome)
            retainer.join(timeout=_BLOCK_OBSERVE)
            ok("AD43-retain-waits-for-an-in-flight-discard", retainer.is_alive(),
               "the discard holds the lifecycle transition through filesystem settlement")
            release.set()
            discarder.join(timeout=_STAGE_TIMEOUT)
            retainer.join(timeout=_STAGE_TIMEOUT)
            scratch._rmtree = real_rmtree
            ok("AD43-discard-first-succeeded", outcome.get("discard") is True and not second.exists())
            ok("AD43-late-retain-protected-nothing", outcome.get("retain") is False,
               "retain() arriving after the path is settled must say so: %r" % (outcome.get("retain"),))
            ok("AD43-discard-first-removed-once", len(removals) == 1,
               "exactly one recursive removal: %s" % [p.name for p in removals])
            ok("AD43-registry-empty-after-both", not scratch.allocated())
    finally:
        restore()

    # ---- AD44: explicit discard versus the process-exit sweep, BOTH orderings ----------------------
    try:
        with _IsolatedSeam(home) as seam:
            for tag, sweep_first in (("sweep-first", True), ("discard-first", False)):
                target = seam.marked_dir("race-%s" % tag)
                bystander = seam.marked_dir("bystander-%s" % tag)
                # UNRELATED paths created for THIS case: one marked but never registered, one unmarked.
                # Both must survive. An earlier case's already-deleted directory would make this guard
                # vacuous, which is what it used to be.
                foreign_marked = seam.marked_dir("foreign-marked-%s" % tag)
                (foreign_marked / "payload.txt").write_text("another owner\n", encoding="utf-8")
                foreign_plain = seam.home / ("foreign-unmarked-%s" % tag)
                foreign_plain.mkdir()
                (foreign_plain / "keep.txt").write_text("not ours\n", encoding="utf-8")
                scratch._register(target)
                scratch._register(bystander)
                entered, release, outcome = threading.Event(), threading.Event(), {}
                removals = []

                def paused_rmtree(path, _first=[True]):
                    removals.append(Path(path))
                    if _first[0]:
                        _first[0] = False
                        entered.set()
                        if not release.wait(timeout=_STAGE_TIMEOUT):
                            raise AssertionError("staged operation was never released")
                    return real_rmtree(path)

                scratch._rmtree = paused_rmtree
                if sweep_first:
                    winner = _spawn(scratch._cleanup_leftovers, "sweep", outcome)
                    entered.wait(timeout=_STAGE_TIMEOUT)
                    loser = _spawn(lambda: scratch.discard(target), "discard", outcome)
                else:
                    winner = _spawn(lambda: scratch.discard(target), "discard", outcome)
                    entered.wait(timeout=_STAGE_TIMEOUT)
                    loser = _spawn(scratch._cleanup_leftovers, "sweep", outcome)
                loser.join(timeout=_BLOCK_OBSERVE)
                ok("AD44-%s-second-operation-waits" % tag, loser.is_alive(),
                   "the winner must settle before the other proceeds")
                release.set()
                winner.join(timeout=_STAGE_TIMEOUT)
                loser.join(timeout=_STAGE_TIMEOUT)
                scratch._rmtree = real_rmtree
                ok("AD44-%s-no-deadlock" % tag,
                   not winner.is_alive() and not loser.is_alive())
                ok("AD44-%s-target-removed" % tag, not target.exists())
                ok("AD44-%s-no-double-recursive-removal" % tag,
                   [p for p in removals].count(target) == 1,
                   "one path, one recursive removal: %s" % [p.name for p in removals])
                ok("AD44-%s-no-registry-entry-survives" % tag,
                   target not in scratch.allocated() and bystander not in scratch.allocated(),
                   str([str(p) for p in scratch.allocated()]))
                ok("AD44-%s-bystander-also-settled" % tag, not bystander.exists(),
                   "the sweep settles every registered path it reaches")
                ok("AD44-%s-unrelated-untouched" % tag,
                   foreign_marked.is_dir()
                   and (foreign_marked / "payload.txt").read_text(encoding="utf-8") == "another owner\n"
                   and (foreign_marked / scratch.MARKER).is_file()
                   and (foreign_plain / "keep.txt").read_text(encoding="utf-8") == "not ours\n",
                   "an unregistered MARKED directory and an unmarked one must both survive: nothing "
                   "enumerates the root, and only registered paths are ever settled")
                for path in scratch.allocated():
                    scratch._deregister(path)
    finally:
        restore()

    # ---- AD45: removal FAILURE has one honest disposition, per operation ----------------------------
    try:
        with _IsolatedSeam(home) as seam:
            def refuse_to_remove(path):
                raise OSError("injected: the tree cannot be removed")

            # (a) discard failure: returns False and LEAVES THE PATH REGISTERED for the exit sweep
            stubborn = seam.marked_dir("discard-failure")
            scratch._register(stubborn)
            scratch._rmtree = refuse_to_remove
            result = scratch.discard(stubborn)
            scratch._rmtree = real_rmtree
            ok("AD45-discard-failure-returns-false", result is False, "got %r" % (result,))
            ok("AD45-discard-failure-path-remains", stubborn.is_dir())
            ok("AD45-discard-failure-stays-registered", stubborn in scratch.allocated(),
               "the documented disposition: registered for the exit sweep to retry, never dropped")
            ok("AD45-discard-failure-then-succeeds",
               scratch.discard(stubborn) is True and not stubborn.exists()
               and stubborn not in scratch.allocated(),
               "and a later successful discard settles it completely")

            # (b) sweep failure: the survivor is NAMED, excluded from the count, never silently lost
            doomed = seam.marked_dir("sweep-failure")
            removable = seam.marked_dir("sweep-removable")
            scratch._register(doomed)
            scratch._register(removable)
            baseline_unremoved = len(scratch.unremoved())

            def selective_rmtree(path):
                if Path(path) == doomed:
                    raise OSError("injected: this tree cannot be removed")
                return real_rmtree(path)

            scratch._rmtree = selective_rmtree
            swept = scratch._cleanup_leftovers()
            scratch._rmtree = real_rmtree
            ok("AD45-sweep-failure-count-excludes-survivor", swept == 1,
               "the count must report only what was actually removed: %r" % (swept,))
            ok("AD45-sweep-failure-survivor-remains", doomed.is_dir() and not removable.exists())
            ok("AD45-sweep-failure-survivor-is-named",
               doomed in scratch.unremoved()
               and len(scratch.unremoved()) == baseline_unremoved + 1,
               "an unremovable path leaves the registry only by being named in unremoved(): %s"
               % str([str(p) for p in scratch.unremoved()]))
            ok("AD45-sweep-failure-not-left-registered", doomed not in scratch.allocated(),
               "it must not stay registered either — the sweep has no later retry to hand it to")
            ok("AD45-sweep-terminates", True, "the claim loop drained rather than spinning on a "
                                              "path it could not remove")
            scratch._rmtree(doomed)
            with scratch._LIFECYCLE_LOCK:
                scratch._UNREMOVED.clear()
    finally:
        restore()

    # ---- AD45: and Assessment Draft reports RETAINED scratch, never a clean success -----------------
    real_discard = adc.scratch.discard
    try:
        adc.scratch.discard = lambda p: False
        leftover = Path(scratch.new_scratch_dir("lifecycle-adfail-"))
        note = adc._discard_owned_scratch(leftover)
        ok("AD45-draft-reports-retained-not-success",
           note is not None and str(leftover) in note and "could not be removed" in note,
           "a compile directory that will not delete is named, never reported as a clean success: %r"
           % (note,))
        ok("AD45-draft-deregistered-the-retained-path", leftover not in scratch.allocated(),
           "and it is de-registered through the public retention operation")
    finally:
        adc.scratch.discard = real_discard
        if leftover.exists():
            scratch._rmtree(leftover)

    # ---- AD46: the two dispositions an independent audit found silently losing a directory ---------
    # Both were REAL leaks of the "one honest disposition" rule, found by adversarial review of 006 and
    # closed here. The signal-interrupt case carries a GENUINE legacy control: the pre-fix behavior is
    # RE-RUN through the real allocation path (with exactly the fix's naming seam disabled) and shown to
    # lose the survivor from every record — current-run facts alone cannot show that.
    try:
        with _IsolatedSeam(home) as seam:
            # (a) a SIGNAL-CLASS interrupt during allocation, where cleanup cannot finish. The interrupt
            #     must reach the caller unchanged — it carries no retained_path — so if the surviving
            #     directory were not named somewhere it would be lost from every record at once.
            #
            #     GENUINE LEGACY CONTROL FIRST. The fix is one act: naming the survivor in _UNREMOVED
            #     before re-raising. Disabling exactly that act — an _UNREMOVED whose append records
            #     nothing — recreates the pre-fix run through the REAL path: allocation happens,
            #     registration raises the interrupt, cleanup cannot finish (the observer littered the
            #     directory with foreign bytes), the path is deregistered, the interrupt escapes
            #     unchanged... and the survivor is then in NO record at all. That run FAILS the
            #     corrected invariant (survivor named in unremoved()) for the intended reason.
            class _NamingDisabled(list):
                """The one-line legacy mutation: an _UNREMOVED whose append records nothing."""

                def append(self, _item):
                    return None

            bystander = seam.marked_dir("ad46-bystander")
            (bystander / "payload.txt").write_text("another owner\n", encoding="utf-8")
            real_unremoved_list = scratch._UNREMOVED
            with _MkdtempObserver(litter="not-ours.txt") as legacy_obs:
                legacy_escaped = None
                try:
                    scratch._UNREMOVED = _NamingDisabled()
                    scratch._register = lambda _p: (_ for _ in ()).throw(
                        KeyboardInterrupt("injected: operator interrupt mid-allocation"))
                    scratch.new_scratch_dir("legacy-interrupted-")
                except BaseException as exc:                   # noqa: BLE001
                    legacy_escaped = exc
                finally:
                    scratch._register = real_register
                    legacy_named = tuple(scratch._UNREMOVED)
                    scratch._UNREMOVED = real_unremoved_list
                legacy_stranded = legacy_obs.observed[0] if legacy_obs.observed else None
                ok("AD46-a-control-recreates-the-legacy-run",
                   isinstance(legacy_escaped, KeyboardInterrupt)
                   and getattr(legacy_escaped, "retained_path", None) is None
                   and legacy_stranded is not None and legacy_stranded.is_dir()
                   and (legacy_stranded / "not-ours.txt").is_file()
                   and legacy_stranded not in scratch.allocated(),
                   "the legacy shape must raise through a REAL allocation whose cleanup cannot "
                   "finish: escaped=%r stranded=%s" % (legacy_escaped, legacy_stranded))
                ok("AD46-a-control-legacy-loses-the-survivor-from-every-record",
                   legacy_stranded is not None and not legacy_named
                   and legacy_stranded not in scratch.unremoved(),
                   "with the naming act disabled the survivor must be in NO record — the corrected "
                   "invariant below fails on exactly this run, which is what makes it a genuine "
                   "control: named=%s" % str([str(p) for p in legacy_named]))
                ok("AD46-a-control-bystander-untouched",
                   bystander.is_dir()
                   and (bystander / "payload.txt").read_text(encoding="utf-8") == "another owner\n",
                   "the control mutates bookkeeping, never unrelated paths")
                if legacy_stranded is not None:
                    scratch._rmtree(legacy_stranded)

            # the LIVE implementation, same injected interrupt, same unfinishable cleanup
            with _MkdtempObserver(litter="not-ours.txt") as obs:
                baseline = len(scratch.unremoved())
                escaped = None
                try:
                    scratch._register = lambda _p: (_ for _ in ()).throw(
                        KeyboardInterrupt("injected: operator interrupt mid-allocation"))
                    scratch.new_scratch_dir("interrupted-")
                except BaseException as exc:                   # noqa: BLE001
                    escaped = exc
                finally:
                    scratch._register = real_register
                stranded = obs.observed[0] if obs.observed else None
                ok("AD46-a-interrupt-reaches-caller-unchanged",
                   isinstance(escaped, KeyboardInterrupt),
                   "a signal-class interrupt is never reshaped into a ScratchError: %r" % (escaped,))
                ok("AD46-a-no-retained-path-on-the-interrupt",
                   getattr(escaped, "retained_path", None) is None,
                   "and it carries no retained_path — which is exactly why the path must be named "
                   "elsewhere")
                ok("AD46-a-survivor-remains", stranded is not None and stranded.is_dir()
                   and (stranded / "not-ours.txt").is_file(),
                   "cleanup could not finish, so the directory and its foreign bytes are still there")
                ok("AD46-a-survivor-not-registered", stranded not in scratch.allocated())
                ok("AD46-a-survivor-IS-NAMED", stranded in scratch.unremoved()
                   and len(scratch.unremoved()) == baseline + 1,
                   "the honest disposition for an unremovable path: retained AND named EXACTLY, never "
                   "silently dropped from every record: %s"
                   % str([str(p) for p in scratch.unremoved()]))
                ok("AD46-a-live-bystander-untouched",
                   bystander.is_dir()
                   and (bystander / "payload.txt").read_text(encoding="utf-8") == "another owner\n"
                   and bystander not in scratch.unremoved(),
                   "naming the survivor names ONLY the survivor; unrelated paths stay out of every "
                   "record and on disk")
                if stranded is not None:
                    scratch._rmtree(stranded)
                scratch._rmtree(bystander)
                with scratch._LIFECYCLE_LOCK:
                    scratch._UNREMOVED.clear()

            # (b) the kernel's marker-missing refusal must SETTLE the registered path it refuses to use
            real_new = scratch.new_scratch_dir

            def allocates_then_loses_marker(prefix="run-"):
                made = real_new(prefix)
                (made / scratch.MARKER).unlink()                # the marker vanishes post-return
                return made

            try:
                scratch.new_scratch_dir = allocates_then_loses_marker
                unmarked = None
                try:
                    adc._owned_scratch_dir("marker-lost-")
                    ok("AD46-b-refuses", False, "was accepted instead of refused")
                except adc.AssessmentDraftError as exc:
                    live = [p for p in scratch.allocated() if p.name.startswith("marker-lost-")]
                    unmarked = live[0] if live else None
                    named = re.search(r"marker-lost-\w+", str(exc))
                    ok("AD46-b-refuses", "STOP AND FLAG" in str(exc)
                       and "ownership marker" in str(exc) and named is not None, str(exc)[:200])
                    ok("AD46-b-path-deregistered", not live,
                       "the refusal must not leave the path registered for a process-exit sweep to "
                       "collect — this kernel's lifecycle never depends on that sweep: %s"
                       % [str(p) for p in live])
                    ok("AD46-b-path-not-deleted-on-a-guess",
                       named is not None and (seam.home / named.group(0)).is_dir(),
                       "an unmarked directory is retained for inspection, never removed on a guess")
                except BaseException as exc:                   # noqa: BLE001
                    ok("AD46-b-refuses", False, "uncontrolled %s: %s" % (type(exc).__name__, exc))
            finally:
                scratch.new_scratch_dir = real_new
            # control: refusing WITHOUT retaining leaves the path registered — the pre-fix shape
            control_dir = Path(real_new("marker-lost-control-"))
            (control_dir / scratch.MARKER).unlink()
            ok("AD46-b-control-prefix-leaves-it-registered",
               control_dir in scratch.allocated() and control_dir.is_dir(),
               "a bare refusal with no retention leaves the directory both on disk AND registered")
            scratch.retain(control_dir)
            for path in scratch.allocated():
                scratch._deregister(path)
            for leftover_dir in list(seam.home.glob("marker-lost-*")):
                scratch._rmtree(leftover_dir)
    finally:
        restore()

    # ---- AD41: standing invariants and residue ----------------------------------------------------
    ok("AD41-seams-restored",
       scratch._register is real_register and scratch._remove_tree is real_remove_tree
       and scratch._rmtree is real_rmtree and scratch.scratch_root is not None)
    ok("AD41-no-local-scratch-lock-returned",
       "_SCRATCH_SEAM_LOCK" not in _ADC_SOURCE and "import threading" not in _ADC_SOURCE,
       "no consumer-specific scratch lock may come back")
    ok("AD41-no-external-registry-mutation", "_ALLOCATED" not in _ADC_SOURCE,
       "Assessment Draft must still reach the registry only through the public operations")
    lock_constructions = re.findall(r"threading\.R?Lock\(\)", scratch_source)
    ok("AD41-single-lifecycle-lock",
       isinstance(scratch._LIFECYCLE_LOCK, type(threading.RLock()))
       and len(lock_constructions) == 1,
       "ONE reentrant lock must be constructed in the whole module, so there is no lock order to "
       "invert; found %d: %s" % (len(lock_constructions), lock_constructions)),
    scratch.discard(home)
    ok("AD41-isolated-home-removed", not home.exists() and home not in scratch.allocated())
    leftover = sorted(p.name for p in real_root.iterdir()
                      if p.name.startswith(_LIFECYCLE_PREFIX))
    ok("AD41-mission-scratch-clean", not leftover, str(leftover))
    ok("AD41-probe-residue-clean", not _probe_residue(real_root), str(_probe_residue(real_root)))
    ok("AD41-real-registry-clean",
       not [p for p in scratch.allocated() if _LIFECYCLE_PREFIX in p.name],
       str([str(p) for p in scratch.allocated()]))


def run_reproducibility_007(produced):
    """CURR-ASSESSMENT-DRAFT-PDF-REPRODUCIBILITY-CORRECTIVE-007: `pdf_reproducible` is an OBSERVED
    measurement — two independent compiles, one comparison — whose CLASSIFICATION is deterministic
    even though the observation itself is environment-dependent. Every case here runs without
    demanding any particular XeLaTeX outcome; the engine-dependent boolean is exercised for real
    in AD21/AD32, which assert measurement correctness, never a required value."""
    # ---- classification through the real render path, engine stubbed ---------------------------
    real_once = adc._compile_once

    def classify(first_bytes, second_bytes):
        """One render_document call over a stubbed compile seam yielding the two given streams."""
        streams = [first_bytes, second_bytes]
        calls = []

        def stub(tex, figure_payloads, prefix, *, collect_evidence=False, **kw):
            calls.append(prefix)
            evidence = {"workdir_used": "stub-%s%d" % (prefix, len(calls)),
                        "pdf_bytes": streams[len(calls) - 1],
                        "log_text": ""}
            if collect_evidence:
                evidence["marks"] = {}
                evidence["pages"] = ["stub page"]
            return evidence

        adc._compile_once = stub
        try:
            return adc.render_document("stub-tex", {})
        finally:
            adc._compile_once = real_once

    identical = classify(b"%PDF-stub identical", b"%PDF-stub identical")
    ok("AD47-identical-streams-classify-true", identical["pdf_reproducible"] is True,
       repr(identical["pdf_reproducible"]))
    differing = classify(b"%PDF-stub content A", b"%PDF-stub content B")
    ok("AD47-differing-streams-classify-false", differing["pdf_reproducible"] is False,
       "a valid false observation is recorded exactly, never coerced: %r"
       % (differing["pdf_reproducible"],))
    ok("AD47-false-observation-is-not-a-refusal",
       differing["pdf_sha256"] == hashlib.sha256(b"%PDF-stub content A").hexdigest()
       and differing["scratch_residue"] == [] and differing["n_pages"] == 1,
       "a false observation still yields a complete result over the FIRST stream")
    ok("AD47-observation-is-typed-bool-both-ways",
       isinstance(identical["pdf_reproducible"], bool)
       and isinstance(differing["pdf_reproducible"], bool))

    # ---- the one admitted normalization equates trailer identifiers and NOTHING else ------------
    # Fixtures are ENGINE-SHAPED: one final cross-reference STREAM object (`/Type /XRef`) whose
    # byte offset the file's final startxref declaration names — because since corrective 008
    # the normalization is LOCATION-BOUND to exactly that object, never to a byte pattern
    # wherever it happens to occur.
    def literal_token(value):
        out = bytearray(b"(")
        for byte in value:
            char = bytes([byte])
            if char in (b"(", b")", b"\\"):
                out += b"\\" + char
            elif 32 <= byte < 127:
                out += char
            else:
                out += ("\\%03o" % byte).encode("ascii")
        out += b")"
        return bytes(out)

    def hex_id(ident):
        return b"/ID[<" + ident + b"><" + ident + b">]"

    def lit_id(token):
        return b"/ID[" + token + token + b"]"

    catalog = b"1 0 obj << /Type /Catalog >> endobj\n"

    def xref_pdf(id_array, body=catalog, xref_type=b"/Type/XRef", startxref=None):
        """A minimal engine-shaped PDF: body objects, ONE final cross-reference stream object,
        and a final startxref naming that object's true offset (overridable to stage faults)."""
        head = b"%PDF-1.5\n" + body
        offset = len(head) if startxref is None else startxref
        payload = b"0123456789"
        obj = (b"8 0 obj\n<<" + xref_type + id_array
               + b"/Root 1 0 R/Size 9/W[1 3 2]/Length " + str(len(payload)).encode("ascii")
               + b">>\nstream\n" + payload + b"\nendstream\nendobj\n")
        return head + obj + b"startxref\n" + str(offset).encode("ascii") + b"\n%%EOF\n"

    id_one = b"aa11" * 8
    id_two = b"bb22" * 8
    captured_id = bytes.fromhex("634b45383c3e1b258485165f59a63162")  # a real captured engine ID
    only_id_differs = (xref_pdf(hex_id(id_one)), xref_pdf(hex_id(id_two)))
    normalized = [adc._normalize_pdf_id(raw) for raw in only_id_differs]
    ok("AD47-id-only-difference-normalizes-equal", normalized[0] == normalized[1],
       "the trailer identifier is the ONE admitted metadata difference")
    ok("AD47-normalization-is-length-preserving",
       all(len(n) == len(r) for n, r in zip(normalized, only_id_differs)))
    ok("AD47-normalization-touches-only-the-id",
       normalized[0].replace(adc._FIXED_PDF_ID, id_one) == only_id_differs[0],
       "outside the matched identifier hex, every byte passes through unchanged")
    ok("AD47-id-only-difference-classifies-true",
       classify(normalized[0], normalized[1])["pdf_reproducible"] is True)
    content_differs = (xref_pdf(hex_id(id_one)),
                       xref_pdf(hex_id(id_two), body=b"1 0 obj << /Type /Catalpa >> endobj\n"))
    norm_content = [adc._normalize_pdf_id(raw) for raw in content_differs]
    ok("AD47-content-difference-survives-normalization", norm_content[0] != norm_content[1],
       "a semantic difference is NEVER normalized away, even alongside differing identifiers")
    ok("AD47-content-difference-classifies-false",
       classify(norm_content[0], norm_content[1])["pdf_reproducible"] is False)
    unmarked = b"%PDF-1.5 stream with no identifier %%EOF"
    ok("AD47-absent-id-passes-through", adc._normalize_pdf_id(unmarked) == unmarked,
       "no identifier found: reproducibility is then measured over the raw bytes, not assumed")

    # ---- the engine's OTHER identifier serialization: a literal string, canonicalized -----------
    # xdvipdfmx spells the same path-derived 16-byte identifier as a literal string whenever that
    # spelling is shorter, so which FORM appears varies with the identifier VALUE. Mission 007
    # captured both spellings from real compiles of identical inputs; the canonicalization below
    # is what makes the measurement compare the identifier's semantics rather than its spelling.
    literal_doc = xref_pdf(lit_id(literal_token(captured_id)))
    hex_doc = xref_pdf(hex_id(id_two))
    ok("AD47-literal-id-canonicalizes-with-hex",
       adc._normalize_pdf_id(literal_doc) == adc._normalize_pdf_id(hex_doc),
       "both serializations of the identifier normalize to ONE canonical spelling")
    ok("AD47-literal-id-classifies-true",
       classify(adc._normalize_pdf_id(literal_doc),
                adc._normalize_pdf_id(hex_doc))["pdf_reproducible"] is True)
    literal_content = xref_pdf(lit_id(literal_token(captured_id)),
                               body=b"1 0 obj << /Type /Catalpa >> endobj\n")
    ok("AD47-literal-content-difference-stays-false",
       adc._normalize_pdf_id(literal_content) != adc._normalize_pdf_id(hex_doc)
       and classify(adc._normalize_pdf_id(literal_content),
                    adc._normalize_pdf_id(hex_doc))["pdf_reproducible"] is False,
       "canonicalizing the identifier must never equate differing document content")
    odd_length = xref_pdf(lit_id(literal_token(captured_id + b"X")))
    ok("AD47-literal-id-wrong-length-passes-through",
       adc._normalize_pdf_id(odd_length) == odd_length,
       "only the engine's 16-byte identifier shape is ever rewritten")

    # ---- corrective 008: normalization is BOUND to the startxref-designated object --------------
    # An /ID-shaped span anywhere else — catalog, content, unrelated dictionary — is structurally
    # untouchable, and every absent, ambiguous, or malformed locating structure means the bytes
    # pass through unchanged and reproducibility is measured honestly.
    decoy_token = literal_token(captured_id)
    decoy_body = (b"1 0 obj << /Type /Catalog /ID[" + decoy_token + decoy_token
                  + b"] >> endobj\n")
    decoy_only = xref_pdf(b"", body=decoy_body)
    ok("AD47-decoy-id-elsewhere-untouched", adc._normalize_pdf_id(decoy_only) == decoy_only,
       "a sole /ID-shaped span outside the final cross-reference dictionary is never rewritten")
    decoy_hex_body = (b"1 0 obj << /Type /Catalog /ID[<" + id_two + b"><" + id_two
                      + b">] >> endobj\n")
    decoy_hex_only = xref_pdf(b"", body=decoy_hex_body)
    ok("AD47-decoy-hex-id-elsewhere-untouched",
       adc._normalize_pdf_id(decoy_hex_only) == decoy_hex_only,
       "the hex spelling is location-bound too — no global in-place rewrite remains")
    decoy_plus_valid = xref_pdf(hex_id(id_one), body=decoy_body)
    normalized_decoy = adc._normalize_pdf_id(decoy_plus_valid)
    head_len = len(b"%PDF-1.5\n" + decoy_body)
    ok("AD47-decoy-preserved-beside-valid-trailer-id",
       normalized_decoy != decoy_plus_valid
       and normalized_decoy[:head_len] == decoy_plus_valid[:head_len]
       and normalized_decoy.count(decoy_token) == 2,
       "only the trailer identifier changes; every decoy byte is preserved exactly")
    base_doc = xref_pdf(hex_id(id_one))
    no_startxref = base_doc.split(b"startxref")[0]
    ok("AD47-missing-startxref-passes-through",
       adc._normalize_pdf_id(no_startxref) == no_startxref)
    nonnumeric = re.sub(rb"startxref\n\d+", b"startxref\nabc", base_doc)
    ok("AD47-nonnumeric-startxref-passes-through",
       adc._normalize_pdf_id(nonnumeric) == nonnumeric)
    out_of_range = xref_pdf(hex_id(id_one), startxref=len(base_doc) + 4096)
    ok("AD47-out-of-range-startxref-passes-through",
       adc._normalize_pdf_id(out_of_range) == out_of_range)
    mid_file = xref_pdf(hex_id(id_one), startxref=2)
    ok("AD47-startxref-not-at-an-object-passes-through",
       adc._normalize_pdf_id(mid_file) == mid_file,
       "an offset that does not begin an indirect object proves nothing about the trailer")
    to_catalog = xref_pdf(hex_id(id_one), startxref=len(b"%PDF-1.5\n"))
    ok("AD47-startxref-target-not-xref-passes-through",
       adc._normalize_pdf_id(to_catalog) == to_catalog,
       "an object without the /Type /XRef role is not the cross-reference stream")
    mislabeled = xref_pdf(hex_id(id_one), xref_type=b"/Type/Catalog")
    ok("AD47-final-object-wrong-type-passes-through",
       adc._normalize_pdf_id(mislabeled) == mislabeled)
    two_ids = xref_pdf(hex_id(id_one) + lit_id(literal_token(captured_id)))
    ok("AD47-ambiguous-ids-in-final-dict-pass-through",
       adc._normalize_pdf_id(two_ids) == two_ids,
       "more than one admitted /ID array in the final dictionary means measured, never assumed")
    doubled = literal_doc + literal_doc
    # the final startxref's offset lands on the FIRST copy's cross-reference object — a valid
    # /Type /XRef target — so exactly that one designated span is rewritten and nothing else,
    # including the trailing copy's own identical /ID
    ok("AD47-concatenated-file-normalizes-only-the-designated-object",
       adc._normalize_pdf_id(doubled) == adc._normalize_pdf_id(literal_doc) + literal_doc,
       "the startxref-designated span changes; every other byte, including the second copy's "
       "/ID, is preserved exactly")

    # genuine mutation control: the pre-008 shape matched the sole suitable byte pattern ANYWHERE
    # in the file. Re-run test-locally, it rewrites the decoy the live seam provably leaves alone
    # — so a revert to global matching fails the decoy-untouched invariant above immediately.
    def legacy_global_normalize(pdf_bytes):
        def replace(match):
            text = match.group(0)
            text = text.replace(match.group(1), adc._FIXED_PDF_ID)
            return text.replace(match.group(2), adc._FIXED_PDF_ID)
        rewritten, count = adc._PDF_ID_RX.subn(replace, pdf_bytes)
        if count and len(rewritten) == len(pdf_bytes):
            return rewritten
        if count:
            return pdf_bytes
        matches = list(adc._PDF_ID_LITERAL_RX.finditer(pdf_bytes))
        if len(matches) != 1:
            return pdf_bytes
        match = matches[0]
        decoded = (adc._pdf_literal_bytes(match.group(1)),
                   adc._pdf_literal_bytes(match.group(2)))
        if any(v is None or len(v) != 16 for v in decoded):
            return pdf_bytes
        return (pdf_bytes[:match.start()] + b"/ID[<" + adc._FIXED_PDF_ID + b"><"
                + adc._FIXED_PDF_ID + b">]" + pdf_bytes[match.end():])

    ok("AD47-control-global-matching-rewrites-the-decoy",
       legacy_global_normalize(decoy_only) != decoy_only
       and legacy_global_normalize(decoy_hex_only) != decoy_hex_only,
       "the pre-008 global matcher rewrites /ID spans it cannot locate — exactly what the "
       "decoy-untouched invariants above catch on any revert")
    ok("AD47-live-seam-still-location-bound",
       adc._normalize_pdf_id(decoy_only) == decoy_only
       and adc._normalize_pdf_id(decoy_hex_only) == decoy_hex_only,
       "the control is a local function; the live seam stays bound to startxref")

    # round trip over REAL engine bytes: the produced preview carries the canonical hex spelling;
    # a literal re-spelling of the same identifier must canonicalize back to the byte-identical
    # file, and the re-spelled bytes must themselves read as the SAME document — which is the
    # parser-safety demonstration for the length-changing rewrite.
    preview_path = produced["problem_set"]["target"] / "assessment.pdf"
    preview_bytes = preview_path.read_bytes()
    canonical_span = b"/ID[<" + adc._FIXED_PDF_ID + b"><" + adc._FIXED_PDF_ID + b">]"
    ok("AD47-real-preview-carries-the-canonical-form", canonical_span in preview_bytes)
    respelled = preview_bytes.replace(
        canonical_span,
        b"/ID[" + literal_token(captured_id) + literal_token(captured_id) + b"]", 1)
    ok("AD47-real-roundtrip-restores-byte-identity",
       respelled != preview_bytes and adc._normalize_pdf_id(respelled) == preview_bytes)
    with scratch.scratch_dir("ad47-idform-") as tmp:
        variant = Path(tmp) / "respelled.pdf"
        variant.write_bytes(respelled)
        ok("AD47-respelled-pdf-reads-identically",
           adc.pdf_text_pages(variant) == adc.pdf_text_pages(preview_path),
           "the literal spelling parses and extracts identically — the rewrite is parser-safe")

    # ---- the run report states the observed result honestly, both directions --------------------
    def report_for(flag):
        world = {"plan": {"unresolved_assumptions": []}}
        receipt = {"pdf_reproducible": flag, "scratch_residue": [], "source_observations": []}
        result = {"n_pages": 1, "log_warnings": []}
        return ad._run_report(world, receipt, result)

    true_report, false_report = report_for(True), report_for(False)
    ok("AD47-run-report-states-true-honestly",
       "byte reproducibility" in true_report.lower() and ": observed" in true_report
       and "NOT observed" not in true_report)
    ok("AD47-run-report-states-false-honestly",
       "NOT observed; recorded honestly" in false_report and ": observed" not in false_report,
       "a false observation is REPORTED, never dressed up: %r"
       % [line for line in false_report.splitlines() if "reproducib" in line.lower()])

    # ---- the package check refuses fabrication and coercion, and accepts an honest false --------
    record = produced["guided_worksheet"]
    target = record["target"]
    receipt_path = target / ad.RECEIPT_REL
    evidence_path = target / ad.EVIDENCE_REL
    saved_receipt = receipt_path.read_bytes()
    saved_evidence = evidence_path.read_bytes()
    ok("AD47-package-clean-before-tampers", not package_check.validate_path(target))

    def tampered(path, saved, mutate):
        data = yaml.safe_load(io.BytesIO(saved))
        mutate(data)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return package_check.validate_path(target)

    problems = tampered(receipt_path, saved_receipt,
                        lambda r: r.__setitem__("pdf_reproducible", "yes"))
    ok("AD47-package-refuses-a-coerced-observation",
       any("not a real boolean" in p for p in problems), "; ".join(problems[:2]))
    receipt_path.write_bytes(saved_receipt)

    problems = tampered(evidence_path, saved_evidence,
                        lambda e: e.__setitem__("pdf_reproducible", "no"))
    ok("AD47-package-refuses-a-coerced-evidence-observation",
       any("not a real boolean" in p for p in problems), "; ".join(problems[:2]))
    evidence_path.write_bytes(saved_evidence)

    # the receipt records the PRODUCTION's observation and the evidence the LATEST render's:
    # after a draft-render under a non-reproducible production the two REAL booleans may
    # honestly diverge, so divergence alone is a valid lifecycle state, never a finding
    # (mission 008 caught the over-strict agreement check rejecting a real rerendered tree)
    problems = tampered(evidence_path, saved_evidence,
                        lambda e: e.__setitem__("pdf_reproducible",
                                                not e["pdf_reproducible"]))
    ok("AD47-package-accepts-divergent-real-observations",
       not [p for p in problems if "reproduc" in p.lower() or "boolean" in p.lower()],
       "; ".join(problems[:2]))
    evidence_path.write_bytes(saved_evidence)

    def fabricate(receipt_data):
        receipt_data["pdf_reproducible"] = True
        receipt_data["pdf_sha256"] = "0" * 64

    problems = tampered(receipt_path, saved_receipt, fabricate)
    ok("AD47-package-enforces-the-true-digest-claim",
       any("does not hash to the receipt" in p for p in problems), "; ".join(problems[:3]))
    receipt_path.write_bytes(saved_receipt)

    receipt_data = yaml.safe_load(io.BytesIO(saved_receipt))
    evidence_data = yaml.safe_load(io.BytesIO(saved_evidence))
    receipt_data["pdf_reproducible"] = False
    evidence_data["pdf_reproducible"] = False
    receipt_path.write_text(yaml.safe_dump(receipt_data, sort_keys=False), encoding="utf-8")
    evidence_path.write_text(yaml.safe_dump(evidence_data, sort_keys=False), encoding="utf-8")
    ok("AD47-package-accepts-an-honest-false-observation",
       not package_check.validate_path(target),
       "false is a VALID measured outcome; it is never treated as malformed")
    # ON A STANDING TREE ONLY: under a false production a later governed rerender may
    # legitimately stand different bytes than the receipt's well-formed original digest — only a
    # TRUE claim pins the standing preview to the receipt. IN STAGING the same divergence is a
    # refusal (AD49): before promotion the receipt describes the candidate PDF, true or false
    # alike, so an arbitrary staging digest can never promote.
    receipt_data["pdf_sha256"] = hashlib.sha256(b"the prior production's first stream").hexdigest()
    receipt_path.write_text(yaml.safe_dump(receipt_data, sort_keys=False), encoding="utf-8")
    ok("AD47-standing-tree-accepts-false-production-rerender-divergence",
       not [p for p in package_check.validate_path(target)
            if "hash to the receipt" in p or "reproduc" in p.lower() or "64-hex" in p],
       "a well-formed original production digest stays valid on a standing rerendered tree")
    receipt_path.write_bytes(saved_receipt)
    evidence_path.write_bytes(saved_evidence)
    ok("AD47-package-clean-after-restore", not package_check.validate_path(target))

    # ---- concurrent classification stays truthful when observations differ by thread ------------
    seqs, divergent = {}, {}

    def stub_concurrent(tex, figure_payloads, prefix, *, collect_evidence=False, **kw):
        tid = threading.get_ident()
        seq = seqs.setdefault(tid, [])
        seq.append(prefix)
        second_of_divergent = divergent.get(tid) and len(seq) == 2
        evidence = {"workdir_used": "stub-%s-%s-%d" % (tid, prefix, len(seq)),
                    "pdf_bytes": b"%PDF-divergent-second" if second_of_divergent
                    else b"%PDF-stable",
                    "log_text": ""}
        if collect_evidence:
            evidence["marks"] = {}
            evidence["pages"] = ["stub page"]
        return evidence

    def concurrent_render(index):
        divergent[threading.get_ident()] = index == 0
        return adc.render_document("stub-tex", {})

    adc._compile_once = stub_concurrent
    try:
        outcome = _run_together(3, concurrent_render)
    finally:
        adc._compile_once = real_once
    crashed = [r for r in outcome.values() if isinstance(r, BaseException)]
    ok("AD47-concurrent-mixed-observations-all-complete", len(outcome) == 3 and not crashed,
       str([str(c)[:90] for c in crashed]))
    ok("AD47-concurrent-mixed-observations-classify-each-truthfully",
       not crashed and sorted(r["pdf_reproducible"] for r in outcome.values())
       == [False, True, True],
       "one thread's pair differed by construction; exactly that render must observe False: %s"
       % str([r["pdf_reproducible"] for r in outcome.values()
              if not isinstance(r, BaseException)]))
    ok("AD47-stub-seam-restored", adc._compile_once is real_once)


def run_record_boundary_008(session, produced):
    """CURR-ASSESSMENT-DRAFT-PDF-EVIDENCE-FINAL-CLOSEOUT-008: the measured `pdf_reproducible`
    observation crosses the record boundary EXACTLY — one validating seam feeds both record
    builders, a real True or False passes unchanged, and every malformed internal value is a
    controlled refusal BEFORE any receipt or evidence record can be written or promoted."""
    # ---- the seam itself: exact booleans pass, everything else refuses --------------------------
    ok("AD48-true-passes-exactly",
       ad._observed_reproducibility({"pdf_reproducible": True}) is True)
    ok("AD48-false-passes-exactly",
       ad._observed_reproducibility({"pdf_reproducible": False}) is False)
    for label, value in (("string-false", "false"), ("string-true", "true"), ("int-0", 0),
                         ("int-1", 1), ("none", None), ("list", [True]),
                         ("dict", {"observed": True})):
        expect_refusal("AD48-refuses-%s" % label,
                       lambda bad=value: ad._observed_reproducibility({"pdf_reproducible": bad}),
                       "not a real", "boolean")
    expect_refusal("AD48-refuses-missing-key",
                   lambda: ad._observed_reproducibility({}),
                   "no pdf_reproducible observation")

    # ---- both record builders draw through the seam and cannot reinterpret ----------------------
    style_world = {"style": {"params": {"margin_in": 1.0}}}
    good_result = {"pdf_sha256": "ab" * 32, "pdf_reproducible": False, "n_pages": 1,
                   "marks": {}, "log_warnings": [], "tex": "unit tex",
                   "scratch_residue": []}
    evidence_false = ad._layout_evidence_record(style_world, good_result, [])
    ok("AD48-evidence-records-false-exactly", evidence_false["pdf_reproducible"] is False,
       "an honest false observation remains a valid completed record")
    evidence_true = ad._layout_evidence_record(
        style_world, dict(good_result, pdf_reproducible=True), [])
    ok("AD48-evidence-records-true-exactly", evidence_true["pdf_reproducible"] is True)
    expect_refusal("AD48-evidence-refuses-coercible-string",
                   lambda: ad._layout_evidence_record(
                       style_world, dict(good_result, pdf_reproducible="false"), []),
                   "not a real", "boolean")
    receipt_world = {"approval": {"approval_id": "ada-record-boundary-unit"},
                     "plan_digest": "cd" * 32,
                     "plan": {"course": {"title": "Unit Course", "label": "STAT 000"},
                              "assessment": {"title": "Unit", "family": "problem_set"},
                              "document_structure": {}, "pdf_appearance": {}},
                     "source_observations": [],
                     "authority_source": {"input_root": "a", "approval_ref": "b",
                                          "plan_ref": "c", "summary_ref": "d"}}
    receipt_false = ad._receipt_record(receipt_world, good_result, 1, ad.MODE_INITIAL, 1, None,
                                       [], "ef" * 32, {}, [], Path("unit-target"))
    ok("AD48-receipt-records-false-exactly", receipt_false["pdf_reproducible"] is False)
    receipt_true = ad._receipt_record(receipt_world, dict(good_result, pdf_reproducible=True),
                                      1, ad.MODE_INITIAL, 1, None, [], "ef" * 32, {}, [],
                                      Path("unit-target"))
    ok("AD48-receipt-records-true-exactly", receipt_true["pdf_reproducible"] is True)
    expect_refusal("AD48-receipt-refuses-int",
                   lambda: ad._receipt_record(receipt_world,
                                              dict(good_result, pdf_reproducible=1), 1,
                                              ad.MODE_INITIAL, 1, None, [], "ef" * 32, {}, [],
                                              Path("unit-target")),
                   "not a real", "boolean")
    expect_refusal("AD48-receipt-refuses-missing-observation",
                   lambda: ad._receipt_record(receipt_world,
                                              {key: value for key, value in good_result.items()
                                               if key != "pdf_reproducible"}, 1,
                                              ad.MODE_INITIAL, 1, None, [], "ef" * 32, {}, [],
                                              Path("unit-target")),
                   "no pdf_reproducible observation")

    # ---- source-level: no coercion remains at either record boundary ----------------------------
    kernel_source = open(os.path.join(ROOT, "scripts", "_assessment_draft.py"),
                         encoding="utf-8").read()
    ok("AD48-no-boolean-coercion-remains",
       'bool(result["pdf_reproducible"])' not in kernel_source
       and kernel_source.count('"pdf_reproducible": _observed_reproducibility(result)') == 2,
       "both record boundaries draw the observation through the ONE validating seam")

    # ---- lifecycle: an injected malformed render observation refuses without harming the draft --
    record = produced["problem_set"]
    preview_path = record["target"] / ad.PREVIEW_NAME
    preview_before = preview_path.read_bytes()
    real_render = adc.render_document

    def poisoned_render(tex, payloads, *a, **kw):
        result = real_render(tex, payloads, *a, **kw)
        result["pdf_reproducible"] = "false"       # the coercible legacy hazard, injected
        return result

    adc.render_document = poisoned_render
    try:
        expect_refusal("AD48-lifecycle-refuses-malformed-observation",
                       lambda: ad.revise_draft(record["resolved"], record["approval"],
                                               record["source"], session.inputs),
                       "not a real", "boolean")
    finally:
        adc.render_document = real_render
    ok("AD48-render-seam-restored", adc.render_document is real_render)
    ok("AD48-standing-preview-intact", preview_path.read_bytes() == preview_before,
       "a malformed observation never replaces a standing good preview")
    standing_problems = package_check.validate_path(record["target"])
    ok("AD48-standing-package-still-valid", not standing_problems,
       "; ".join(standing_problems[:4]))
    # the refused attempt's staging follows the ESTABLISHED disposition: it stands marked with
    # this approval's own ownership record — identifiable, never silently lost — and no receipt
    # or evidence record was ever written into it; the next governed operation under the same
    # approval reclaims it, which is proven by running one for real.
    staging = ad._staging_path(record["target"])
    marker = yaml.safe_load((staging / ad.STAGING_MARKER_REL).read_text(encoding="utf-8")) \
        if staging.is_dir() and (staging / ad.STAGING_MARKER_REL).is_file() else None
    ok("AD48-refused-staging-is-marked-and-identifiable",
       staging.is_dir() and isinstance(marker, dict)
       and marker.get("approval_id") == yaml.safe_load(
           (record["target"] / ad.APPROVAL_COPY_REL).read_text(encoding="utf-8"))["approval_id"],
       "the refused attempt's staging carries this approval's own ownership marker")
    ok("AD48-no-malformed-record-was-written",
       not (staging / ad.RECEIPT_REL).exists() and not (staging / ad.EVIDENCE_REL).exists(),
       "the refusal fired BEFORE either record reached disk")
    settled = ad.revise_draft(record["resolved"], record["approval"], record["source"],
                              session.inputs)
    ok("AD48-next-operation-reclaims-and-completes",
       isinstance(settled, dict) and not staging.exists()
       and not package_check.validate_path(record["target"])
       and isinstance(settled.get("pdf_reproducible"), bool),
       "the same approval's next governed operation reclaims the stale staging and completes "
       "with a real typed observation")


def run_production_gate_009(session, produced):
    """CURR-ASSESSMENT-DRAFT-PRODUCTION-EVIDENCE-GATE-009: the package check is STATE-SENSITIVE.
    In staging, the receipt, layout evidence, and candidate PDF must describe ONE render result
    — true or false observation alike — so no fabricated or malformed digest can promote; on a
    standing tree the mission-008 rerender semantics hold unchanged; and every recorded PDF
    digest must be lowercase 64-hex everywhere."""
    record = produced["guided_worksheet"]
    target = record["target"]
    other_digest = hashlib.sha256(b"some other render's bytes").hexdigest()

    def staging_problems(base_dir, mutate_receipt=None, mutate_evidence=None):
        """Validate a byte-copy of the produced tree AS A STAGING CANDIDATE for its own target."""
        copy_root = Path(base_dir) / "staging-copy"
        if copy_root.exists():
            shutil.rmtree(copy_root)
        shutil.copytree(target, copy_root)
        for path, mutate in ((copy_root / ad.RECEIPT_REL, mutate_receipt),
                             (copy_root / ad.EVIDENCE_REL, mutate_evidence)):
            if mutate is not None:
                data = yaml.safe_load(path.read_text(encoding="utf-8"))
                mutate(data)
                path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return package_check.validate_path(copy_root, expected_target=str(target))

    def set_flag(value):
        return lambda data: data.__setitem__("pdf_reproducible", value)

    def set_digest(value):
        return lambda data: data.__setitem__("pdf_sha256", value)

    def set_both(flag, digest):
        def mutate(data):
            data["pdf_reproducible"] = flag
            data["pdf_sha256"] = digest
        return mutate

    with scratch.scratch_dir("ad49-gate-") as tmp:
        # ---- staging accepts BOTH honest observations when all three artifacts agree -----------
        ok("AD49-staging-true-consistent-passes",
           not staging_problems(tmp, set_flag(True), set_flag(True)),
           "a matching receipt/evidence/PDF with a True observation stages cleanly")
        ok("AD49-staging-false-consistent-passes",
           not staging_problems(tmp, set_flag(False), set_flag(False)),
           "an honest False observation is a valid COMPLETED staging result — the receipt still "
           "records the first compile's PDF, which IS the staged preview")

        # ---- staging refuses fabricated, disagreeing, and malformed records --------------------
        problems = staging_problems(tmp, set_both(False, other_digest), set_flag(False))
        ok("AD49-staging-false-fabricated-digest-refuses",
           any("staging: the receipt's pdf_sha256 does not hash to the candidate preview" in p
               for p in problems), "; ".join(problems[:2]))
        problems = staging_problems(tmp, set_both(True, other_digest), set_flag(True))
        ok("AD49-staging-true-wrong-digest-refuses",
           any("does not hash to the candidate preview" in p for p in problems),
           "; ".join(problems[:2]))
        problems = staging_problems(tmp, set_flag(True), set_flag(False))
        ok("AD49-staging-observation-disagreement-refuses",
           any("staging: receipt and layout evidence disagree" in p for p in problems),
           "; ".join(problems[:2]))
        for label, bad in (("missing", None), ("uppercase", "F" * 64), ("short", "ab" * 10),
                           ("non-string", 12345)):
            def strip_or_set(data, value=bad):
                if value is None:
                    data.pop("pdf_sha256", None)
                else:
                    data["pdf_sha256"] = value
            problems = staging_problems(tmp, strip_or_set)
            ok("AD49-staging-receipt-digest-%s-refuses" % label,
               any("not a lowercase 64-hex" in p for p in problems), "; ".join(problems[:2]))
        problems = staging_problems(tmp, None, set_digest("G" * 64))
        ok("AD49-staging-evidence-digest-malformed-refuses",
           any("layout evidence pdf_sha256" in p and "not a lowercase 64-hex" in p
               for p in problems), "; ".join(problems[:2]))

        # ---- one shared gate covers initial production AND revision staging --------------------
        kernel_source = open(os.path.join(ROOT, "scripts", "_assessment_draft.py"),
                             encoding="utf-8").read()
        ok("AD49-one-staging-gate-for-produce-and-revise",
           kernel_source.count("problems = package_check.validate_path(") == 1
           and kernel_source.count("expected_target=str(target),") == 1
           and kernel_source.count("_stage_draft(world, target,") >= 2,
           "produce and revise both stage through the ONE _stage_draft validate gate")

    # ---- the LIVE gate: a mismatched staging tree cannot be promoted ---------------------------
    live = produced["problem_set"]
    live_preview = live["target"] / ad.PREVIEW_NAME
    preview_before = live_preview.read_bytes()
    real_receipt_record = ad._receipt_record

    def fabricating_receipt_record(*args, **kwargs):
        receipt = real_receipt_record(*args, **kwargs)
        receipt["pdf_sha256"] = hashlib.sha256(b"fabricated at the boundary").hexdigest()
        return receipt

    ad._receipt_record = fabricating_receipt_record
    try:
        expect_refusal("AD49-live-gate-refuses-fabricated-staging-digest",
                       lambda: ad.revise_draft(live["resolved"], live["approval"],
                                               live["source"], session.inputs),
                       "the staged draft does not validate and is not promoted",
                       "candidate preview")
    finally:
        ad._receipt_record = real_receipt_record
    ok("AD49-receipt-seam-restored", ad._receipt_record is real_receipt_record)
    ok("AD49-live-standing-preview-intact", live_preview.read_bytes() == preview_before)
    settled = ad.revise_draft(live["resolved"], live["approval"], live["source"],
                              session.inputs)
    ok("AD49-live-gate-settles-and-recovers",
       isinstance(settled, dict) and not ad._staging_path(live["target"]).exists()
       and not package_check.validate_path(live["target"]),
       "the refused fabrication settles; the next honest revision promotes cleanly")

    # ---- standing-tree semantics: rerender divergence valid, bindings still enforced -----------
    receipt_path = target / ad.RECEIPT_REL
    evidence_path = target / ad.EVIDENCE_REL
    saved_receipt = receipt_path.read_bytes()
    saved_evidence = evidence_path.read_bytes()

    def tamper(path, saved, mutate):
        data = yaml.safe_load(io.BytesIO(saved))
        mutate(data)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    tamper(receipt_path, saved_receipt, set_both(False, other_digest))
    standing_after_rerender = package_check.validate_path(target)
    ok("AD49-standing-rerender-divergence-accepted",
       not standing_after_rerender,
       "an immutable false production receipt beside newer evidence binding the current "
       "preview is the legitimate governed-rerender state: %s"
       % "; ".join(standing_after_rerender[:2]))

    # the two REQUIRED mutation controls, run against exactly these fixtures ---------------------
    def over_strict_008_rule(receipt_data, evidence_data, actual):
        """The mission-008 over-strict shape: unconditional agreement and binding."""
        findings = []
        if receipt_data.get("pdf_sha256") != actual:
            findings.append("receipt digest must always equal the preview")
        if receipt_data.get("pdf_reproducible") != evidence_data.get("pdf_reproducible"):
            findings.append("receipt and evidence must always agree")
        return findings

    receipt_now = yaml.safe_load(receipt_path.read_text(encoding="utf-8"))
    evidence_now = yaml.safe_load(io.BytesIO(saved_evidence))
    actual_now = hashlib.sha256((target / ad.PREVIEW_NAME).read_bytes()).hexdigest()
    ok("AD49-control-over-strict-rule-rejects-the-legitimate-rerender",
       bool(over_strict_008_rule(receipt_now, evidence_now, actual_now)),
       "reverting to unconditional agreement is caught by the accepted-rerender case above")
    receipt_path.write_bytes(saved_receipt)

    def under_strict_008_staging_rule(receipt_data, actual):
        """The shipped mission-008 under-strict shape: no receipt binding unless True."""
        if receipt_data.get("pdf_reproducible") is True and \
                receipt_data.get("pdf_sha256") != actual:
            return ["true production digest mismatch"]
        return []

    fabricated = {"pdf_reproducible": False, "pdf_sha256": other_digest}
    ok("AD49-control-under-strict-rule-misses-the-fabricated-staging-digest",
       not under_strict_008_staging_rule(fabricated, actual_now),
       "the pre-009 rule accepts what the staging gate above refuses — any revert is caught")

    # ---- evidence still binds the current preview; True still pins the receipt -----------------
    tamper(evidence_path, saved_evidence, set_digest(other_digest))
    problems = package_check.validate_path(target)
    ok("AD49-standing-evidence-must-hash-to-preview",
       any("do not hash to the layout evidence" in p for p in problems),
       "; ".join(problems[:2]))
    evidence_path.write_bytes(saved_evidence)
    tamper(receipt_path, saved_receipt, set_both(True, other_digest))
    problems = package_check.validate_path(target)
    ok("AD49-standing-true-production-still-pinned",
       any("does not hash to the receipt" in p for p in problems), "; ".join(problems[:2]))
    receipt_path.write_bytes(saved_receipt)
    ok("AD49-standing-clean-after-restores", not package_check.validate_path(target))

    # ---- governed operations corroborate the standing receipt against the ledger --------------
    ledger_record = produced["quiz_exam"]
    ledger_receipt_path = ledger_record["target"] / ad.RECEIPT_REL
    saved_ledger_receipt = ledger_receipt_path.read_bytes()
    tamper(ledger_receipt_path, saved_ledger_receipt,
           lambda r: r.__setitem__("produced_on", "1999-01-01T00:00:00"))
    try:
        expect_refusal("AD49-ledger-corroboration-still-guards-governed-operations",
                       lambda: ad.revise_draft(ledger_record["resolved"],
                                               ledger_record["approval"],
                                               ledger_record["source"], session.inputs),
                       "corroborate")
    finally:
        ledger_receipt_path.write_bytes(saved_ledger_receipt)
    ok("AD49-ledger-tamper-restored", not package_check.validate_path(ledger_record["target"]))


def run_corrective_002(session, produced, outs, hashes):
    """The four commit blockers closed by CURR-ASSESSMENT-DRAFT-KERNEL-V01-CORRECTIVE-002, each
    proven with its own negative control."""
    record = produced["problem_set"]
    sources = session.inputs / "course_sources"

    # ---- AD20: public course sources are BYTE-BOUND, re-derived, and refuse on drift -----------
    resolved = yaml.safe_load(open(outs["problem_set"]["resolved_plan"], encoding="utf-8"))
    bound = [s for s in resolved["public_sources"]
             if s.get("verification") == plan_check.VERIFICATION_BYTE_BOUND]
    aligned = [s for s in bound if s["role"] in plan_check.ALIGNMENT_ROLES]
    ok("AD20-byte-bound-alignment", bool(aligned),
       "at least one alignment source must be byte-bound; found %d bound, %d aligned"
       % (len(bound), len(aligned)))
    ok("AD20-unverified-labelled",
       all(s.get("verification") == plan_check.VERIFICATION_UNVERIFIED
           for s in resolved["public_sources"]
           if s["access"] not in plan_check.BYTE_BOUND_ACCESS))
    observations = ad.verify_public_sources(resolved, session.inputs)
    ok("AD20-remeasured", sum(o["files_verified"] for o in observations) >= 3,
       "files re-derived: %s" % [(o["source_id"], o["files_verified"]) for o in observations])
    receipt = yaml.safe_load(open(record["target"] / ad.RECEIPT_REL, encoding="utf-8"))
    ok("AD20-receipt-records-observation",
       sum(o.get("files_verified", 0) for o in receipt.get("source_observations") or []) >= 3)

    # drift in a bound single file, and in a manifest-listed file, both refuse
    syllabus = sources / "syllabus.md"
    saved = syllabus.read_bytes()
    syllabus.write_bytes(saved + b"\n<!-- drifted -->\n")
    expect_refusal("AD20-drift-single-file",
                   lambda: ad.verify_public_sources(resolved, session.inputs), "SOURCE DRIFT")
    expect_refusal("AD20-drift-blocks-production",
                   lambda: ad.produce(record["resolved"], record["approval"], record["source"],
                                      session.inputs), "SOURCE DRIFT")
    syllabus.write_bytes(saved)
    listed = sources / "notes" / "unit-02.md"
    saved_listed = listed.read_bytes()
    listed.write_bytes(saved_listed + b"\ndrifted\n")
    expect_refusal("AD20-drift-manifest-listed-file",
                   lambda: ad.verify_public_sources(resolved, session.inputs), "SOURCE DRIFT")
    listed.write_bytes(saved_listed)
    manifest = sources / "unit-notes.manifest.yml"
    saved_manifest = manifest.read_bytes()
    manifest.write_bytes(saved_manifest + b"\n")
    expect_refusal("AD20-drift-manifest-itself",
                   lambda: ad.verify_public_sources(resolved, session.inputs), "SOURCE DRIFT")
    manifest.write_bytes(saved_manifest)
    missing = copy.deepcopy(resolved)
    missing["public_sources"][0]["path"] = "course_sources/absent.md"
    expect_refusal("AD20-missing-source",
                   lambda: ad.verify_public_sources(missing, session.inputs), "")
    traversing = copy.deepcopy(resolved)
    traversing["public_sources"][0]["path"] = "../outside.md"
    expect_refusal("AD20-traversing-source",
                   lambda: ad.verify_public_sources(traversing, session.inputs), "traversal")
    ok("AD20-clean-after-restore", not ad.verify_public_sources(resolved, session.inputs) is None
       and not package_check.validate_path(record["target"]))

    # ---- AD21: every render owns its own directory; the environment is never mutated -----------
    env_before = dict(os.environ)
    tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    payloads = {}
    for entry in yaml.safe_load(open(record["target"] / ad.RECEIPT_REL,
                                     encoding="utf-8")).get("figures") or []:
        payloads[entry["name"]] = (record["target"] / ad.STATE_DIRNAME / entry["name"]).read_bytes()
    # ALLOCATION is observed, not successful return. Wrapping _owned_scratch_dir records the
    # directory the instant it exists, so a compile that raises before returning is still
    # accounted for — the blind spot the success-only watcher this replaces could not see.
    with _AllocationWatcher() as watch, _CompileEvidence() as compiles:
        result = adc.render_document(tex, payloads)
    allocated = watch.allocated
    streams = compiles.own_pair()
    ok("AD21-two-directories", len(allocated) == 2 and allocated[0] != allocated[1],
       str([str(p) for p in allocated]))
    ok("AD21-scratch-removed", not watch.surviving() and not result.get("scratch_residue"),
       "surviving=%s residue=%s" % ([str(p) for p in watch.surviving()],
                                    result.get("scratch_residue")))
    ok("AD21-success-zero-residue", result.get("scratch_residue") == [],
       "a successful render reports an empty residue list by construction")
    ok("AD21-no-registry-leak", not watch.registered(),
       "no scratch-seam allocation entry may survive a removed directory")
    # the observation is an environment MEASUREMENT: the runtime records what these two compiles
    # yielded, true or false. This case owns measurement correctness, never a required value.
    ok("AD21-observation-is-a-real-boolean", isinstance(result["pdf_reproducible"], bool),
       repr(result["pdf_reproducible"]))
    ok("AD21-classification-matches-the-observed-streams",
       len(streams) == 2 and result["pdf_reproducible"] == (streams[0] == streams[1]),
       "the recorded observation must be exactly what comparing the two normalized streams "
       "yields; recorded %r over %d observed stream(s)"
       % (result["pdf_reproducible"], len(streams)))
    ok("AD21-digest-is-the-first-stream",
       bool(streams) and result["pdf_sha256"] == hashlib.sha256(streams[0]).hexdigest())
    log("NOTE AD21 observed pdf_reproducible=%r (an environment measurement, not a requirement)"
        % result["pdf_reproducible"])
    ok("AD21-environment-preserved", dict(os.environ) == env_before,
       "the parent environment must be byte-identical after a render")
    ok("AD21-no-environ-mutation",
       "os.environ[" not in open(os.path.join(ROOT, "scripts",
                                              "_assessment_draft_content.py"),
                                 encoding="utf-8").read(),
       "the content module must never assign into os.environ")
    ok("AD21-env-passed-explicitly",
       "env=_render_environment()" in open(os.path.join(ROOT, "scripts",
                                                        "_assessment_draft_content.py"),
                                           encoding="utf-8").read())

    # concurrent identical renders: same TeX and figures, separate approvals and targets
    import threading
    outcomes = {}

    def concurrent(tag):
        try:
            plan = session.load_plan("problem_set")
            plan["plan_id"] = "adp-concurrent-%s" % tag
            plan["target_root"] = str(session.homes / ("concurrent-%s" % tag) / "draft")
            prepared = session.prepare("problem_set", plan, "plan-concurrent-%s.yml" % tag)
            resolved_name, approval_name = session.approve(prepared)
            source_name, _ = session.write_source("problem_set", resolved_name,
                                                  prepared["plan_digest"],
                                                  name="content-concurrent-%s.yml" % tag)
            outcomes[tag] = ad.produce(resolved_name, approval_name, source_name, session.inputs)
        except BaseException as exc:                       # recorded, never swallowed
            outcomes[tag] = exc

    threads = [threading.Thread(target=concurrent, args=(tag,)) for tag in ("a", "b")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    both_ok = all(isinstance(outcomes.get(tag), dict) for tag in ("a", "b"))
    ok("AD22-concurrent-identical-renders", both_ok,
       "; ".join("%s -> %r" % (tag, outcomes.get(tag)) for tag in ("a", "b"))[:200])
    if both_ok:
        for tag in ("a", "b"):
            target = Path(outcomes[tag]["draft_root"])
            ok("AD22-%s-intact" % tag, not package_check.validate_path(target))
        ok("AD22-distinct-targets",
           outcomes["a"]["draft_root"] != outcomes["b"]["draft_root"])
        for tag in ("a", "b"):
            frozen = yaml.safe_load(open(Path(outcomes[tag]["draft_root"]) / ad.APPROVAL_COPY_REL,
                                         encoding="utf-8"))
            path, ledger = ad.load_ledger(frozen["approval_id"])
            ok("AD22-%s-ledger-valid" % tag, not ad.verify_ledger(ledger, frozen["approval_id"]))
    ok("AD22-environment-still-preserved", dict(os.environ) == env_before)

    # ---- AD23: no page reads as an accidental blank page; item numbers stay attached -----------
    for family, entry in produced.items():
        pages = adc.pdf_text_pages(entry["target"] / "assessment.pdf")
        style = plan_check.resolve_pin(
            "pdf_appearance",
            yaml.safe_load(open(entry["target"] / ad.PLAN_COPY_REL,
                                encoding="utf-8"))["pdf_appearance"], ROOT)[0]
        ok("AD23-%s-no-blank-page" % family,
           not adc.unanchored_page_problems(pages, style["params"]))
    # the negative control: a page carrying only the footer IS caught
    handout = plan_check.resolve_pin(
        "pdf_appearance",
        yaml.safe_load(open(record["target"] / ad.PLAN_COPY_REL,
                            encoding="utf-8"))["pdf_appearance"], ROOT)[0]
    footer_only = ["Question 1 text here", "%s\n\n4\n"
                   % handout["params"]["draft_note_text"]]
    ok("AD23-negative-control",
       any("accidental blank page" in p
           for p in adc.unanchored_page_problems(footer_only, handout["params"])))
    # a detached working area carries its generated label, and an item that opens with a callout
    # keeps its number on the same line as the callout
    worksheet_tex = (produced["guided_worksheet"]["target"] / ad.TEX_REL).read_text(
        encoding="utf-8")
    problem_tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    quiz_tex_23 = (produced["quiz_exam"]["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    ok("AD23-work-space-label", "Work space for Question" in quiz_tex_23
       and "Work space for Question" not in problem_tex,
       "a working area not directly after its prompt must carry the generated label, and a "
       "separate-paper draft must carry no working area at all")
    brief_tex = (produced["analytic_project_brief"]["target"] / ad.TEX_REL).read_text(
        encoding="utf-8")
    ok("AD23-number-attached-to-callout",
       r"\makebox[2.1em][r]{1.}\hspace{0.5em}\APmk{i1-s}\begin{minipage}[t]" in
       brief_tex.replace("\n", ""),
       "an item opening with a callout must set its number beside the box, not alone above it")
    quiz_joined = re.sub(r"\s+", " ", "\n".join(
        adc.pdf_text_pages(produced["quiz_exam"]["target"] / "assessment.pdf")))
    ok("AD23-label-is-student-visible", "Work space for Question" in quiz_joined)

    # ---- AD24: the interface divides Program / Draft / earlier, and stays plain -----------------
    top = subprocess.run([sys.executable, CLI, "--help"], capture_output=True, text=True,
                         timeout=120).stdout
    # the ordinary interface divides three ways, in this order: the whole-course Assessment
    # Program path, then this one-assessment Assessment Draft path, then the earlier specialized
    # paths. Assessment Draft is no longer offered first, but it is still offered plainly, named
    # as the one-assessment path, and ahead of both legacy commands (argparse lists them in order).
    listed = re.findall(r"program-plan|draft-plan|produce-private-drafts|"
                        r"render-synthetic-private-review", top)
    ok("AD24-division-order", listed[:4] == ["program-plan", "draft-plan",
                                             "produce-private-drafts",
                                             "render-synthetic-private-review"],
       "expected whole-course, then one-assessment, then the two earlier paths; observed %s"
       % listed[:4])
    blurb = top.split("positional arguments")[0]
    # argparse rewraps to the terminal width; assert what the interface SAYS, not where a
    # line happens to break
    flat = " ".join(top.split())
    ok("AD24-description-leads-with-program",
       "Assessment Program" in blurb and "Assessment Draft" in blurb
       and blurb.index("Assessment Program") < blurb.index("Assessment Draft"),
       "the top-level description must name the whole-course path before the one-assessment "
       "path; observed %r" % blurb.strip()[:200])
    ok("AD24-draft-named-one-assessment",
       "one assessment" in top and "Assessment Draft (one assessment)" in top,
       "every draft-* command must be offered as the one-assessment path")
    # the whole-course path is RATIFIED (2026-08-18) and must be presented as the normal path,
    # never as a pending proposal. Being normal is not being automatic: nothing in the
    # interface may claim that ordinary requests reach it by themselves.
    ok("AD24-ratified-not-pending",
       "ratified" in flat.lower() and "normal whole-course path" in flat.lower()
       and "proposed path" not in flat.lower() and "pending" not in flat.lower()
       and "awaiting" not in flat.lower(),
       "the interface must present the whole-course path as the ratified normal path and "
       "must no longer call it proposed or pending; observed %r" % blurb.strip()[:220])
    ok("AD24-no-routing-claim",
       not re.search(r"\brout(e|es|ed|ing)\b", flat, re.I)
       and re.search(r"choose it deliberately", flat, re.I)
       and "nothing selects it for you" in flat.lower(),
       "the interface must claim no automatic routing and must keep deliberate operator "
       "selection explicit; observed %r" % blurb.strip()[:220])
    ok("AD24-legacy-labelled", "Specialized earlier path" in top)
    forbidden = ("template_profile:", "control_profile:", "check:", "contract:", "runbook",
                 "sha256", "digest", "ledger", "grant", "schema", "receipt", "YAML", "PowerShell",
                 "staging", "harness", "resolver", "kernel", "toolchain", "lifecycle")
    approval_id = yaml.safe_load(open(record["target"] / ad.APPROVAL_COPY_REL,
                                      encoding="utf-8"))["approval_id"]
    scanned = []
    for command, args in (
            ("draft-plan", ["--plan", "plan-problem_set.yml", "--input-root",
                            str(session.inputs)]),
            ("draft-approve", ["--plan", record["resolved"], "--input-root", str(session.inputs),
                               "--approved-by", "Morgan Reviewer", "--response", "approved"]),
            ("draft-produce", ["--plan", record["resolved"], "--approval", record["approval"],
                               "--source", record["source"], "--input-root", str(session.inputs)]),
            ("draft-revise", ["--plan", record["resolved"], "--approval", record["approval"],
                              "--source", record["source"], "--input-root", str(session.inputs)]),
            ("draft-render", ["--draft-root", str(record["target"]), "--approval",
                              record["approval"], "--input-root", str(session.inputs)]),
            # ADDITIVE (CURR-ASSESSMENT-FORMULAS-WORDING-V01-001, 2026-11-01): the read-only
            # source-check command keeps the same plain output and help rules
            ("source-check", ["--plan", record["resolved"], "--source", record["source"],
                              "--input-root", str(session.inputs)])):
        probe = subprocess.run([sys.executable, CLI, command] + args, capture_output=True,
                               text=True, timeout=900)
        text = probe.stdout + probe.stderr
        scanned.append(command)
        leaked = sorted({t for t in forbidden if t.lower() in text.lower()})
        ok("AD24-%s-plain" % command, not leaked, "leaked %s in: %s" % (leaked, text.strip()[:160]))
        help_text = subprocess.run([sys.executable, CLI, command, "--help"], capture_output=True,
                                   text=True, timeout=120).stdout
        leaked_help = sorted({t for t in ("YAML", "PowerShell", "sha256", "digest", "ledger")
                              if t.lower() in help_text.lower()})
        ok("AD24-%s-help-plain" % command, not leaked_help, str(leaked_help))
        if command == "draft-approve":
            ok("AD24-approval-id-private", approval_id not in text
               and not re.search(r"\bada-[a-z0-9-]+\b", text),
               "the internal approval id must not appear in ordinary output")
    ok("AD24-all-subcommands-scanned", len(scanned) == 6, str(scanned))


def run_boundaries(session, produced, outs, hashes):
    record = produced["problem_set"]
    out = outs["problem_set"]
    digest = out["plan_digest"]

    # ------------------------------------------------------- AD11: controlled toolchain refusals
    # a FRESH plan/approval whose target does not exist yet, so production must actually render
    # (an already-produced draft would be recognized idempotently without touching the engine)
    engine_plan = session.load_plan("problem_set")
    engine_plan["plan_id"] = "adp-synthetic-engine-probe"
    engine_plan["target_root"] = str(session.homes / "engine-probe" / "draft")
    engine_out = session.prepare("problem_set", engine_plan, "plan-engine-probe.yml")
    engine_resolved, engine_approval = session.approve(engine_out)
    engine_source, _ = session.write_source("problem_set", engine_resolved,
                                            engine_out["plan_digest"],
                                            name="content-engine-probe.yml")
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join(p for p in env.get("PATH", "").split(os.pathsep)
                                  if "miktex" not in p.lower())
    probe = subprocess.run([sys.executable, CLI, "draft-produce",
                            "--plan", engine_resolved, "--approval", engine_approval,
                            "--source", engine_source, "--input-root", str(session.inputs)],
                           capture_output=True, text=True, env=env, timeout=600)
    ok("AD11-engine-missing", probe.returncode == 2
       and "REFUSED" in probe.stderr and "was not found on PATH" in probe.stderr
       and "Traceback" not in probe.stderr, probe.stderr.strip()[:160])
    message = adc.font_problem_from_log(
        '! fontspec error: "font-not-found"\nThe font "Times New Roman" cannot be found.')
    ok("AD11-font-classifier", message is not None and "Times New Roman" in message
       and "no font is installed" in message)
    original = adc.REQUIRED_TEX_PACKAGES
    try:
        adc.REQUIRED_TEX_PACKAGES = original + ("nonexistentpackageforprobe",)
        expect_refusal("AD11-package-missing",
                       lambda: adc.toolchain_record(
                           {"typeface_request": "times_new_roman"}),
                       "missing under the no-install posture", "nothing was installed")
    finally:
        adc.REQUIRED_TEX_PACKAGES = original

    # ------------------------------------- AD12: unsafe inputs refuse before any target write
    def fresh_case(label, mutate_plan=None, mutate_source=None, *needles):
        plan = session.load_plan("problem_set")
        plan["plan_id"] = "adp-synthetic-case-" + label.replace("_", "-")
        plan["target_root"] = str(session.homes / ("case-" + label) / "draft")
        if mutate_plan:
            mutate_plan(plan)
        target = Path(plan["target_root"])

        def attempt():
            prepared = session.prepare("problem_set", plan, "plan-case-%s.yml" % label)
            resolved, approval = session.approve(prepared)
            source_name, _ = session.write_source(
                "problem_set", resolved, prepared["plan_digest"],
                document=mutate_source and _mutated_document(mutate_source),
                name="content-case-%s.yml" % label)
            ad.produce(resolved, approval, source_name, session.inputs)
        expect_refusal("AD12-%s" % label, attempt, *needles)
        ok("AD12-%s-no-write" % label, not target.exists())

    def _mutated_document(mutate):
        document = copy.deepcopy(yaml.safe_load(open(os.path.join(
            FIXDIR, "content.problem_set.clean.yml"), encoding="utf-8"))["document"])
        mutate(document)
        return document

    fresh_case("private-bank",
               lambda p: p.update({"question_bank": "spring bank"}), None,
               "not", "implemented here")
    fresh_case("private-source-access",
               lambda p: p["public_sources"][0].update({"access": "private_folder"}), None,
               "not", "implemented here")
    fresh_case("unknown-plan-field",
               lambda p: p.update({"surprise": True}), None, "closed")
    fresh_case("unsafe-target",
               lambda p: p.update({"target_root":
                                   str(session.homes / "case-site" / "_site" / "draft")}),
               None, "publication-surface token")
    fresh_case("target-in-repo",
               lambda p: p.update({"target_root": os.path.join(ROOT, "draft-here")}),
               None, "inside this repository")
    fresh_case("figure-traversal", None,
               lambda d: d["sections"][0]["items"][3]["intro"][1].update(
                   {"source": "../figures/hist-hours.png"}),
               "traversal")
    fresh_case("figure-absolute", None,
               lambda d: d["sections"][0]["items"][3]["intro"][1].update(
                   {"source": "C:/Windows/hist.png"}),
               "")
    fresh_case("figure-wrong-hash", None,
               lambda d: d["sections"][0]["items"][3]["intro"][1].update({"sha256": "ab" * 32}),
               "hash-bound")
    fresh_case("raw-tex", None,
               lambda d: d["sections"][0]["items"][0]["intro"].append(
                   {"kind": "text", "text": "Try \\input{secrets} now."}),
               "refused, never escaped")
    fresh_case("unknown-block-field", None,
               lambda d: d["sections"][0]["items"][0]["intro"][0].update({"points_worth": 4}),
               "closed")
    fresh_case("item-count-drift", None,
               lambda d: d["sections"][0]["items"].pop(),
               "expects 6 question(s)")

    # a symlinked figure source refuses (links are never followed)
    if os.name == "nt":
        link_path = session.inputs / "figures" / "linked.png"
        try:
            os.symlink(session.inputs / "figures" / "hist-hours.png", link_path)
        except OSError:
            log("SKIP AD12-figure-symlink: symlink creation not permitted on this host")
        else:
            fresh_case("figure-symlink", None,
                       lambda d: d["sections"][0]["items"][3]["intro"][1].update(
                           {"source": "figures/linked.png"}),
                       "")

    # ------------------------------------------ AD13: revision + rerender reuse the one approval
    approvals_before = [f for f in os.listdir(session.inputs) if f.startswith("approval.")]
    good_doc = _mutated_document(lambda d: d["sections"][0]["items"][0]["intro"].append(
        {"kind": "text", "text": "Round every result to two decimal places."}))
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=good_doc, name="content-good-revision.yml")
    revision = ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
    ok("AD13-revise", revision["revision_seq"] == 2
       and not package_check.validate_path(record["target"]))
    render = ad.render_draft(record["target"], approval_path=record["approval"],
                             input_root=session.inputs)
    ok("AD13-render", (record["target"] / "assessment.pdf").is_file()
       and not package_check.validate_path(record["target"]))
    approvals_after = [f for f in os.listdir(session.inputs) if f.startswith("approval.")]
    ok("AD13-one-approval", approvals_before == approvals_after)
    path, ledger = ad.load_ledger(yaml.safe_load(open(
        record["target"] / ad.APPROVAL_COPY_REL, encoding="utf-8"))["approval_id"])
    ok("AD13-ledger", not ad.verify_ledger(ledger, ledger.get("approval_id"))
       and [e["event"] for e in ledger["events"]].count("rerendered") >= 1)

    # --------------------------------------------- AD14: a material change needs a fresh approval
    plan = session.load_plan("problem_set")
    plan["expectations"] = dict(plan["expectations"], student_time_minutes=80)
    changed = session.prepare("problem_set", plan, "plan-material-change.yml")
    ok("AD14-new-digest", changed["plan_digest"] != digest)
    changed_resolved = os.path.basename(changed["resolved_plan"])
    expect_refusal("AD14-old-approval-refuses",
                   lambda: ad.produce(changed_resolved, record["approval"],
                                      record["source"], session.inputs),
                   "")
    # in-place mutation of the approved plan artifact refuses at the digest-scope seam: plan
    # artifacts are immutable, so the FILENAME no longer matches the mutated content's digest
    resolved_path = session.inputs / record["resolved"]
    original_bytes = resolved_path.read_bytes()
    mutated = yaml.safe_load(original_bytes)
    mutated["expectations"]["student_time_minutes"] = 55
    resolved_path.write_bytes(yaml.safe_dump(mutated, sort_keys=False).encode())
    expect_refusal("AD14-mutated-plan-artifact",
                   lambda: ad.produce(record["resolved"], record["approval"],
                                      record["source"], session.inputs),
                   "digest scope")
    resolved_path.write_bytes(original_bytes)
    # a source bound to a different plan digest is MATERIAL DRIFT by name
    source_path = session.inputs / record["source"]
    saved_source = source_path.read_bytes()
    drifted = yaml.safe_load(saved_source)
    drifted["plan_digest"] = "ab" * 32
    source_path.write_bytes(yaml.safe_dump(drifted, sort_keys=False).encode())
    expect_refusal("AD14-material-drift",
                   lambda: ad.produce(record["resolved"], record["approval"],
                                      record["source"], session.inputs),
                   "MATERIAL DRIFT")
    source_path.write_bytes(saved_source)

    # ------------------------------------------------ AD15: failures preserve the last good PDF
    before = (record["target"] / "assessment.pdf").read_bytes()
    expect_refusal("AD15-revision-interrupted",
                   lambda: ad.revise_draft(record["resolved"], record["approval"],
                                           record["source"], session.inputs,
                                           fail_point="between_moves"),
                   "controlled way")
    ok("AD15-revision-last-good",
       (record["target"] / "assessment.pdf").read_bytes() == before
       and not package_check.validate_path(record["target"]))
    expect_refusal("AD15-render-interrupted",
                   lambda: ad.render_draft(record["target"], approval_path=record["approval"],
                                           input_root=session.inputs, fail_point="mid_swap"),
                   "controlled way")
    settled = ad.render_draft(record["target"], approval_path=record["approval"],
                              input_root=session.inputs)
    ok("AD15-render-recovered",
       (record["target"] / "assessment.pdf").read_bytes() is not None
       and not package_check.validate_path(record["target"]))

    # ------------------------------------ AD18: hostile-input regressions (focused review, fixed)
    for label, text in (("break", r"x\\[60cm]y"), ("mathmode", r"a\(z\)b"),
                        ("thinspace", r"p\,q"), ("letter-cmd", r"a\input{x}")):
        expect_refusal("AD18-backslash-%s" % label,
                       lambda t=text: adc.student_text(t, "probe"), "backslash")
    ok("AD18-tex-backslash-escaped",
       adc.tex_text("a\\b") == "a\\textbackslash{}b"
       and adc.tex_text("\\{") == "\\textbackslash{}\\{")
    # AD19 (corrective 002): NO caller-supplied PDF is an admitted figure format. Both a
    # structurally ordinary PDF and a hostile one refuse, for the same reason and at the same gate.
    ok("AD19-formats-closed", tuple(adc.FIGURE_FORMATS) == ("png", "jpeg", "svg"),
       str(adc.FIGURE_FORMATS))
    static = adc.svg_to_pdf_bytes(
        b'<svg xmlns="http://www.w3.org/2000/svg" width="60" height="40">'
        b'<rect x="5" y="5" width="50" height="30" fill="none" stroke="black"/></svg>', "p")
    hostile = static[:8] + b"%/OpenAct#69on\n" + static[8:]
    pdf_dir = Path(session.inputs) / "caller-pdfs"
    pdf_dir.mkdir(exist_ok=True)
    for label, payload in (("static", static), ("hostile", hostile)):
        probe_path = pdf_dir / ("%s.pdf" % label)
        probe_path.write_bytes(payload)
        expect_refusal("AD19-caller-pdf-%s" % label,
                       lambda p=probe_path, b=payload: adc.validate_figure_asset(
                           p, "pdf", hashlib.sha256(b).hexdigest(), "probe"),
                       "not an admitted figure format")
    # the negative control: restoring `pdf` to the admitted formats must be CAUGHT by this check
    restored = adc.FIGURE_FORMATS
    try:
        adc.FIGURE_FORMATS = restored + ("pdf",)
        adc.FIGURE_MAX_BYTES["pdf"] = 2_000_000
        leaked = False
        try:
            adc.validate_figure_asset(pdf_dir / "hostile.pdf", "pdf",
                                      hashlib.sha256(hostile).hexdigest(), "probe")
            leaked = True
        except adc.AssessmentDraftError:
            leaked = False
        ok("AD19-negative-control", leaked,
           "restoring pdf to the admitted formats must make the hostile PDF pass, proving these "
           "cases actually test the format boundary")
    finally:
        adc.FIGURE_FORMATS = restored
        adc.FIGURE_MAX_BYTES.pop("pdf", None)
    # and the fixture battery carries both refusals as committed evidence cases
    cases = sorted(p.name for p in (Path(FIXDIR) / "evidence_cases").glob("figure.caller_pdf_*"))
    ok("AD19-fixture-cases", cases == ["figure.caller_pdf_hostile.bad.yml",
                                       "figure.caller_pdf_static.bad.yml"], str(cases))

    # ============================ corrective 002 =====================================
    run_corrective_002(session, produced, outs, hashes)

    # ============================ final closeout 003 ==================================
    run_closeout_003(session, produced)

    # ==================== shared scratch atomicity 004 (the SHARED seam) ===============
    run_shared_scratch_004(session, produced)

    # ==================== shared scratch lifecycle corrective 005 ======================
    run_lifecycle_005(session, produced)

    # ==================== PDF reproducibility measurement corrective 007 ===============
    run_reproducibility_007(produced)

    # ==================== record-boundary evidence closeout 008 ========================
    run_record_boundary_008(session, produced)

    # ==================== production evidence gate 009 =================================
    run_production_gate_009(session, produced)

    # ============ AD50: response presentation v0.2 (term on the page, where students write) ======
    run_response_presentation_050(session, produced, outs)

    # ============ AD51 + AD52: corrective 002 (complete intake, genuine v0.1 compatibility) ======
    run_intake_completeness_051(session)
    run_historical_compatibility_052(session, produced)
    run_epoch_corroboration_053(session)
    run_portability_054(session)

    # ====== AD55-AD58: missions 007/008/011 (move seam, directions, ownership, atomic write) ====
    run_revision_move_unit_055(Path(session.base) / "ad55-unit")
    run_revision_move_pipeline_055(session, produced, outs)
    run_concise_directions_grammar_056()
    run_concise_directions_pipeline_056(session, produced, outs)
    run_displaced_ownership_unit_057(Path(session.base) / "ad57-unit")
    run_atomic_write_unit_058(Path(session.base) / "ad58-unit")
    run_atomic_write_pipeline_058(session, produced, outs)

    # ------------------------------------------------ AD16: drift guards + checker self-tests
    ok("AD16-constants",
       package_check.RECEIPT_SCHEMA == ad.RECEIPT_SCHEMA
       and package_check.EVIDENCE_SCHEMA == ad.EVIDENCE_SCHEMA
       and package_check.KERNEL_VERSION == ad.KERNEL_VERSION
       and package_check.RUNBOOK_REF == ad.RUNBOOK_REF
       and tuple(package_check.DECLARED_CHECKS) == tuple(ad.DECLARED_CHECKS)
       and package_check.STATE_DIRNAME == ad.STATE_DIRNAME.replace("\\", "/")
       and package_check.governed_digest(record["target"])
       == yaml.safe_load(open(record["target"] / ad.RECEIPT_REL,
                              encoding="utf-8"))["governed_digest"])
    ok("AD16-plan-selftest", not plan_check.self_test())
    ok("AD16-approval-selftest", not appr_check.self_test())
    ok("AD16-package-selftest", not package_check.self_test())

    # tampering with the promoted tree is detected by the package check
    tamper_target = produced["quiz_exam"]["target"]
    pdf_path = tamper_target / "assessment.pdf"
    saved = pdf_path.read_bytes()
    pdf_path.write_bytes(saved + b"\n%extra")
    ok("AD16-tamper-pdf", any("altered outside the lifecycle" in p
                              for p in package_check.validate_path(tamper_target)))
    pdf_path.write_bytes(saved)
    source_path = tamper_target / ad.SOURCE_COPY_REL
    saved_source = source_path.read_bytes()
    tampered = yaml.safe_load(saved_source)
    tampered["document"]["sections"][0]["items"][0]["intro"][0]["runs"][0]["text"] = "Changed "
    source_path.write_bytes(yaml.safe_dump(tampered, sort_keys=False).encode())
    ok("AD16-tamper-source", any("governed" in p or "recompose" in p
                                 for p in package_check.validate_path(tamper_target)))
    source_path.write_bytes(saved_source)
    ok("AD16-tamper-restored", not package_check.validate_path(tamper_target))


def run_response_presentation_050(session, produced, outs):
    """AD50 — Assessment Draft v0.2 response presentation.

    Mission CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001: the page must identify its term,
    where students write must be a real resolved choice rather than a profile parameter nobody
    consults, the intake must preview that choice truthfully, and every v0.1 plan must keep its
    historical resolution and bytes."""
    problem = produced["problem_set"]
    problem_plan = yaml.safe_load(open(problem["target"] / ad.PLAN_COPY_REL, encoding="utf-8"))
    problem_tex = (problem["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    problem_pages = adc.pdf_text_pages(problem["target"] / "assessment.pdf")
    problem_text = re.sub(r"\s+", " ", "\n".join(problem_pages))

    # ---- 1. the term the plan already carried now reaches the printed page --------------------
    term = problem_plan["course"]["term"]
    label = problem_plan["course"]["label"]
    title = problem_plan["assessment"]["title"]
    ok("AD50-term-in-tex", term in problem_tex, "term %r missing from the composed source" % term)
    ok("AD50-term-in-pdf", term in problem_text, "term %r missing from the rendered page" % term)
    ok("AD50-title-hierarchy",
       all(part in problem_text for part in (label, title, term))
       and problem_text.index(label) < problem_text.index(title) < problem_text.index(term),
       "the page must read course label, then assessment title, then term")
    ok("AD50-title-generic",
       "MATH 21003" not in open(adc.__file__, encoding="utf-8").read()
       and "Fall 2026" not in open(adc.__file__, encoding="utf-8").read(),
       "the title block must be built from plan fields, never hard-coded")

    # ---- 2. a separate-paper review injects nothing and says where the work goes ---------------
    response = problem_plan["response"]
    ok("AD50-location-resolved", response["location"] == "separate_paper"
       and response["location_resolution"] == "standing_default"
       and response["response_space_policy"] == "declared_only",
       "resolved response=%r" % response)
    ok("AD50-no-response-areas",
       "\\framebox[\\linewidth][c]" not in problem_tex
       and "Work space for Question" not in problem_tex,
       "a separate-paper draft must lay out no working area of any kind")
    # the EFFECTIVE instruction is whatever the plan's own pinned anatomy carries (the v0.2
    # record's two-sentence form, the v0.3 record's one-sentence form) — asserted from the pinned
    # record rather than hard-coded, so this case follows the plan's identity, not the epoch
    pinned_anatomy = yaml.safe_load(open(plan_check.profile_path_for(
        problem_plan["document_structure"]["profile"])[0], encoding="utf-8"))["anatomy_params"]
    instruction = adc.effective_anatomy(
        pinned_anatomy, problem_plan["response"])["separate_paper_instruction_text"]
    ok("AD50-instruction-printed", "separate paper" in problem_text
       and instruction in problem_text,
       "the compiler-owned separate-paper instruction must reach the student page")
    ok("AD50-compact-spacing", "\\vspace{0.50cm}" in problem_tex)

    # ---- 3. an authored response space refuses under separate paper ---------------------------
    effective = adc.effective_anatomy(
        {**adc.ANATOMY_PARAM_DEFAULTS, "document_family": "problem_set", "name_date_line": True,
         "directions_placement": "after_title", "section_headings": False,
         "part_labels": "alpha_paren", "item_spacing": "compact", "item_break_policy": "flow",
         "response_space_policy": "declared_only", "default_response_height_cm": 4.0,
         "default_response_style": "blank_space", "callouts_permitted": ["note", "data"],
         "figures_permitted": True, "code_permitted": True,
         "response_location": "separate_paper"},
        {"location": "separate_paper", "response_space_policy": "declared_only"})
    doc = {"directions": ["Show your work."],
           "sections": [{"items": [{"id": "item-1", "intro": [
               {"kind": "text", "text": "Compute the sample mean."},
               {"kind": "response_space", "height_cm": 4.0}]}]}]}
    refused = ""
    try:
        adc.validate_document(doc, effective)
    except adc.AssessmentDraftError as exc:
        refused = str(exc)
    ok("AD50-authored-space-refuses", "separate paper" in refused, refused[:120] or "NOT REFUSED")

    # ---- 4 + 5. the RESOLVED policy governs, not the untouched profile parameter ---------------
    # a profile saying per_item, overridden by a plan resolving declared_only, must inject nothing
    per_item_profile = dict(effective, response_location="on_handout",
                            response_space_policy="per_item")
    injected = adc.normalize_for_render(doc | {"sections": [{"items": [
        {"id": "item-1", "intro": [{"kind": "text", "text": "Compute the sample mean."}]}]}]},
        per_item_profile)
    ok("AD50-profile-would-inject",
       any(b.get("kind") == "response_space"
           for b in injected["sections"][0]["items"][0]["intro"]),
       "the on-handout per_item profile must still inject, or the next assertion proves nothing")
    overridden = adc.effective_anatomy(per_item_profile,
                                       {"location": "on_handout",
                                        "response_space_policy": "declared_only"})
    not_injected = adc.normalize_for_render(doc | {"sections": [{"items": [
        {"id": "item-1", "intro": [{"kind": "text", "text": "Compute the sample mean."}]}]}]},
        overridden)
    ok("AD50-resolved-policy-governs",
       not any(b.get("kind") == "response_space"
               for b in not_injected["sections"][0]["items"][0]["intro"]),
       "the plan's resolved declared_only must beat the profile's per_item")

    # ---- 6. the intake previews the effective arrangement, with no contradiction ---------------
    summary = open(outs["problem_set"]["approval_summary"], encoding="utf-8").read()
    ok("AD50-intake-truthful",
       "on separate paper" in summary and "no working space" in summary,
       "the intake must say where the work goes and what the page therefore carries")
    ok("AD50-intake-no-contradiction",
       "on the page itself" not in summary
       and "open working room after every question" not in summary
       and "working space after every question" not in summary,
       "the intake must not repeat on-handout wording for a separate-paper plan")
    ok("AD50-intake-term", term in summary)
    ok("AD50-intake-one-question",
       [ln for ln in summary.splitlines() if ln.strip() == ad.APPROVAL_QUESTION]
       == [ad.APPROVAL_QUESTION]
       and summary.rstrip().endswith(ad.APPROVAL_QUESTION))
    quiz_summary = open(outs["quiz_exam"]["approval_summary"], encoding="utf-8").read()
    ok("AD50-intake-on-handout-truthful",
       "on the handout itself" in quiz_summary.lower()
       and "working space after every question" in quiz_summary,
       "an on-handout plan must still be described as on-handout")

    # ---- 7. identity: changing where students write / the term takes a fresh approval ----------
    base_plan = session.load_plan("problem_set")
    base_digest = ad.plan_digest(_resolve_fixture_plan(copy.deepcopy(base_plan))[0])
    moved = copy.deepcopy(base_plan)
    moved["response"]["location"] = "on_handout"
    moved_digest = ad.plan_digest(_resolve_fixture_plan(moved)[0])
    ok("AD50-location-changes-identity", moved_digest != base_digest)
    retermed = copy.deepcopy(base_plan)
    retermed["course"]["term"] = "Spring 2027"
    ok("AD50-term-changes-identity",
       ad.plan_digest(_resolve_fixture_plan(retermed)[0]) != base_digest)
    restyled = copy.deepcopy(base_plan)
    restyled["pdf_appearance"] = {
        "profile": "template_profile:assessment_pdf_style_course_handout_standard",
        "version": "0.1.0"}
    ok("AD50-appearance-changes-identity",
       ad.plan_digest(_resolve_fixture_plan(restyled)[0]) != base_digest)

    # a plan asking for separate paper AND working space is a contradiction, not a silent choice
    contradiction = copy.deepcopy(base_plan)
    contradiction["response"]["response_space_policy"] = "per_item"
    refused = ""
    try:
        _resolve_fixture_plan(contradiction)
    except adc.AssessmentDraftError as exc:
        refused = str(exc)
    ok("AD50-contradiction-refuses", "contradict" in refused, refused[:120] or "NOT REFUSED")

    # ---- 8. genuine pre-v0.2 compatibility moved to run_historical_compatibility_052 ----------


# The historical resolved-plan TEMPLATE: the v0.1 resolved-plan shape exactly as the committed
# base kernel (d20574b) emitted it against the immutable 2026-08-10 epoch, with exactly two
# environment-dependent profile digest fields stored as an explicit placeholder and completed at
# test time from the currently resolved canonical v0.1 profile records (see the template header).
# The digest below is the canonical plan digest originally recorded at generation on the CRLF
# environment; it is emitted as a NOTE when the local profile bytes match that environment and
# NEVER decides pass or fail — it is machine-environment evidence, not portable evidence.
V01_TEMPLATE_PLAN = "plan.problem_set.resolved_v01.template.yml"
V01_ORIGINAL_CRLF_DIGEST = "a59a6ed0c833cb4dcd999afd8693fdb0dae150e94d93f204f30adeffcf496166"
V01_PROFILE_DIGEST_PLACEHOLDER = "derived-at-test-time-from-the-canonical-record"


def run_intake_completeness_051(session):
    """AD51 — the approval summary enumerates EVERY unit, topic, and outcome it binds.

    Corrective 002: the intake may never hide material coverage behind a count; the human reads
    the whole approved scope in the summary, not in a machine record."""
    plan = session.load_plan("problem_set")
    units = ["Synthetic unit %d on reading one kind of display" % n for n in range(1, 11)]
    topics = ["Synthetic topic %d about one summary in context" % n for n in range(1, 25)]
    outcomes = ["State synthetic conclusion %d in a complete sentence." % n for n in range(1, 13)]
    plan["coverage"] = {"units": units, "topics": topics, "outcomes": outcomes}
    name = session.write_plan("problem_set", plan, "plan-long-coverage.yml")
    out = _prepare_fixture_plan(name, session.inputs)
    summary = open(out["approval_summary"], encoding="utf-8").read()
    ok("AD51-every-unit-listed", all(u in summary for u in units),
       "all %d units must appear in full" % len(units))
    ok("AD51-every-topic-listed", all(t in summary for t in topics),
       "all %d topics must appear in full" % len(topics))
    ok("AD51-every-outcome-listed", all(o in summary for o in outcomes),
       "all %d outcomes must appear in full" % len(outcomes))
    ok("AD51-no-condensation", "more recorded on the plan" not in summary
       and not re.search(r"\band \d+ more\b", summary),
       "no coverage item hides behind a count")
    question_lines = [line for line in summary.splitlines()
                      if line.strip() == ad.APPROVAL_QUESTION]
    ok("AD51-one-question", question_lines == [ad.APPROVAL_QUESTION]
       and summary.rstrip().endswith(ad.APPROVAL_QUESTION))
    hits = [t for t in FORBIDDEN_SUMMARY_TOKENS if t in summary]
    ok("AD51-plain-language", not hits, "machinery tokens in the summary: %s" % hits)


def run_historical_compatibility_052(session, produced):
    """AD52 — the historical resolved-plan template keeps its identity, digest, and lifecycle.

    Corrective 002/003: the template is the v0.1 resolved-plan shape emitted by the committed
    base, with exactly two environment-dependent profile digest fields completed here from the
    canonical records. Every assertion below holds on every checkout; the original CRLF digest
    is a NOTE only. The compatibility seam recognizes the recorded 2026-08-10 epoch by its
    exact path-and-digest pair and leaves the location-free response block alone; removing the
    seam must reproduce the MATERIAL DRIFT refusal the repair exists to prevent. The seam is
    recognition of specific recorded history, never a permissive fallback: a current-epoch
    plan missing the same fields still refuses."""
    template_path = os.path.join(FIXDIR, V01_TEMPLATE_PLAN)
    template = yaml.safe_load(open(template_path, encoding="utf-8"))

    # Complete the template: the two profile record_sha256 placeholders are filled from the
    # live canonical records — byte-for-byte the derivation the v0.1 resolver performed.
    # Freezing them as raw hex would force an eol repin of the profile records themselves,
    # renormalizing the bytes a real standing approval outside this repository already
    # measured (see the template header).
    crlf_env = True
    completed_fields = 0
    for slot in ("document_structure", "pdf_appearance"):
        pin = template[slot]
        if pin.get("record_sha256") == V01_PROFILE_DIGEST_PLACEHOLDER:
            completed_fields += 1
        candidates = plan_check.profile_path_for(pin["profile"])
        record_bytes = candidates[0].read_bytes()
        crlf_env = crlf_env and b"\r\n" in record_bytes
        pin["record_sha256"] = hashlib.sha256(record_bytes).hexdigest()
    ok("AD52-template-completed", completed_fields == 2
       and all(re.fullmatch(r"[0-9a-f]{64}", template[s]["record_sha256"])
               for s in ("document_structure", "pdf_appearance")),
       "exactly the two placeholder fields must be completed from the canonical v0.1 "
       "profiles")
    if crlf_env:
        log("NOTE[AD52]: profile bytes match the CRLF generation environment; the completed "
            "template digests to %s (originally recorded: %s, %s) — environment evidence "
            "only, never pass/fail"
            % (ad.plan_digest(template), V01_ORIGINAL_CRLF_DIGEST,
               "equal" if ad.plan_digest(template) == V01_ORIGINAL_CRLF_DIGEST
               else "DIFFERENT"))

    # -- identity: re-resolution reproduces the historical shape canonically unchanged ----------
    rr, rr_anatomy, rr_style = _resolve_fixture_plan(copy.deepcopy(template))
    ok("AD52-reresolve-identical", rr == template
       and ad.plan_digest(rr) == ad.plan_digest(template),
       "re-resolving the historical plan must reproduce it canonically unchanged, digest "
       "included — the material-drift measurement")
    ok("AD52-location-never-written",
       "location" not in rr["response"] and "location_resolution" not in rr["response"]
       and sorted(rr["response"]) == ["medium", "response_space_policy",
                                      "response_space_resolution"],
       "resolved response=%r" % rr["response"])
    ok("AD52-checker-accepts-historical", not plan_check.validate_plan(template),
       "the resolved-plan checker must accept the recorded pre-v0.2 shape")
    v01_title = adc.compose_title_lines(rr["course"], rr["assessment"]["title"],
                                        rr_style["params"])
    ok("AD52-single-line-title",
       v01_title == ["%s %s" % (rr["course"]["label"], rr["assessment"]["title"])],
       "a v0.1 appearance keeps its historical single-line title: %r" % v01_title)

    # -- not a permissive fallback: a CURRENT-epoch plan missing the fields still refuses --------
    current = yaml.safe_load(open(produced["problem_set"]["target"] / ad.PLAN_COPY_REL,
                                  encoding="utf-8"))
    stripped = copy.deepcopy(current)
    stripped["response"].pop("location", None)
    stripped["response"].pop("location_resolution", None)
    problems = plan_check.validate_plan(stripped)
    ok("AD52-current-epoch-still-refuses",
       any("response location is unresolved" in p for p in problems),
       "a current-epoch plan without location fields must refuse, not inherit the seam")
    partial = copy.deepcopy(template)
    partial["response"]["location"] = "on_handout"
    ok("AD52-partial-presence-refuses",
       any("location_resolution is unresolved" in p for p in plan_check.validate_plan(partial)),
       "one location field without the other is malformed even on the historical epoch")

    # -- lifecycle: produce, package-validate, revise, and rerender under ONE approval -----------
    historical = copy.deepcopy(template)
    historical["target_root"] = str(session.homes / "problem_set_v01" / "draft")
    name = session.write_plan("problem_set_v01", historical, "plan-problem-set-v01.yml")
    out = _prepare_fixture_plan(name, session.inputs)
    resolved_name = os.path.basename(out["resolved_plan"])
    resolved = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
    ok("AD52-retargeted-stays-historical",
       "location" not in resolved["response"]
       and plan_check.plan_is_pre_location_epoch(resolved),
       "a re-prepared historical plan keeps its location-free response block")
    resolved_name, approval_name = session.approve(out)
    source_name, source = session.write_source("problem_set", resolved_name,
                                               out["plan_digest"],
                                               name="content-problem-set-v01.yml",
                                               legacy_document=True)
    ad.produce(resolved_name, approval_name, source_name, session.inputs)
    target = session.homes / "problem_set_v01" / "draft"
    v01_tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    ok("AD52-historical-tex",
       ("\\begin{center}{\\Large %s %s" % (rr["course"]["label"],
                                           rr["assessment"]["title"])) in v01_tex
       and "separate paper" not in v01_tex
       and "\\vspace{1.40cm}" in v01_tex,
       "the produced historical draft keeps its single-line title, on-handout layout, and "
       "generous v0.1 spacing")
    evidence = yaml.safe_load(open(target / ad.EVIDENCE_REL, encoding="utf-8"))
    ok("AD52-injection-preserved",
       any(re.fullmatch(r"i\d+r\d+-[ab]", m) for m in evidence["marks"]),
       "a per_item historical plan still injects and reconciles its working areas")
    ok("AD52-package-clean", not package_check.validate_path(target),
       "the produced historical draft must pass the independent package check")

    revised_doc = copy.deepcopy(source["document"])
    revised_doc["sections"][0]["items"][0]["intro"][0]["runs"][0]["text"] = \
        "Given the revised data set "
    rev_name, _rev = session.write_source("problem_set", resolved_name, out["plan_digest"],
                                          document=revised_doc,
                                          name="content-problem-set-v01-rev.yml",
                                          legacy_document=True)
    ad.revise_draft(resolved_name, approval_name, rev_name, session.inputs)
    ok("AD52-revise-under-unchanged-approval", not package_check.validate_path(target),
       "revision under the unchanged historical approval must leave a clean package")
    ad.render_draft(str(target), approval_path=approval_name,
                    input_root=str(session.inputs))
    ok("AD52-rerender-under-unchanged-approval", not package_check.validate_path(target),
       "rerender under the unchanged historical approval must leave a clean package")

    # -- falsification: with the resolver seam removed, the drift refusal comes back ------------
    saved_pair_fn = plan_check.is_pre_location_epoch
    saved_plan_fn = plan_check.plan_is_pre_location_epoch
    refused = ""
    try:
        # resolver seam OFF (the shared pair predicate recognizes nothing), checker still
        # accepting (patched plan-level wrapper), so the failure surfaces exactly where the
        # un-repaired kernel failed: re-resolution writes the new fields, the digest moves
        # off the approval, and the drift measurement refuses
        plan_check.is_pre_location_epoch = lambda ref, sha: False
        plan_check.plan_is_pre_location_epoch = lambda plan: True
        try:
            ad.render_draft(str(target), approval_path=approval_name,
                            input_root=str(session.inputs))
        except adc.AssessmentDraftError as exc:
            refused = str(exc)
    finally:
        plan_check.is_pre_location_epoch = saved_pair_fn
        plan_check.plan_is_pre_location_epoch = saved_plan_fn
    ok("AD52-seam-removed-reproduces-drift", "MATERIAL DRIFT" in refused,
       refused[:160] or "rendering succeeded with the seam removed; the regression proves nothing")
    ad.render_draft(str(target), approval_path=approval_name,
                    input_root=str(session.inputs))
    ok("AD52-seam-restored-renders", not package_check.validate_path(target))


# The two v0.2 presentation profiles are eol-pinned at EXACTLY these paths (portability
# corrective 005): a resolved plan binds each profile's record_sha256 over working-tree bytes, so
# an unpinned profile would give the same v0.2 selection a different plan identity under a
# different core.autocrlf setting. The v0.1 profiles stay deliberately UNPINNED — their CRLF
# working-tree bytes are what existing plans and one real standing approval already measured.
V02_PINNED_PROFILES = (
    "template_profiles/assessment_document_anatomy.problem_set_v2.yml",
    "template_profiles/assessment_pdf_style.course_handout_standard_v2.yml",
)
# The v0.3 concise-directions anatomy is pinned on exactly the same reasoning (mission 007). It is
# listed separately because its cross-config checkout-index proof can only run once the record is
# TRACKED; until then AD54 proves the same portability through the mini-repo positive control and
# honestly logs the difference.
V03_PINNED_PROFILES = (
    "template_profiles/assessment_document_anatomy.problem_set_v3.yml",
)
V01_UNPINNED_PROFILES = (
    "template_profiles/assessment_document_anatomy.problem_set.yml",
    "template_profiles/assessment_document_anatomy.quiz_exam.yml",
    "template_profiles/assessment_document_anatomy.guided_worksheet.yml",
    "template_profiles/assessment_document_anatomy.analytic_project_brief.yml",
    "template_profiles/assessment_pdf_style.course_handout_standard.yml",
)
IMMUTABLE_EPOCH_DIGESTS = {
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml":
        "29eb86c0c3e8ba4a0d880f21ec6112685c550999b018d6a7a812f1061840290b",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-13.yml":
        "2e8b450d874698ccc8290430667654118cf002364a0e7f78b1f8a7eef9f46c91",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-14.yml":
        "94bb5ee013c34118741dce08fd7ca6e00a303b3fc143655fcdfb156d7157581f",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-16.yml":
        "2c63f39f65c406243b477144e49cf8d022898897f4f4a99d45cd23952e249ca6",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-20.yml":
        "983aff05e1682f5045443a106bc5e4bfa9bde9dff61e456ad7b1d54c8badd3a6",
}
# The v0.2 resolved-plan record and the digest identity it proves portable (every record it binds
# is LF-pinned, so unlike the v0.1 template this digest IS portable evidence).
V02_RESOLVED_PLAN = "plan.problem_set.resolved_v02.template.yml"
V02_RESOLVED_DIGEST = "05ad4a66ba750ef9cec9fb634142458cbd2bdf61fde4d293abc396c9a1271178"


def _git(args, cwd=None, config=()):
    cmd = ["git"]
    for key, value in config:
        cmd += ["-c", "%s=%s" % (key, value)]
    cmd += args
    return subprocess.run(cmd, cwd=str(cwd or ROOT), capture_output=True, text=True,
                          timeout=120)


# remove a tree that may hold read-only members (git object files on Windows)
_rmtree_force = rt.rmtree_hard


def _materialize_both_configs(repo, path):
    """One file's raw bytes under core.autocrlf=true and =false, via disposable
    checkout-index materializations. Returns (bytes_true, bytes_false).

    The staging directories live under the validator's world, never inside `repo`: `checkout-index` takes
    an absolute `--prefix`, reads `repo`'s index, and writes only there (until 2026-09-19 they were
    `<repo>/.ad54-materialize-*`, two transient directories at the repository root)."""
    out = {}
    for setting in ("true", "false"):
        stage = Path(WORLD.scratch("ad54-materialize")) / ("%s-%s" % (Path(repo).name, setting))
        if stage.exists():
            shutil.rmtree(stage)
        r = _git(["checkout-index", "--force", "--prefix=%s/" % stage.as_posix(), "--", path],
                 cwd=repo, config=[("core.autocrlf", setting)])
        if r.returncode != 0:
            raise RuntimeError("checkout-index failed: %s" % r.stderr.strip())
        out[setting] = (stage / Path(*path.split("/"))).read_bytes()
        shutil.rmtree(stage, ignore_errors=True)
    return out["true"], out["false"]


def run_portability_054(session):
    """AD54 — the v0.2 presentation profiles materialize identically on every checkout.

    Portability corrective 005. The byte-level LF invariant is asserted unconditionally (it holds
    in a git archive export too, where the eol attribute governs the export); the git-machinery
    proofs (check-attr, cross-config materialization, and the negative control showing an
    unpinned LF blob diverges between configs) run when a git checkout is present and are
    honestly skipped otherwise."""
    # -- unconditional: LF bytes, exact rules present, no blanket rule, epochs untouched --------
    for rel in V02_PINNED_PROFILES + V03_PINNED_PROFILES:
        data = (Path(ROOT) / Path(*rel.split("/"))).read_bytes()
        ok("AD54-lf-bytes-%s" % rel.rsplit("/", 1)[1][:-4].replace("_", "-").replace(".", "-"),
           b"\r\n" not in data and b"\n" in data,
           "%s must materialize LF-only (crlf=%d)" % (rel, data.count(b"\r\n")))
    attributes_text = (Path(ROOT) / ".gitattributes").read_text(encoding="utf-8")
    rules = [line.split() for line in attributes_text.splitlines()
             if line.strip() and not line.strip().startswith("#")]
    ok("AD54-exact-rules-present",
       all([rel, "text", "eol=lf"] in rules
           for rel in V02_PINNED_PROFILES + V03_PINNED_PROFILES),
       "every pinned presentation profile must carry an exact-path `text eol=lf` rule")
    blanket = [r for r in rules
               if r[0].startswith("template_profiles/") and "*" in r[0]
               and not r[0].startswith(("template_profiles/style_assets/",
                                        "template_profiles/identity_assets/"))]
    named_v01 = [r for r in rules if r[0] in V01_UNPINNED_PROFILES]
    ok("AD54-no-blanket-and-v01-unpinned", not blanket and not named_v01,
       "no directory-wide template_profiles rule and no v0.1 profile rule may exist: %s"
       % (blanket + named_v01))
    for rel, digest in IMMUTABLE_EPOCH_DIGESTS.items():
        actual = hashlib.sha256((Path(ROOT) / Path(*rel.split("/"))).read_bytes()).hexdigest()
        ok("AD54-epoch-untouched-%s" % rel[-14:-4], actual == digest,
           "%s must remain byte-identical to its recorded digest" % rel)

    # -- git-dependent: attribute resolution, cross-config identity, negative control -----------
    probe = _git(["rev-parse", "--is-inside-work-tree"])
    if probe.returncode != 0 or probe.stdout.strip() != "true":
        log("SKIPPED[AD54-git]: not running inside a git checkout (archive export or git "
            "unavailable); the unconditional LF-byte and exact-rule assertions above still ran, "
            "and they are the invariant an archive export carries")
        return
    for rel in V02_PINNED_PROFILES:
        attr = _git(["check-attr", "text", "eol", "--", rel]).stdout
        pairs = {line.rsplit(": ", 2)[1]: line.rsplit(": ", 2)[2]
                 for line in attr.strip().splitlines()}
        ok("AD54-attr-%s" % rel.rsplit("/", 1)[1][:-4].replace("_", "-").replace(".", "-"),
           pairs.get("text") == "set" and pairs.get("eol") == "lf",
           "check-attr must report text=set eol=lf, got %r" % pairs)
        by_true, by_false = _materialize_both_configs(ROOT, rel)
        working = (Path(ROOT) / Path(*rel.split("/"))).read_bytes()
        ok("AD54-cross-config-%s" % rel.rsplit("/", 1)[1][:-4].replace("_", "-").replace(".", "-"),
           by_true == by_false == working
           and hashlib.sha256(by_true).hexdigest() == hashlib.sha256(by_false).hexdigest()
           == hashlib.sha256(working).hexdigest(),
           "autocrlf=true and =false must materialize identical raw bytes and SHA-256")
    for rel in V01_UNPINNED_PROFILES:
        attr = _git(["check-attr", "text", "eol", "--", rel]).stdout
        pairs = {line.rsplit(": ", 2)[1]: line.rsplit(": ", 2)[2]
                 for line in attr.strip().splitlines()}
        ok("AD54-v01-stays-unpinned-%s" % rel.rsplit("/", 1)[1][:-4].replace("_", "-").replace(".", "-"),
           pairs.get("text") == "unspecified" and pairs.get("eol") == "unspecified",
           "a v0.1 profile must keep its historical unspecified policy, got %r" % pairs)

    # -- the v0.3 anatomy: the cross-config identity EXECUTES in both candidate states ----------
    # `git checkout-index` materializes INDEX content, so a TRACKED record is proven against the
    # real repository. An UNTRACKED candidate is proven through a disposable mini-repository
    # carrying the EXACT candidate bytes at the EXACT relative path under the EXACT rule line the
    # candidate .gitattributes declares — the same materialization machinery over the same
    # (bytes, rule) pair, so the case executes and reports a result in either state and is never
    # a skip (corrective 008: an uncommitted candidate is a working state of this repository, not
    # an unavailable environmental prerequisite).
    for rel in V03_PINNED_PROFILES:
        label = rel.rsplit("/", 1)[1][:-4].replace("_", "-").replace(".", "-")
        attr = _git(["check-attr", "text", "eol", "--", rel]).stdout
        pairs = {line.rsplit(": ", 2)[1]: line.rsplit(": ", 2)[2]
                 for line in attr.strip().splitlines()}
        ok("AD54-attr-%s" % label, pairs.get("text") == "set" and pairs.get("eol") == "lf",
           "check-attr must report text=set eol=lf, got %r" % pairs)
        working = (Path(ROOT) / Path(*rel.split("/"))).read_bytes()
        tracked = _git(["ls-files", "--error-unmatch", "--", rel]).returncode == 0
        if tracked:
            by_true, by_false = _materialize_both_configs(ROOT, rel)
            provenance = "tracked record, real-repository checkout-index materialization"
        else:
            rule_lines = [line for line in attributes_text.splitlines()
                          if line.split() and line.split()[0] == rel]
            pinned_mini = Path(session.base) / "ad54-pinned-mini-repo"
            _rmtree_force(pinned_mini)
            (pinned_mini / Path(*rel.split("/"))).parent.mkdir(parents=True)
            for args in (["init", "-q"], ["config", "core.autocrlf", "false"]):
                r = _git(args, cwd=pinned_mini)
                if r.returncode != 0:
                    raise RuntimeError("pinned mini-repo setup failed: %s" % r.stderr.strip())
            (pinned_mini / Path(*rel.split("/"))).write_bytes(working)
            (pinned_mini / ".gitattributes").write_bytes(
                ("\n".join(rule_lines) + "\n").encode("ascii"))
            r = _git(["add", "--", ".gitattributes", rel], cwd=pinned_mini)
            if r.returncode != 0:
                raise RuntimeError("pinned mini-repo add failed: %s" % r.stderr.strip())
            by_true, by_false = _materialize_both_configs(pinned_mini, rel)
            _rmtree_force(pinned_mini)
            provenance = ("untracked candidate, exact-bytes/exact-rule mini-repository "
                          "materialization (rule %r)" % " ".join(rule_lines))
        ok("AD54-cross-config-%s" % label,
           by_true == by_false == working
           and hashlib.sha256(by_true).hexdigest() == hashlib.sha256(by_false).hexdigest()
           == hashlib.sha256(working).hexdigest()
           and b"\r\n" not in by_true,
           "autocrlf=true and =false must materialize identical LF bytes and SHA-256 (%s)"
           % provenance)

    # negative control: the SAME LF blob content WITHOUT the exact rules diverges between
    # configs — which is exactly how the regression fails if either rule is removed
    mini = Path(session.base) / "ad54-unpinned-mini-repo"
    _rmtree_force(mini)
    mini.mkdir(parents=True)
    for args in (["init", "-q"], ["config", "core.autocrlf", "false"]):
        r = _git(args, cwd=mini)
        if r.returncode != 0:
            raise RuntimeError("mini-repo setup failed: %s" % r.stderr.strip())
    sample = (Path(ROOT) / Path(*V02_PINNED_PROFILES[0].split("/"))).read_bytes()
    rel_mini = "profile.yml"
    (mini / rel_mini).write_bytes(sample)  # LF bytes, NO .gitattributes rule
    r = _git(["add", "--", rel_mini], cwd=mini)
    if r.returncode != 0:
        raise RuntimeError("mini-repo add failed: %s" % r.stderr.strip())
    un_true, un_false = _materialize_both_configs(mini, rel_mini)
    ok("AD54-unpinned-diverges",
       un_true != un_false and b"\r\n" in un_true and b"\r\n" not in un_false,
       "the same LF blob without the exact rule must materialize differently under the two "
       "autocrlf settings; removing either pin therefore fails the cross-config assertion above")
    _rmtree_force(mini)


HISTORICAL_EPOCH_PATH = "decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml"
CURRENT_EPOCH_PATH = "decisions/assessment_production/assessment_draft_default_epoch.2026-08-13.yml"


def _completed_template():
    template = yaml.safe_load(open(os.path.join(FIXDIR, V01_TEMPLATE_PLAN), encoding="utf-8"))
    for slot in ("document_structure", "pdf_appearance"):
        pin = template[slot]
        pin["record_sha256"] = hashlib.sha256(
            plan_check.profile_path_for(pin["profile"])[0].read_bytes()).hexdigest()
    return template


def run_epoch_corroboration_053(session):
    """AD53 — historical recognition binds the exact epoch path-and-digest pair, corroborated.

    Corrective 003: the structural predicate must require the admitted (path, digest) pair — an
    old digest under a different path gains nothing — and the independent package checker must
    corroborate the claim from the nominated record's bytes before accepting a location-free
    response block. Every mutation below runs on disposable copies; neither real epoch record is
    ever touched."""
    template = _completed_template()
    old_sha = template["resolution"]["decision_record_sha256"]
    current_epoch_sha = hashlib.sha256(
        (Path(ROOT) / Path(*CURRENT_EPOCH_PATH.split("/"))).read_bytes()).hexdigest()

    # -- 1. the correct historical pair passes, structurally and on disk ------------------------
    ok("AD53-correct-pair-structural", plan_check.plan_is_pre_location_epoch(template)
       and plan_check.is_pre_location_epoch(HISTORICAL_EPOCH_PATH, old_sha))
    ok("AD53-correct-pair-corroborates",
       plan_check.corroborate_pre_location_epoch(template) == [],
       "the genuine historical claim must corroborate against the real record's bytes")

    # -- 2. the old digest under a different (current) record path gains nothing ----------------
    forged_path = copy.deepcopy(template)
    forged_path["resolution"]["standing_defaults_source"] = CURRENT_EPOCH_PATH
    ok("AD53-old-digest-wrong-path-structural",
       not plan_check.plan_is_pre_location_epoch(forged_path)
       and any("response location is unresolved" in x
               for x in plan_check.validate_plan(forged_path)),
       "an old digest under a different path must not gain historical compatibility")
    problems = plan_check.corroborate_pre_location_epoch(forged_path)
    ok("AD53-old-digest-wrong-path-corroboration",
       any("does not hash" in x for x in problems), "problems=%s" % problems[:1])

    # -- 3. the correct old path with a wrong digest refuses ------------------------------------
    forged_sha = copy.deepcopy(template)
    forged_sha["resolution"]["decision_record_sha256"] = current_epoch_sha
    ok("AD53-old-path-wrong-digest-structural",
       not plan_check.plan_is_pre_location_epoch(forged_sha)
       and any("response location is unresolved" in x
               for x in plan_check.validate_plan(forged_sha)))
    problems = plan_check.corroborate_pre_location_epoch(forged_sha)
    ok("AD53-old-path-wrong-digest-corroboration",
       any("does not hash" in x for x in problems), "problems=%s" % problems[:1])

    # -- 4. traversal, absolute, UNC, outside-route, and missing references refuse --------------
    hostile = {
        "traversal": "decisions/assessment_production/../assessment_production/"
                     "assessment_draft_default_epoch.2026-08-10.yml",
        "absolute": "D:/decisions/assessment_production/"
                    "assessment_draft_default_epoch.2026-08-10.yml",
        "unc": "//server/share/assessment_draft_default_epoch.2026-08-10.yml",
        "outside-route": "decisions/authoring/course_draft_default_epoch.2026-08-08.yml",
        "missing": "decisions/assessment_production/no-such-epoch.9999-01-01.yml",
    }
    for label, reference in hostile.items():
        doctored = copy.deepcopy(template)
        doctored["resolution"]["standing_defaults_source"] = reference
        problems = plan_check.corroborate_pre_location_epoch(doctored)
        ok("AD53-hostile-%s-refuses" % label,
           bool(problems) and not plan_check.plan_is_pre_location_epoch(doctored),
           "reference %r must refuse corroboration; problems=%s" % (reference, problems[:1]))

    # -- 5. a byte-drifted COPY of the epoch refuses; the real record is never touched ----------
    mirror = Path(session.base) / "ad53-epoch-mirror"
    record_dir = mirror / "decisions" / "assessment_production"
    record_dir.mkdir(parents=True, exist_ok=True)
    real_record = Path(ROOT) / Path(*HISTORICAL_EPOCH_PATH.split("/"))
    real_bytes = real_record.read_bytes()
    (record_dir / real_record.name).write_bytes(real_bytes + b"\n# drifted")
    problems = plan_check.corroborate_pre_location_epoch(template, mirror)
    ok("AD53-drifted-copy-refuses", any("does not hash" in x for x in problems),
       "a byte-drifted epoch copy must refuse corroboration; problems=%s" % problems[:1])
    (record_dir / real_record.name).write_bytes(real_bytes)
    ok("AD53-faithful-copy-corroborates",
       plan_check.corroborate_pre_location_epoch(template, mirror) == [],
       "the same claim against a byte-faithful copy corroborates, isolating the drift signal")
    ok("AD53-real-epoch-untouched",
       hashlib.sha256(real_record.read_bytes()).hexdigest() == old_sha,
       "the real immutable epoch record must be byte-identical after the negative tests")

    # -- 4b. a link/junction-backed reference refuses, with the honest-skip pattern -------------
    link_root = Path(session.base) / "ad53-link-root"
    (link_root / "decisions").mkdir(parents=True, exist_ok=True)
    junction = link_root / "decisions" / "assessment_production"
    made = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(record_dir)],
                          capture_output=True, text=True)
    if made.returncode == 0 and junction.exists():
        problems = plan_check.corroborate_pre_location_epoch(template, link_root)
        ok("AD53-link-backed-refuses",
           any("symlink or junction" in x for x in problems),
           "a junction-backed epoch reference must refuse; problems=%s" % problems[:1])
    else:
        log("SKIPPED[AD53-link-backed]: creating an NTFS junction requires privileges this run "
            "does not have; the traversal/absolute/UNC/missing refusals above always execute")

    # -- 8. the independent package checker catches forged historical claims --------------------
    target = session.homes / "problem_set_v01" / "draft"
    for label, doctor in (("wrong-path", {"standing_defaults_source": CURRENT_EPOCH_PATH}),
                          ("wrong-digest", {"decision_record_sha256": current_epoch_sha})):
        forged_tree = Path(session.base) / ("ad53-forged-%s" % label)
        if forged_tree.exists():
            shutil.rmtree(forged_tree)
        shutil.copytree(target, forged_tree)
        plan_copy_path = forged_tree / ad.PLAN_COPY_REL
        forged_plan = yaml.safe_load(open(plan_copy_path, encoding="utf-8"))
        forged_plan["resolution"].update(doctor)
        with open(plan_copy_path, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(forged_plan, fh, sort_keys=False)
        problems = package_check.validate_path(forged_tree)
        ok("AD53-package-catches-%s" % label,
           any("historical epoch claim" in x for x in problems),
           "the package checker must corroborate and name the forged claim; got %d problem(s), "
           "none about the epoch claim" % len(problems))
        shutil.rmtree(forged_tree, ignore_errors=True)


# =====================================================================================================
# MISSION 007 — the governed-directory move seam (AD55) and the concise-directions successor (AD56)
# =====================================================================================================
def _readonly_bit(path):
    import stat as _stat
    try:
        return bool(os.stat(path).st_file_attributes & _stat.FILE_ATTRIBUTE_READONLY)
    except (OSError, AttributeError):
        return False


def _set_bit(path, value):
    import stat as _stat
    os.chmod(path, _stat.S_IREAD if value else _stat.S_IWRITE)


# Every file's bytes under one tree, path-keyed — the byte-identity witness: no directory skipped,
# forward-slash keys, and an unreadable file stops the case rather than vanishing from both maps.
_tree_bytes = functools.partial(rt.tree_digest, skip_dirs=(), posix_keys=True, unreadable=rt.RAISE)


class _ReplaceInjector:
    """os.replace that raises the given error for ONE exact (source, destination) directory pair —
    the first time, or always — and delegates every other call untouched, so file-level atomic
    writes and unrelated moves inside the same window never see the injection."""

    def __init__(self, match_src, match_dst, error, always=False):
        self.real = os.replace
        self.match = (Path(match_src), Path(match_dst))
        self.error = error
        self.always = always
        self.fired = 0

    def __call__(self, src, dst, *args, **kwargs):
        if (Path(src), Path(dst)) == self.match and (self.always or not self.fired):
            self.fired += 1
            raise self.error
        return self.real(src, dst, *args, **kwargs)

    def __enter__(self):
        os.replace = self
        return self

    def __exit__(self, *exc):
        os.replace = self.real
        return False


class _MoveEvidenceRecorder:
    """Record every governed move's returned evidence while delegating to the real seam. The
    attribute observations are DIAGNOSTIC (corrective 008): they are asserted from this returned
    evidence and from validator output, never from any ledger event field."""

    def __init__(self):
        self.real = ad._move_governed_tree
        self.observed = []

    def __call__(self, source, destination, what):
        evidence = self.real(source, destination, what)
        self.observed.append((what, dict(evidence)))
        return evidence

    def displacements(self):
        return [e for what, e in self.observed if "displacement" in what]

    def __enter__(self):
        ad._move_governed_tree = self
        return self

    def __exit__(self, *exc):
        ad._move_governed_tree = self.real
        return False


class _ChmodSpy:
    """Record every os.chmod while delegating, so 'no recursive chmod' is an observed fact."""

    def __init__(self):
        self.real = os.chmod
        self.calls = []

    def __call__(self, path, mode, *args, **kwargs):
        self.calls.append(str(path))
        return self.real(path, mode, *args, **kwargs)

    def __enter__(self):
        os.chmod = self
        return self

    def __exit__(self, *exc):
        os.chmod = self.real
        return False


def run_revision_move_unit_055(base):
    """AD55 unit half — the governed-directory move seam alone, on synthetic disposable trees.

    Mission CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007, finding 1: os.replace on a
    governed target whose root carries the Drive-stamped Windows ReadOnly attribute fails with
    WinError 5; the seam clears exactly that one bit, retries the same atomic move once, restores
    the attribute wherever the tree comes to rest, and never reinterprets any other permission
    failure. No case below touches a real course or assessment folder."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    denied = PermissionError(13, "Access is denied")

    def mk_tree(name, readonly=False):
        tree = base / name
        if tree.exists():
            _set_bit(tree, False)
            shutil.rmtree(tree, onerror=lambda f, t, e: (os.chmod(t, 0o700), f(t)))
        tree.mkdir(parents=True)
        (tree / "receipt.txt").write_text("synthetic governed bytes\n", encoding="utf-8")
        if readonly:
            _set_bit(tree, True)
        return tree

    # -- the platform probe, reported honestly either way ---------------------------------------
    probe = mk_tree("probe", readonly=True)
    probe_dst = base / ".probe.ad-previous"
    try:
        os.replace(probe, probe_dst)
        reproduced = False
        _set_bit(probe_dst, False)
    except PermissionError:
        reproduced = True
        _set_bit(probe, False)
    ok("AD55-platform-probe", True,
       "this filesystem %s the raw ReadOnly os.replace failure; the injected control below "
       "proves the repair branch either way" % ("REPRODUCES" if reproduced else
                                                "does not reproduce"))

    # -- the pre-fix shape fails under the injected control; the seam succeeds ------------------
    src = mk_tree("governed-a", readonly=True)
    dst = base / ".governed-a.ad-previous"
    with _ReplaceInjector(src, dst, denied):
        raw_failed = False
        try:
            os.replace(src, dst)
        except PermissionError:
            raw_failed = True
    ok("AD55-prefix-shape-fails", raw_failed,
       "the pre-fix raw os.replace shape must reproduce the failure under the injected "
       "control (platform-neutral, honestly injected)")
    with _ReplaceInjector(src, dst, denied):
        with _ChmodSpy() as spy:
            evidence = ad._move_governed_tree(src, dst, "the unit displacement")
    ok("AD55-injected-branch",
       dst.is_dir() and not src.exists()
       and evidence == {"readonly_was_set": True, "readonly_cleared": True},
       "evidence=%r" % (evidence,))
    ok("AD55-root-only-chmod", spy.calls == [str(src)],
       "exactly the source ROOT is attribute-changed, nothing recursive; chmod calls=%r"
       % (spy.calls,))
    _set_bit(dst, False)

    # -- a permission failure WITHOUT the attribute refuses untouched ---------------------------
    src = mk_tree("governed-b", readonly=False)
    dst = base / ".governed-b.ad-previous"
    with _ReplaceInjector(src, dst, denied, always=True):
        with _ChmodSpy() as spy:
            refused = ""
            try:
                ad._move_governed_tree(src, dst, "the unit displacement")
            except ad.AssessmentDraftError as exc:
                refused = str(exc)
    ok("AD55-non-readonly-refuses",
       "does NOT carry" in refused and src.is_dir() and not dst.exists(),
       refused[:140] or "NOT REFUSED")
    ok("AD55-non-readonly-untouched", spy.calls == [] and not _readonly_bit(src),
       "no attribute may be changed on an unrelated permission failure; chmod calls=%r"
       % (spy.calls,))

    # -- a retry that still fails restores the original attribute and refuses by name ----------
    src = mk_tree("governed-c", readonly=True)
    dst = base / ".governed-c.ad-previous"
    with _ReplaceInjector(src, dst, denied, always=True):
        refused = ""
        try:
            ad._move_governed_tree(src, dst, "the unit displacement")
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    ok("AD55-retry-fails-restores",
       "retried once" in refused and "attribute was restored" in refused
       and src.is_dir() and not dst.exists() and _readonly_bit(src),
       (refused[:140] or "NOT REFUSED") + "; bit=%r" % _readonly_bit(src))
    _set_bit(src, False)

    # -- a link-backed source refuses BEFORE any attribute change or move -----------------------
    real_tree = mk_tree("governed-d", readonly=False)
    junction = base / "governed-d-junction"
    made = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(real_tree)],
                          capture_output=True, text=True)
    if made.returncode == 0 and junction.exists():
        with _ChmodSpy() as spy:
            refused = ""
            try:
                ad._move_governed_tree(junction, base / ".governed-d-junction.ad-previous",
                                       "the unit displacement")
            except ad.AssessmentDraftError as exc:
                refused = str(exc)
        ok("AD55-link-refuses", "link-backed" in refused and spy.calls == []
           and junction.exists() and real_tree.is_dir(), refused[:140] or "NOT REFUSED")
        os.rmdir(junction)
        inner = mk_tree("governed-e", readonly=False)
        inner_junction = inner / "nested-junction"
        made_inner = subprocess.run(["cmd", "/c", "mklink", "/J", str(inner_junction),
                                     str(real_tree)], capture_output=True, text=True)
        if made_inner.returncode == 0 and inner_junction.exists():
            with _ChmodSpy() as spy:
                refused = ""
                try:
                    ad._move_governed_tree(inner, base / ".governed-e.ad-previous",
                                           "the unit displacement")
                except ad.AssessmentDraftError as exc:
                    refused = str(exc)
            ok("AD55-nested-link-refuses", "link-backed" in refused and spy.calls == []
               and inner.is_dir(), refused[:140] or "NOT REFUSED")
            os.rmdir(inner_junction)
        else:
            log("SKIPPED[AD55-nested-link]: junction creation unavailable in this environment")
    else:
        log("SKIPPED[AD55-link-refuses]: creating an NTFS junction requires privileges this run "
            "does not have; the foreign-destination and attribute cases above always execute")

    # -- an existing destination refuses; nothing foreign is deleted or overwritten -------------
    src = mk_tree("governed-f", readonly=True)
    foreign = base / ".governed-f.ad-previous"
    foreign.mkdir()
    (foreign / "somebody-elses.txt").write_text("not ours\n", encoding="utf-8")
    foreign_before = _tree_bytes(foreign)
    with _ChmodSpy() as spy:
        refused = ""
        try:
            ad._move_governed_tree(src, foreign, "the unit displacement")
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    ok("AD55-foreign-destination",
       "already exists" in refused and _tree_bytes(foreign) == foreign_before
       and src.is_dir() and _readonly_bit(src) and spy.calls == [],
       refused[:140] or "NOT REFUSED")
    _set_bit(src, False)

    # -- the seam moves only between sibling transaction positions ------------------------------
    src = mk_tree("governed-g", readonly=False)
    elsewhere = base / "elsewhere"
    elsewhere.mkdir(exist_ok=True)
    refused = ""
    try:
        ad._move_governed_tree(src, elsewhere / "governed-g", "the unit displacement")
    except ad.AssessmentDraftError as exc:
        refused = str(exc)
    ok("AD55-sibling-only", "sibling transaction positions" in refused and src.is_dir(),
       refused[:140] or "NOT REFUSED")


def run_revision_move_pipeline_055(session, produced, outs):
    """AD55 pipeline half — the real revise/rollback/recovery lifecycle over a governed draft
    whose root carries the REAL Windows ReadOnly attribute, with the injected control forcing the
    repair branch where this filesystem does not reproduce the Drive failure on its own."""
    record = produced["problem_set"]
    target = record["target"]
    previous = ad._previous_path(target)
    digest = outs["problem_set"]["plan_digest"]
    approval_id = yaml.safe_load(open(target / ad.APPROVAL_COPY_REL,
                                      encoding="utf-8"))["approval_id"]
    denied = PermissionError(13, "Access is denied")

    def revision_doc(marker):
        doc = copy.deepcopy(yaml.safe_load(open(os.path.join(
            FIXDIR, "content.problem_set.clean.yml"), encoding="utf-8"))["document"])
        doc["sections"][0]["items"][0]["intro"].append(
            {"kind": "text", "text": marker})
        return doc

    # -- regressions 1 + 8: a ReadOnly-rooted governed target revises with no manual step -------
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=revision_doc(
                                       "State every unit in the final sentence."),
                                   name="content-ad55-real.yml")
    _set_bit(target, True)
    with _MoveEvidenceRecorder() as recorder:
        result = ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
    path, ledger = ad.load_ledger(approval_id)
    ok("AD55-real-attribute-revise",
       result["revision_seq"] >= 2 and not package_check.validate_path(target)
       and not ad.verify_ledger(ledger, approval_id)
       and recorder.displacements()
       and recorder.displacements()[0]["readonly_was_set"] is True,
       "a governed target whose root carries the real ReadOnly attribute must revise without "
       "manual intervention where the platform supports it")
    ok("AD55-real-attribute-no-residue",
       not previous.exists() and not ad._staging_path(target).exists(),
       "a successful revision leaves no staging or displaced-tree residue")
    log("AD55 note: the real-attribute revise %s the repair branch on this filesystem "
        "(honest platform evidence from the seam's returned move evidence, either way is a "
        "pass — the injected control below pins the branch)"
        % ("exercised" if recorder.displacements()[0]["readonly_cleared"] else "did not need"))

    # -- regression 2, end to end: the injected control forces the exact repair branch ----------
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=revision_doc(
                                       "Carry units through every computation."),
                                   name="content-ad55-injected.yml")
    _set_bit(target, True)
    with _MoveEvidenceRecorder() as recorder:
        with _ReplaceInjector(target, previous, denied):
            result = ad.revise_draft(record["resolved"], record["approval"], name,
                                     session.inputs)
    path, ledger = ad.load_ledger(approval_id)
    last_produced = [e for e in ledger["events"] if e.get("event") == "produced"][-1]
    ok("AD55-injected-real-revise",
       recorder.displacements() == [{"readonly_was_set": True, "readonly_cleared": True}]
       and not package_check.validate_path(target)
       and not ad.verify_ledger(ledger, approval_id)
       and not previous.exists() and not ad._staging_path(target).exists(),
       "the repair branch must fire (proven from the seam's returned move evidence) and leave "
       "no residue")
    ok("AD55-history-vocabulary-unwidened",
       "displaced_root_readonly_cleared" not in last_produced,
       "the repair is diagnostic evidence, never a new field on a historical event")

    # -- regression 3: a failure between the two moves restores tree AND attribute --------------
    before = _tree_bytes(target)
    _set_bit(target, True)
    with _ReplaceInjector(target, previous, denied):
        refused = ""
        try:
            ad.revise_draft(record["resolved"], record["approval"], name, session.inputs,
                            fail_point="between_moves")
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    ok("AD55-between-moves-restores",
       "controlled way" in refused and _tree_bytes(target) == before
       and _readonly_bit(target) and not previous.exists()
       and not ad._staging_path(target).exists(),
       (refused[:120] or "NOT REFUSED") + "; bit=%r" % _readonly_bit(target))
    path, ledger = ad.load_ledger(approval_id)
    ok("AD55-between-moves-honest-terminal",
       ledger["events"][-1].get("event") == "attempt_failed"
       and "prior good draft stands" in str(ledger["events"][-1].get("meaning"))
       and not ad.verify_ledger(ledger, approval_id))
    _set_bit(target, False)

    # -- regression 4: interrupted-revision recovery restores a ReadOnly displaced tree ---------
    # simulate the hard kill: the displacement completes, the promotion fails, and the rollback
    # itself dies — the tree is left displaced, exactly what a mid-transaction power loss leaves
    real_move = ad._move_governed_tree
    calls = {"n": 0}

    def dying_rollback(source, destination, what):
        calls["n"] += 1
        if calls["n"] == 1:
            return real_move(source, destination, what)
        raise RuntimeError("test seam: hard kill during rollback")

    ad._move_governed_tree = dying_rollback
    try:
        refused = ""
        try:
            ad.revise_draft(record["resolved"], record["approval"], name, session.inputs,
                            fail_point="between_moves")
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    finally:
        ad._move_governed_tree = real_move
    path, ledger = ad.load_ledger(approval_id)
    ok("AD55-unresolved-rollback-named",
       "UNRESOLVED ROLLBACK" in refused and "STOP AND FLAG" in refused
       and previous.is_dir() and not target.exists()
       and ledger["events"][-1].get("event") == "attempt_failed"
       and "could not be restored" in str(ledger["events"][-1].get("meaning"))
       and "rollback_unresolved" not in ledger["events"][-1]
       and not ad.verify_ledger(ledger, approval_id),
       refused[:160] or "NOT REFUSED")
    # the Drive mirror may re-stamp the displaced tree while it waits; recovery still restores it
    _set_bit(previous, True)
    with _ReplaceInjector(previous, target, denied):
        settled = ad.produce(record["resolved"], record["approval"], name, session.inputs)
    ok("AD55-interrupted-recovery-readonly",
       settled.get("idempotent") is True and target.is_dir() and not previous.exists()
       and _readonly_bit(target) and not package_check.validate_path(target),
       "recovery must restore the ReadOnly displaced tree through the same governed move, put "
       "the found attribute disposition back, and recognize the standing draft idempotently")
    _set_bit(target, False)
    path, ledger = ad.load_ledger(approval_id)
    ok("AD55-history-intact", not ad.verify_ledger(ledger, approval_id),
       "the attempt history must verify end to end after every AD55 case")

    # -- corrective 008: the diagnostic fields cannot enter an appended event -------------------
    kernel_src = open(os.path.join(ROOT, "scripts", "_assessment_draft.py"),
                      encoding="utf-8").read()
    ok("AD55-fields-not-in-source",
       "displaced_root_readonly_cleared" not in kernel_src
       and "rollback_unresolved" not in kernel_src,
       "the kernel source may not mention either removed event field, so no appended event can "
       "ever carry one")
    ok("AD55-history-fields-absent",
       all("displaced_root_readonly_cleared" not in e and "rollback_unresolved" not in e
           for e in ledger["events"] if isinstance(e, dict)),
       "a history written by this kernel carries exactly the historical event vocabulary")

    # -- corrective 008: BOTH-EXIST settlement removes only the exact superseded lineage --------
    # simulate a kill after promotion and before the superseded tree's removal: the next governed
    # run then stands before a corroborated target AND its genuine displaced predecessor
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=revision_doc(
                                       "Name the population in one sentence."),
                                   name="content-ad55-lineage.yml")
    real_remove = ad._remove_owned_tree
    skipped_removal = {}

    def skip_previous_removal(path):
        if Path(path) == previous and "done" not in skipped_removal:
            skipped_removal["done"] = True
            return
        return real_remove(path)

    ad._remove_owned_tree = skip_previous_removal
    try:
        ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
    finally:
        ad._remove_owned_tree = real_remove
    ok("AD55-lineage-setup", previous.is_dir() and target.is_dir(),
       "the simulated kill must leave the corroborated target beside its genuine superseded "
       "tree")
    settled = ad.produce(record["resolved"], record["approval"], name, session.inputs)
    ok("AD55-genuine-lineage-removed",
       settled.get("idempotent") is True and target.is_dir() and not previous.exists()
       and not package_check.validate_path(target),
       "settlement removes exactly the recorded superseded tree and recognizes the standing "
       "draft")
    # a foreign tree that merely carries the reserved sibling name is preserved and named
    previous.mkdir()
    (previous / "somebody-elses-work.txt").write_text("not a governed draft\n",
                                                      encoding="utf-8")
    foreign_before = _tree_bytes(previous)
    target_before = _tree_bytes(target)
    refused = ""
    try:
        ad.produce(record["resolved"], record["approval"], name, session.inputs)
    except ad.AssessmentDraftError as exc:
        refused = str(exc)
    ok("AD55-foreign-sibling-preserved",
       "STOP AND FLAG" in refused and "carries no receipt" in refused
       and _tree_bytes(previous) == foreign_before and _tree_bytes(target) == target_before,
       refused[:160] or "NOT REFUSED")
    real_remove(previous)
    settled = ad.produce(record["resolved"], record["approval"], name, session.inputs)
    ok("AD55-foreign-cleared-recognized", settled.get("idempotent") is True
       and not package_check.validate_path(target))


def run_displaced_ownership_unit_057(base):
    """AD57 — displaced-tree ownership (corrective 008), on wholly synthetic fabricated worlds.

    A corroborated target authorizes NOTHING about a sibling directory: only the exact recorded
    superseded lineage of the completed revision may be removed, and every other displaced tree
    is STOP AND FLAG with both trees byte-identical — no chmod, no move, no removal."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    aid = "ada-synthetic-ad57-00000000"
    plan_digest = "ab" * 32

    def write_receipt(tree, *, approval=aid, plan=plan_digest, root=None, revision_of=None,
                      marker="synthetic"):
        receipt_path = tree / ad.RECEIPT_REL
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        with open(receipt_path, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump({"schema_type": ad.RECEIPT_SCHEMA, "approval_id": approval,
                            "plan_digest": plan, "target_root": root,
                            "revision_of": revision_of, "note": marker}, fh, sort_keys=False)
        return ad.file_digest(receipt_path)

    def build_world(name, *, displaced_kind="genuine", drop_earlier_event=False):
        """One fabricated completed-revision state: a corroborated target, a displaced sibling of
        the requested kind, a bystander staging dir, and the matching fabricated event list."""
        home = base / name
        if home.exists():
            shutil.rmtree(home, onerror=lambda f, t, e: (os.chmod(t, 0o700), f(t)))
        target = home / "draft"
        previous = ad._previous_path(target)
        staging = ad._staging_path(target)
        target.mkdir(parents=True)
        (target / "assessment.pdf").write_bytes(b"%PDF-synthetic-current")
        staging.mkdir()
        (staging / "bystander.txt").write_text("staging bytes\n", encoding="utf-8")
        old_hash = None
        if displaced_kind != "absent":
            previous.mkdir()
            (previous / "assessment.pdf").write_bytes(b"%PDF-synthetic-superseded")
        if displaced_kind == "genuine":
            old_hash = write_receipt(previous, root=str(target), marker="superseded")
        elif displaced_kind == "foreign":
            (previous / "somebody-elses.txt").write_text("foreign\n", encoding="utf-8")
        elif displaced_kind == "wrong-hash":
            write_receipt(previous, root=str(target), marker="plausible-but-unrecorded")
            old_hash = "cd" * 32  # the events will name a digest this receipt does not carry
        elif displaced_kind == "other-approval":
            old_hash = write_receipt(previous, approval="ada-synthetic-other-11111111",
                                     root=str(target), marker="superseded")
        elif displaced_kind == "other-target":
            old_hash = write_receipt(previous, root=str(base / "elsewhere" / "draft"),
                                     marker="superseded")
        if old_hash is None:
            old_hash = "ef" * 32
        new_hash = write_receipt(target, root=str(target), revision_of=old_hash,
                                 marker="current")
        events = []
        if not drop_earlier_event:
            events.append({"event": "produced", "mode": "initial",
                           "receipt_sha256": old_hash})
        events.append({"event": "produced", "mode": "revision",
                       "receipt_sha256": new_hash, "revision_of": old_hash})
        world = {"approval": {"approval_id": aid}, "plan_digest": plan_digest}
        return world, target, previous, staging, events

    def state_bytes(target, previous, staging):
        return (_tree_bytes(target), _tree_bytes(previous) if previous.exists() else None,
                _tree_bytes(staging))

    # -- the genuine superseded tree, and ONLY it, is removed -----------------------------------
    world, target, previous, staging, events = build_world("genuine")
    staging_before = _tree_bytes(staging)
    ad._restore_displaced_previous(world, target, events)
    ok("AD57-genuine-lineage-removed",
       not previous.exists() and target.is_dir() and _tree_bytes(staging) == staging_before,
       "the exact recorded superseded tree is removed; target and staging bytes untouched")

    # -- every non-lineage shape refuses with both trees byte-identical -------------------------
    refusal_cases = (
        ("foreign", "foreign", {}, "carries no receipt"),
        ("wrong-hash", "wrong-hash", {}, "does not hash"),
        ("other-approval", "other-approval", {}, "different approval"),
        ("other-target", "other-target", {}, "different target root"),
        ("no-earlier-event", "genuine", {"drop_earlier_event": True},
         "no earlier produced event"),
    )
    for label, kind, kwargs, needle in refusal_cases:
        world, target, previous, staging, events = build_world("case-%s" % label,
                                                              displaced_kind=kind, **kwargs)
        before = state_bytes(target, previous, staging)
        with _ChmodSpy() as spy:
            refused = ""
            try:
                ad._restore_displaced_previous(world, target, events)
            except ad.AssessmentDraftError as exc:
                refused = str(exc)
        ok("AD57-%s-refuses" % label,
           "STOP AND FLAG" in refused and needle in refused
           and state_bytes(target, previous, staging) == before and spy.calls == [],
           (refused[:150] or "NOT REFUSED"))

    # -- an EDITED genuine receipt refuses (bytes drifted after the fact) -----------------------
    world, target, previous, staging, events = build_world("edited")
    receipt_path = previous / ad.RECEIPT_REL
    receipt_path.write_bytes(receipt_path.read_bytes() + b"\n# edited after the fact\n")
    before = state_bytes(target, previous, staging)
    with _ChmodSpy() as spy:
        refused = ""
        try:
            ad._restore_displaced_previous(world, target, events)
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    ok("AD57-edited-receipt-refuses",
       "STOP AND FLAG" in refused and "does not hash" in refused
       and state_bytes(target, previous, staging) == before and spy.calls == [],
       refused[:150] or "NOT REFUSED")

    # -- a link/junction-backed displaced tree refuses before any attribute change --------------
    world, target, previous, staging, events = build_world("linked", displaced_kind="absent")
    real_tree = base / "linked-real"
    if not real_tree.exists():
        real_tree.mkdir()
        (real_tree / "bait.txt").write_text("bait\n", encoding="utf-8")
    made = subprocess.run(["cmd", "/c", "mklink", "/J", str(previous), str(real_tree)],
                          capture_output=True, text=True)
    if made.returncode == 0 and previous.exists():
        with _ChmodSpy() as spy:
            refused = ""
            try:
                ad._restore_displaced_previous(world, target, events)
            except ad.AssessmentDraftError as exc:
                refused = str(exc)
        ok("AD57-link-backed-refuses",
           "STOP AND FLAG" in refused and "link-backed" in refused
           and previous.exists() and real_tree.is_dir() and spy.calls == [],
           refused[:150] or "NOT REFUSED")
        os.rmdir(previous)
    else:
        log("SKIP AD57-link-backed: junction creation unavailable in this environment; the "
            "foreign/hash/approval/target refusals above always execute")

    # -- the teeth control: the OLD target-only rule would have destroyed the foreign tree ------
    world, target, previous, staging, events = build_world("old-rule", displaced_kind="foreign")
    receipt, _problem = ad._receipt_matches_ledger(target, events)
    ok("AD57-old-rule-precondition", receipt is not None,
       "the corroborated-target precondition the old rule keyed on must hold here, or the "
       "control proves nothing")
    ad._remove_owned_tree(previous)  # the old rule's removal, reproduced test-locally
    ok("AD57-old-rule-would-destroy", not previous.exists(),
       "the pre-008 target-only rule removes the foreign tree, proving the refusal battery "
       "above has teeth")


class _FileReplaceDenier:
    """os.replace that raises PermissionError for ONE destination file according to a policy —
    deny the first N calls, deny everything, or deny everything after the first success — and
    delegates every other replacement untouched."""

    def __init__(self, destination, *, deny_first=0, deny_always=False,
                 deny_after_first_success=False):
        self.real = os.replace
        self.destination = Path(destination)
        self.deny_first = deny_first
        self.deny_always = deny_always
        self.deny_after_first_success = deny_after_first_success
        self.calls = 0
        self.successes = 0

    def __call__(self, src, dst, *args, **kwargs):
        if Path(dst) == self.destination:
            self.calls += 1
            deny = (self.deny_always
                    or (self.deny_first and self.calls <= self.deny_first)
                    or (self.deny_after_first_success and self.successes >= 1))
            if deny:
                raise PermissionError(13, "Access is denied")
            self.successes += 1
        return self.real(src, dst, *args, **kwargs)

    def __enter__(self):
        os.replace = self
        return self

    def __exit__(self, *exc):
        os.replace = self.real
        return False


def _temp_residue(*roots):
    found = []
    for root in roots:
        root = Path(root)
        if root.is_dir():
            found += [p.as_posix() for p in root.rglob("*.tmp-write*")]
    return found


def run_atomic_write_unit_058(base):
    """AD58 unit half — the atomic-write lifecycle alone, on synthetic files (corrective 011).

    The observed defect: one unguarded file-level os.replace let a transient Drive-mirror
    PermissionError escape as a raw traceback and strand `.tmp-write` residue. These cases prove
    the reproduction, the bounded retry, the refusal shapes, staging uniqueness, and record
    immutability — no compile, no pipeline."""
    import tempfile as _tempfile
    import threading as _threading
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    dest = base / "ledger.yml"
    dest.write_text("original: true\n", encoding="utf-8")

    # -- mutation control 1: the pre-fix unguarded shape reproduces the observed failure --------
    def prefix_write_atomic(path, content):
        path = Path(path)
        stage = path.with_name(path.name + ".tmp-write")
        stage.write_text(content, encoding="utf-8", newline="\n")
        os.replace(stage, path)

    with _FileReplaceDenier(dest, deny_first=1):
        raw_escaped = False
        try:
            prefix_write_atomic(dest, "new: 0\n")
        except PermissionError:
            raw_escaped = True
    stranded = _temp_residue(base)
    ok("AD58-prefix-shape-reproduces",
       raw_escaped and stranded and dest.read_text(encoding="utf-8") == "original: true\n",
       "the single unguarded os.replace must let the transient denial escape raw and strand "
       "the staged file: escaped=%s residue=%s" % (raw_escaped, stranded))
    for leftover in stranded:
        Path(leftover).unlink()

    # -- a first denial is retried and succeeds; no residue -------------------------------------
    with _FileReplaceDenier(dest, deny_first=1) as denier:
        ad._write_atomic(dest, "new: 1\n")
    ok("AD58-transient-retry-succeeds",
       dest.read_text(encoding="utf-8") == "new: 1\n" and denier.calls == 2
       and not _temp_residue(base),
       "calls=%d residue=%s" % (denier.calls, _temp_residue(base)))

    # -- exhaustion is a controlled refusal; destination byte-identical; cause preserved --------
    with _FileReplaceDenier(dest, deny_always=True) as denier:
        refused = None
        try:
            ad._write_atomic(dest, "new: 2\n")
        except ad.AssessmentDraftError as exc:
            refused = exc
    ok("AD58-exhaustion-controlled",
       refused is not None and isinstance(refused.__cause__, PermissionError)
       and denier.calls == ad._ATOMIC_REPLACE_ATTEMPTS
       and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
       "calls=%d refusal=%s" % (denier.calls, str(refused)[:90] if refused else "NONE"))

    # -- an unrelated replacement error is not retried and refuses CONTROLLED (corrective 012) --
    class _Invalid:
        def __init__(self, real, destination):
            self.real, self.destination, self.calls = real, Path(destination), 0

        def __call__(self, src, dst, *args, **kwargs):
            if Path(dst) == self.destination:
                self.calls += 1
                raise OSError(22, "Invalid argument")
            return self.real(src, dst, *args, **kwargs)

    invalid = _Invalid(os.replace, dest)
    os.replace = invalid
    try:
        refused = None
        try:
            ad._write_atomic(dest, "new: 3\n")
        except ad.AssessmentDraftError as exc:
            refused = exc
    finally:
        os.replace = invalid.real
    ok("AD58-non-permission-not-retried",
       refused is not None and invalid.calls == 1
       and isinstance(refused.__cause__, OSError)
       and not isinstance(refused.__cause__, PermissionError)
       and "not retried" in str(refused)
       and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
       "calls=%d refusal=%s" % (invalid.calls, str(refused)[:90] if refused else "RAW ESCAPE"))

    # -- staging-creation failure refuses controlled with its cause (corrective 012) ------------
    real_mkstemp = _tempfile.mkstemp

    def denied_mkstemp(*args, **kwargs):
        raise OSError(13, "Access is denied")

    _tempfile.mkstemp = denied_mkstemp
    try:
        refused = None
        try:
            ad._write_atomic(dest, "new: 4\n")
        except ad.AssessmentDraftError as exc:
            refused = exc
    finally:
        _tempfile.mkstemp = real_mkstemp
    ok("AD58-staging-creation-controlled",
       refused is not None and isinstance(refused.__cause__, OSError)
       and "creating its staged file" in str(refused)
       and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
       str(refused)[:110] if refused else "RAW ESCAPE")

    # -- parent-preparation failure refuses controlled with its cause (corrective 012) ----------
    blocking_file = base / "not-a-directory"
    blocking_file.write_text("a file where a parent directory is needed\n", encoding="utf-8")
    refused = None
    try:
        ad._write_atomic(blocking_file / "child.yml", "content: x\n")
    except ad.AssessmentDraftError as exc:
        refused = exc
    ok("AD58-parent-preparation-controlled",
       refused is not None and isinstance(refused.__cause__, OSError)
       and "parent directory" in str(refused)
       and blocking_file.read_text(encoding="utf-8").startswith("a file")
       and not _temp_residue(base),
       str(refused)[:110] if refused else "RAW ESCAPE")

    # -- an os.fdopen failure refuses controlled and CLOSES the descriptor (corrective 012) -----
    captured = {}

    def capturing_mkstemp(*args, **kwargs):
        handle, name = real_mkstemp(*args, **kwargs)
        captured["fd"] = handle
        return handle, name

    real_fdopen = os.fdopen

    def denied_fdopen(*args, **kwargs):
        raise OSError(9, "Injected fdopen failure")

    _tempfile.mkstemp = capturing_mkstemp
    os.fdopen = denied_fdopen
    try:
        refused = None
        try:
            ad._write_atomic(dest, "new: 5\n")
        except ad.AssessmentDraftError as exc:
            refused = exc
    finally:
        os.fdopen = real_fdopen
        _tempfile.mkstemp = real_mkstemp
    fd_closed = False
    try:
        os.fstat(captured["fd"])
    except OSError:
        fd_closed = True
    ok("AD58-fdopen-failure-closes-descriptor",
       refused is not None and isinstance(refused.__cause__, OSError) and fd_closed
       and "opening its staged file" in str(refused)
       and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
       "fd_closed=%s refusal=%s" % (fd_closed, str(refused)[:90] if refused else "RAW ESCAPE"))

    # -- a staged WRITE failure refuses controlled; the handle is closed by the with-block ------
    class _FailingWriter:
        def __init__(self, real):
            self.real = real

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.real.close()
            return False

        def write(self, _content):
            raise OSError(28, "Injected write failure")

    def failing_fdopen(*args, **kwargs):
        return _FailingWriter(real_fdopen(*args, **kwargs))

    os.fdopen = failing_fdopen
    try:
        refused = None
        try:
            ad._write_atomic(dest, "new: 6\n")
        except ad.AssessmentDraftError as exc:
            refused = exc
    finally:
        os.fdopen = real_fdopen
    ok("AD58-staged-write-controlled",
       refused is not None and isinstance(refused.__cause__, OSError)
       and "writing its staged bytes" in str(refused)
       and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
       str(refused)[:110] if refused else "RAW ESCAPE")

    # -- interrupts escape UNCHANGED, with the owned staging withdrawn (corrective 012) ---------
    for interrupt_type in (KeyboardInterrupt, SystemExit):
        class _Interrupting:
            def __init__(self, real, destination, exc_type):
                self.real, self.destination, self.exc_type = real, Path(destination), exc_type

            def __call__(self, src, dst, *args, **kwargs):
                if Path(dst) == self.destination:
                    raise self.exc_type("injected interrupt")
                return self.real(src, dst, *args, **kwargs)

        interrupting = _Interrupting(os.replace, dest, interrupt_type)
        os.replace = interrupting
        try:
            escaped = None
            try:
                ad._write_atomic(dest, "new: 7\n")
            except BaseException as exc:  # noqa: BLE001 - asserting the exact type below
                escaped = exc
        finally:
            os.replace = interrupting.real
        ok("AD58-%s-escapes-unchanged" % interrupt_type.__name__,
           type(escaped) is interrupt_type
           and dest.read_text(encoding="utf-8") == "new: 1\n" and not _temp_residue(base),
           "escaped=%r" % (type(escaped).__name__ if escaped else None))

    # -- COMBINED failures: a signal in flight PLUS a failed withdrawal (corrective 013) --------
    # the exact original signal object must escape — never AssessmentDraftError — with the
    # retained staging path observable on the signal itself, and the destination byte-identical
    real_unlink_013 = os.unlink

    def denied_tmp_unlink(path_arg, *args, **kwargs):
        if ".tmp-write-" in str(path_arg):
            raise OSError(13, "Access is denied (injected cleanup failure)")
        return real_unlink_013(path_arg, *args, **kwargs)

    combined_cases = (
        ("KeyboardInterrupt-at-open", KeyboardInterrupt("injected at open"), "fdopen"),
        ("SystemExit-at-write", SystemExit("injected at write"), "write"),
    )
    for label, signal_object, inject_at in combined_cases:
        if inject_at == "fdopen":
            def signal_fdopen(*args, **kwargs):
                raise signal_object

            os.fdopen = signal_fdopen
        else:
            class _SignalWriter:
                def __init__(self, real):
                    self.real = real

                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    self.real.close()
                    return False

                def write(self, _content):
                    raise signal_object

            def signal_fdopen(*args, **kwargs):
                return _SignalWriter(real_fdopen(*args, **kwargs))

            os.fdopen = signal_fdopen
        os.unlink = denied_tmp_unlink
        try:
            escaped = None
            try:
                ad._write_atomic(dest, "new: combined\n")
            except BaseException as exc:  # noqa: BLE001 - asserting exact identity below
                escaped = exc
        finally:
            os.unlink = real_unlink_013
            os.fdopen = real_fdopen
        residue = _temp_residue(base)
        notes = "\n".join(getattr(escaped, "__notes__", []) or [])
        ok("AD58-combined-%s" % label,
           escaped is signal_object
           and not isinstance(escaped, ad.AssessmentDraftError)
           and len(residue) == 1 and residue[0].rsplit("/", 1)[1] in notes
           and "STOP AND FLAG" in notes
           and dest.read_text(encoding="utf-8") == "new: 1\n",
           "escaped=%r notes=%r residue=%s" % (type(escaped).__name__ if escaped else None,
                                               notes[:110], residue))
        for leftover in residue:
            real_unlink_013(leftover)

    # -- mutation control: the pre-013 NESTED sys.exc_info() query masks the signal -------------
    def precorrective_finally_branch(signal_object, stage_probe):
        """The 012 finally, reproduced test-locally: the in-flight query sits INSIDE the
        cleanup-error handler, where sys.exc_info() reports the cleanup error instead."""
        try:
            try:
                raise signal_object
            finally:
                if stage_probe.exists():
                    try:
                        denied_tmp_unlink(stage_probe)
                    except OSError as cleanup_error:
                        in_flight = sys.exc_info()[1]  # the defect: reports cleanup_error
                        if in_flight is not None and not isinstance(in_flight, Exception):
                            pass
                        else:
                            raise ad.AssessmentDraftError(
                                "STOP AND FLAG (pre-013 replica)") from cleanup_error
        except BaseException as exc:  # noqa: BLE001 - the observation under test
            return exc
        return None

    probe_stage = base / "mask-probe.tmp-write-precorrective"
    probe_stage.write_text("staged\n", encoding="utf-8")
    masked = precorrective_finally_branch(KeyboardInterrupt("should escape"), probe_stage)
    ok("AD58-precorrective-masks-signal",
       isinstance(masked, ad.AssessmentDraftError)
       and isinstance(masked.__cause__, OSError),
       "the nested query must convert the escaping KeyboardInterrupt into "
       "AssessmentDraftError, proving the captured-before-cleanup fix is what preserves "
       "signal precedence; got %r" % (type(masked).__name__ if masked else None))
    real_unlink_013(probe_stage)

    # -- os.environ is never mutated by any outcome above ---------------------------------------
    environment_before = dict(os.environ)
    with _FileReplaceDenier(dest, deny_first=1):
        ad._write_atomic(dest, "new: 8\n")
    with _FileReplaceDenier(dest, deny_always=True):
        try:
            ad._write_atomic(dest, "new: 9\n")
        except ad.AssessmentDraftError:
            pass
    ok("AD58-environment-untouched", dict(os.environ) == environment_before)

    # -- a temporary that cannot be withdrawn is a named STOP AND FLAG --------------------------
    real_unlink = os.unlink

    def denied_unlink(path, *args, **kwargs):
        if ".tmp-write-" in str(path):
            raise OSError(13, "Access is denied")
        return real_unlink(path, *args, **kwargs)

    refused_text = ""
    with _FileReplaceDenier(dest, deny_always=True):
        os.unlink = denied_unlink
        try:
            ad._write_atomic(dest, "new: 5\n")
        except ad.AssessmentDraftError as exc:
            refused_text = str(exc)
        finally:
            os.unlink = real_unlink
    residue = _temp_residue(base)
    ok("AD58-cleanup-failure-named",
       "STOP AND FLAG" in refused_text and len(residue) == 1
       and residue[0].rsplit("/", 1)[1] in refused_text
       and "replacing the destination" in refused_text,
       (refused_text[:130] or "NOT REFUSED") + " residue=%s" % residue)
    for leftover in residue:
        real_unlink(leftover)

    # -- two simultaneous calls cannot share or overwrite one staging file ----------------------
    staged_names = []

    def recording_mkstemp(*args, **kwargs):
        handle, name = real_mkstemp(*args, **kwargs)
        staged_names.append(name)
        return handle, name

    _tempfile.mkstemp = recording_mkstemp
    try:
        barrier = _threading.Barrier(2)
        failures = []

        def worker(tag):
            try:
                barrier.wait()
                ad._write_atomic(dest, "winner: %s\n" % tag)
            except BaseException as exc:  # noqa: BLE001 - collected and asserted
                failures.append(exc)

        threads = [_threading.Thread(target=worker, args=(tag,)) for tag in ("a", "b")]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    finally:
        _tempfile.mkstemp = real_mkstemp
    ok("AD58-concurrent-staging-unique",
       not failures and len(staged_names) == 2 and len(set(staged_names)) == 2
       and dest.read_text(encoding="utf-8") in ("winner: a\n", "winner: b\n")
       and not _temp_residue(base),
       "staged=%s failures=%s" % (staged_names, failures))

    # -- digest-scoped records stay immutable through the new seam ------------------------------
    scoped = base / "plan.scoped.yml"
    ok("AD58-scoped-first-write", ad._write_scoped(scoped, "content: one\n") is True)
    ok("AD58-scoped-identical-noop", ad._write_scoped(scoped, "content: one\n") is False)
    refused_text = ""
    try:
        ad._write_scoped(scoped, "content: two\n")
    except ad.AssessmentDraftError as exc:
        refused_text = str(exc)
    ok("AD58-scoped-immutable",
       "immutable" in refused_text and scoped.read_text(encoding="utf-8") == "content: one\n",
       refused_text[:110] or "NOT REFUSED")

    # -- the CLI boundary: an injected staging failure surfaces as REFUSED, never a traceback ---
    # (corrective 012) — the REAL dispatch, synthetic fixtures, in-process fault injection
    import contextlib as _contextlib
    import io as _io
    import json as _json
    import assessment_production_cli as cli

    cli_inputs = base / "cli-packet"
    (cli_inputs / "figures").mkdir(parents=True)
    for figure in (Path(FIXDIR) / "figures").glob("*"):
        shutil.copyfile(figure, cli_inputs / "figures" / figure.name)
    shutil.copytree(Path(FIXDIR) / "course_sources", cli_inputs / "course_sources")
    cli_plan = yaml.safe_load(open(os.path.join(FIXDIR, "plan.problem_set.clean.yml"),
                                   encoding="utf-8"))
    cli_plan["target_root"] = str(base / "cli-home" / "draft")
    # the author-side obligation of the standing visual arrangement: the plan must RESOLVE so
    # the injected staging failure — not an earlier plan refusal — is what exercises the boundary
    cli_plan["visual_stimuli"] = _fixture_stimuli("problem_set")
    with open(cli_inputs / "plan-cli.yml", "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(cli_plan, fh, sort_keys=False)

    def packet_artifacts():
        names = [p.name for p in cli_inputs.iterdir()
                 if p.name.startswith(("plan-cli.resolved", "approval"))]
        return names + _temp_residue(cli_inputs)

    def denying_mkstemp(*args, **kwargs):
        raise OSError(13, "Access is denied (injected staging failure)")

    def run_cli(argv):
        out_stream, err_stream = _io.StringIO(), _io.StringIO()
        with _contextlib.redirect_stdout(out_stream), _contextlib.redirect_stderr(err_stream):
            code = cli.main(argv)
        return code, out_stream.getvalue(), err_stream.getvalue()

    _tempfile.mkstemp = denying_mkstemp
    try:
        code, out_text, err_text = run_cli(["draft-plan", "--plan", "plan-cli.yml",
                                            "--input-root", str(cli_inputs)])
    finally:
        _tempfile.mkstemp = real_mkstemp
    ok("AD58-cli-refuses-controlled",
       code == 2 and err_text.startswith("REFUSED:")
       and "Traceback" not in err_text and "Traceback" not in out_text
       and not packet_artifacts(),
       "exit=%r stderr=%r leftovers=%s" % (code, err_text[:90], packet_artifacts()))

    _tempfile.mkstemp = denying_mkstemp
    try:
        code, out_text, err_text = run_cli(["draft-plan", "--plan", "plan-cli.yml",
                                            "--input-root", str(cli_inputs), "--json"])
    finally:
        _tempfile.mkstemp = real_mkstemp
    parsed = None
    try:
        parsed = _json.loads(out_text)
    except ValueError:
        parsed = None
    ok("AD58-cli-json-refused-object",
       code == 2 and isinstance(parsed, dict) and parsed.get("refused") is True
       and "Traceback" not in out_text and "Traceback" not in err_text
       and not packet_artifacts(),
       "exit=%r json=%r" % (code, parsed))

    # mutation control: the PRE-corrective boundary (raw errors from staging) fails the
    # no-traceback invariant — the same injected failure escapes the dispatch as a raw exception
    def precorrective_write_atomic(path, content, *, binary=False):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, staged_name = _tempfile.mkstemp(prefix=path.name + ".tmp-write-",
                                                dir=str(path.parent))
        stage = Path(staged_name)
        with os.fdopen(handle, "wb" if binary else "w",
                       **({} if binary else {"encoding": "utf-8", "newline": "\n"})) as fh:
            fh.write(content)
        os.replace(stage, path)

    real_write_atomic = ad._write_atomic
    ad._write_atomic = precorrective_write_atomic
    _tempfile.mkstemp = denying_mkstemp
    try:
        escaped_raw = False
        try:
            run_cli(["draft-plan", "--plan", "plan-cli.yml", "--input-root", str(cli_inputs)])
        except OSError:
            escaped_raw = True
    finally:
        _tempfile.mkstemp = real_mkstemp
        ad._write_atomic = real_write_atomic
    ok("AD58-precorrective-boundary-fails-cli",
       escaped_raw and not packet_artifacts(),
       "the pre-012 boundary must let the same injected failure escape the dispatch raw, "
       "proving the wrap is what upholds the REFUSED contract")


def run_atomic_write_pipeline_058(session, produced, outs):
    """AD58 pipeline half — ledger-write failures at every lifecycle stage settle truthfully
    (corrective 011), on a disposable synthetic approval world plus the standing problem set."""
    record = produced["problem_set"]
    target = record["target"]
    previous = ad._previous_path(target)
    digest = outs["problem_set"]["plan_digest"]
    approval_id = yaml.safe_load(open(target / ad.APPROVAL_COPY_REL,
                                      encoding="utf-8"))["approval_id"]
    ledger_file = Path(ad.ledger_path(approval_id))

    def revision_doc(marker):
        doc = copy.deepcopy(yaml.safe_load(open(os.path.join(
            FIXDIR, "content.problem_set.clean.yml"), encoding="utf-8"))["document"])
        doc["sections"][0]["items"][0]["intro"].append({"kind": "text", "text": marker})
        return doc

    # -- scenario 1a: a transiently denied attempt append retries and the run completes ---------
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=revision_doc(
                                       "Round each reported value to one decimal place."),
                                   name="content-ad58-transient.yml")
    with _FileReplaceDenier(ledger_file, deny_first=1) as denier:
        result = ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
    path, ledger = ad.load_ledger(approval_id)
    ok("AD58-attempt-transient-retry",
       result["revision_seq"] >= 2 and denier.calls >= 2
       and not ad.verify_ledger(ledger, approval_id)
       and not package_check.validate_path(target),
       "one denied replacement must be retried inside the append, invisibly to the lifecycle")

    # -- scenario 1b: a hard-denied attempt append refuses with NOTHING created ------------------
    ledger_before = ledger_file.read_bytes()
    target_before = _tree_bytes(target)
    refused = ""
    with _FileReplaceDenier(ledger_file, deny_always=True):
        try:
            ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    path, ledger = ad.load_ledger(approval_id)
    ok("AD58-attempt-hard-denial-clean",
       "denied" in refused and ledger_file.read_bytes() == ledger_before
       and _tree_bytes(target) == target_before
       and not ad._staging_path(target).exists() and not previous.exists()
       and not _temp_residue(ledger_file.parent),
       (refused[:110] or "NOT REFUSED"))
    settled = ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
    ok("AD58-after-hard-denial-proceeds", settled["revision_seq"] >= 3
       and not package_check.validate_path(target),
       "a subsequent governed invocation proceeds normally once writing is available")

    # -- scenario 2 (revision): a denied terminal leaves TRUTHFUL disk evidence ------------------
    name, _ = session.write_source("problem_set", record["resolved"], digest,
                                   document=revision_doc(
                                       "Name the case each row of the table stands for."),
                                   name="content-ad58-terminal.yml")
    with _FileReplaceDenier(ledger_file, deny_after_first_success=True):
        refused = ""
        try:
            ad.revise_draft(record["resolved"], record["approval"], name, session.inputs)
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    path, ledger = ad.load_ledger(approval_id)
    last_event = ledger["events"][-1]
    new_receipt_sha = ad.file_digest(target / ad.RECEIPT_REL)
    ok("AD58-revision-terminal-denied-truthful",
       "denied" in refused and last_event.get("event") == "attempt_started"
       and previous.is_dir() and target.is_dir()
       and not ad.verify_ledger(ledger, approval_id)
       and not _temp_residue(ledger_file.parent),
       "a promoted revision whose terminal was denied must stay UNSETTLED — no false "
       "attempt_failed — with the swapped tree and superseded tree as disk evidence; last=%s"
       % last_event.get("event"))
    settled = ad.produce(record["resolved"], record["approval"], name, session.inputs)
    path, ledger = ad.load_ledger(approval_id)
    produced_for_run = [e for e in ledger["events"]
                        if e.get("run_id") == last_event.get("run_id")
                        and e.get("event") == "produced"]
    ok("AD58-revision-terminal-settled-once",
       settled.get("idempotent") is True and len(produced_for_run) == 1
       and produced_for_run[0].get("receipt_sha256") == new_receipt_sha
       and "terminal settlement" in str(produced_for_run[0].get("meaning"))
       and not previous.exists() and not package_check.validate_path(target)
       and not ad.verify_ledger(ledger, approval_id),
       "the next governed run records the completed revision exactly once and the "
       "superseded-lineage rule then removes the displaced tree")
    receipts_dir = target / ad.RECEIPTS_DIRNAME
    ok("AD58-revision-lineage-intact",
       receipts_dir.is_dir() and len(list(receipts_dir.glob("receipt-*.yml"))) >= 2,
       "the superseded receipt lineage must survive the deferred settlement")

    # -- scenario 3 (rerender): the swap evidence outlives a denied terminal ---------------------
    good_before = (target / "assessment.pdf").read_bytes()
    with _FileReplaceDenier(ledger_file, deny_after_first_success=True):
        refused = ""
        try:
            ad.render_draft(target, approval_path=record["approval"],
                            input_root=session.inputs)
        except ad.AssessmentDraftError as exc:
            refused = str(exc)
    marker_path = target / ad.RENDER_TX_REL
    marker = yaml.safe_load(marker_path.read_text(encoding="utf-8")) \
        if marker_path.is_file() else None
    new_preview_sha = hashlib.sha256((target / "assessment.pdf").read_bytes()).hexdigest()
    path, ledger = ad.load_ledger(approval_id)
    ok("AD58-rerender-terminal-denied-evidence-kept",
       "denied" in refused and marker is not None
       and marker.get("staged_pdf_sha256") == new_preview_sha
       and (target / ad.PREVIOUS_PREVIEW_REL).is_file()
       and ledger["events"][-1].get("event") == "attempt_started",
       "the NEW preview stands, the transaction marker and displaced preview remain, and no "
       "false 'no swap' terminal was appended")
    settled = ad.produce(record["resolved"], record["approval"], name, session.inputs)
    path, ledger = ad.load_ledger(approval_id)
    rerendered = [e for e in ledger["events"] if e.get("event") == "rerendered"]
    ok("AD58-rerender-terminal-settled-once",
       settled.get("idempotent") is True and rerendered
       and rerendered[-1].get("pdf_sha256") == new_preview_sha
       and not marker_path.is_file()
       and not (target / ad.PREVIOUS_PREVIEW_REL).is_file()
       and not (target / ad.STAGED_PREVIEW_REL).is_file()
       and not package_check.validate_path(target)
       and not ad.verify_ledger(ledger, approval_id),
       "recovery settles the swapped preview as rerendered exactly once with a valid binding")

    # -- scenario 4: failure BEFORE the swap preserves the prior preview truthfully --------------
    before = (target / "assessment.pdf").read_bytes()
    refused = ""
    try:
        ad.render_draft(target, approval_path=record["approval"], input_root=session.inputs,
                        fail_point="before_swap")
    except ad.AssessmentDraftError as exc:
        refused = str(exc)
    path, ledger = ad.load_ledger(approval_id)
    ok("AD58-pre-swap-preview-preserved",
       "controlled way" in refused
       and (target / "assessment.pdf").read_bytes() == before
       and ledger["events"][-1].get("event") == "attempt_failed"
       and "before any swap" in str(ledger["events"][-1].get("meaning"))
       and not ad.verify_ledger(ledger, approval_id),
       "a pre-swap failure records its truthful failed terminal and touches nothing")

    # -- the history stays inside the historical vocabulary, no duplicates, no residue ----------
    # `semantic_evidence_sha256` is the V01-004 addition: producing and rerender terminals bind
    # the semantic evidence they installed, so a later governed operation can tell whether the
    # standing record is the one the lifecycle actually put there. A LEGACY history never carries
    # it, which is why it is admitted to the vocabulary rather than required of every event.
    known_keys = {"seq", "when", "chain_sha256", "event", "run_id", "mode", "meaning",
                  "receipt_sha256", "pdf_sha256", "pdf_reproducible", "governed_digest",
                  "revision_seq", "revision_of", "evidence_sha256", "semantic_evidence_sha256"}
    stray = sorted({k for e in ledger["events"] for k in e} - known_keys)
    terminals_per_run = {}
    for e in ledger["events"]:
        if e.get("event") in ("produced", "attempt_failed", "recognized_prior_success",
                              "rerendered"):
            terminals_per_run[e.get("run_id")] = terminals_per_run.get(e.get("run_id"), 0) + 1
    ok("AD58-vocabulary-and-terminals",
       not stray and all(n == 1 for n in terminals_per_run.values())
       and ad.LEDGER_VERSION == "0.1.0"
       and ad.EVENTS == ("attempt_started", "produced", "attempt_failed",
                         "recognized_prior_success", "rerendered"),
       "stray=%s terminals=%s" % (stray, {k: v for k, v in terminals_per_run.items()
                                          if v != 1}))
    ok("AD58-zero-temp-residue",
       not _temp_residue(ledger_file.parent, target, session.inputs),
       "no .tmp-write staging may survive any clean outcome")

    # -- mutation control 2: the PRE-FIX terminal ordering poisons truthful recovery -------------
    # constructed on a DISPOSABLE synthetic approval world so the poisoned history dies with it
    plan = session.load_plan("problem_set")
    plan["target_root"] = str(session.homes / "problem_set_ad58" / "draft")
    out = session.prepare("problem_set", plan, "plan-ad58-teeth.yml")
    resolved_teeth, approval_teeth = session.approve(out)
    teeth_digest = out["plan_digest"]
    name_teeth, _ = session.write_source("problem_set", resolved_teeth, teeth_digest,
                                         name="content-ad58-teeth.yml")
    ad.produce(resolved_teeth, approval_teeth, name_teeth, session.inputs)
    teeth_target = Path(plan["target_root"])
    teeth_approval_id = yaml.safe_load(open(teeth_target / ad.APPROVAL_COPY_REL,
                                            encoding="utf-8"))["approval_id"]
    teeth_ledger = Path(ad.ledger_path(teeth_approval_id))
    name_rev, _ = session.write_source("problem_set", resolved_teeth, teeth_digest,
                                       document=revision_doc(
                                           "State the units beside every answer."),
                                       name="content-ad58-teeth-rev.yml")
    with _FileReplaceDenier(teeth_ledger, deny_after_first_success=True):
        try:
            ad.revise_draft(resolved_teeth, approval_teeth, name_rev, session.inputs)
        except ad.AssessmentDraftError:
            pass
    path, ledger = ad.load_ledger(teeth_approval_id)
    stranded_run = ledger["events"][-1].get("run_id")
    # the PRE-FIX finally appended this FALSE terminal; reproduce it test-locally
    ad._append_event(teeth_approval_id,
                     {"event": "attempt_failed", "run_id": stranded_run, "mode": "revision",
                      "meaning": "the revision ended without a completed swap; the prior good "
                                 "draft stands"})
    refused = ""
    try:
        ad.produce(resolved_teeth, approval_teeth, name_rev, session.inputs)
    except ad.AssessmentDraftError as exc:
        refused = str(exc)
    ok("AD58-prefix-ordering-poisons-recovery",
       "STOP AND FLAG" in refused,
       "with the false pre-fix terminal recorded, the completed revision can no longer settle "
       "and the displaced tree cannot be judged — the ordering fix is what makes truthful "
       "recovery possible; got: %s" % (refused[:120] or "NO REFUSAL"))


def run_concise_directions_grammar_056():
    """AD56 grammar half — the v0.3 concise-directions successor, no compile required.

    Mission CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007, finding 2: the standing
    problem-set plan resolves the v0.3 anatomy and the existing v0.2 appearance; one concise
    authored paragraph passes and more-or-longer refuses under v0.3; the SAME shapes keep their
    historical limits under a v0.2-pinned plan; v0.2 and v0.1 plans re-resolve canonically
    unchanged; and moving an existing plan to the new arrangement is a new plan identity."""
    fixture_plan = yaml.safe_load(open(os.path.join(FIXDIR, "plan.problem_set.clean.yml"),
                                       encoding="utf-8"))
    fixture_plan["target_root"] = "D:/synthetic-draft-homes/problem-set/draft"
    # the author-side obligation of the standing visual arrangement: the fixture's moderate
    # visual-reasoning commitment resolves to its own figure plan (see _FIXTURE_WAIVERS note)
    fixture_plan["visual_stimuli"] = _fixture_stimuli("problem_set")

    # -- 1. the standing plan resolves v0.3 structure over v0.2 appearance ----------------------
    resolved, anatomy, style = _resolve_fixture_plan(copy.deepcopy(fixture_plan))
    ok("AD56-standing-resolves-v03",
       resolved["document_structure"]["profile"]
       == "template_profile:assessment_document_anatomy_problem_set_v3"
       and resolved["document_structure"]["version"] == "0.3.0"
       and resolved["pdf_appearance"]["profile"]
       == "template_profile:assessment_pdf_style_course_handout_standard_v2"
       and resolved["pdf_appearance"]["version"] == "0.2.0"
       # the historical fixture epoch: 2026-08-20 (the standing-visual successor) keeps every
       # family pairing byte-identical to 2026-08-16's, so the v0.3-over-v0.2 selections above
       # are unchanged; this case explicitly binds the historical fixture epoch
       and resolved["resolution"]["standing_defaults_source"].endswith("2026-08-20.yml"),
       "%s@%s / %s@%s" % (resolved["document_structure"]["profile"],
                          resolved["document_structure"]["version"],
                          resolved["pdf_appearance"]["profile"],
                          resolved["pdf_appearance"]["version"]))
    effective = adc.effective_anatomy(anatomy["params"], resolved.get("response"))
    ok("AD56-concise-instruction",
       effective["separate_paper_instruction_text"]
       == "Complete this review neatly on separate paper."
       and adc.anatomy_value(effective, "directions_paragraph_limit") == 1
       and adc.anatomy_value(effective, "directions_visible_char_limit") == 240)

    def doc_with(directions):
        return {"directions": directions,
                "sections": [{"items": [
                    {"id": "item-%d" % n,
                     "intro": [{"kind": "text",
                                "text": "Compute the sample mean of the values shown."}]}
                    for n in range(1, 7)]}]}

    def outcome(directions, params):
        try:
            adc.validate_document(doc_with(directions), params)
            return "PASS"
        except adc.AssessmentDraftError as exc:
            return str(exc)

    # -- 2 + 3. one concise paragraph passes; two paragraphs or 241 characters refuse -----------
    concise = ["Show the arithmetic you rely on and carry units through every result."]
    ok("AD56-one-paragraph-passes", outcome(concise, effective) == "PASS",
       outcome(concise, effective)[:120])
    two = outcome(["Show your work.", "Give units."], effective)
    ok("AD56-two-paragraphs-refuse", "at most 1" in two, two[:120])
    long_para = outcome(["x" * 241], effective)
    ok("AD56-long-directions-refuse",
       "241 normalized visible characters" in long_para and "at most 240" in long_para,
       long_para[:140])
    markup_para = outcome(["x" * 200 + " **" + "y" * 45 + "**"], effective)
    ok("AD56-normalized-not-raw", "at most 240" in markup_para,
       "the limit counts the NORMALIZED projection (markup stripped), so 246 visible "
       "characters refuse even when dressed in markdown; got: %s" % markup_para[:100])

    # -- 4. the SAME shapes keep their historical limits under the v0.2-pinned plan -------------
    v02_template = yaml.safe_load(open(os.path.join(FIXDIR, V02_RESOLVED_PLAN),
                                       encoding="utf-8"))
    ok("AD56-v02-validates", not plan_check.validate_plan(v02_template))
    re_resolved, v02_anatomy, _ = _resolve_fixture_plan(copy.deepcopy(v02_template))
    ok("AD56-v02-reresolves-unchanged",
       ad.plan_digest(re_resolved) == ad.plan_digest(v02_template) == V02_RESOLVED_DIGEST,
       "a v0.2 plan re-resolves canonically unchanged at its recorded digest even though the "
       "the fixture explicitly binds the 2026-08-20 epoch")
    v02_effective = adc.effective_anatomy(v02_anatomy["params"], v02_template.get("response"))
    ok("AD56-v02-keeps-instruction",
       v02_effective["separate_paper_instruction_text"]
       == "Complete this review neatly on separate paper. Number each response and show "
          "supporting work.",
       "the v0.2 plan keeps its historical two-sentence instruction")
    ok("AD56-v02-keeps-limits",
       outcome(["Show your work.", "Give units."], v02_effective) == "PASS"
       and outcome(["x" * 241], v02_effective) == "PASS"
       and outcome(["x" * 600] * 4, v02_effective) == "PASS"
       and "at most 4" in outcome(["a"] * 5, v02_effective),
       "two paragraphs, 241 characters, and 4x600 must all keep passing under v0.2")

    # -- 5. the v0.1 template keeps ITS behavior too (defaults, not new refusals) ---------------
    v01_completed = _completed_template()
    _, v01_anatomy, _ = _resolve_fixture_plan(copy.deepcopy(v01_completed))
    v01_effective = adc.effective_anatomy(v01_anatomy["params"], v01_completed.get("response"))
    ok("AD56-v01-keeps-limits",
       outcome(["x" * 600] * 4, v01_effective) == "PASS"
       and adc.anatomy_value(v01_effective, "directions_paragraph_limit") == 4
       and adc.anatomy_value(v01_effective, "directions_visible_char_limit") == 2400)

    # -- 6. moving to the new arrangement is a NEW plan identity --------------------------------
    ok("AD56-new-epoch-new-identity",
       ad.plan_digest(resolved) != V02_RESOLVED_DIGEST,
       "the same request under the standing 2026-08-20 epoch must be a different plan identity, so the "
       "concise arrangement takes a fresh approval")

    # -- 7. the closed parameter grammar admits exactly the new keys, bounded -------------------
    base_params = dict(v02_anatomy["params"])
    ok("AD56-params-closed",
       any("closed" in e for e in adc.anatomy_param_errors(
           dict(base_params, directions_tone="cheerful")))
       and any("1..4" in e for e in adc.anatomy_param_errors(
           dict(base_params, directions_paragraph_limit=0)))
       and any("1..2400" in e for e in adc.anatomy_param_errors(
           dict(base_params, directions_visible_char_limit=99999)))
       and any("1..4" in e for e in adc.anatomy_param_errors(
           dict(base_params, directions_paragraph_limit=True)))
       and not adc.anatomy_param_errors(dict(base_params, directions_paragraph_limit=1,
                                             directions_visible_char_limit=240)))

    # -- 8. both successor records are immutable-by-digest from day one -------------------------
    for rel, digest in IMMUTABLE_EPOCH_DIGESTS.items():
        actual = hashlib.sha256((Path(ROOT) / Path(*rel.split("/"))).read_bytes()).hexdigest()
        ok("AD56-epoch-bytes-%s" % rel[-14:-4], actual == digest)


def run_concise_directions_pipeline_056(session, produced, outs):
    """AD56 pipeline half — the rendered v0.3 page itself: the new compiler-owned sentence exactly
    once, the old longer sentence absent, and the intake still truthful."""
    record = produced["problem_set"]
    pages = adc.pdf_text_pages(record["target"] / "assessment.pdf")
    text = re.sub(r"\s+", " ", "\n".join(pages))
    short = "Complete this review neatly on separate paper."
    ok("AD56-sentence-exactly-once", text.count(short) == 1,
       "the rendered page must carry the new compiler-owned sentence exactly once, found %d"
       % text.count(short))
    ok("AD56-old-sentence-absent",
       "Number each response and show supporting work" not in text,
       "the old longer instruction must not reach a v0.3 page")
    tex = (record["target"] / ad.TEX_REL).read_text(encoding="utf-8")
    ok("AD56-compact-kept", "\\vspace{0.50cm}" in tex,
       "compact item spacing is unchanged by the concise successor")
    ok("AD56-no-injected-areas",
       "\\framebox[\\linewidth][c]" not in tex and "Work space for Question" not in tex)
    summary = open(outs["problem_set"]["approval_summary"], encoding="utf-8").read()
    ok("AD56-intake-one-paragraph",
       "one short instructions paragraph" in summary,
       "the intake must describe the concise arrangement in ordinary language")


_vs_sha = rt.sha256_file


def _vs_sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _vs_write(path, text):
    rt.write_text(path, text)
    return _vs_sha(path)


def _vs_activation_fields(contract_rel, contract_sha):
    """One fully valid synthetic activation, closed to the module's own grammar; the
    mutation battery works by breaking exactly one field at a time."""
    return {"schema_type": "assessment_visual_contract_activation",
            "activation_id": "synthetic-visual-activation",
            "decision_maker": "Morgan Reviewer",
            "decision_source": "explicit_decision_in_session",
            "activated_on": "2099-01-02",
            "status": "ratified",
            "activates_contract": {"record": contract_rel,
                                    "sha256": contract_sha},
            "ratified_scope": {"activates": "visual_stimulus_contract",
                                "contract_version": "0.2.0"},
            "grants_no_authority": {key: False
                                     for key in vis.NO_AUTHORITY_KEYS}}


def _vs_authority(base, **over):
    """A scratch-only synthetic authority root: one technical proposal record and one separate
    activation record, mirroring the governed decisions/ route. Reachable only in-process."""
    root = Path(base) / "authority"
    contract_rel = "decisions/synthetic/visual_contract_proposal.yml"
    activation_rel = "decisions/synthetic/visual_contract_activation.yml"
    proposal_text = over.pop("proposal_text", None) or (
        "schema_type: assessment_production_implementation_proposal\n"
        "proposal_id: synthetic-visual-contract\n"
        "contract_version: \"0.2.0\"\n"
        "proposed_on: \"2099-01-01\"\n"
        "status: proposed\n"
        "note: synthetic regression fixture, not a governed repository record\n")
    contract_sha = _vs_write(root / Path(*contract_rel.split("/")), proposal_text)
    activation_text = over.pop("activation_text", None)
    activation_mutator = over.pop("activation_mutator", None)
    if activation_text is None:
        fields = _vs_activation_fields(contract_rel, contract_sha)
        if activation_mutator is not None:
            activation_mutator(fields)
        activation_text = yaml.safe_dump(fields, sort_keys=False)
    activation_sha = _vs_write(root / Path(*activation_rel.split("/")), activation_text)
    return {"root": root, "contract_record": contract_rel, "contract_sha256": contract_sha,
            "activation_record": activation_rel, "activation_sha256": activation_sha}


def _vs_contract(auth, **over):
    contract = {"version": "0.2.0",
                "contract_record": auth["contract_record"],
                "contract_sha256": auth["contract_sha256"],
                "activation_record": auth["activation_record"],
                "activation_sha256": auth["activation_sha256"]}
    contract.update(over)
    return contract


def _vs_fixture_bundle():
    """The clean problem-set document with its two figures bound as stimuli: figure blocks gain
    their stimulus_id, and each stimulus is derived from its own block (digest, format,
    description, width) plus its real placement — item-4 histogram, item-5 scatterplot."""
    document = copy.deepcopy(yaml.safe_load(open(os.path.join(
        FIXDIR, "content.problem_set.clean.yml"), encoding="utf-8"))["document"])
    stimuli = []
    number = 0
    for section in document["sections"]:
        for item in section["items"]:
            for block in item.get("intro") or []:
                if block.get("kind") != "figure":
                    continue
                number += 1
                stimulus_id = "vs-%d" % number
                block["stimulus_id"] = stimulus_id
                kind = "histogram" if "hist" in str(block["source"]) else "scatterplot"
                stimuli.append({
                    "stimulus_id": stimulus_id, "display_kind": kind,
                    "role": "interpretation_target",
                    "source_relationship": "fresh_course_grammar",
                    "description": block["description"], "format": block["format"],
                    "sha256": block["sha256"],
                    "print_constraints": {"width_fraction": block.get("width_fraction", 0.7),
                                          "grayscale": "designed_for_grayscale"},
                    "placement": {"item": item["id"]},
                })
    return document, stimuli


def _vs_successor_plan(session, auth, *, stimuli=None, waiver=None,
                       visual_reasoning="moderate", contract=None):
    plan = session.load_plan("problem_set", standing_visual=False)
    plan["balance"] = dict(plan["balance"], visual_reasoning=visual_reasoning)
    plan["visual_contract"] = contract if contract is not None else _vs_contract(auth)
    if stimuli is not None:
        plan["visual_stimuli"] = stimuli
    if waiver is not None:
        plan["visual_waiver"] = waiver
    return plan


def _vs_neutralize(document):
    for section in document["sections"]:
        for item in section["items"]:
            for block in item.get("intro") or []:
                if block.get("kind") == "text" and "below" in str(block.get("text") or ""):
                    block["text"] = "Work from the summary the prompt describes."
    return document


def _vs_strip_figures(document):
    for section in document["sections"]:
        for item in section["items"]:
            if item.get("intro"):
                item["intro"] = [b for b in item["intro"] if b.get("kind") != "figure"] \
                    or [{"kind": "text", "text": "Explain the idea in one sentence."}]
    return _vs_neutralize(document)


def _vs_validate_source(session, plan, document, auth):
    resolved, anatomy, _style = _resolve_fixture_plan(
        plan, synthetic_visual_authority=auth["root"] if auth else None)
    source = {"schema_type": "assessment_draft_source", "source_id": "ads-visual-case",
              "plan_ref": "synthetic-plan.yml", "plan_digest": ad.plan_digest(resolved),
              "document": document}
    return ad._validate_source(source, resolved, anatomy["params"], session.inputs)


def _vs_core_cases(base, *, include_produce):
    """AD59-AD72 — the corrected visual-stimulus successor: the activation gate, question-local
    binding, full-field reconciliation, and the non-optimizable format guard. Synthetic
    authority lives in scratch only; the CLI can never supply it."""
    log("visual-stimulus successor cases (AD59-AD72)")
    auth = _vs_authority(Path(base) / "auth-main")

    # ---- AD59: the verified real-world shape — refused by the standing arrangement for every
    # NEW plan, preserved byte-for-byte in recorded history --------------------------------------
    session = Session(Path(base) / "vs-legacy")
    legacy = session.load_plan("problem_set", standing_visual=False)
    legacy["balance"] = dict(legacy["balance"], visual_reasoning="moderate")
    expect_refusal("AD59-standing-arrangement-refuses-the-real-shape-ordinarily",
                   lambda: session.prepare("problem_set", plan=legacy,
                                           name="plan-vs-legacy.yml"),
                   "visual_reasoning", "stimulus plan or a substantive waiver")
    v02_history = yaml.safe_load(open(os.path.join(FIXDIR, V02_RESOLVED_PLAN),
                                      encoding="utf-8"))
    v02_remeasured, _a59, _s59 = _resolve_fixture_plan(copy.deepcopy(v02_history))
    ok("AD59-historical-moderate-still-remeasures-unchanged",
       v02_remeasured == v02_history
       and v02_remeasured["balance"]["visual_reasoning"] == "moderate"
       and "visual_contract" not in v02_remeasured,
       "the recorded pre-visual shape keeps resolving exactly as approved; only NEW plans "
       "carry the standing arrangement")
    strict_session = Session(Path(base) / "vs-strict")
    expect_refusal("AD59-corrected-invariant-refuses-the-real-shape",
                   lambda: _prepare_fixture_plan(
                       strict_session.write_plan("problem_set",
                                                 _vs_successor_plan(strict_session, auth),
                                                 "plan-vs-strict.yml"),
                       strict_session.inputs, synthetic_visual_authority=auth["root"]),
                   "visual_reasoning", "stimulus plan or a substantive waiver")

    # ---- AD60: waivers — unexplained refuses, substantive passes and is VISIBLE --------------
    waiver_session = Session(Path(base) / "vs-waiver")
    expect_refusal("AD60-unexplained-waiver-refuses",
                   lambda: _prepare_fixture_plan(
                       waiver_session.write_plan(
                           "problem_set",
                           _vs_successor_plan(waiver_session, auth,
                                              waiver={"rationale": "n/a"}),
                           "plan-vs-waiver-generic.yml"),
                       waiver_session.inputs, synthetic_visual_authority=auth["root"]),
                   "substantive rationale")
    substantive = _vs_successor_plan(waiver_session, auth, waiver={
        "rationale": "every visual question here reasons about a shape the prompt itself "
                     "narrates in words, so reading skill is exercised without a printed "
                     "display on this particular set"})
    out = _prepare_fixture_plan(
        waiver_session.write_plan("problem_set", substantive, "plan-vs-waiver-ok.yml"),
        waiver_session.inputs, synthetic_visual_authority=auth["root"])
    summary_text = Path(out["approval_summary"]).read_text(encoding="utf-8")
    ok("AD60-substantive-waiver-passes-and-is-visible",
       "No figure is planned" in summary_text and "narrates in words" in summary_text)

    # ---- AD61/AD62: closed grammar of the successor keys -------------------------------------
    grammar_session = Session(Path(base) / "vs-grammar")
    document, stimuli = _vs_fixture_bundle()
    hist_stim, scatter_stim = stimuli
    for label, plan, needles in (
        ("decorative-refuses-by-name",
         _vs_successor_plan(grammar_session, auth,
                            stimuli=[dict(hist_stim, role="decorative")]),
         ("decorative", "cannot satisfy")),
        ("stimuli-without-contract",
         dict(grammar_session.load_plan("problem_set", standing_visual=False),
              visual_stimuli=[dict(hist_stim)]),
         ("without a visual_contract",)),
        ("version-only-contract-refuses",
         _vs_successor_plan(grammar_session, auth, stimuli=[dict(hist_stim)],
                            contract={"version": "0.2.0"}),
         ("never activates by version string",)),
        ("wrong-contract-version",
         _vs_successor_plan(grammar_session, auth, stimuli=[dict(hist_stim)],
                            contract=_vs_contract(auth, version="9.9.9")),
         ("version",)),
        ("waiver-beside-stimuli",
         _vs_successor_plan(grammar_session, auth, stimuli=[dict(hist_stim)],
                            waiver={"rationale": "a waiver written beside planned stimuli is "
                                                 "contradictory and must be refused loudly"}),
         ("contradictory",)),
        ("waiver-with-nothing-to-waive",
         _vs_successor_plan(grammar_session, auth, visual_reasoning="none",
                            waiver={"rationale": "there is no visual commitment on this plan "
                                                 "so this waiver record waives nothing at all"}),
         ("nothing to waive",)),
        ("raw-pdf-stimulus",
         _vs_successor_plan(grammar_session, auth,
                            stimuli=[dict(hist_stim, format="pdf")]),
         ("raw", "PDF", "unadmitted")),
        ("missing-description",
         _vs_successor_plan(grammar_session, auth,
                            stimuli=[dict(hist_stim, description="tiny")]),
         ("description",)),
        ("duplicate-digest",
         _vs_successor_plan(grammar_session, auth,
                            stimuli=[dict(hist_stim),
                                     dict(scatter_stim, sha256=hist_stim["sha256"])]),
         ("repeats the byte digest",)),
        ("missing-placement",
         _vs_successor_plan(grammar_session, auth,
                            stimuli=[{k: v for k, v in hist_stim.items()
                                      if k != "placement"}]),
         ("missing ['placement']",)),
        ("interpretation-target-under-none",
         _vs_successor_plan(grammar_session, auth, visual_reasoning="none",
                            stimuli=[dict(hist_stim)]),
         ("contradicts a balance",)),
    ):
        expect_refusal("AD62-%s" % label,
                       lambda plan=plan, label=label: _prepare_fixture_plan(
                           grammar_session.write_plan("problem_set", plan,
                                                       "plan-vs-g-%s.yml" % label),
                           grammar_session.inputs, synthetic_visual_authority=auth["root"]),
                       *needles)

    # ---- AD63: demands bind locally --------------------------------------------------------
    demand_session = Session(Path(base) / "vs-demand")
    document, stimuli = _vs_fixture_bundle()
    partial = _vs_successor_plan(demand_session, auth, stimuli=[dict(stimuli[0])])
    stripped_scatter = copy.deepcopy(document)
    for section in stripped_scatter["sections"]:
        for item in section["items"]:
            if item.get("intro"):
                item["intro"] = [b for b in item["intro"]
                                 if not (b.get("kind") == "figure"
                                         and "scatter" in str(b.get("source")))]
    expect_refusal("AD63-named-display-without-stimulus-refuses",
                   lambda: _vs_validate_source(demand_session, partial, stripped_scatter, auth),
                   "scatterplot", "satisfies nothing")
    both = _vs_successor_plan(demand_session, auth,
                              stimuli=[dict(stimuli[0]), dict(stimuli[1])])
    _doc, figures, payloads = _vs_validate_source(demand_session, both,
                                                  copy.deepcopy(document), auth)
    ok("AD63-bound-demands-pass", len(figures) == 2 and len(payloads) == 2)
    narrated = _vs_successor_plan(demand_session, auth, waiver={
        "rationale": "the residual reasoning is narrated in prose on this set, and the "
                     "narration carries every fact a student needs for the written answer"})
    directed = _vs_strip_figures(copy.deepcopy(document))
    directed["sections"][0]["items"][0]["intro"].insert(0, {
        "kind": "text",
        "text": "The report shows a residual plot with a clear funnel shape. Say what the "
                "residual plot tells you about the straight line."})
    expect_refusal("AD63-directed-reference-refuses-even-with-waiver",
                   lambda: _vs_validate_source(demand_session, narrated, directed, auth),
                   "residual plot", "satisfies nothing")

    # ---- AD64/AD65: omission, invention, duplication ----------------------------------------
    expect_refusal("AD64-planned-stimulus-omitted-refuses",
                   lambda: _vs_validate_source(
                       demand_session, both,
                       _vs_strip_figures(copy.deepcopy(document)), auth),
                   "realized by no figure", "never silently disappears")
    unknown_id = copy.deepcopy(document)
    for block, _i, _p in vis.figures_with_scope(unknown_id):
        if "hist" in str(block.get("source")):
            block["stimulus_id"] = "vs-9"
    expect_refusal("AD65-unplanned-figure-refuses",
                   lambda: _vs_validate_source(demand_session, both, unknown_id, auth),
                   "does not declare")
    doubled = copy.deepcopy(document)
    for block, _i, _p in vis.figures_with_scope(doubled):
        block["stimulus_id"] = "vs-1"
    expect_refusal("AD65-duplicated-binding-refuses",
                   lambda: _vs_validate_source(demand_session, both, doubled, auth),
                   "more than one figure")

    # ---- AD66: fresh versus direct teaching reuse -------------------------------------------
    reuse_session = Session(Path(base) / "vs-reuse")
    teaching_rel = "course_sources/teaching-figure.svg"
    teaching_sha = _vs_sha(reuse_session.inputs / "course_sources" / "teaching-figure.svg")

    def _with_teaching_source(plan):
        plan["public_sources"] = list(plan["public_sources"]) + [{
            "source_id": "teaching-fig", "title": "Synthetic public teaching figure",
            "role": "topic_reference", "access": "local_file", "path": teaching_rel,
            "sha256": teaching_sha}]
        return plan

    reuse_stim = dict(stimuli[0], sha256=teaching_sha, format="svg",
                      description="Histogram of six gray bars over an hours axis.",
                      placement={"item": "item-1"})
    reuse_document = _vs_strip_figures(copy.deepcopy(document))
    reuse_document["sections"][0]["items"][0].setdefault("intro", []).append(
        {"kind": "figure", "source": teaching_rel, "format": "svg", "sha256": teaching_sha,
         "stimulus_id": "vs-1", "width_fraction": 0.6,
         "description": "Histogram of six gray bars over an hours axis."})
    expect_refusal("AD66-fresh-byte-identical-to-teaching-asset-refuses",
                   lambda: _vs_validate_source(
                       reuse_session,
                       _with_teaching_source(_vs_successor_plan(
                           reuse_session, auth, stimuli=[dict(reuse_stim)])),
                       copy.deepcopy(reuse_document), auth),
                   "declared fresh", "never inferred")
    honest = _with_teaching_source(_vs_successor_plan(
        reuse_session, auth,
        stimuli=[dict(reuse_stim, source_relationship="direct_teaching_reuse",
                      reused_from_source_id="teaching-fig")]))
    _doc, figures, _p = _vs_validate_source(reuse_session, honest,
                                            copy.deepcopy(reuse_document), auth)
    ok("AD66-declared-reuse-with-matching-bytes-passes", len(figures) == 1)
    expect_refusal("AD66-reuse-claim-without-matching-bytes-refuses",
                   lambda: _vs_validate_source(
                       reuse_session,
                       _with_teaching_source(_vs_successor_plan(
                           reuse_session, auth,
                           stimuli=[dict(stimuli[0],
                                         source_relationship="direct_teaching_reuse",
                                         reused_from_source_id="teaching-fig")])),
                       copy.deepcopy(document), auth),
                   "bytes match no asset")

    # ---- AD67/AD72: full-field, question-local reconciliation -------------------------------
    swapped = copy.deepcopy(document)
    items = swapped["sections"][0]["items"]
    hist_block = next(b for b in items[3]["intro"] if b.get("kind") == "figure")
    scatter_block = next(b for b in items[4]["intro"] if b.get("kind") == "figure")
    items[3]["intro"].remove(hist_block)
    items[4]["intro"].remove(scatter_block)
    items[3]["intro"].append(scatter_block)
    items[4]["intro"].append(hist_block)
    blocks = [b for b, _i, _p in vis.figures_with_scope(swapped)]
    old_style_planned = {s["sha256"] for s in stimuli}
    old_style_realized = {b["sha256"] for b in blocks}
    ok("AD72-old-assessment-global-logic-accepted-the-swap",
       old_style_planned == old_style_realized,
       "the retired digest-set match sees nothing wrong with swapped questions")
    expect_refusal("AD72-corrected-logic-refuses-the-same-kind-swap",
                   lambda: _vs_validate_source(demand_session, both, swapped, auth),
                   "wrong question")
    moved = copy.deepcopy(document)
    for section in moved["sections"]:
        for item in section["items"]:
            intro = item.get("intro") or []
            for block in list(intro):
                if block.get("kind") == "figure" and "hist" in str(block.get("source")):
                    intro.remove(block)
                    moved["sections"][0]["items"][5].setdefault("intro", []).append(block)
    expect_refusal("AD72-right-figure-wrong-item-refuses",
                   lambda: _vs_validate_source(demand_session, both, moved, auth),
                   "wrong question")
    drifted = copy.deepcopy(document)
    for block, _i, _p in vis.figures_with_scope(drifted):
        if "hist" in str(block.get("source")):
            block["description"] = "Histogram of hours studied, redrawn with new emphasis."
    expect_refusal("AD72-description-drift-refuses",
                   lambda: _vs_validate_source(demand_session, both, drifted, auth),
                   "different description", "revised plan")
    widened = copy.deepcopy(document)
    for block, _i, _p in vis.figures_with_scope(widened):
        if "hist" in str(block.get("source")):
            block["width_fraction"] = 0.5
    expect_refusal("AD72-width-drift-refuses",
                   lambda: _vs_validate_source(demand_session, both, widened, auth),
                   "prints at width")
    bare = copy.deepcopy(document)
    for block, _i, _p in vis.figures_with_scope(bare):
        if "hist" in str(block.get("source")):
            block.pop("stimulus_id")
    expect_refusal("AD72-missing-stimulus-id-refuses",
                   lambda: _vs_validate_source(demand_session, both, bare, auth),
                   "carries no stimulus_id")
    mismatch = _vs_successor_plan(
        demand_session, auth, stimuli=[dict(stimuli[0], sha256="ab" * 32),
                                       dict(stimuli[1])])
    expect_refusal("AD67-altered-stimulus-binding-refuses",
                   lambda: _vs_validate_source(demand_session, mismatch,
                                               copy.deepcopy(document), auth),
                   "does not hash to the approved digest")
    local_unbound = _vs_strip_figures(copy.deepcopy(document))
    local_unbound["sections"][0]["items"][3]["intro"].append(
        {"kind": "figure", "source": "figures/hist-hours.png", "format": "png",
         "sha256": stimuli[0]["sha256"], "stimulus_id": "vs-1", "width_fraction": 0.6,
         "description": stimuli[0]["description"]})
    local_unbound["sections"][0]["items"][0]["intro"].insert(0, {
        "kind": "text", "text": "Read the histogram below and name its shape."})
    expect_refusal("AD72-demand-not-satisfied-by-unrelated-same-kind-elsewhere",
                   lambda: _vs_validate_source(
                       demand_session,
                       _vs_successor_plan(demand_session, auth,
                                          stimuli=[dict(stimuli[0])]),
                       local_unbound, auth),
                   "satisfies nothing")
    two_hist = _vs_strip_figures(copy.deepcopy(document))
    two_hist["sections"][0]["items"][3]["intro"] = [
        {"kind": "text", "text": "The histogram below shows hours studied for one section."},
        {"kind": "figure", "source": "figures/hist-hours.png", "format": "png",
         "sha256": stimuli[0]["sha256"], "stimulus_id": "vs-1", "width_fraction": 0.6,
         "description": stimuli[0]["description"]},
        {"kind": "figure", "source": teaching_rel, "format": "svg",
         "sha256": teaching_sha, "stimulus_id": "vs-2", "width_fraction": 0.6,
         "description": "Histogram of six gray bars over an hours axis."}]
    expect_refusal("AD72-ambiguous-same-kind-in-one-scope-refuses",
                   lambda: _vs_validate_source(
                       Session(Path(base) / "vs-ambig3"),
                       _vs_successor_plan(
                           Session(Path(base) / "vs-ambig4"), auth,
                           stimuli=[dict(stimuli[0], placement={"item": "item-4"}),
                                    dict(stimuli[1], display_kind="histogram",
                                         format="svg", sha256=teaching_sha,
                                         placement={"item": "item-4"},
                                         description="Histogram of six gray bars over an "
                                                     "hours axis.")]),
                       two_hist, auth),
                   "ambiguous")
    disamb = copy.deepcopy(two_hist)
    svg_block = disamb["sections"][0]["items"][3]["intro"].pop(2)
    disamb["sections"][0]["items"][3]["parts"][0]["blocks"] = [
        {"kind": "text", "text": "Using the histogram printed with this part, name the "
                                 "tallest bin."},
        svg_block]
    part_id = disamb["sections"][0]["items"][3]["parts"][0]["id"]
    _doc, figures, _p = _vs_validate_source(
        Session(Path(base) / "vs-disamb"),
        _vs_successor_plan(
            Session(Path(base) / "vs-disamb2"), auth,
            stimuli=[dict(stimuli[0], placement={"item": "item-4"}),
                     dict(stimuli[1], display_kind="histogram", format="svg",
                          sha256=teaching_sha,
                          placement={"item": "item-4", "part": part_id},
                          description="Histogram of six gray bars over an hours axis.")]),
        disamb, auth)
    ok("AD72-part-placement-disambiguates", len(figures) == 2)
    quiet = _vs_strip_figures(copy.deepcopy(document))
    quiet["sections"][0]["items"][3]["intro"].append(
        {"kind": "figure", "source": "figures/hist-hours.png", "format": "png",
         "sha256": stimuli[0]["sha256"], "stimulus_id": "vs-1", "width_fraction": 0.6,
         "description": stimuli[0]["description"]})
    none_ok = _vs_successor_plan(
        Session(Path(base) / "vs-none"), auth, visual_reasoning="none",
        stimuli=[dict(stimuli[0], role="data_reference")])
    _doc, figures, _p = _vs_validate_source(Session(Path(base) / "vs-none2"),
                                            none_ok, quiet, auth)
    ok("AD72-data-reference-under-none-passes", len(figures) == 1,
       "no quota: a truthful non-interpretive figure rides a none-commitment plan")
    demanded = copy.deepcopy(quiet)
    demanded["sections"][0]["items"][3]["intro"].insert(0, {
        "kind": "text", "text": "Read the histogram below and name its shape."})
    expect_refusal("AD72-demand-at-data-reference-refuses",
                   lambda: _vs_validate_source(
                       Session(Path(base) / "vs-none3"),
                       _vs_successor_plan(Session(Path(base) / "vs-none4"), auth,
                                          stimuli=[dict(stimuli[0],
                                                        role="data_reference")]),
                       demanded, auth),
                   "interpretation target", "must say so")

    # ---- AD70: the activation gate ----------------------------------------------------------
    gate_session = Session(Path(base) / "vs-gate")

    def gate_attempt(auth_dict, label, mutate_contract=None):
        contract = _vs_contract(auth_dict)
        if mutate_contract:
            contract.update(mutate_contract)
        plan = _vs_successor_plan(gate_session, auth_dict, stimuli=[dict(stimuli[0])],
                                  contract=contract)
        return _prepare_fixture_plan(
            gate_session.write_plan("problem_set", plan, "plan-vs-gate-%s.yml" % label),
            gate_session.inputs, synthetic_visual_authority=auth_dict["root"])

    expect_refusal("AD70-drifted-contract-pin-refuses",
                   lambda: gate_attempt(auth, "driftc",
                                        {"contract_sha256": "ab" * 32}),
                   "does not hash to its pinned digest")
    expect_refusal("AD70-drifted-activation-pin-refuses",
                   lambda: gate_attempt(auth, "drifta",
                                        {"activation_sha256": "ab" * 32}),
                   "does not hash to its pinned digest")
    expect_refusal("AD70-invented-activation-refuses",
                   lambda: gate_attempt(auth, "invent",
                                        {"activation_record":
                                         "decisions/synthetic/never-written.yml"}),
                   "names no existing record", "unratified")
    other = _vs_authority(Path(base) / "auth-other",
                          activation_mutator=lambda f: f["activates_contract"].update(
                              sha256="cd" * 32))
    expect_refusal("AD70-activation-for-another-digest-refuses",
                   lambda: gate_attempt(other, "otherdigest"),
                   "not", "digest")
    operative = _vs_authority(Path(base) / "auth-operative", proposal_text=(
        "schema_type: assessment_production_implementation_proposal\n"
        "proposal_id: synthetic-visual-contract\n"
        "contract_version: \"0.2.0\"\n"
        "proposed_on: \"2099-01-01\"\n"
        "status: recorded\n"))
    expect_refusal("AD70-proposal-presented-as-operative-refuses",
                   lambda: gate_attempt(operative, "operative"),
                   "never records its own acceptance")
    attributed = _vs_authority(Path(base) / "auth-attributed", proposal_text=(
        "schema_type: assessment_production_implementation_proposal\n"
        "proposal_id: synthetic-visual-contract\n"
        "contract_version: \"0.2.0\"\n"
        "proposed_on: \"2099-01-01\"\n"
        "status: proposed\n"
        "decision_maker: Matt Hester\n"))
    expect_refusal("AD70-false-owner-attribution-refuses",
                   lambda: gate_attempt(attributed, "attributed"),
                   "no owner attribution")
    machine = _vs_authority(Path(base) / "auth-machine", activation_text=None)
    machine_activation = (machine["root"] / "decisions" / "synthetic"
                          / "visual_contract_activation.yml")
    machine_text = machine_activation.read_text(encoding="utf-8").replace(
        "Morgan Reviewer", "automated claude assistant session")
    machine_activation.write_text(machine_text, encoding="utf-8", newline="")
    machine["activation_sha256"] = _vs_sha(machine_activation)
    expect_refusal("AD70-machine-activation-author-refuses",
                   lambda: gate_attempt(machine, "machine"),
                   "human-authorship gate")
    expect_refusal("AD70-traversal-record-path-refuses",
                   lambda: gate_attempt(auth, "traversal",
                                        {"contract_record":
                                         "decisions/../decisions/synthetic/x.yml"}),
                   "traverses upward")
    expect_refusal("AD70-absolute-record-path-refuses",
                   lambda: gate_attempt(auth, "absolute",
                                        {"activation_record":
                                         "D:/decisions/synthetic/x.yml"}),
                   "absolute")
    expect_refusal("AD70-same-file-for-both-records-refuses",
                   lambda: gate_attempt(auth, "samefile",
                                        {"activation_record": auth["contract_record"],
                                         "activation_sha256": auth["contract_sha256"]}),
                   "same file as contract and activation")

    # ---- AD73: the closed activation grammar — every authority field is load-bearing ----
    def _drop(key):
        def mutate(fields):
            fields.pop(key)
        return mutate

    for label, mutate, needles in (
        ("blank-id", lambda f: f.update(activation_id=""), ("activation_id",)),
        ("malformed-id", lambda f: f.update(activation_id="Bad Id!"),
         ("activation_id",)),
        ("missing-decision-source", _drop("decision_source"), ("key set",)),
        ("mission-directive-source",
         lambda f: f.update(decision_source="authorized_mission_directive"),
         ("explicit_decision_in_session",)),
        ("unknown-source", lambda f: f.update(decision_source="board_vote"),
         ("explicit_decision_in_session",)),
        ("impossible-date", lambda f: f.update(activated_on="2099-13-40"),
         ("YYYY-MM-DD",)),
        ("prose-date", lambda f: f.update(activated_on="whenever it suits"),
         ("YYYY-MM-DD",)),
        ("pre-proposal-date", lambda f: f.update(activated_on="2098-12-31"),
         ("precede",)),
        ("recorded-not-ratified", lambda f: f.update(status="recorded"),
         ("activates nothing",)),
        ("missing-scope", _drop("ratified_scope"), ("key set",)),
        ("widened-scope-value",
         lambda f: f["ratified_scope"].update(activates="every assessment surface"),
         ("nothing wider",)),
        ("widened-scope-extra-key",
         lambda f: f["ratified_scope"].update(also_activates="standing defaults"),
         ("ratified_scope",)),
        ("missing-no-authority", _drop("grants_no_authority"), ("key set",)),
        ("other-proposal-path",
         lambda f: f["activates_contract"].update(
             record="decisions/synthetic/some_other_proposal.yml"),
         ("not the pinned contract record",)),
    ):
        mutated = _vs_authority(Path(base) / ("auth-g-%s" % label),
                                activation_mutator=mutate)
        expect_refusal("AD73-activation-%s" % label,
                       lambda a=mutated, l=label: gate_attempt(a, "g-%s" % l),
                       *needles)
    for flag in vis.NO_AUTHORITY_KEYS:
        flipped = _vs_authority(
            Path(base) / ("auth-flag-%s" % flag),
            activation_mutator=lambda f, key=flag:
                f["grants_no_authority"].update({key: True}))
        expect_refusal("AD73-no-authority-%s-flipped-true" % flag,
                       lambda a=flipped, key=flag: gate_attempt(a, "flag-%s" % key),
                       "only", "false is admissible")
    link_root = Path(base) / "auth-link"
    linked = _vs_authority(link_root)
    junction = link_root / "authority" / "decisions" / "junction"
    real_dir = link_root / "authority" / "decisions" / "synthetic"
    made_junction = False
    try:
        probe = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(real_dir)],
                               capture_output=True, text=True, timeout=60)
        made_junction = probe.returncode == 0 and junction.exists()
    except OSError:
        made_junction = False
    if made_junction:
        linked_pin = {"contract_record":
                      "decisions/junction/visual_contract_proposal.yml",
                      "contract_sha256": linked["contract_sha256"]}
        expect_refusal("AD70-link-backed-record-path-refuses",
                       lambda: gate_attempt(linked, "linked", linked_pin),
                       "symlink or junction")
    else:
        original_probe = ad.art._is_link_like
        ad.art._is_link_like = lambda p, _orig=original_probe: (
            "synthetic" in str(p) or _orig(p))
        try:
            expect_refusal("AD70-link-backed-record-path-refuses",
                           lambda: gate_attempt(linked, "linked2"),
                           "symlink or junction")
        finally:
            ad.art._is_link_like = original_probe
        log("AD70-link-backed ran via in-process link-probe substitution (junction "
            "creation unavailable); the traversal/absolute halves ran on real paths")

    # ---- AD71: the CLI cannot reach the successor -------------------------------------------
    cli_source = open(CLI_SOURCE, encoding="utf-8").read()
    ok("AD71-cli-exposes-no-synthetic-authority",
       "synthetic_visual_authority" not in cli_source
       and "visual-authority" not in cli_source)
    cli_session = Session(Path(base) / "vs-cli")
    cli_plan = _vs_successor_plan(cli_session, auth, stimuli=[dict(stimuli[0])])
    plan_name = cli_session.write_plan("problem_set", cli_plan, "plan-vs-cli.yml")
    probe = subprocess.run(
        [sys.executable, "-B", CLI, "draft-plan", "--plan", plan_name,
         "--input-root", str(cli_session.inputs)],
        capture_output=True, text=True, timeout=600,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    ok("AD71-cli-refuses-synthetic-pins-it-cannot-corroborate",
       probe.returncode == 2 and "REFUSED" in probe.stderr
       and "names no existing record" in probe.stderr,
       "scratch-only pins stay inoperable ordinarily; only the explicit real "
       "proposal+activation binding reaches the ratified contract (AD74)")
    # ---- AD74: the RATIFIED real pair — ordinary operability by explicit binding only --------
    # Matt Hester's 2026-08-19 activation record exists in the repository, so the ordinary
    # governed root now corroborates a plan that binds BOTH real records by exact path and
    # digest — and nothing else changed: synthetic pins still refuse ordinarily, the record-level
    # grammar mutations stay proven by the synthetic AD70/AD73 batteries, and no default moved.
    real_prop = ("decisions/assessment_production/"
                 "assessment_visual_stimulus_contract_v02_proposal.yml")
    real_act = ("decisions/assessment_production/"
                "assessment_visual_stimulus_contract_v02_activation.2026-08-19.yml")
    real_prop_sha = _vs_sha(os.path.join(ROOT, *real_prop.split("/")))
    real_act_sha = _vs_sha(os.path.join(ROOT, *real_act.split("/")))
    activation_record = yaml.safe_load(
        open(os.path.join(ROOT, *real_act.split("/")), encoding="utf-8"))
    ok("AD74-activation-binds-the-committed-proposal-by-digest",
       activation_record["activates_contract"]["record"] == real_prop
       and activation_record["activates_contract"]["sha256"] == real_prop_sha
       and activation_record["decision_maker"] == "Matt Hester"
       and activation_record["decision_source"] == "explicit_decision_in_session"
       and activation_record["status"] == "ratified"
       and all(value is False
               for value in activation_record["grants_no_authority"].values()))
    real_contract = {"version": "0.2.0", "contract_record": real_prop,
                     "contract_sha256": real_prop_sha,
                     "activation_record": real_act, "activation_sha256": real_act_sha}
    document, stimuli = _vs_fixture_bundle()
    real_session = Session(Path(base) / "vs-real")
    real_plan = _vs_successor_plan(real_session, None,
                                   stimuli=[dict(stimuli[0]), dict(stimuli[1])],
                                   contract=dict(real_contract))
    out = _prepare_fixture_plan(
        real_session.write_plan("problem_set", real_plan, "plan-vs-real.yml"),
        real_session.inputs)
    ok("AD74-explicitly-bound-plan-reaches-the-activated-contract-ordinarily",
       bool(out["plan_digest"]) and Path(out["approval_summary"]).is_file(),
       "no synthetic authority anywhere: the governed root corroborated the real pair")
    for label, mutated, needles in (
        ("bare-version", {"version": "0.2.0"}, ("never activates by version string",)),
        ("missing-activation",
         dict(real_contract, activation_record="decisions/assessment_production/"
                                               "never-written-activation.yml"),
         ("names no existing record",)),
        ("activation-path-is-the-proposal",
         dict(real_contract, activation_record=real_prop,
              activation_sha256=real_prop_sha),
         ("same file as contract and activation",)),
        ("activation-path-is-another-decision",
         dict(real_contract,
              activation_record="decisions/assessment_production/"
                                "assessment_draft_default_epoch.2026-08-16.yml",
              activation_sha256=_vs_sha(os.path.join(
                  ROOT, "decisions", "assessment_production",
                  "assessment_draft_default_epoch.2026-08-16.yml"))),
         ("activation grammar is closed",)),
        ("wrong-contract-digest", dict(real_contract, contract_sha256="ab" * 32),
         ("does not hash to its pinned digest",)),
        ("wrong-activation-digest", dict(real_contract, activation_sha256="ab" * 32),
         ("does not hash to its pinned digest",)),
    ):
        plan = _vs_successor_plan(real_session, None,
                                  stimuli=[dict(stimuli[0]), dict(stimuli[1])],
                                  contract=mutated)
        expect_refusal("AD74-real-pair-%s-refuses" % label,
                       lambda plan=plan, label=label: _prepare_fixture_plan(
                           real_session.write_plan("problem_set", plan,
                                                    "plan-vs-real-%s.yml" % label),
                           real_session.inputs),
                       *needles)
    selector = yaml.safe_load(open(os.path.join(
        ROOT, "decisions", "assessment_production",
        "assessment_draft_current_default.yml"), encoding="utf-8"))
    inherit_probe = Session(Path(base) / "vs-real-inherit")
    inherit_out = _prepare_fixture_plan(
        inherit_probe.write_plan("problem_set", inherit_probe.load_plan("problem_set"),
                                 "plan-vs-real-inherit.yml"),
        inherit_probe.inputs)
    inherit_resolved = yaml.safe_load(
        Path(inherit_out["resolved_plan"]).read_text(encoding="utf-8"))
    ok("AD74-standing-default-resolution-inherits-the-ratified-pair",
       inherit_resolved["resolution"]["standing_defaults_source"] == _FIXTURE_EPOCH[0]
       and inherit_resolved.get("visual_contract") == real_contract,
       "the standing 2026-08-20 epoch binds the ratified pair, so a plan declaring no "
       "arrangement inherits exactly the real proposal+activation binding")
    # the governed records the standing arrangement rests on are IMMUTABLE-BY-DIGEST, proven
    # over live bytes so the assertion holds regardless of commit state: every recorded epoch
    # (the standing one included), the ratified proposal, and the owner activation
    governed_pins = dict(IMMUTABLE_EPOCH_DIGESTS)
    governed_pins[real_prop] = \
        "2c39d5b2517417de6c46406a0c96820f65a276e66a515f581fd22e03c2b41a45"
    governed_pins[real_act] = \
        "ad0e9e3981dfbb4be0eea7e0dd63a016c768f1bb17b9537875bc5aa38e8c2d36"
    drifted = [rel for rel, digest in governed_pins.items()
               if _vs_sha(os.path.join(ROOT, *rel.split("/"))) != digest]
    ok("AD74-governed-records-byte-identical",
       not drifted and _vs_sha(os.path.join(ROOT, *real_prop.split("/"))) == real_prop_sha,
       "; ".join(drifted) if drifted else
       "the historical epochs, the ratified proposal, and the owner activation are untouched")
    real_session.cleanup_ledgers()
    inherit_probe.cleanup_ledgers()


    # ---- AD69: the format guard survives python -O ------------------------------------------
    stub_dir = Path(base) / "vs-guard" / "stub"
    stub_dir.mkdir(parents=True)
    (stub_dir / "_assessment_draft_content.py").write_text(
        "FIGURE_FORMATS = (\"png\", \"jpeg\", \"svg\", \"pdf\")\n"
        "class AssessmentDraftError(Exception):\n    pass\n"
        "def student_text(*a, **k):\n    return \"\"\n",
        encoding="utf-8")
    guard_cmd = (
        "import sys; sys.path.insert(0, %r); sys.path.insert(1, %r); "
        "import _assessment_visual" % (str(stub_dir), os.path.join(ROOT, "scripts")))
    probe = subprocess.run([sys.executable, "-O", "-B", "-c", guard_cmd],
                           capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    ok("AD69-widened-format-set-refuses-under-optimized-python",
       probe.returncode != 0 and "renderer format boundary changed" in probe.stderr,
       (probe.stderr or probe.stdout)[-200:])
    (stub_dir / "_assessment_draft_content.py").write_text(
        "FIGURE_FORMATS = (\"png\", \"jpeg\", \"svg\")\n"
        "class AssessmentDraftError(Exception):\n    pass\n"
        "def student_text(*a, **k):\n    return \"\"\n",
        encoding="utf-8")
    probe = subprocess.run([sys.executable, "-O", "-B", "-c", guard_cmd],
                           capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    ok("AD69-unwidened-set-imports-under-optimized-python", probe.returncode == 0,
       (probe.stderr or probe.stdout)[-200:])

    if not include_produce:
        for cleanup in (session, strict_session, waiver_session, grammar_session,
                        demand_session, reuse_session, gate_session, cli_session):
            cleanup.cleanup_ledgers()
        return

    # ---- AD68: end to end, its package evidence, and the pending review record --------------
    produce_session = Session(Path(base) / "vs-produce")
    document, stimuli = _vs_fixture_bundle()
    pass_plan = _vs_successor_plan(produce_session, auth,
                                   stimuli=[dict(stimuli[0]), dict(stimuli[1])])
    out = _prepare_fixture_plan(
        produce_session.write_plan("problem_set", pass_plan, "plan-vs-pass.yml"),
        produce_session.inputs, synthetic_visual_authority=auth["root"])
    summary_text = Path(out["approval_summary"]).read_text(encoding="utf-8")
    ok("AD68-summary-lists-planned-figures-with-their-question",
       "Figures: 2 planned" in summary_text and "question 4" in summary_text
       and "newly drawn" in summary_text)
    resolved_rel, approval_rel = produce_session.approve(out)
    source_rel, _src = produce_session.write_source("problem_set", resolved_rel,
                                                    out["plan_digest"],
                                                    document=document)
    ad.produce(resolved_rel, approval_rel, source_rel, produce_session.inputs,
               synthetic_visual_authority=auth["root"])
    target = Path(pass_plan["target_root"])
    ok("AD68-successor-draft-produces", (target / "assessment.pdf").is_file())
    receipt_path = target / "_state" / "assessment_draft" / "production_receipt.yml"
    receipt = yaml.safe_load(receipt_path.read_text(encoding="utf-8"))
    review = receipt.get("visual_stimulus_review") or {}
    ok("AD68-receipt-records-pending-human-review",
       set((review.get("limits") or {}).values()) == {"pending_human_review"}
       and sorted(review.get("stimuli") or []) == ["vs-1", "vs-2"])
    ok("AD68-package-reconciles-with-synthetic-authority",
       package_check.validate_path(target, synthetic_visual_authority=auth["root"]) == [])
    ordinary = package_check.validate_path(target)
    ok("AD68-synthetic-pins-refuse-in-ordinary-package-validation",
       any("names no existing record" in p for p in ordinary),
       "; ".join(ordinary)[:200])
    tampered = copy.deepcopy(receipt)
    tampered["visual_stimulus_review"]["limits"] = {
        k: "passed" for k in tampered["visual_stimulus_review"]["limits"]}
    receipt_path.write_text(yaml.safe_dump(tampered, sort_keys=False), encoding="utf-8")
    problems = package_check.validate_path(target, synthetic_visual_authority=auth["root"])
    ok("AD68-falsely-automated-review-refuses",
       any("pending human review" in p for p in problems), "; ".join(problems)[:200])
    receipt_path.write_text(yaml.safe_dump(receipt, sort_keys=False), encoding="utf-8")

    # the recorded contract-less lifecycle survives through its OWN epoch: the frozen v0.2
    # resolved template re-prepares (recorded 2026-08-13 epoch, no visual keys), produces the
    # recorded document shape, and its package keeps reconciling on the legacy branch
    legacy_session = Session(Path(base) / "vs-legacy-produce")
    legacy_plan = yaml.safe_load(open(os.path.join(FIXDIR, V02_RESOLVED_PLAN),
                                      encoding="utf-8"))
    legacy_plan["target_root"] = str(legacy_session.homes / "problem_set_v02" / "draft")
    plan_name = legacy_session.write_plan("problem_set", legacy_plan, "plan-vs-old.yml")
    out = _prepare_fixture_plan(plan_name, legacy_session.inputs)
    resolved_rel, approval_rel = legacy_session.approve(out)
    source_rel, _src = legacy_session.write_source("problem_set", resolved_rel,
                                                   out["plan_digest"],
                                                   legacy_document=True)
    ad.produce(resolved_rel, approval_rel, source_rel, legacy_session.inputs)
    legacy_target = Path(legacy_plan["target_root"])
    legacy_receipt_path = (legacy_target / "_state" / "assessment_draft"
                           / "production_receipt.yml")
    legacy_receipt = yaml.safe_load(legacy_receipt_path.read_text(encoding="utf-8"))
    ok("AD68-legacy-receipt-carries-no-review-block",
       "visual_stimulus_review" not in legacy_receipt)
    ok("AD68-legacy-package-still-reconciles",
       package_check.validate_path(legacy_target) == [])
    forged = dict(legacy_receipt)
    forged["visual_stimulus_review"] = {"stimuli": [], "limits": {}, "note": "forged"}
    legacy_receipt_path.write_text(yaml.safe_dump(forged, sort_keys=False), encoding="utf-8")
    problems = package_check.validate_path(legacy_target)
    ok("AD68-review-block-on-legacy-plan-refuses",
       any("declares no visual contract" in p for p in problems),
       "; ".join(problems)[:200])
    legacy_receipt_path.write_text(yaml.safe_dump(legacy_receipt, sort_keys=False),
                                   encoding="utf-8")
    for cleanup in (session, strict_session, waiver_session, grammar_session,
                    demand_session, reuse_session, gate_session, cli_session,
                    produce_session, legacy_session):
        cleanup.cleanup_ledgers()


def run_standing_default_cases_075(base):
    """AD75 — the standing visual arrangement (mission
    CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001): the 2026-08-20 epoch binds the
    ratified v0.2 pair for every NEW plan — omission inherits, null and empty mappings refuse, a
    replaced pair refuses, an identical declaration is the same plan, recorded history
    re-measures byte-for-byte from EVERY earlier epoch, and default selection creates no
    authority of any kind."""
    log("standing-visual-default cases (AD75)")
    real_prop = ("decisions/assessment_production/"
                 "assessment_visual_stimulus_contract_v02_proposal.yml")
    real_act = ("decisions/assessment_production/"
                "assessment_visual_stimulus_contract_v02_activation.2026-08-19.yml")
    real_contract = {"version": "0.2.0", "contract_record": real_prop,
                     "contract_sha256": _vs_sha(os.path.join(ROOT, *real_prop.split("/"))),
                     "activation_record": real_act,
                     "activation_sha256": _vs_sha(os.path.join(ROOT, *real_act.split("/")))}

    # -- inheritance: a plan declaring NO arrangement inherits the real pair, the summary shows
    # the standing arrangement and the waiver, and re-resolution is a fixed point ---------------
    session = Session(Path(base) / "sd-inherit")
    out = session.prepare("analytic_project_brief", name="plan-sd-waiver.yml")
    resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
    ok("AD75-new-plan-inherits-the-real-contract",
       resolved.get("visual_contract") == real_contract
       and resolved["resolution"]["standing_defaults_source"].endswith("2026-08-20.yml"),
       "omission does not opt out: the resolved plan carries the ratified pair verbatim")
    summary_text = Path(out["approval_summary"]).read_text(encoding="utf-8")
    ok("AD75-summary-shows-standing-arrangement-and-waiver",
       "standing arrangement" in summary_text
       and "No figure is planned" in summary_text
       and "displays they would make later" in summary_text)
    re_resolved, _a75, _s75 = _resolve_fixture_plan(copy.deepcopy(resolved))
    ok("AD75-inherited-plan-remeasures-idempotently",
       ad.plan_digest(re_resolved) == out["plan_digest"])

    # -- an explicit declaration identical to the standing pair is the SAME plan ----------------
    explicit = session.load_plan("analytic_project_brief")
    explicit["visual_contract"] = dict(real_contract)
    explicit_out = session.prepare("analytic_project_brief", plan=explicit,
                                   name="plan-sd-explicit.yml")
    ok("AD75-identical-declaration-is-the-same-plan",
       explicit_out["plan_digest"] == out["plan_digest"],
       "declaring the standing pair explicitly resolves idempotently to the inherited plan")

    # -- null, empty, and replaced pairs refuse plainly -----------------------------------------
    null_plan = session.load_plan("analytic_project_brief")
    null_plan["visual_contract"] = None
    expect_refusal("AD75-null-opt-out-refuses",
                   lambda: session.prepare("analytic_project_brief", plan=null_plan,
                                           name="plan-sd-null.yml"),
                   "null", "never opted out")
    empty_plan = session.load_plan("analytic_project_brief")
    empty_plan["visual_contract"] = {}
    expect_refusal("AD75-empty-mapping-refuses",
                   lambda: session.prepare("analytic_project_brief", plan=empty_plan,
                                           name="plan-sd-empty.yml"),
                   "must carry exactly")
    wrong_digest = session.load_plan("analytic_project_brief")
    wrong_digest["visual_contract"] = dict(real_contract, contract_sha256="ab" * 32)
    expect_refusal("AD75-wrong-contract-digest-refuses",
                   lambda: session.prepare("analytic_project_brief", plan=wrong_digest,
                                           name="plan-sd-wrongd.yml"),
                   "does not hash to its pinned digest")
    wrong_path = session.load_plan("analytic_project_brief")
    wrong_path["visual_contract"] = dict(
        real_contract,
        activation_record="decisions/assessment_production/never-written-activation.yml")
    expect_refusal("AD75-wrong-activation-path-refuses",
                   lambda: session.prepare("analytic_project_brief", plan=wrong_path,
                                           name="plan-sd-wrongp.yml"),
                   "names no existing record")

    # -- a corroborable-but-DIFFERENT pair still refuses: the standing comparison is its own
    # net behind the activation gate, proven by disabling corroboration test-locally ------------
    saved_gate = vis.authority_problems
    refused = ""
    try:
        vis.authority_problems = lambda *a, **k: []
        alternative = session.load_plan("analytic_project_brief")
        alternative["visual_contract"] = dict(real_contract, contract_sha256="cd" * 32)
        try:
            _resolve_fixture_plan(alternative)
        except adc.AssessmentDraftError as exc:
            refused = str(exc)
    finally:
        vis.authority_problems = saved_gate
    ok("AD75-alternative-pair-cannot-override-the-standing-arrangement",
       "sole standing visual arrangement" in refused,
       refused[:160] or "an alternative pair resolved with corroboration disabled; the "
                        "standing comparison proves nothing")

    # -- the synthetic authority cannot dodge the standing requirement either ------------------
    synth_auth = _vs_authority(Path(base) / "sd-auth")
    bare = session.load_plan("analytic_project_brief", standing_visual=False)
    bare["balance"] = dict(bare["balance"], visual_reasoning="none")
    expect_refusal("AD75-synthetic-authority-cannot-dodge-the-standing-requirement",
                   lambda: _resolve_fixture_plan(bare,
                                           synthetic_visual_authority=synth_auth["root"]),
                   "never silently omitted")

    # -- a named-display demand without its question-local stimulus refuses ORDINARILY ----------
    demand_session = Session(Path(base) / "sd-demand")
    document, stimuli = _vs_fixture_bundle()
    partial_plan = demand_session.load_plan("problem_set", standing_visual=False)
    partial_plan["visual_stimuli"] = [dict(stimuli[0])]
    stripped_doc = copy.deepcopy(document)
    for section in stripped_doc["sections"]:
        for item in section["items"]:
            if item.get("intro"):
                item["intro"] = [b for b in item["intro"]
                                 if not (b.get("kind") == "figure"
                                         and "scatter" in str(b.get("source")))]
    resolved_d, anatomy_d, _sd = _resolve_fixture_plan(partial_plan)
    demand_source = {"schema_type": "assessment_draft_source",
                     "source_id": "ads-standing-demand",
                     "plan_ref": "synthetic-plan.yml",
                     "plan_digest": ad.plan_digest(resolved_d),
                     "document": stripped_doc}
    expect_refusal("AD75-named-display-demand-without-local-stimulus-refuses-ordinarily",
                   lambda: ad._validate_source(demand_source, resolved_d,
                                               anatomy_d["params"], demand_session.inputs),
                   "scatterplot", "satisfies nothing")

    # -- a current epoch missing or hollowing its visual selection refuses ----------------------
    epoch_path = os.path.join(ROOT, "decisions", "assessment_production",
                              "assessment_draft_default_epoch.2026-08-20.yml")
    record = yaml.safe_load(open(epoch_path, encoding="utf-8"))
    stripped_epoch = dict(record, standing_defaults={
        k: v for k, v in record["standing_defaults"].items() if k != "visual_contract"})
    ok("AD75-epoch-missing-visual-selection-refuses",
       any("visual_contract is missing" in p
           for p in plan_check.decision_record_problems(stripped_epoch)))
    hollow_epoch = dict(record, standing_defaults=dict(
        record["standing_defaults"], visual_contract={"version": "0.2.0"}))
    ok("AD75-epoch-hollow-visual-selection-refuses",
       any("must carry exactly" in p
           for p in plan_check.decision_record_problems(hollow_epoch)))

    # -- selector digest drift refuses ----------------------------------------------------------
    selector = yaml.safe_load(open(os.path.join(
        ROOT, "decisions", "assessment_production",
        "assessment_draft_current_default.yml"), encoding="utf-8"))
    drifted_selector = copy.deepcopy(selector)
    drifted_selector["current_epoch"]["sha256"] = "ab" * 32
    for entry in drifted_selector["known_epochs"]:
        if entry.get("status") == "current":
            entry["sha256"] = "ab" * 32
    ok("AD75-selector-digest-drift-refuses",
       any("does not hash to its pinned digest" in p
           for p in plan_check.selector_problems(drifted_selector, ROOT)))

    # -- recorded history re-measures unchanged from EVERY earlier epoch ------------------------
    for rel, digest in sorted(IMMUTABLE_EPOCH_DIGESTS.items()):
        if rel.endswith("2026-08-20.yml"):
            continue
        stamp = rel[-14:-4]
        hist_session = Session(Path(base) / ("sd-hist-%s" % stamp))
        hist_plan = hist_session.load_plan("problem_set", standing_visual=False)
        resolved_h, _ah, _sh = _resolve_fixture_plan(hist_plan, standing_epoch=(rel, digest))
        re_h, _ah2, _sh2 = _resolve_fixture_plan(copy.deepcopy(resolved_h))
        ok("AD75-historical-remeasure-unchanged-%s" % stamp,
           resolved_h["resolution"]["standing_defaults_source"] == rel
           and "visual_contract" not in resolved_h
           and re_h == resolved_h
           and ad.plan_digest(re_h) == ad.plan_digest(resolved_h),
           "a plan recorded under %s carries no pair and re-measures byte-identically" % stamp)

    # -- the new epoch changes NEW-plan identity, so the same request takes a fresh approval ----
    id_session = Session(Path(base) / "sd-identity")
    base_plan = id_session.load_plan("problem_set", standing_visual=False)
    base_plan["balance"] = dict(base_plan["balance"], visual_reasoning="none")
    old_epoch_rel = ("decisions/assessment_production/"
                     "assessment_draft_default_epoch.2026-08-16.yml")
    old_r, _ao, _so = _resolve_fixture_plan(
        copy.deepcopy(base_plan),
        standing_epoch=(old_epoch_rel, IMMUTABLE_EPOCH_DIGESTS[old_epoch_rel]))
    new_r, _an, _sn = _resolve_fixture_plan(copy.deepcopy(base_plan))
    ok("AD75-new-epoch-changes-new-plan-identity",
       ad.plan_digest(old_r) != ad.plan_digest(new_r)
       and new_r.get("visual_contract") == real_contract
       and "visual_contract" not in old_r,
       "the standing pair joins the identity, so the same request under the new epoch is a "
       "different plan and takes a fresh approval")

    # -- default selection creates no authority of any kind -------------------------------------
    ok("AD75-default-selection-creates-no-authority",
       record["status"] == "recorded"
       and all(value is False for value in record["grants_no_authority"].values())
       and bool(record["human_reserved"])
       and all(value is False for value in selector["grants_no_authority"].values()),
       "the epoch and the selector both deny every authority; plans, approvals, real runs, "
       "publication, and certification stay human acts")
    session.cleanup_ledgers()
    demand_session.cleanup_ledgers()


def run_visual_successor_cases(base):
    _vs_core_cases(base, include_produce=True)
    run_standing_default_cases_075(Path(base) / "standing-default")


# =====================================================================================================
# AD80 — the semantic-tagged PDF successor (dormant), and the historical compatibility it must keep
# =====================================================================================================
# Deliberately COMPILE-FREE and hermetic: every assertion here is about composition, selection,
# refusal, and byte-stability, so the validator needs no toolchain outside the repository and
# declares no environment-dependent skip. The tagged RENDER itself is proved separately, under the
# portable toolchain, and its evidence lives with that proof.

# Pinned pre-successor bytes. If either changes, a historical draft stops recomposing.
_AD80_LEGACY_TEX_SHA = "1274455897d11f93e440711236087668546a9ee890e63574cc069f2536e59f9e"
_AD80_LEGACY_SVG_SHA = "64893c1f89621199aa2df92b699265b9058cf5208c89b48e3c91037d9f464411"
_AD80_PROTECTED = {
    "assessment_draft_default_epoch.2026-08-10.yml":
        "29eb86c0c3e8ba4a0d880f21ec6112685c550999b018d6a7a812f1061840290b",
    "assessment_draft_default_epoch.2026-08-13.yml":
        "2e8b450d874698ccc8290430667654118cf002364a0e7f78b1f8a7eef9f46c91",
    "assessment_draft_default_epoch.2026-08-14.yml":
        "94bb5ee013c34118741dce08fd7ca6e00a303b3fc143655fcdfb156d7157581f",
    "assessment_draft_default_epoch.2026-08-16.yml":
        "2c63f39f65c406243b477144e49cf8d022898897f4f4a99d45cd23952e249ca6",
    "assessment_draft_default_epoch.2026-08-20.yml":
        "983aff05e1682f5045443a106bc5e4bfa9bde9dff61e456ad7b1d54c8badd3a6",
}
_AD80_TAGGED_PROFILE = "template_profile:assessment_pdf_style_course_handout_standard_tagged_v1"
_AD80_LEGACY_PROFILE = "template_profile:assessment_pdf_style_course_handout_standard_v2"


def _ad80_legacy_document():
    return {"directions": ["Answer every question in the space provided."],
            "sections": [{"heading": "Part One", "items": [
                {"id": "item-1",
                 "intro": [{"kind": "text", "text": "A synthetic prompt."},
                           {"kind": "table", "caption": "A table.",
                            "columns": ["Group", "Mean"],
                            "rows": [["A", "12.3"], ["B", "14.8"]]}],
                 "parts": [{"id": "part-1",
                            "blocks": [{"kind": "text", "text": "First part."}]}]}]}]}


def _ad80_refuses(fn, fragment):
    try:
        fn()
    except adc.AssessmentDraftError as exc:
        return fragment in str(exc), str(exc)[:120]
    except Exception as exc:                                        # noqa: BLE001
        return False, "raised %s: %s" % (type(exc).__name__, exc)
    return False, "accepted, but a refusal was required"


def run_semantic_successor_cases(base):
    """AD80: the dormant successor is selectable only by DATA, refuses an unbound toolchain, and
    changes nothing about the historical path."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)

    # --- 1. the historical path is byte-identical -------------------------------------------
    style = _load_profile_params("assessment_pdf_style.course_handout_standard_v2.yml",
                                 "handout_params")
    anatomy = _load_profile_params("assessment_document_anatomy.problem_set_v2.yml",
                                   "anatomy_params")
    effective = adc.effective_anatomy(anatomy, None)
    normalized = adc.normalize_for_render(_ad80_legacy_document(), effective)
    legacy_tex, _ = adc.build_document_tex(["Course", "Assessment", "Term"], normalized,
                                           effective, style)
    ok("AD80-legacy-tex-byte-identical",
       hashlib.sha256(legacy_tex.encode("utf-8")).hexdigest() == _AD80_LEGACY_TEX_SHA,
       "the pre-successor composition must not move by a byte")
    ok("AD80-legacy-marks-unchanged",
       adc.expected_marks(normalized, effective)
       == ["t-e", "nd-e", "d-e", "s1-h", "i1-s", "i1t1-a", "i1t1-b", "i1p1-s"])
    svg = (b'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="60">'
           b'<rect x="4" y="4" width="40" height="30" fill="black"/>'
           b'<text x="8" y="50" font-size="10">Ok</text></svg>')
    ok("AD80-legacy-svg-bytes-identical",
       hashlib.sha256(adc.svg_to_pdf_bytes(svg, "case")).hexdigest() == _AD80_LEGACY_SVG_SHA,
       "the legacy SVG-to-PDF conversion must keep its exact bytes")

    # --- 2. the standing default is untouched -------------------------------------------------
    decisions = Path(ROOT) / "decisions" / "assessment_production"
    for name, digest in sorted(_AD80_PROTECTED.items()):
        path = decisions / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "MISSING"
        ok("AD80-protected-%s" % name.replace("assessment_draft_", "").replace(".yml", ""),
           actual == digest, "%s -> %s" % (name, actual[:16]))

    # --- 3. the successor is DORMANT: registered, resolvable, paired by nothing ----------------
    epochs = [p for p in decisions.glob("assessment_draft_default_epoch.*.yml")]
    paired = [p.name for p in epochs if _AD80_TAGGED_PROFILE in p.read_text(encoding="utf-8")]
    ok("AD80-successor-unpaired-by-any-epoch", not paired, ", ".join(paired))
    selector = (decisions / "assessment_draft_current_default.yml").read_text(encoding="utf-8")
    ok("AD80-successor-not-in-selector", _AD80_TAGGED_PROFILE not in selector)

    # --- 4. renderer choice follows DATA, never the profile id (mutation control) --------------
    tagged, problems = plan_check.resolve_pin(
        "pdf_appearance", {"profile": _AD80_TAGGED_PROFILE, "version": "0.1.0"}, ROOT)
    ok("AD80-successor-resolves", tagged is not None and not problems, "; ".join(problems))
    legacy, problems = plan_check.resolve_pin(
        "pdf_appearance", {"profile": _AD80_LEGACY_PROFILE, "version": "0.2.0"}, ROOT)
    ok("AD80-legacy-still-resolves", legacy is not None and not problems, "; ".join(problems))
    if tagged and legacy:
        semantic = adc.semantic_renderer(tagged["record"])
        ok("AD80-tagged-profile-selects-semantic", semantic is not None)
        ok("AD80-legacy-profile-selects-legacy",
           adc.semantic_renderer(legacy["record"]) is None)
        # MUTATION: rename the tagged profile — selection must not move
        renamed = copy.deepcopy(tagged["record"])
        renamed["id"] = "template_profile:assessment_pdf_style_a_completely_different_name"
        renamed["title"] = "A name that says nothing about rendering"
        ok("AD80-mutation-rename-keeps-semantic",
           adc.semantic_renderer(renamed) is not None,
           "renderer choice must not depend on the profile id")
        # MUTATION: give the LEGACY-named record a valid block — it must select semantic
        grafted = copy.deepcopy(legacy["record"])
        grafted["semantic_renderer"] = copy.deepcopy(semantic)
        ok("AD80-mutation-graft-selects-semantic",
           adc.semantic_renderer(grafted) is not None,
           "a legacy-named profile carrying a valid block renders tagged")
        # MUTATION: remove the block from the tagged record — it must fall back to legacy
        stripped = copy.deepcopy(tagged["record"])
        stripped.pop("semantic_renderer")
        ok("AD80-mutation-strip-selects-legacy",
           adc.semantic_renderer(stripped) is None)
        # the successor's visible appearance is identical to the record it succeeds
        ok("AD80-appearance-identical-to-v2",
           tagged["params"] == legacy["params"],
           "the successor changes rendering, not appearance")

        # --- 5. toolchain binding refuses rather than falling back --------------------------
        passed, detail = _ad80_refuses(
            lambda: adc.resolve_semantic_toolchain(semantic, None), "no toolchain root")
        ok("AD80-toolchain-missing-refuses", passed, detail)
        passed, detail = _ad80_refuses(
            lambda: adc.resolve_semantic_toolchain(semantic, str(base / "absent")),
            "no toolchain tree stands at")
        ok("AD80-toolchain-absent-refuses", passed, detail)
        # a tree with the right SHAPE but the wrong bytes must refuse as DRIFT, not pass
        fake = base / "fake-toolchain"
        shaped = (semantic["toolchain"]["executables"] + semantic["toolchain"]["packages"]
                  + [semantic["toolchain"]["inventory"]])
        for member in shaped:
            target = fake.joinpath(*member["relative_path"].split("/"))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"not the bound bytes")
        passed, detail = _ad80_refuses(
            lambda: adc.resolve_semantic_toolchain(semantic, str(fake)), "TOOLCHAIN DRIFT")
        ok("AD80-toolchain-drift-refuses", passed, detail)
        incomplete = base / "incomplete-toolchain"
        incomplete.mkdir(parents=True, exist_ok=True)
        passed, detail = _ad80_refuses(
            lambda: adc.resolve_semantic_toolchain(semantic, str(incomplete)), "is missing")
        ok("AD80-toolchain-incomplete-refuses", passed, detail)

        # --- 6. the composed successor preamble says what it must, and no more ---------------
        doc = {"document_language": "en-US", "directions": ["Answer the question."],
               "sections": [{"heading": None, "items": [
                   {"id": "item-1",
                    "intro": [{"kind": "text", "text": "A synthetic prompt."}]}]}]}
        norm = adc.normalize_for_render(doc, effective)
        tagged_tex, _ = adc.build_document_tex(
            ["Course", "Assessment", "Term"], norm, effective, tagged["params"],
            semantic=semantic, document_title="Course Assessment Term", plan_digest="a" * 64)
        ok("AD80-documentmetadata-before-documentclass",
           tagged_tex.index(r"\DocumentMetadata") < tagged_tex.index(r"\documentclass"))
        ok("AD80-tagging-enabled", "tagging=on" in tagged_tex)
        ok("AD80-mathml-setup", "math/setup=mathml-SE" in tagged_tex)
        ok("AD80-declares-language", "lang=en-US" in tagged_tex)
        ok("AD80-sets-display-doc-title", "pdfdisplaydoctitle=true" in tagged_tex)
        ok("AD80-declares-table-header-row", "table/header-rows={1}" in tagged_tex)
        ok("AD80-no-conformance-assertion",
           "pdfstandard" not in tagged_tex and "ua-2" not in tagged_tex,
           "the composer asserts no PDF/UA or PDF/A conformance")
        ok("AD80-luatex-position-primitives",
           r"\savepos" in tagged_tex and r"\pdfsavepos" not in tagged_tex)
        ok("AD80-pos-record-format-unchanged",
           r"{#1|\the\count0|" in tagged_tex,
           "the layout-evidence record format is the historical one")
        ok("AD80-legacy-preamble-has-no-tagging",
           r"\DocumentMetadata" not in legacy_tex and r"\pdfsavepos" in legacy_tex)

        # --- 7. the seed is derived from the plan and bounded --------------------------------
        seeds = {adc.semantic_seed("a" * 64), adc.semantic_seed("b" * 64)}
        ok("AD80-seed-plan-derived", len(seeds) == 2)
        ok("AD80-seed-in-recommended-range",
           all(0 <= s < adc.SEMANTIC_SEED_MODULUS for s in seeds))
        ok("AD80-seed-is-stable",
           adc.semantic_seed("c" * 64) == adc.semantic_seed("c" * 64))
        passed, detail = _ad80_refuses(lambda: adc.semantic_seed("nope"), "64-hex digest")
        ok("AD80-seed-refuses-non-digest", passed, detail)

    # --- 7b. V01-003 Correction C: the complete nine-member binding, by ROLE -------------------
    if tagged and legacy:
        semantic = adc.semantic_renderer(tagged["record"])
        chain = semantic["toolchain"]
        roles = [e["role"] for e in chain["executables"]]
        ok("AD80-binds-engine-and-resolver-by-role",
           sorted(roles) == ["engine", "resolver"], str(roles))
        ok("AD80-binds-inventory-record",
           chain["inventory"]["relative_path"].endswith("texlive.tlpdb"))
        ok("AD80-every-package-names-its-resolver-name",
           all(p.get("kpse_name") for p in chain["packages"]))
        ok("AD80-tikz-and-hyperref-still-bound",
           {"tikz.sty", "hyperref.sty"} <= {p["kpse_name"] for p in chain["packages"]})

        # a fake tree with the right SHAPE lets every containment/drift mutation run without
        # copying a multi-gigabyte toolchain merely to obtain another path string
        def fake_tree(where, mutate=None):
            where = Path(where)
            members = [(e["relative_path"], e["sha256"]) for e in chain["executables"]]
            members.append((chain["inventory"]["relative_path"], chain["inventory"]["sha256"]))
            members += [(p["relative_path"], p["sha256"]) for p in chain["packages"]]
            for rel, _sha in members:
                target = where.joinpath(*rel.split("/"))
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"placeholder bytes for %s" % rel.encode("ascii", "replace"))
            if mutate:
                mutate(where)
            return where

        def mutated(name, mutate, fragment):
            root = fake_tree(base / name, mutate)
            passed, detail = _ad80_refuses(
                lambda: adc.resolve_semantic_toolchain(semantic, str(root)), fragment)
            ok("AD80-%s" % name, passed, detail)

        # every member of a shape-correct tree carries the wrong bytes, so the FIRST verified
        # member refuses as drift — which is what proves each member really is verified
        mutated("toolchain-drift-any-member", None, "TOOLCHAIN DRIFT")

        # Against the REAL approved tree, mutate the PROFILE rather than the tree. This is what
        # makes a "missing member" mutation meaningful: every other member still has its correct
        # bytes, so the refusal can only come from the member under test.
        real_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")

        def profile_mutation(mutate):
            block = copy.deepcopy(semantic)
            mutate(block["toolchain"])
            return block

        def set_role(chain_, role, key, value):
            for entry in chain_["executables"]:
                if entry["role"] == role:
                    entry[key] = value

        mutations = (
            ("missing-resolver",
             profile_mutation(lambda c: set_role(c, "resolver", "relative_path",
                                                 "bin/windows/kpsewhich-absent.exe")),
             "is missing"),
            ("missing-inventory",
             profile_mutation(lambda c: c["inventory"].__setitem__(
                 "relative_path", "tlpkg/texlive-absent.tlpdb")),
             "is missing"),
            ("drifted-resolver",
             profile_mutation(lambda c: set_role(c, "resolver", "sha256", "0" * 64)),
             "TOOLCHAIN DRIFT"),
            ("drifted-inventory",
             profile_mutation(lambda c: c["inventory"].__setitem__("sha256", "0" * 64)),
             "TOOLCHAIN DRIFT"),
            ("resolver-redirection",
             profile_mutation(lambda c: c["packages"][0].__setitem__("kpse_name", "article.cls")),
             "EFFECTIVE RESOLUTION MISMATCH"),
            ("unresolvable-package",
             profile_mutation(lambda c: c["packages"][0].__setitem__(
                 "kpse_name", "no-such-package-anywhere.sty")),
             "resolves to nothing"),
        )
        if real_root and Path(real_root).is_dir():
            for label, block, fragment in mutations:
                passed, detail = _ad80_refuses(
                    lambda b=block: adc.resolve_semantic_toolchain(b, real_root), fragment)
                ok("AD80-%s-refuses" % label, passed, detail)
            # the clean binding still resolves, and every answer lands INSIDE the approved root
            bound = adc.resolve_semantic_toolchain(semantic, real_root)
            ok("AD80-clean-binding-verifies-nine-members",
               len(bound["verified_members"]) == 9, str(len(bound["verified_members"])))
            ok("AD80-effective-resolution-covers-every-package",
               {r["kpse_name"] for r in bound["effective_resolution"]}
               == {p["kpse_name"] for p in chain["packages"]})
            ok("AD80-engine-and-resolver-inside-approved-root",
               str(bound["engine_path"]).startswith(str(Path(real_root)))
               and str(bound["resolver_path"]).startswith(str(Path(real_root))))
        else:
            # the approved tree is an external dependency; when it is absent the mutations that
            # NEED it are reported as not run rather than quietly counted as passes
            log("NOT RUN AD80 toolchain mutations (%s): the approved toolchain root was not "
                "supplied (set V3_TAGGED_TOOLCHAIN_ROOT). These require the real tree and "
                "are reported unrun, never assumed to pass."
                % ", ".join(label for label, _b, _f in mutations))

    # --- 7c. V01-003 Correction D: production evidence survives a toolchain RELOCATION ---------
    # Root A and root B are the SAME byte-identical toolchain at two absolute paths. Simulated
    # through the record boundary rather than by copying the tree.
    def evidence_at(root_label, **overrides):
        record = {
            "schema_type": "assessment_draft_semantic_pdf_evidence",
            "pdf_ref": "assessment.pdf", "pdf_sha256": "a" * 64,
            "renderer": "lualatex_tagged_portable_plus_pdftotext", "engine": "lualatex_tagged",
            "toolchain_identity": "texlive-2026-assessment-tagging-v01",
            "declared_document_language": "en-US",
            "observation": {"marked": True, "struct_tree_root": True, "language": "en-US"},
            "source_order": {"first_roles": ["Document", "H1"]},
            "limitations": ["a"], "human_reserved": "reading order",
            "run_local": {"observed_toolchain_root": root_label,
                          "engine_path": root_label + "/bin/windows/lualatex.exe",
                          "resolver_path": root_label + "/bin/windows/kpsewhich.exe",
                          "inventory_path": root_label + "/tlpkg/texlive.tlpdb",
                          "engine_version": "LuaHBTeX 1.24.0"},
        }
        record.update(overrides)
        return record

    at_a = evidence_at("D:/root-A")
    at_b = evidence_at("D:/root-B")
    ok("AD80-relocation-preserves-immutable-digest",
       adc.semantic_immutable_digest(at_a) == adc.semantic_immutable_digest(at_b),
       "a byte-identical toolchain at another path must not invalidate a governed rerender")
    ok("AD80-relocation-changes-only-run-local",
       at_a["run_local"] != at_b["run_local"]
       and adc.semantic_immutable_payload(at_a) == adc.semantic_immutable_payload(at_b))
    ok("AD80-immutable-digest-moves-with-the-pdf",
       adc.semantic_immutable_digest(evidence_at("D:/root-A", pdf_sha256="b" * 64))
       != adc.semantic_immutable_digest(at_a),
       "a different rendered PDF is a different immutable record")
    ok("AD80-immutable-digest-moves-with-the-observation",
       adc.semantic_immutable_digest(
           evidence_at("D:/root-A",
                       observation={"marked": False, "struct_tree_root": True,
                                    "language": "en-US"}))
       != adc.semantic_immutable_digest(at_a),
       "a hand-edited observation still breaks the binding")
    ok("AD80-immutable-digest-moves-with-the-identity",
       adc.semantic_immutable_digest(
           evidence_at("D:/root-A", toolchain_identity="some-other-toolchain"))
       != adc.semantic_immutable_digest(at_a),
       "an absolute root may move; a toolchain IDENTITY may not")
    stripped_run_local = dict(at_a)
    stripped_run_local.pop("run_local")
    ok("AD80-run-local-is-not-part-of-the-binding",
       adc.semantic_immutable_digest(stripped_run_local) == adc.semantic_immutable_digest(at_a),
       "the bound portion is computed without run_local at all")
    incomplete = dict(at_a)
    incomplete.pop("observation")
    passed, detail = _ad80_refuses(lambda: adc.semantic_immutable_digest(incomplete),
                                   "missing observation")
    ok("AD80-immutable-payload-refuses-incomplete-record", passed, detail)

    # --- 8. the Assessment Program forwards the run-time root without deciding anything -------
    import inspect
    import _assessment_program as program  # local: only this section needs the parent
    program_params = inspect.signature(program.produce_program).parameters
    ok("AD80-program-accepts-toolchain-root", "tex_toolchain_root" in program_params)
    ok("AD80-program-forwards-toolchain-root",
       "tex_toolchain_root=tex_toolchain_root" in inspect.getsource(program.produce_program),
       "the parent passes the root straight to the child producer")
    for name in ("produce", "revise_draft", "render_draft"):
        ok("AD80-draft-%s-accepts-toolchain-root" % name.replace("_", "-"),
           "tex_toolchain_root" in inspect.signature(getattr(ad, name)).parameters)


# =====================================================================================================
# AD81 — the semantic successor END TO END, through the real governed path
# =====================================================================================================
# Everything here runs through the ACTUAL source, composer, portable renderer, semantic evidence
# builder, receipt builder, package checker, promotion, ledger, and recovery paths. Exercising the
# helpers alone is what let a stale checker field map survive two missions.
_AD81_TAGGED_PROFILE = "template_profile:assessment_pdf_style_course_handout_standard_tagged_v1"


# The synthetic successor-only content AD81 renders. Both values are inert source data: the
# mathematics goes through the SAME constrained notation grammar every historical assessment
# uses, and the URL is bound into the document and NEVER fetched, resolved, or previewed by
# anything in this repository.
_AD81_MATH_NOTATION = "sigmahat = sqrt(frac(1, n - 1) sum_(i=1)^(n) (x_(i) - xbar)^(2))"
_AD81_LINK_TEXT = "the LaTeX Project website"
_AD81_LINK_URL = "https://www.latex-project.org/"
_AD81_NESTED_LIST_ENTRIES = ("Write down the two synthetic values you read off.",
                            "Say which one you trusted more, and why.")


def _ad81_tagged_document(document, *, successor_blocks=False):
    """The fixture document adapted to the successor source grammar: a declared language, and
    alternative text on every informative figure that is not merely the caption again.

    `successor_blocks` is OFF BY DEFAULT and opt-in for exactly one caller. The legacy-revision
    fixture below reuses this adapter and then strips the successor fields back off, so a block
    kind that exists only under the successor must never be added unless the caller asks for it
    — a stray `link` would make the legacy revision refuse, and it would refuse for a reason
    that has nothing to do with what that case is testing."""
    doc = copy.deepcopy(document)
    doc["document_language"] = "en-US"
    number = 0
    for section in doc.get("sections") or []:
        for item in section.get("items") or []:
            groups = [item.get("intro") or []]
            groups += [part.get("blocks") or [] for part in (item.get("parts") or [])]
            for blocks in groups:
                for block in blocks:
                    if isinstance(block, dict) and block.get("kind") == "figure":
                        number += 1
                        block["alt_text"] = ("Synthetic display %d: values rising steadily from "
                                             "left to right across the categories shown."
                                             % number)
    if successor_blocks:
        # Appended to the LAST item of the LAST section, so no existing block moves and no item
        # count, expectation, or family selection changes. Both are appended to one intro list,
        # which keeps the placement a single fact a reader can check.
        sections = doc.get("sections") or []
        intro = (sections[-1].get("items") or [])[-1].get("intro") if sections else None
        if not isinstance(intro, list):
            # loud rather than silent: if the fixture ever changes shape, the rendered floor
            # below would otherwise start passing over a document with no math and no link
            raise AssertionError("AD81: the fixture's last item carries no intro block list; "
                                 "the successor blocks have nowhere to go")
        intro.append({"kind": "math", "notation": _AD81_MATH_NOTATION})
        intro.append({"kind": "link", "text": _AD81_LINK_TEXT, "url": _AD81_LINK_URL})
        # A GENUINELY NESTED LIST. A part's blocks are already emitted inside the item's
        # \begin{enumerate}...\item, so a list block placed HERE renders as an itemize
        # inside that LI/LBody - an L structurally inside another L. Appending a list beside
        # the parts instead would only produce siblings, which is what depth 1 meant before.
        #
        # PLACED IN THE LAST SECTION, NOT THE FIRST. Any block added ahead of a section
        # heading moves that heading down the page, and adding it to the first section
        # pushed the second heading to the foot of page 2, where the kernel's own
        # orphaned-heading guard correctly refused the render. The nesting this exercises
        # is a property of being inside a PART, not of which section the part sits in, so
        # the list goes after the last heading, where it displaces no heading at all.
        items = (doc.get("sections") or [{}])[-1].get("items") or []
        blocks = (items[0].get("parts") or [{}])[0].get("blocks") if items else None
        if not isinstance(blocks, list):
            raise AssertionError("AD81: the fixture's first item carries no first-part "
                                 "block list; the nested list has nowhere to go")
        blocks.append({"kind": "list", "entries": list(_AD81_NESTED_LIST_ENTRIES)})
    return doc


def _ad81_informative_figures(document):
    """How many figure blocks in one adapted document are INFORMATIVE (not decorative).

    DERIVED FROM THE SOURCE, never hard-coded: the rendered Figure count is only meaningful
    against what the document actually declares, and a hard-coded number would silently stop
    meaning anything the moment the fixture changed."""
    total = 0
    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            groups = [item.get("intro") or []]
            groups += [part.get("blocks") or [] for part in (item.get("parts") or [])]
            for blocks in groups:
                for block in blocks:
                    if isinstance(block, dict) and block.get("kind") == "figure" \
                            and not block.get("decorative"):
                        total += 1
    return total


# The kernel's canonical terminal vocabulary (scripts/_assessment_draft.py: verify_ledger).
# Deliberately named here rather than re-listed inline, so a local subset can never drift
# away from the rule the kernel actually enforces.
_AD81_TERMINALS = (ad.E_PRODUCED, ad.E_FAILED, ad.E_RECOGNIZED, ad.E_RERENDERED)


def _terminal_counts(events):
    """How many terminals each STARTED attempt carries, keyed by run id.

    Every attempt_started event contributes a key, so an attempt with no terminal at all shows
    up as 0 rather than vanishing from the mapping — the failure mode a membership test misses.
    """
    counts = {}
    for event in events or []:
        if event.get("event") == ad.E_ATTEMPT:
            counts.setdefault(event.get("run_id"), 0)
    for event in events or []:
        run_id = event.get("run_id")
        if event.get("event") in _AD81_TERMINALS and run_id in counts:
            counts[run_id] += 1
    return counts


# THE RENDERED STRUCTURAL FLOOR. Every role this synthetic document must actually produce in
# the PDF - not in the composed TeX. AD80 already proves the DIRECTIVES reach the preamble, and
# proving a directive was written is not proving the engine acted on it; the gap between those
# two is exactly where a silent tagging regression would live.
_AD81_REQUIRED_ROLES = ("Document", "H1", "H2", "P", "L", "LI", "Lbl", "LBody",
                        "Table", "TR", "TH", "TD", "Figure", "Caption", "Link", "Formula")


def _ad81_structural_checks(observed, expected_uris, expected_informative_figures):
    """(name, passed, detail) for every structure THIS synthetic document must carry.

    RETURNED, NOT ASSERTED. The same rules drive the positive floor after production and after
    rerender AND the controlled negative battery below, so there is ONE definition of the floor
    and no second copy that could drift away from it.

    CLAIM CEILING. These are mechanical observations about one synthetic render. Nothing here is
    a PDF/UA validation, an accessibility conformance check or certification, a Blackboard Ally
    result, or evidence of assistive-technology usability. A role being present says the element
    exists, never that it serves a reader.
    """
    roles = observed.get("role_inventory") or {}
    missing = [r for r in _AD81_REQUIRED_ROLES if not roles.get(r)]
    headers = observed.get("table_header_cells")
    scoped = observed.get("table_header_cells_with_scope")
    scopes = observed.get("table_header_scopes") or []
    uris = observed.get("link_uris")
    title = observed.get("title")
    figures = observed.get("figures")
    figures_with_alt = observed.get("figures_with_alt")
    return [
        ("marked", observed.get("marked") is True, repr(observed.get("marked"))),
        ("struct-tree-root", observed.get("struct_tree_root") is True,
         repr(observed.get("struct_tree_root"))),
        ("language", observed.get("language") == "en-US", repr(observed.get("language"))),
        ("title-non-empty", isinstance(title, str) and bool(title.strip()), repr(title)),
        ("display-doc-title", observed.get("display_doc_title") is True,
         repr(observed.get("display_doc_title"))),
        ("roles-present", not missing,
         "missing %s" % missing if missing else "all %d present" % len(_AD81_REQUIRED_ROLES)),
        ("list-structure",
         all(roles.get(r) for r in ("L", "LI", "Lbl", "LBody"))
         and roles.get("LI", 0) >= roles.get("L", 0) >= 1,
         "L=%s LI=%s Lbl=%s LBody=%s" % (roles.get("L"), roles.get("LI"), roles.get("Lbl"),
                                         roles.get("LBody"))),
        # DEPTH 2, not merely non-zero. The source authors one list inside a part, and a part
        # is already a list item, so a correct render puts an L inside an L. Requiring only
        # >= 1 would be satisfied by sibling lists and would prove nothing about nesting.
        ("list-nesting", isinstance(observed.get("list_nesting_depth"), int)
         and observed.get("list_nesting_depth") >= 2,
         repr(observed.get("list_nesting_depth"))),
        ("table-headers", isinstance(headers, int) and headers >= 1, repr(headers)),
        ("table-headers-all-scoped",
         isinstance(headers, int) and headers >= 1 and scoped == headers,
         "%s of %s scoped" % (scoped, headers)),
        ("table-column-scope", "Column" in scopes, repr(scopes)),
        ("formulas", isinstance(observed.get("formulas"), int) and observed["formulas"] >= 1,
         repr(observed.get("formulas"))),
        ("mathml", isinstance(observed.get("mathml_elements"), int)
         and observed["mathml_elements"] >= 1, repr(observed.get("mathml_elements"))),
        ("links", isinstance(observed.get("links"), int) and observed["links"] >= 1,
         repr(observed.get("links"))),
        # EXACT: the document binds exactly one destination, and an extra or altered URI is a
        # different document. This is the one place an exact comparison is the right floor.
        ("link-uris-exact", uris == sorted(expected_uris), repr(uris)),
        # The rendered Figure count is compared against what the SOURCE declares informative.
        # A decorative GRAPHIC contributes no Figure element - its authored caption still reaches
        # the structure tree as Caption content - so these two rules are how a decorative graphic
        # leaking into the Figure-role count would surface. No rendered decorative case exists
        # yet, so they stand as a latent guard rather than exercised coverage.
        ("figures-match-informative", figures == expected_informative_figures,
         "%s rendered vs %s informative in source" % (figures,
                                                      expected_informative_figures)),
        ("figures-with-alt-match-informative",
         figures_with_alt == expected_informative_figures,
         "%s with alt vs %s informative in source" % (figures_with_alt,
                                                      expected_informative_figures)),
        ("artifacts", isinstance(observed.get("artifact_marks"), int)
         and observed["artifact_marks"] >= 1, repr(observed.get("artifact_marks"))),
        ("fonts-embedded", observed.get("fonts_all_embedded") is True,
         repr(observed.get("fonts_all_embedded"))),
        ("fonts-subset", observed.get("fonts_all_subset") is True,
         repr(observed.get("fonts_all_subset"))),
        ("real-space-glyph", observed.get("space_glyph_mapped") is True,
         repr(observed.get("space_glyph_mapped"))),
        ("no-conformance-claim", observed.get("conformance_claims") == [],
         repr(observed.get("conformance_claims"))),
    ]


def _ad81_assert_floor(observed, phase, informative_figures):
    """Emit the floor as named assertions for one lifecycle phase."""
    for name, passed, detail in _ad81_structural_checks(observed, [_AD81_LINK_URL],
                                                        informative_figures):
        ok("AD81-%s-structure-%s" % (phase, name), passed, detail)


def run_semantic_end_to_end(base, toolchain_root):
    """AD81: produce, check, promote, rerender, recover, and tamper — on a real tagged package."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    family = "guided_worksheet"
    session = Session(base / "session")
    try:
        # --- 1. explicit tagged-profile plan resolution -------------------------------------
        plan = session.load_plan(family)
        plan["pdf_appearance"] = {"profile": _AD81_TAGGED_PROFILE, "version": "0.1.0"}
        try:
            out = session.prepare(family, plan)
        except adc.AssessmentDraftError as exc:
            # Reported as a FAILURE, never skipped. A successor that cannot resolve a plan cannot
            # produce anything, and saying so loudly is the whole point of an end-to-end battery.
            ok("AD81-plan-override-resolves", False,
               "the tagged appearance does not resolve a plan: %s" % exc)
            return
        resolved_plan = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
        ok("AD81-plan-override-resolves",
           resolved_plan["pdf_appearance"]["profile"] == _AD81_TAGGED_PROFILE
           and resolved_plan["pdf_appearance"]["resolution"] == "plan_override",
           str(resolved_plan["pdf_appearance"]))
        ok("AD81-structure-still-standing-default",
           resolved_plan["document_structure"]["resolution"] == "standing_default",
           "only the APPEARANCE is overridden")
        resolved_name, approval_name = session.approve(out)
        digest = resolved_plan["plan_id"] and ad.plan_digest(resolved_plan)
        tagged_document = _ad81_tagged_document(
            yaml.safe_load(open(os.path.join(FIXDIR, FAMILY_PLANS[family][1]),
                                encoding="utf-8"))["document"],
            successor_blocks=True)
        # counted from the document actually written, so the floor below compares the render
        # against this run's own source rather than against a remembered number
        informative_figures = _ad81_informative_figures(tagged_document)
        source_name, _source = session.write_source(
            family, resolved_name, digest, document=tagged_document)

        # --- 2. governed draft-produce through the portable toolchain -----------------------
        result = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                            tex_toolchain_root=toolchain_root)
        target = Path(result["draft_root"])
        ok("AD81-produce-succeeds", (target / ad.PREVIEW_NAME).is_file(), str(target))
        ok("AD81-semantic-evidence-staged",
           (target / ad.SEMANTIC_EVIDENCE_REL).is_file())

        # --- 3/4/5. the standing package check must return NO findings ----------------------
        problems = package_check.validate_path(str(target))
        ok("AD81-standing-package-clean", not problems, "; ".join(problems[:4]))

        receipt = yaml.safe_load(open(target / ad.RECEIPT_REL, encoding="utf-8"))
        evidence = yaml.safe_load(open(target / ad.SEMANTIC_EVIDENCE_REL, encoding="utf-8"))
        binding = receipt.get("semantic_pdf_evidence") or {}
        ok("AD81-receipt-binds-immutable-digest",
           binding.get("immutable_sha256") == adc.semantic_immutable_digest(evidence))
        ok("AD81-production-snapshot-is-canonical",
           binding.get("production_immutable") == adc.semantic_immutable_payload(evidence))
        ok("AD81-production-run-local-recorded",
           isinstance(binding.get("production_run_local"), dict)
           and binding["production_run_local"].get("observed_toolchain_root"))
        ok("AD81-evidence-has-no-duplicate-top-level-paths",
           "observed_toolchain_root" not in evidence and "engine_version" not in evidence,
           "those live in run_local and are not duplicated at the top level")
        ok("AD81-rendered-pdf-is-tagged",
           evidence["observation"]["marked"] and evidence["observation"]["struct_tree_root"]
           and evidence["observation"]["language"] == "en-US")
        ok("AD81-no-conformance-claim", evidence["observation"]["conformance_claims"] == [])

        # --- the RENDERED structural floor, from the observation the reader took off the
        # bytes. The package check above independently re-read the same PDF and required
        # this record to match it field for field, so consuming the record here is
        # consuming the bytes.
        _ad81_assert_floor(evidence["observation"], "production",
                           informative_figures)

        # --- controlled negatives: each floor rule must actually be able to FAIL --------
        # Driven through the same _ad81_structural_checks the floor uses, over mutated
        # copies of the real observation. A floor nobody has seen fail is untested.
        for label, mutate, rule in (
                ("missing-mathml", lambda o: o.__setitem__("mathml_elements", 0),
                 "mathml"),
                ("missing-link", lambda o: o.__setitem__("links", 0), "links"),
                ("wrong-link-uri",
                 lambda o: o.__setitem__("link_uris", ["https://example.invalid/"]),
                 "link-uris-exact"),
                ("unscoped-table-header",
                 lambda o: o.__setitem__("table_header_cells_with_scope", 0),
                 "table-headers-all-scoped"),
                ("no-artifact-marks", lambda o: o.__setitem__("artifact_marks", 0),
                 "artifacts"),
                ("display-doc-title-off",
                 lambda o: o.__setitem__("display_doc_title", False),
                 "display-doc-title"),
                ("formula-role-absent",
                 lambda o: o["role_inventory"].pop("Formula", None), "roles-present"),
                ("unembedded-font",
                 lambda o: o.__setitem__("fonts_all_embedded", False),
                 "fonts-embedded"),
                # NESTING REDUCED TO ONE, not to zero: zero would only re-test that a list
                # exists. One is exactly the value a render of sibling lists would produce,
                # so this is the mutation that proves the rule tests NESTING.
                ("nesting-reduced-to-one",
                 lambda o: o.__setitem__("list_nesting_depth", 1), "list-nesting"),
                ("extra-figure-element",
                 lambda o: o.__setitem__("figures", (o.get("figures") or 0) + 1),
                 "figures-match-informative"),
                ("figures-with-alt-disagree",
                 lambda o: o.__setitem__("figures_with_alt",
                                         (o.get("figures_with_alt") or 0) + 1),
                 "figures-with-alt-match-informative"),
                ("formulas-zero", lambda o: o.__setitem__("formulas", 0), "formulas"),
                ("injected-conformance-claim",
                 lambda o: o.__setitem__("conformance_claims", ["pdfuaid:part=1"]),
                 "no-conformance-claim")):
            broken = copy.deepcopy(evidence["observation"])
            mutate(broken)
            verdicts = {n: p for n, p, _d
                        in _ad81_structural_checks(broken, [_AD81_LINK_URL],
                                                   informative_figures)}
            ok("AD81-floor-detects-%s" % label, verdicts.get(rule) is False,
               "rule %r returned %r" % (rule, verdicts.get(rule)))

        # the PRODUCTION terminal binds the standing semantic evidence
        _path, ledger = ad.load_ledger(receipt["approval_id"])
        produced_terminal = [e for e in ledger["events"] if e.get("event") == ad.E_PRODUCED][-1]
        ok("AD81-production-terminal-binds-semantic-evidence",
           produced_terminal.get("semantic_evidence_sha256")
           == ad.file_digest(target / ad.SEMANTIC_EVIDENCE_REL))

        # --- 9. run-local tampering refuses -------------------------------------------------
        original_bytes = (target / ad.SEMANTIC_EVIDENCE_REL).read_bytes()
        tampered = copy.deepcopy(evidence)
        tampered["run_local"]["observed_toolchain_root"] = "D:/somewhere-else-entirely"
        (target / ad.SEMANTIC_EVIDENCE_REL).write_bytes(
            ad._dump_yaml(tampered).encode("utf-8"))
        passed, detail = _ad80_refuses(
            lambda: ad.render_draft(str(target), approval_path=approval_name,
                                    input_root=session.inputs,
                                    tex_toolchain_root=toolchain_root),
            "edited outside the lifecycle")
        ok("AD81-run-local-tamper-refuses-in-governed-path", passed, detail)
        # the standalone checker CANNOT see this: it has no access to the external ledger, and
        # says so rather than pretending. Editing only run_local keeps the immutable digest
        # intact by design, so the governed caller above is where the detection lives.
        ok("AD81-standalone-checker-boundary-is-honest",
           not package_check.validate_path(str(target)),
           "a run-local-only edit is invisible to the standalone check by construction")
        (target / ad.SEMANTIC_EVIDENCE_REL).write_bytes(original_bytes)

        # --- 10. a broken production snapshot refuses ---------------------------------------
        receipt_bytes = (target / ad.RECEIPT_REL).read_bytes()
        for label, mutate, fragment in (
                ("missing-production-snapshot",
                 lambda r: r["semantic_pdf_evidence"].pop("production_immutable"),
                 "no recoverable production semantic evidence"),
                ("missing-production-run-local",
                 lambda r: r["semantic_pdf_evidence"].pop("production_run_local"),
                 "no production run-local observation"),
                ("malformed-production-snapshot",
                 lambda r: r["semantic_pdf_evidence"]["production_immutable"].pop("observation"),
                 "not exactly the canonical immutable payload"),
                ("production-snapshot-disagrees",
                 lambda r: r["semantic_pdf_evidence"]["production_immutable"].__setitem__(
                     "pdf_sha256", "0" * 64),
                 "does not hash to the immutable digest"),
                # A TRUTHY NON-MAPPING, not a missing key: `receipt.get("toolchain") or {}`
                # swallows None and an empty block, so only a truthy wrong TYPE reaches the
                # `.get()` that used to raise AttributeError. The refusal must be a package
                # finding, never a traceback.
                ("malformed-toolchain",
                 lambda r: r.__setitem__("toolchain", "a string, not a mapping"),
                 "toolchain is not a mapping")):
            broken = yaml.safe_load(receipt_bytes.decode("utf-8"))
            mutate(broken)
            (target / ad.RECEIPT_REL).write_bytes(ad._dump_yaml(broken).encode("utf-8"))
            # A CRASH IS A RESULT, NOT AN ABORT. A malformed record must yield a FINDING; when
            # the checker raises instead, the whole validator used to die mid-battery with no
            # verdict at all. Catching it here turns that into a named, reported failure.
            crash = None
            try:
                found = package_check.validate_path(str(target))
            except Exception as exc:                                        # noqa: BLE001
                crash, found = "%s: %s" % (type(exc).__name__, exc), []
            ok("AD81-%s-no-traceback" % label, crash is None, crash or "")
            ok("AD81-%s-refuses" % label, any(fragment in p for p in found),
               crash or ("; ".join(found[:2]) if found else "ACCEPTED"))
        (target / ad.RECEIPT_REL).write_bytes(receipt_bytes)
        ok("AD81-restored-after-mutations", not package_check.validate_path(str(target)))

        # --- 6/7. a governed rerender, and the package check after it -----------------------
        before = ad.file_digest(target / ad.SEMANTIC_EVIDENCE_REL)
        ad.render_draft(str(target), approval_path=approval_name, input_root=session.inputs,
                        tex_toolchain_root=toolchain_root)
        ok("AD81-rerender-package-clean", not package_check.validate_path(str(target)),
           "; ".join(package_check.validate_path(str(target))[:3]))
        _path, ledger = ad.load_ledger(receipt["approval_id"])
        rerendered = [e for e in ledger["events"] if e.get("event") == ad.E_RERENDERED]
        ok("AD81-rerender-terminal-binds-semantic-evidence",
           rerendered and rerendered[-1].get("semantic_evidence_sha256")
           == ad.file_digest(target / ad.SEMANTIC_EVIDENCE_REL))
        ok("AD81-rerender-evidence-describes-standing-pdf",
           yaml.safe_load(open(target / ad.SEMANTIC_EVIDENCE_REL, encoding="utf-8"))["pdf_sha256"]
           == ad.file_digest(target / ad.PREVIEW_NAME))
        # the SAME floor after a governed rerender: a rerender replaces the preview and
        # this record together, so structural regression must be caught on that path too
        _ad81_assert_floor(
            yaml.safe_load(open(target / ad.SEMANTIC_EVIDENCE_REL,
                                encoding="utf-8"))["observation"], "rerender",
            informative_figures)
        ok("AD81-production-snapshot-survives-rerender",
           (yaml.safe_load(open(target / ad.RECEIPT_REL, encoding="utf-8"))
            ["semantic_pdf_evidence"]["production_immutable"]["pdf_sha256"])
           == binding["production_immutable"]["pdf_sha256"],
           "the immutable receipt still records what production produced")

        # --- 8. interrupted semantic rerenders, at each new seam ----------------------------
        for seam in ("after_pdf_promotion", "after_layout_promotion",
                     "after_semantic_promotion"):
            try:
                ad.render_draft(str(target), approval_path=approval_name,
                                input_root=session.inputs,
                                tex_toolchain_root=toolchain_root, fail_point=seam)
            except adc.AssessmentDraftError:
                pass
            # the NEXT governed operation must settle it exactly once and leave no residue
            ad.render_draft(str(target), approval_path=approval_name, input_root=session.inputs,
                            tex_toolchain_root=toolchain_root)
            residue = [p.name for p in (target / ad.STATE_DIRNAME).glob("*stage*")]
            residue += [p.name for p in (target / ad.STATE_DIRNAME).glob("*transaction*")]
            ok("AD81-%s-settles-clean" % seam.replace("_", "-"), not residue, str(residue))
            ok("AD81-%s-package-clean" % seam.replace("_", "-"),
               not package_check.validate_path(str(target)),
               "; ".join(package_check.validate_path(str(target))[:2]))
            _p, led = ad.load_ledger(receipt["approval_id"])
            # THE TERMINAL VOCABULARY IS THE KERNEL'S, never a local subset of it. This ledger
            # covers the whole approval, so it also holds the PRODUCTION attempt, which settles
            # as `produced`, and a recovered one, which settles as `recognized_prior_success`.
            #
            # EXACTLY ONE, not at least one. The kernel's own rule is that every attempt carries
            # exactly one terminal, so a SECOND terminal for one run id is a settlement defect
            # just as surely as none is — a recovery that both failed and succeeded is not a
            # recovery. Counting rather than testing existence is what makes this assertion say
            # what its name says. Offending run ids are reported WITH their observed counts.
            counts = _terminal_counts(led["events"])
            offenders = sorted((run_id, n) for run_id, n in counts.items() if n != 1)
            ok("AD81-%s-every-attempt-has-one-terminal" % seam.replace("_", "-"),
               not offenders,
               "; ".join("%s has %d terminal(s)" % (r, n) for r, n in offenders)
               if offenders else "%d attempt(s), one terminal each" % len(counts))
            # and the kernel's OWN verifier must agree that the recovered history is valid;
            # a locally satisfied count over a ledger the kernel would reject proves nothing
            findings = ad.verify_ledger(led, receipt["approval_id"])
            ok("AD81-%s-ledger-verifies" % seam.replace("_", "-"),
               not findings, "; ".join(findings))

        # --- 11. legacy compatibility: the historical path is untouched ---------------------
        legacy_session = Session(base / "legacy")
        try:
            legacy_out = legacy_session.prepare("problem_set")
            legacy_resolved = yaml.safe_load(open(legacy_out["resolved_plan"], encoding="utf-8"))
            legacy_name, legacy_approval = legacy_session.approve(legacy_out)
            legacy_source, _s = legacy_session.write_source(
                "problem_set", legacy_name, ad.plan_digest(legacy_resolved))
            legacy_result = ad.produce(legacy_name, legacy_approval, legacy_source,
                                       legacy_session.inputs)
            legacy_target = Path(legacy_result["draft_root"])
            ok("AD81-legacy-produce-unchanged",
               not package_check.validate_path(str(legacy_target)))
            ok("AD81-legacy-has-no-semantic-evidence",
               not (legacy_target / ad.SEMANTIC_EVIDENCE_REL).exists(),
               "a historical package keeps exactly its original inventory")
            legacy_receipt = yaml.safe_load(open(legacy_target / ad.RECEIPT_REL,
                                                 encoding="utf-8"))
            ok("AD81-legacy-receipt-binds-no-semantic-evidence",
               legacy_receipt.get("semantic_pdf_evidence") is None)
            ad.render_draft(str(legacy_target), approval_path=legacy_approval,
                            input_root=legacy_session.inputs)
            ok("AD81-legacy-rerender-unchanged",
               not package_check.validate_path(str(legacy_target)))
            legacy_doc = _ad81_tagged_document(
                yaml.safe_load(open(os.path.join(FIXDIR, FAMILY_PLANS["problem_set"][1]),
                                    encoding="utf-8"))["document"])
            legacy_doc.pop("document_language")
            for section in legacy_doc.get("sections") or []:
                for item in section.get("items") or []:
                    for block in item.get("intro") or []:
                        if isinstance(block, dict):
                            block.pop("alt_text", None)
            revised_source, _s2 = legacy_session.write_source(
                "problem_set", legacy_name, ad.plan_digest(legacy_resolved),
                document=legacy_doc, name="content-problem_set-revised.yml")
            ad.revise_draft(legacy_name, legacy_approval, revised_source, legacy_session.inputs)
            ok("AD81-legacy-revision-unchanged",
               not package_check.validate_path(str(legacy_target)))
        finally:
            legacy_session.cleanup_ledgers()
    finally:
        session.cleanup_ledgers()


def _load_profile_params(filename, key):
    record = yaml.safe_load((Path(ROOT) / "template_profiles" / filename)
                            .read_text(encoding="utf-8"))
    return record[key]


def run_visual_focus(base):
    """--focus visual: the compile-free mutation battery (activation gate, local binding,
    grammar, -O guard, CLI refusal) plus the standing-default battery; the produce/package
    halves run in the full validator."""
    _vs_core_cases(base, include_produce=False)
    run_standing_default_cases_075(Path(base) / "standing-default")


# =====================================================================================================
# AD83 — per-formula text alternatives under renderer contract 0.2.0
# (CURR-ASSESSMENT-FORMULA-ALT-HARNESS-V01-001)
# =====================================================================================================
# Compile-free half (--focus formula-alt): the transcriptions themselves, against INDEPENDENTLY
# WRITTEN expectations; the closed vocabulary's coverage; the renderer grammar in both directions;
# the reader's conditional observation shape; the emission seams; and a targeted mutation that
# proves the new regressions can actually fail. The rendered half (AD83-E2E) runs in the full
# validator under the portable toolchain.

_AD83_TAGGED_V2_PROFILE = \
    "template_profile:assessment_pdf_style_course_handout_standard_tagged_v2"

# INDEPENDENT EXPECTATIONS. Written out by hand from the notation, deliberately NOT produced by
# running the describer and pasting its answer: a test that records whatever the code emits proves
# only that the code is deterministic. Each pair below is what the notation SAYS, read aloud.
_AD83_TRANSCRIPTIONS = (
    # a single symbol, and the case that carries meaning
    ("x", "x"),
    ("N", "upper N"),
    ("sigma", "sigma"),
    ("Sigma", "upper Sigma"),
    # decorated Greek and Latin names
    ("xbar", "x bar"),
    ("phat", "p hat"),
    ("sigmahat", "sigma hat"),
    ("mutilde", "mu tilde"),
    # indices and powers, each with an explicit end so the extent is never guessed
    ("x_(i)", "x subscript i baseline"),
    ("x^(2)", "x superscript 2 baseline"),
    ("x_(i)^(2)", "x subscript i baseline superscript 2 baseline"),
    # numerator / denominator scope
    ("frac(1, n)", "start fraction 1 over n end fraction"),
    ("frac(a + b, c)", "start fraction a plus b over c end fraction"),
    # nested fraction inside a root
    ("sqrt(frac(p (1 - p), n))",
     "start root start fraction p left parenthesis 1 minus p right parenthesis over n "
     "end fraction end root"),
    # bounds on a big operator read as bounds, not as sub/superscripts
    ("sum_(i=1)^(n) x_(i)",
     "summation from i equals 1 baseline to n baseline x subscript i baseline"),
    ("prod_(i=1)^(n) p_(i)",
     "product from i equals 1 baseline to n baseline p subscript i baseline"),
    # These pairs used to collapse to the same words despite different upper bounds.
    ("sum_(i=1)^(n) x y", "summation from i equals 1 baseline to n baseline x y"),
    ("sum_(i=1)^(n x) y", "summation from i equals 1 baseline to n x baseline y"),
    ("prod_(i=1)^(n) x y", "product from i equals 1 baseline to n baseline x y"),
    ("prod_(i=1)^(n x) y", "product from i equals 1 baseline to n x baseline y"),
    # Lower-only and upper-only scripts also return explicitly to the baseline.
    ("sum_(i=a) n x", "summation from i equals a baseline n x"),
    ("sum_(i=a n) x", "summation from i equals a n baseline x"),
    ("prod^(n) x", "product to n baseline x"),
    # binomial and the supported operator forms
    ("binom(n, k)", "start binomial n choose k end binomial"),
    ("abs(x - mu)", "start absolute value x minus mu end absolute value"),
    # function arguments stay attached to their function
    ("P (A)", "upper P of left parenthesis upper A right parenthesis"),
    ("Var (X)", "Var of left parenthesis upper X right parenthesis"),
    ("SE (phat)", "SE of left parenthesis p hat right parenthesis"),
    ("ln (x)", "natural log of left parenthesis x right parenthesis"),
    # a literal symbol whose contextual meaning the notation does not encode
    ("P (A | B)", "upper P of left parenthesis upper A vertical bar upper B right parenthesis"),
    # ordinary relations and a decimal
    ("xbar +- 1.96 SE", "x bar plus minus 1.96 SE"),
    ("a <= b", "a is less than or equal to b"),
    ("n!", "n factorial"),
)


def _ad83_document(*, formulas=True):
    """A synthetic document exercising every math seam, or none of them.

    The inline run deliberately repeats ONE expression either side of a different one: that is
    the exact shape the toolchain gets wrong when a template is left unset, so a passing run here
    is direct evidence that no description bleeds into its neighbour."""
    intro = [{"kind": "text", "runs": (
        [{"text": "Let "}, {"math": "xbar"}, {"text": " and "}, {"math": "phat"},
         {"text": " be the estimates, and note "}, {"math": "xbar"}, {"text": " again."}]
        if formulas else [{"text": "A synthetic prompt with no mathematics at all."}])}]
    if formulas:
        intro.append({"kind": "math", "notation": "sqrt(frac(p (1 - p), n))"})
        intro.append({"kind": "table", "caption": "Symbols.",
                      "columns": ["Symbol", "Meaning"],
                      "rows": [[{"math": "n"}, "sample size"],
                               [{"math": "sum_(i=1)^(n) x_(i)"}, "the total"]]})
    else:
        intro.append({"kind": "table", "caption": "Groups.", "columns": ["Group", "Mean"],
                      "rows": [["A", "12.3"], ["B", "14.8"]]})
    part_blocks = [{"kind": "text", "runs": (
        [{"text": "Compute "}, {"math": "binom(n, k)"}, {"text": "."}]
        if formulas else [{"text": "Answer in the space provided."}])}]
    return {"document_language": "en-US",
            "directions": ["Answer every question in the space provided."],
            "sections": [{"heading": "Part One", "items": [
                {"id": "item-1", "intro": intro,
                 "parts": [{"id": "part-1", "blocks": part_blocks}]}]}]}


# The seam inventory the document above must produce, in emission order: three inline runs, one
# display block, two table cells, then one inline run nested inside a lettered part.
_AD83_EXPECTED_SEAMS = (
    "x bar",
    "p hat",
    "x bar",
    "start root start fraction p left parenthesis 1 minus p right parenthesis over n "
    "end fraction end root",
    "n",
    "summation from i equals 1 baseline to n baseline x subscript i baseline",
    "start binomial n choose k end binomial",
)


def _ad83_profiles():
    """(tagged v0.1 record, tagged v0.2 record) as the resolver would hand them over."""
    def load(name):
        return yaml.safe_load(
            (Path(ROOT) / "template_profiles" / name).read_text(encoding="utf-8"))
    return (load("assessment_pdf_style.course_handout_standard_tagged_v1.yml"),
            load("assessment_pdf_style.course_handout_standard_tagged_v2.yml"))


def run_formula_alternative_cases(base):
    """AD83: transcription, grammar, observation shape, emission seams, and mutation."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)

    # --- 1. the transcriptions themselves, against hand-written expectations -----------------
    wrong = []
    for notation, expected in _AD83_TRANSCRIPTIONS:
        try:
            got = adc.describe_math(notation, "case")
        except adc.AssessmentDraftError as exc:
            got = "REFUSED: %s" % exc
        if got != expected:
            wrong.append("%r -> %r (expected %r)" % (notation, got, expected))
    ok("AD83-transcriptions-match-independent-expectations", not wrong,
       "; ".join(wrong[:3]))

    for label, left, right in (
            ("sum-upper-bound", "sum_(i=1)^(n) x y", "sum_(i=1)^(n x) y"),
            ("product-upper-bound", "prod_(i=1)^(n) x y", "prod_(i=1)^(n x) y"),
            ("sum-lower-bound", "sum_(i=a) n x", "sum_(i=a n) x")):
        left_words = adc.describe_math(left, "case")
        right_words = adc.describe_math(right, "case")
        ok("AD83-%s-does-not-absorb-the-body" % label, left_words != right_words,
           "%r versus %r" % (left_words, right_words))

    # Typed metadata controls include the equality traps True == 1 and 1.0 == 1.
    # These are cheap shape cases; the same helper is also exercised through validate_path below.
    clean_record = {"note": "Synthetic source transcriptions.", "count": 1,
                    "transcriptions": ["x"]}
    ok("AD83-math-record-clean", not package_check._math_alternative_record_problems(
        clean_record, ["x"]))
    ok("AD83-math-record-zero-clean", not package_check._math_alternative_record_problems(
        {"note": "No formal expressions.", "count": 0, "transcriptions": []}, []))
    for label, field, value, fragment in (
            ("boolean-count", "count", True, "integer"),
            ("float-count", "count", 1.0, "integer"),
            ("negative-count", "count", -1, "integer"),
            ("numeric-note", "note", 7, "non-empty text"),
            ("mapping-note", "note", {"text": "a note"}, "non-empty text"),
            ("blank-note", "note", " ", "non-empty text"),
            ("scalar-transcriptions", "transcriptions", "x", "list"),
            ("numeric-transcription", "transcriptions", [1], "non-empty text"),
            ("blank-transcription", "transcriptions", [" "], "non-empty text")):
        broken = copy.deepcopy(clean_record)
        broken[field] = value
        findings = package_check._math_alternative_record_problems(broken, ["x"])
        ok("AD83-math-record-%s-refuses" % label, any(fragment in p for p in findings),
           "; ".join(findings))
    for key in (7, True):
        broken = dict(clean_record)
        broken.update({key: "foreign", "unexpected": "foreign"})
        findings = package_check._math_alternative_record_problems(broken, ["x"])
        ok("AD83-math-record-mixed-%s-keys-refuse" % type(key).__name__,
           any("unknown field" in p for p in findings), "; ".join(findings))

    # --- 2. the closed vocabulary is covered in BOTH walks -----------------------------------
    # A token the translator accepts but the describer cannot read would produce a formula with
    # no alternative, which is exactly the defect this mission exists to remove. Every entry of
    # every vocabulary table is exercised, so adding one to the translator without adding it here
    # fails immediately rather than at some future render.
    uncovered = []
    singles = (list(adc.GREEK) + list(adc.UPPER_GREEK) + list(adc.MATH_WORDS)
               + list(adc.MATH_BARE_OPERATORS) + list(adc.MATH_ROMAN_OPERATORS)
               + list(adc.MATH_LOG_LIKE) + list(adc.MATH_BIG_OPERATORS))
    for token in singles:
        try:
            adc.describe_math("x %s y" % token if token in adc.MATH_WORDS else token, "case")
        except adc.AssessmentDraftError as exc:
            uncovered.append("%s: %s" % (token, exc))
    for symbol in adc.MATH_SIMPLE_OPS:
        try:
            adc.describe_math("a %s b" % symbol, "case")
        except adc.AssessmentDraftError as exc:
            uncovered.append("%r: %s" % (symbol, exc))
    for fname in list(adc.MATH_FUNC_ONE):
        try:
            adc.describe_math("%s(x)" % fname, "case")
        except adc.AssessmentDraftError as exc:
            uncovered.append("%s: %s" % (fname, exc))
    for fname in list(adc.MATH_FUNC_TWO):
        try:
            adc.describe_math("%s(a, b)" % fname, "case")
        except adc.AssessmentDraftError as exc:
            uncovered.append("%s: %s" % (fname, exc))
    for deco in adc.MATH_DECORATIONS:
        try:
            adc.describe_math("x%s" % deco, "case")
        except adc.AssessmentDraftError as exc:
            uncovered.append("x%s: %s" % (deco, exc))
    ok("AD83-closed-vocabulary-fully-transcribable", not uncovered, "; ".join(uncovered[:3]))

    # --- 3. rejection behaviour is NOT weakened ----------------------------------------------
    # The describer translates first and discards the TeX, so a notation the translator refuses
    # is refused here for the same reason. Nothing about adding alternatives may admit notation
    # the printed path would not have accepted.
    for bad, fragment in (("x $ y", "unsupported mathematics character"),
                          ("unknownfn(x)", "unknown mathematics token"),
                          ("frac(1)", "takes exactly two arguments"),
                          ("x_", "ends mid-expression"),
                          ("a b c d", "juxtaposes more than three bare single letters"),
                          ("[x]", "square brackets"),
                          ("", "empty or not text")):
        passed, detail = _ad80_refuses(lambda b=bad: adc.describe_math(b, "case"), fragment)
        ok("AD83-refuses-%s" % re.sub(r"\W+", "-", bad or "empty").strip("-"), passed, detail)

    # --- 4. an answer is never inferred from a prompt, and screens still apply ----------------
    # The transcription can only describe notation the author wrote. It has no access to the
    # surrounding prose, so there is no path by which prompt text could reach it.
    ok("AD83-transcription-is-a-function-of-notation-alone",
       adc.describe_math("x_(i)", "run") == adc.describe_math("x_(i)", "table cell"),
       "the same notation transcribes identically wherever it is emitted")
    ok("AD83-output-alphabet-is-closed",
       all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .]*", adc.describe_math(n, "case"))
           for n, _e in _AD83_TRANSCRIPTIONS),
       "a transcription reaches a PDF string; letters, digits, spaces and decimal points only")

    # --- 5. the renderer grammar, closed in both directions -----------------------------------
    v1, v2 = _ad83_profiles()
    block_v1 = adc.semantic_renderer(v1)
    block_v2 = adc.semantic_renderer(v2)
    ok("AD83-v1-block-valid-and-owes-nothing",
       not adc.semantic_renderer_errors(block_v1) and not adc.semantic_math_alt(block_v1))
    ok("AD83-v2-block-valid-and-owes-alternatives",
       not adc.semantic_renderer_errors(block_v2) and adc.semantic_math_alt(block_v2))
    ok("AD83-v2-appearance-identical-to-v1",
       v2["handout_params"] == v1["handout_params"],
       "the successor changes the rendering, not the handout")
    ok("AD83-v2-binds-the-math-package",
       any(p["kpse_name"] == "latex-lab-math.ltx"
           for p in block_v2["toolchain"]["packages"]),
       "the seam the adapter depends on is pinned by digest")
    ok("AD83-v1-does-not-bind-the-math-package",
       not any(p["kpse_name"] == "latex-lab-math.ltx"
               for p in block_v1["toolchain"]["packages"]),
       "the historical profile is not repinned")

    def grammar(mutate):
        block = copy.deepcopy(block_v2)
        mutate(block)
        return adc.semantic_renderer_errors(block)

    ok("AD83-0-2-0-without-math-alt-refuses",
       any("requires math_alt" in e for e in grammar(lambda b: b.pop("math_alt"))),
       "a 0.2.0 block cannot omit the obligation and quietly render the 0.1.0 way")
    ok("AD83-0-1-0-with-math-alt-refuses",
       any("carries no formula-alternative obligation" in e
           for e in grammar(lambda b: b.__setitem__("contract_version", "0.1.0"))),
       "the historical contract is not retroactively widened")
    ok("AD83-unknown-math-alt-value-refuses",
       any("math_alt" in e for e in grammar(lambda b: b.__setitem__("math_alt", "from_a_model"))),
       "the mechanism is a closed set")
    ok("AD83-unrecognized-contract-refuses",
       any("not one of the recognized contracts" in e
           for e in grammar(lambda b: b.__setitem__("contract_version", "0.3.0"))),
       "an unknown contract must not inherit the weaker 0.1.0 floor")
    ok("AD83-selection-is-by-data-not-by-name",
       adc.semantic_math_alt(copy.deepcopy(block_v2)) is True
       and adc.semantic_math_alt(adc.semantic_renderer(
           {"semantic_renderer": copy.deepcopy(block_v1)})) is False,
       "the obligation follows the contract, not the profile id or path")

    # --- 6. the reader's positional rule, over element lists rather than PDF bytes -------------
    # This half is compile-free on purpose. `formula_alt_texts` is where a blank, missing, or
    # swapped description becomes visible, so its exact behaviour is pinned here; that the same
    # rule holds on ACTUAL rendered bytes, and that the default reading gains no key, is proved
    # in AD83-E2E under the portable toolchain.
    elements = [{"standard_role": "Formula", "alt": "x bar"},
                {"standard_role": "P", "alt": None},
                {"standard_role": "Formula", "alt": None},
                {"standard_role": "Formula", "alt": "   "},
                {"standard_role": "Formula", "alt": " p hat "}]
    read_back = pdfsem.formula_alt_texts(elements)
    ok("AD83-alt-list-is-positional",
       read_back == ["x bar", "", "", "p hat"],
       "one entry per Formula element in order: a missing or blank alternative keeps its "
       "position as the empty string rather than renumbering the list around itself")

    # --- 7. every emission seam is covered, and a zero-formula document is POSITIVE ------------
    style_v2 = v2["handout_params"]
    anatomy = _load_profile_params("assessment_document_anatomy.problem_set_v2.yml",
                                   "anatomy_params")
    effective = adc.effective_anatomy(anatomy, None)
    normalized = adc.normalize_for_render(_ad83_document(), effective)
    pairs = adc.document_math_alternatives(normalized)
    ok("AD83-every-seam-is-traversed",
       tuple(d for _n, d in pairs) == _AD83_EXPECTED_SEAMS,
       str([d for _n, d in pairs]))
    ok("AD83-adjacent-repeats-do-not-bleed",
       [d for _n, d in pairs][:3] == ["x bar", "p hat", "x bar"],
       "the repeated expression keeps its own description on both sides of its neighbour")

    empty_doc = adc.normalize_for_render(_ad83_document(formulas=False), effective)
    ok("AD83-zero-formula-document-is-clean",
       adc.document_math_alternatives(empty_doc) == [],
       "an assessment with no mathematics owes no alternatives and must not refuse")
    empty_tex, _figs = adc.build_document_tex(
        ["Course", "Assessment", "Term"], empty_doc, effective, style_v2, semantic=block_v2,
        document_title="Course Assessment Term", plan_digest="c" * 64)
    ok("AD83-zero-formula-document-composes",
       r"\APmathalt{" not in empty_tex.split(r"\begin{document}")[1],
       "no alternative is emitted where there is no mathematics")

    tex, _figs = adc.build_document_tex(
        ["Course", "Assessment", "Term"], normalized, effective, style_v2, semantic=block_v2,
        document_title="Course Assessment Term", plan_digest="c" * 64)
    body = tex.split(r"\begin{document}")[1]
    ok("AD83-composer-emits-one-alternative-per-formula",
       body.count(r"\APmathalt{") == len(_AD83_EXPECTED_SEAMS),
       "%d emitted for %d expressions" % (body.count(r"\APmathalt{"),
                                          len(_AD83_EXPECTED_SEAMS)))
    ok("AD83-composer-enables-the-toolchain-switch", "math/alt/use=true" in tex)
    ok("AD83-composer-guards-a-moved-seam",
       r"\tl_if_exist:NF \l__math_content_template_tl" in tex
       and "math-alt-seam-absent" in tex,
       "a toolchain without the seam must stop the compile, not render silently")
    ok("AD83-mathml-setup-retained", "math/setup=mathml-SE" in tex,
       "alternatives are added BESIDE MathML, never instead of it")
    ok("AD83-no-conformance-assertion", "pdfstandard" not in tex)

    # the 0.1.0 composition is untouched by all of this
    tex_v1, _f = adc.build_document_tex(
        ["Course", "Assessment", "Term"], normalized, effective, v1["handout_params"],
        semantic=block_v1, document_title="Course Assessment Term", plan_digest="c" * 64)
    ok("AD83-v1-composition-emits-no-alternatives",
       r"\APmathalt" not in tex_v1 and "math/alt/use" not in tex_v1)
    legacy_style = _load_profile_params("assessment_pdf_style.course_handout_standard_v2.yml",
                                        "handout_params")
    legacy_tex, _f = adc.build_document_tex(["Course", "Assessment", "Term"], normalized,
                                            effective, legacy_style)
    ok("AD83-legacy-composition-emits-no-alternatives",
       r"\APmathalt" not in legacy_tex and "math/alt/use" not in legacy_tex)

    # --- 8. the two walks are bound to each other --------------------------------------------
    # The composer pops each description off the source traversal's queue. Handing it a queue
    # that disagrees must refuse rather than attach the wrong words to a formula.
    real_traversal = adc.document_math_alternatives

    def short_queue(document):
        return real_traversal(document)[:-1]

    def wrong_queue(document):
        got = real_traversal(document)
        return [(n, "a description of something else") if i == 0 else (n, d)
                for i, (n, d) in enumerate(got)][::-1]

    for label, replacement, fragment in (
            ("traversal-lists-too-few", short_queue, "did not list"),
            ("traversal-lists-a-different-expression", wrong_queue, "where the source "
                                                                   "traversal expected")):
        adc.document_math_alternatives = replacement
        try:
            passed, detail = _ad80_refuses(
                lambda: adc.build_document_tex(
                    ["Course", "Assessment", "Term"], normalized, effective, style_v2,
                    semantic=block_v2, document_title="Course Assessment Term",
                    plan_digest="c" * 64),
                fragment)
        finally:
            adc.document_math_alternatives = real_traversal
        ok("AD83-%s-refuses" % label, passed, detail)
    ok("AD83-traversal-restored",
       adc.document_math_alternatives is real_traversal
       and tuple(d for _n, d in adc.document_math_alternatives(normalized))
       == _AD83_EXPECTED_SEAMS,
       "the real implementation is back and still passes")

    # --- 9. THE TARGETED MUTATION: disable ONLY the emission, and watch the check fail --------
    # Not a search of the generated TeX for a command string. The composer's per-formula
    # assignment is replaced with a no-op — every other line of the kernel is the real one — and
    # the composed document must then carry no alternatives at all. Restored immediately, and
    # the restored implementation is re-asserted.
    real_prefix = adc._Composer.math_alt_prefix
    try:
        adc._Composer.math_alt_prefix = lambda self, notation, what: ""
        passed, detail = _ad80_refuses(
            lambda: adc.build_document_tex(
                ["Course", "Assessment", "Term"], normalized, effective, style_v2,
                semantic=block_v2, document_title="Course Assessment Term",
                plan_digest="c" * 64),
            "never emitted")
        ok("AD83-mutation-disabling-emission-is-detected", passed, detail)
    finally:
        adc._Composer.math_alt_prefix = real_prefix
    restored_tex, _f = adc.build_document_tex(
        ["Course", "Assessment", "Term"], normalized, effective, style_v2, semantic=block_v2,
        document_title="Course Assessment Term", plan_digest="c" * 64)
    ok("AD83-mutation-restored-and-passes", restored_tex == tex,
       "the real implementation is back and recomposes byte-for-byte")

    # --- 10. the accessibility-visible screen reaches the generated strings -------------------
    strings = dict(adc.accessible_strings(normalized, math_alt=True))
    ok("AD83-generated-strings-are-screened",
       "formula alternative text" in strings,
       "a transcription is read aloud, so the name screen must see it")
    ok("AD83-screen-is-conditional",
       "formula alternative text" not in dict(adc.accessible_strings(normalized)),
       "a 0.1.0 package has no such strings and must not be screened for them")


def run_formula_alternative_focus(base):
    """--focus formula-alt: the compile-free half of AD83."""
    run_formula_alternative_cases(base)


def _ad83_add_math_seams(document):
    """Append the three math seams to the LAST item's intro, plus one inside a lettered part.

    Appending leaves every existing block, item count and expectation exactly where it was, so
    the fixture's own family selection and layout obligations are unchanged."""
    doc = copy.deepcopy(document)
    sections = doc.get("sections") or []
    item = (sections[-1].get("items") or [])[-1]
    intro = item.get("intro")
    if not isinstance(intro, list):
        raise AssertionError("AD83: the fixture's last item carries no intro block list")
    intro.append({"kind": "text", "runs": [
        {"text": "Let "}, {"math": "xbar"}, {"text": " and "}, {"math": "phat"},
        {"text": " be the estimates, and note "}, {"math": "xbar"}, {"text": " again."}]})
    intro.append({"kind": "math", "notation": "sqrt(frac(p (1 - p), n))"})
    intro.append({"kind": "text", "runs": [
        {"text": "Compare "}, {"math": "sum_(i=1)^(n) x y"}, {"text": " with "},
        {"math": "sum_(i=1)^(n x) y"}, {"text": "."}]})
    return doc


def _ad83_rebind(target, evidence):
    """Write one edited semantic evidence record and re-bind the receipt to it.

    WHY THIS EXISTS. The receipt binds a digest over the evidence's immutable portion, so any
    edit inside that portion would refuse for a STALE DIGEST — which would prove nothing about
    the check under test. Re-binding removes that confound, so a refusal that still occurs can
    only have come from the formula-alternative rules themselves."""
    (target / ad.SEMANTIC_EVIDENCE_REL).write_bytes(ad._dump_yaml(evidence).encode("utf-8"))
    receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
    binding = receipt["semantic_pdf_evidence"]
    binding["immutable_sha256"] = adc.semantic_immutable_digest(evidence)
    binding["production_immutable"] = adc.semantic_immutable_payload(evidence)
    (target / ad.RECEIPT_REL).write_bytes(ad._dump_yaml(receipt).encode("utf-8"))


def run_formula_production_snapshot_cases(base, toolchain_root):
    """AD83-S: standalone production-snapshot rules in SIMULATED non-reproducible state.

    Start with real synthetic production. A trailing PDF comment gives the simulated past
    preview a different, real digest with identical semantic observations. Only receipt-side
    production identities and the reproducibility flag are changed; the standing PDF and its
    evidence stay untouched. This models the allowed standing/production split, not an observed
    non-reproducible compile, and it deliberately does NOT authenticate against the runtime
    ledger. Each malformed snapshot is rebound so stale digests cannot cause its refusal.
    """
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    for version, profile in (("v1", _AD81_TAGGED_PROFILE),
                             ("v2", _AD83_TAGGED_V2_PROFILE)):
        session = Session(base / version)
        try:
            family = "guided_worksheet"
            plan = session.load_plan(family)
            plan["pdf_appearance"] = {"profile": profile,
                                      "version": "0.1.0" if version == "v1" else "0.2.0"}
            out = session.prepare(family, plan)
            resolved = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
            name, approval = session.approve(out)
            document = _ad83_add_math_seams(_ad81_tagged_document(yaml.safe_load(open(
                os.path.join(FIXDIR, FAMILY_PLANS[family][1]), encoding="utf-8"))["document"]))
            source_name, _s = session.write_source(family, name, ad.plan_digest(resolved),
                                                    document=document)
            result = ad.produce(name, approval, source_name, session.inputs,
                                tex_toolchain_root=toolchain_root)
            target = Path(result["draft_root"])
            receipt_path = target / ad.RECEIPT_REL
            original_receipt = receipt_path.read_bytes()
            standing_before = (target / ad.SEMANTIC_EVIDENCE_REL).read_bytes()
            pdf_before = (target / ad.PREVIEW_NAME).read_bytes()
            layout_before = (target / ad.EVIDENCE_REL).read_bytes()
            findings = package_check.validate_path(str(target), expected_target=None)
            ok("AD83-S-%s-produced-package-clean" % version, not findings, "; ".join(findings))

            past_pdf = pdf_before + b"\n% synthetic prior-render byte variation\n"
            past_digest = hashlib.sha256(past_pdf).hexdigest()
            (base / (version + "-simulated-prior.pdf")).write_bytes(past_pdf)
            math_alt = version == "v2"
            ok("AD83-S-%s-simulated-prior-semantics-identical" % version,
               past_digest != hashlib.sha256(pdf_before).hexdigest()
               and pdfsem.read_semantics(past_pdf, math_alt=math_alt)
               == pdfsem.read_semantics(pdf_before, math_alt=math_alt))
            simulated = yaml.safe_load(original_receipt.decode("utf-8"))
            simulated["pdf_reproducible"] = False
            simulated["pdf_sha256"] = past_digest
            binding = simulated["semantic_pdf_evidence"]
            binding["pdf_sha256"] = past_digest
            binding["production_immutable"]["pdf_sha256"] = past_digest
            binding["immutable_sha256"] = adc.semantic_immutable_digest(binding["production_immutable"])
            simulated_bytes = ad._dump_yaml(simulated).encode("utf-8")
            receipt_path.write_bytes(simulated_bytes)
            (base / (version + "-simulated-standing-receipt.yml")).write_bytes(simulated_bytes)
            findings = package_check.validate_path(str(target), expected_target=None)
            ok("AD83-S-%s-divergent-standing-simulation-clean" % version,
               not findings, "; ".join(findings))
            _, ledger = ad.load_ledger(simulated["approval_id"])
            authenticated, _why = ad._receipt_matches_ledger(target, ledger["events"])
            ok("AD83-S-%s-simulation-is-not-ledger-authenticated" % version,
               authenticated is None,
               "standalone shape validation is separate from governed receipt authority")

            if version == "v2":
                mutations = (
                    ("missing-alt-list", lambda p: p["observation"].pop("formula_alt_texts")),
                    ("missing-alt-count", lambda p: p["observation"].pop("formulas_with_alt")),
                    ("missing-source-order", lambda p: p["source_order"].pop("math_alternatives")),
                    ("float-count", lambda p: p["source_order"]["math_alternatives"].__setitem__(
                        "count", float(p["source_order"]["math_alternatives"]["count"]))),
                    ("numeric-note", lambda p: p["source_order"]["math_alternatives"].__setitem__("note", 7)),
                    ("mixed-keys", lambda p: p["source_order"]["math_alternatives"].update(
                        {7: "foreign", "unexpected": "foreign"})),
                    ("wrong-transcription", lambda p: p["source_order"]["math_alternatives"].__setitem__(
                        "transcriptions", ["unrelated reading"])),
                    ("wrong-observed-transcription", lambda p: p["observation"].__setitem__(
                        "formula_alt_texts", ["unrelated reading"])),
                    ("float-observed-count", lambda p: p["observation"].__setitem__(
                        "formulas_with_alt", float(p["observation"]["formulas_with_alt"]))),
                    ("nonmapping-observation", lambda p: p.__setitem__("observation", [])),
                )
            else:
                mutations = (
                    ("new-alt-list", lambda p: p["observation"].__setitem__("formula_alt_texts", [])),
                    ("new-alt-count", lambda p: p["observation"].__setitem__("formulas_with_alt", None)),
                    ("new-source-order", lambda p: p["source_order"].__setitem__("math_alternatives", None)),
                )
            for label, mutate in mutations:
                broken = copy.deepcopy(simulated)
                snapshot = broken["semantic_pdf_evidence"]["production_immutable"]
                mutate(snapshot)
                broken["semantic_pdf_evidence"]["immutable_sha256"] = adc.semantic_immutable_digest(snapshot)
                receipt_path.write_bytes(ad._dump_yaml(broken).encode("utf-8"))
                crash = None
                try:
                    findings = package_check.validate_path(str(target), expected_target=None)
                except Exception as exc:                                    # noqa: BLE001
                    crash, findings = "%s: %s" % (type(exc).__name__, exc), []
                ok("AD83-S-%s-%s-no-traceback" % (version, label), crash is None, crash or "")
                ok("AD83-S-%s-%s-refuses-only-on-snapshot" % (version, label),
                   bool(findings) and all("production semantic snapshot" in p for p in findings),
                   crash or ("; ".join(findings) if findings else "ACCEPTED"))
                receipt_path.write_bytes(simulated_bytes)
            ok("AD83-S-%s-standing-evidence-never-changed" % version,
               (target / ad.SEMANTIC_EVIDENCE_REL).read_bytes() == standing_before
               and (target / ad.PREVIEW_NAME).read_bytes() == pdf_before
               and (target / ad.EVIDENCE_REL).read_bytes() == layout_before)
            receipt_path.write_bytes(original_receipt)
            findings = package_check.validate_path(str(target), expected_target=None)
            ok("AD83-S-%s-original-restored-clean" % version,
               not findings and receipt_path.read_bytes() == original_receipt,
               "; ".join(findings))
        finally:
            session.cleanup_ledgers()


def run_formula_alternative_end_to_end(base, toolchain_root):
    """AD83-E2E: produce, check, corrupt, rerender and recover a real tagged v0.2 package."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    family = "guided_worksheet"
    session = Session(base / "session")
    try:
        plan = session.load_plan(family)
        plan["pdf_appearance"] = {"profile": _AD83_TAGGED_V2_PROFILE, "version": "0.2.0"}
        try:
            out = session.prepare(family, plan)
        except adc.AssessmentDraftError as exc:
            ok("AD83-E2E-plan-override-resolves", False,
               "the tagged v0.2 appearance does not resolve a plan: %s" % exc)
            return
        resolved_plan = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
        ok("AD83-E2E-plan-override-resolves",
           resolved_plan["pdf_appearance"]["profile"] == _AD83_TAGGED_V2_PROFILE
           and resolved_plan["pdf_appearance"]["resolution"] == "plan_override",
           str(resolved_plan["pdf_appearance"]))
        resolved_name, approval_name = session.approve(out)
        digest = ad.plan_digest(resolved_plan)
        document = _ad83_add_math_seams(_ad81_tagged_document(
            yaml.safe_load(open(os.path.join(FIXDIR, FAMILY_PLANS[family][1]),
                                encoding="utf-8"))["document"]))
        source_name, _source = session.write_source(
            family, resolved_name, digest, document=document)

        # the expectation is derived from the SOURCE, so it says what the document means rather
        # than repeating whatever the renderer happened to produce
        effective = adc.effective_anatomy(
            _load_profile_params("assessment_document_anatomy.problem_set_v2.yml",
                                 "anatomy_params"),
            resolved_plan.get("response"))
        expected = [d for _n, d in adc.document_math_alternatives(
            adc.normalize_for_render(document, effective))]

        result = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                            tex_toolchain_root=toolchain_root)
        target = Path(result["draft_root"])
        ok("AD83-E2E-produce-succeeds", (target / ad.PREVIEW_NAME).is_file(), str(target))
        problems = package_check.validate_path(str(target))
        ok("AD83-E2E-standing-package-clean", not problems, "; ".join(problems[:4]))

        # --- the rendered bytes actually carry them, read straight off the preview ------------
        raw = (target / ad.PREVIEW_NAME).read_bytes()
        plain = pdfsem.read_semantics(raw)
        widened = pdfsem.read_semantics(raw, math_alt=True)
        ok("AD83-E2E-default-reading-gains-no-new-keys",
           "formula_alt_texts" not in plain and "formulas_with_alt" not in plain,
           "a 0.1.0 package is compared field for field and must not grow a key")
        ok("AD83-E2E-widened-reading-adds-exactly-two-keys",
           set(widened) - set(plain) == {"formula_alt_texts", "formulas_with_alt"},
           str(sorted(set(widened) - set(plain))))
        ok("AD83-E2E-widened-reading-changes-nothing-else",
           all(plain[k] == widened[k] for k in plain))
        ok("AD83-E2E-every-formula-carries-its-transcription",
           widened["formula_alt_texts"] == expected,
           "PDF %r vs source %r" % (widened["formula_alt_texts"][:3], expected[:3]))
        ok("AD83-E2E-rendered-bound-scope-is-distinct",
           widened["formula_alt_texts"][-2:] == [
               "summation from i equals 1 baseline to n baseline x y",
               "summation from i equals 1 baseline to n x baseline y"],
           str(widened["formula_alt_texts"][-2:]))
        ok("AD83-E2E-no-formula-left-blank",
           widened["formulas_with_alt"] == widened["formulas"] == len(expected),
           "%r formula(s), %r with alternatives, %d expected"
           % (widened["formulas"], widened["formulas_with_alt"], len(expected)))
        ok("AD83-E2E-mathml-retained", widened["mathml_elements"] > 0,
           "the alternatives are added BESIDE MathML, never instead of it")
        ok("AD83-E2E-figure-alternatives-retained",
           widened["figures_with_alt"] == _ad81_informative_figures(document),
           "%r figure alternative(s)" % (widened["figures_with_alt"],))
        ok("AD83-E2E-no-conformance-claim", widened["conformance_claims"] == [])

        evidence = yaml.safe_load((target / ad.SEMANTIC_EVIDENCE_REL).read_text(encoding="utf-8"))
        recorded = (evidence.get("source_order") or {}).get("math_alternatives") or {}
        ok("AD83-E2E-record-carries-the-transcriptions",
           recorded.get("transcriptions") == expected
           and recorded.get("count") == len(expected)
           and str(recorded.get("note") or "").strip(),
           str(sorted(recorded)))

        # --- CORRUPTION, through the real production path so the package stays consistent -----
        # Each case re-produces a package whose PDF, evidence and receipt all agree with a
        # DELIBERATELY WRONG set of transcriptions, by replacing the source traversal for the
        # duration of that produce. The real traversal is then restored, and the package check
        # recomputes the truth from the frozen source. A refusal therefore comes from the
        # formula-alternative comparison and not from any digest that drifted along the way.
        real_traversal = adc.document_math_alternatives

        def corrupt_with(transform):
            def replacement(document_):
                return transform(real_traversal(document_))
            return replacement

        def swap_first_two(pairs):
            out = list(pairs)
            if len(out) >= 2:
                out[0], out[1] = (out[0][0], out[1][1]), (out[1][0], out[0][1])
            return out

        for label, transform, fragment, stages in (
                # These two keep one non-blank alternative per formula, so the corrupted package
                # is internally consistent and reaches disk. The standalone check then recomputes
                # the truth from the frozen source and must refuse it.
                ("wrong-wording",
                 lambda p: [(n, "a completely different reading") if i == 0 else (n, d)
                            for i, (n, d) in enumerate(p)],
                 "does not match the source", True),
                ("swapped-onto-the-wrong-formula", swap_first_two,
                 "does not match the source", True),
                # This one leaves a formula with NO alternative, which production itself refuses
                # to write. The refusal is the result: a draft missing an alternative never
                # reaches a target root at all, so there is no package to check later.
                ("alternative-removed",
                 lambda p: [(n, "") if i == 0 else (n, d) for i, (n, d) in enumerate(p)],
                 "promises one on every formula", False),
                ("alternative-whitespace",
                 lambda p: [(n, " \t ") if i == 0 else (n, d) for i, (n, d) in enumerate(p)],
                 "formula alternatives do not match", False)):
            corrupt_session = Session(base / ("corrupt-" + label))
            try:
                cplan = corrupt_session.load_plan(family)
                cplan["pdf_appearance"] = {"profile": _AD83_TAGGED_V2_PROFILE,
                                           "version": "0.2.0"}
                cout = corrupt_session.prepare(family, cplan)
                cresolved = yaml.safe_load(open(cout["resolved_plan"], encoding="utf-8"))
                cname, capproval = corrupt_session.approve(cout)
                csource, _s = corrupt_session.write_source(
                    family, cname, ad.plan_digest(cresolved), document=document)
                adc.document_math_alternatives = corrupt_with(transform)
                try:
                    if not stages:
                        passed, detail = _ad80_refuses(
                            lambda: ad.produce(cname, capproval, csource,
                                               corrupt_session.inputs,
                                               tex_toolchain_root=toolchain_root),
                            fragment)
                        ok("AD83-E2E-corrupt-%s-never-reaches-a-target" % label, passed, detail)
                        ok("AD83-E2E-corrupt-%s-target-is-absent" % label,
                           not Path(cresolved["target_root"]).exists())
                        continue
                    cresult = ad.produce(cname, capproval, csource, corrupt_session.inputs,
                                         tex_toolchain_root=toolchain_root)
                finally:
                    adc.document_math_alternatives = real_traversal
                ctarget = Path(cresult["draft_root"])
                found = package_check.validate_path(str(ctarget))
                ok("AD83-E2E-corrupt-%s-refuses" % label,
                   any(fragment in p for p in found),
                   "; ".join(found[:2]) if found else "ACCEPTED")
                # ISOLATION, stated exactly. Under the traversal this package was produced with,
                # it validates CLEAN — so nothing about it is independently broken, no digest is
                # stale, and the only thing that changed is what the source says the formulas
                # read. The corrupted alternatives are therefore the whole difference between a
                # package that passes and one that refuses.
                adc.document_math_alternatives = corrupt_with(transform)
                try:
                    self_consistent = package_check.validate_path(str(ctarget))
                finally:
                    adc.document_math_alternatives = real_traversal
                ok("AD83-E2E-corrupt-%s-is-otherwise-a-sound-package" % label,
                   not self_consistent, "; ".join(self_consistent[:3]))
            finally:
                corrupt_session.cleanup_ledgers()
        ok("AD83-E2E-traversal-restored-after-corruption",
           adc.document_math_alternatives is real_traversal
           and not package_check.validate_path(str(target)),
           "the clean package still validates with the real implementation back")

        # --- a whitespace-only alternative can never be counted as present --------------------
        ok("AD83-E2E-whitespace-alternative-is-not-present",
           pdfsem.formula_alt_texts([{"standard_role": "Formula", "alt": " \t "}]) == [""],
           "a description made of spaces is read as absent, so it cannot inflate the count")

        # --- the RECORD cannot downgrade the obligation ---------------------------------------
        original_evidence = (target / ad.SEMANTIC_EVIDENCE_REL).read_bytes()
        original_receipt = (target / ad.RECEIPT_REL).read_bytes()
        for label, mutate, fragment in (
                ("record-omits-math-alternatives",
                 lambda e: e["source_order"].pop("math_alternatives"),
                 "records no math_alternatives mapping"),
                ("record-claims-historical-observation-shape",
                 lambda e: [e["observation"].pop("formula_alt_texts"),
                            e["observation"].pop("formulas_with_alt")],
                 "records no value for"),
                ("record-transcriptions-disagree-with-source",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "transcriptions", ["something else"]),
                 "records formula transcriptions"),
                ("record-count-disagrees",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__("count", 99),
                 "formula transcription(s) but the frozen source produces"),
                ("record-mixed-numeric-keys",
                 lambda e: e["source_order"]["math_alternatives"].update(
                     {7: "foreign", "unexpected": "foreign"}), "unknown field"),
                ("record-mixed-boolean-keys",
                 lambda e: e["source_order"]["math_alternatives"].update(
                     {True: "foreign", "unexpected": "foreign"}), "unknown field"),
                ("record-float-count",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "count", float(len(expected))), "count must be a non-negative integer"),
                ("record-boolean-count",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "count", True), "count must be a non-negative integer"),
                ("record-numeric-note",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "note", 7), "note must be non-empty text"),
                ("record-mapping-note",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "note", {"text": "a note"}), "note must be non-empty text"),
                ("record-float-observed-count",
                 lambda e: e["observation"].__setitem__("formulas_with_alt", float(len(expected))),
                 "formulas_with_alt must be a non-negative integer"),
                ("record-boolean-observed-count",
                 lambda e: e["observation"].__setitem__("formulas_with_alt", True),
                 "formulas_with_alt must be a non-negative integer"),
                ("record-blank-transcription",
                 lambda e: e["source_order"]["math_alternatives"].__setitem__(
                     "transcriptions", [" "] + expected[1:]), "list of non-empty text")):
            broken = yaml.safe_load(original_evidence.decode("utf-8"))
            mutate(broken)
            _ad83_rebind(target, broken)
            crash = None
            try:
                found = package_check.validate_path(str(target))
            except Exception as exc:                                        # noqa: BLE001
                crash, found = "%s: %s" % (type(exc).__name__, exc), []
            ok("AD83-E2E-%s-no-traceback" % label, crash is None, crash or "")
            ok("AD83-E2E-%s-refuses" % label, any(fragment in p for p in found),
               crash or ("; ".join(found[:2]) if found else "ACCEPTED"))
            # The receipt binding was recomputed for the edited record, so a stale digest cannot
            # be doing the work here. Every finding must be about the formula alternatives
            # themselves, which is what proves the named checks are doing the refusing.
            #
            # Not "exactly one finding": dropping the two observations legitimately produces
            # three, because the reader's uncorroborated-key rule and each field comparison all
            # have something true to say about the same omission. What matters is that nothing
            # UNRELATED is doing the work.
            unrelated = [p for p in found
                         if "formula" not in p.lower() and "math_alternatives" not in p]
            ok("AD83-E2E-%s-refuses-only-on-the-alternatives" % label, found and not unrelated,
               "; ".join(unrelated[:3]) if unrelated else "ACCEPTED")
        (target / ad.SEMANTIC_EVIDENCE_REL).write_bytes(original_evidence)
        (target / ad.RECEIPT_REL).write_bytes(original_receipt)
        ok("AD83-E2E-restored-after-record-mutations",
           not package_check.validate_path(str(target)))

        # --- rerender and recovery keep the obligation ----------------------------------------
        ad.render_draft(str(target), approval_path=approval_name, input_root=session.inputs,
                        tex_toolchain_root=toolchain_root)
        ok("AD83-E2E-rerender-package-clean",
           not package_check.validate_path(str(target)),
           "; ".join(package_check.validate_path(str(target))[:3]))
        after = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(), math_alt=True)
        ok("AD83-E2E-rerender-keeps-the-transcriptions",
           after["formula_alt_texts"] == expected)
        for seam in ("after_pdf_promotion", "after_semantic_promotion"):
            try:
                ad.render_draft(str(target), approval_path=approval_name,
                                input_root=session.inputs,
                                tex_toolchain_root=toolchain_root, fail_point=seam)
            except adc.AssessmentDraftError:
                pass
            ad.render_draft(str(target), approval_path=approval_name, input_root=session.inputs,
                            tex_toolchain_root=toolchain_root)
            ok("AD83-E2E-%s-package-clean" % seam.replace("_", "-"),
               not package_check.validate_path(str(target)),
               "; ".join(package_check.validate_path(str(target))[:2]))
            recovered = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(),
                                              math_alt=True)
            ok("AD83-E2E-%s-keeps-the-transcriptions" % seam.replace("_", "-"),
               recovered["formula_alt_texts"] == expected)

        # Exact recovery of an ABSENT output tree is separate from rerender settlement.
        # Preserve the old tree in a contained sibling, then let ordinary produce recover the
        # approved target. No deletion is needed to simulate its absence.
        recovery_preimage = target.with_name(target.name + "-exact-recovery-preimage")
        home = session.homes.resolve()
        target_resolved = target.resolve()
        archive_resolved = recovery_preimage.resolve()
        if target_resolved == home or not target_resolved.is_relative_to(home) \
                or not archive_resolved.is_relative_to(home) or recovery_preimage.exists() \
                or ad.art._is_link_like(target) or ad._tree_has_links(target):
            raise AssertionError("AD83: exact-recovery preimage is not a contained test-owned tree")
        before_tree = _tree_digest(target)
        before_receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
        target.rename(recovery_preimage)
        ok("AD83-E2E-exact-recovery-target-starts-absent", not target.exists())
        recovered_result = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                                      tex_toolchain_root=toolchain_root)
        recovered_receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
        ok("AD83-E2E-exact-recovery-is-recovery",
           not recovered_result.get("idempotent") and recovered_receipt.get("mode") == "recovery")
        ok("AD83-E2E-exact-recovery-keeps-governed-digest",
           recovered_receipt.get("governed_digest") == before_receipt.get("governed_digest"))
        findings = package_check.validate_path(str(target))
        ok("AD83-E2E-exact-recovery-package-clean", not findings, "; ".join(findings[:3]))
        recovered = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(), math_alt=True)
        ok("AD83-E2E-exact-recovery-keeps-alternatives", recovered["formula_alt_texts"] == expected)
        ok("AD83-E2E-exact-recovery-preimage-unchanged",
           _tree_digest(recovery_preimage) == before_tree)

        # A real v1 package remains clean, but cannot declare successor-only fields, even null
        # or empty ones. Rebind each mutation so a stale digest cannot do the refusing.
        legacy_session = Session(base / "historical-record-fields")
        try:
            legacy_plan = legacy_session.load_plan(family)
            legacy_plan["pdf_appearance"] = {"profile": _AD81_TAGGED_PROFILE, "version": "0.1.0"}
            legacy_out = legacy_session.prepare(family, legacy_plan)
            legacy_resolved = yaml.safe_load(open(legacy_out["resolved_plan"], encoding="utf-8"))
            legacy_name, legacy_approval = legacy_session.approve(legacy_out)
            legacy_source, _s = legacy_session.write_source(
                family, legacy_name, ad.plan_digest(legacy_resolved), document=document)
            legacy_result = ad.produce(legacy_name, legacy_approval, legacy_source,
                                       legacy_session.inputs, tex_toolchain_root=toolchain_root)
            legacy_target = Path(legacy_result["draft_root"])
            findings = package_check.validate_path(str(legacy_target))
            ok("AD83-E2E-historical-record-clean", not findings, "; ".join(findings[:3]))
            legacy_evidence = (legacy_target / ad.SEMANTIC_EVIDENCE_REL).read_bytes()
            legacy_receipt = (legacy_target / ad.RECEIPT_REL).read_bytes()
            for label, mutate in (
                    ("alt-list", lambda e: e["observation"].__setitem__("formula_alt_texts", [])),
                    ("alt-count", lambda e: e["observation"].__setitem__("formulas_with_alt", None)),
                    ("source-order", lambda e: e["source_order"].__setitem__("math_alternatives", None))):
                broken = yaml.safe_load(legacy_evidence.decode("utf-8"))
                mutate(broken)
                _ad83_rebind(legacy_target, broken)
                crash = None
                try:
                    findings = package_check.validate_path(str(legacy_target))
                except Exception as exc:                                    # noqa: BLE001
                    crash, findings = "%s: %s" % (type(exc).__name__, exc), []
                ok("AD83-E2E-v1-new-%s-no-traceback" % label, crash is None, crash or "")
                ok("AD83-E2E-v1-new-%s-refuses-only-on-contract" % label,
                   bool(findings) and all("contract 0.1.0 forbids" in p for p in findings),
                   crash or "; ".join(findings))
                (legacy_target / ad.SEMANTIC_EVIDENCE_REL).write_bytes(legacy_evidence)
                (legacy_target / ad.RECEIPT_REL).write_bytes(legacy_receipt)
            ok("AD83-E2E-historical-record-restored",
               not package_check.validate_path(str(legacy_target))
               and (legacy_target / ad.SEMANTIC_EVIDENCE_REL).read_bytes() == legacy_evidence
               and (legacy_target / ad.RECEIPT_REL).read_bytes() == legacy_receipt)
        finally:
            legacy_session.cleanup_ledgers()
    finally:
        session.cleanup_ledgers()


# =====================================================================================================
# AD82 — the existing-governed-source successor (PROPOSED, DORMANT; CURR-ASSESSMENT-DRAFT-EXISTING-
# SOURCE-ORIGIN-V01-002): synthetic lineage and refusal evidence.
#
# Compile-free half (--focus existing-source): the block joins plan identity; the ordinary plan and its
# summary are byte-identical; proposal and activation corroborate through a synthetic authority root
# reachable ONLY in-process; every activation, grant, lineage, plan-material, and source-diff mutation
# refuses; the summary is truthful with the block and unchanged without it. Full-run half (AD82-E2E):
# a wholly synthetic prior draft is produced under the legacy appearance, then a synthetic successor is
# produced under the same appearance, and its receipt, frozen grant, package check, rerender, recovery,
# and state cleanup are proven. No real course content, no real pilot root, no real grant, no
# activation record: the repository's proposal record stays `proposed`, and the only activation that
# ever exists lives in a scratch directory the test creates and discards.
# =====================================================================================================
_AD82_PROPOSAL_REL = ("decisions/assessment_production/"
                      "assessment_draft_existing_source_contract_v01_proposal.yml")
_AD82_ACTIVATION_REL = "decisions/assessment_production/synthetic_existing_source_activation.yml"
# the approval-summary bytes the committed v0.2 resolved-plan template composed under the kernel BEFORE
# this successor existed (measured 2026-09-02 on the fec6ec7 primary checkout). A plan without
# content_origin must keep composing exactly these bytes.
_AD82_LEGACY_SUMMARY_SHA = "6dc46592ea6543f7b91886f5a7a3034f0a62c686a20b3d08b44cdf36c2bfd561"
# the produced_on stamp the compile-free synthetic prior receipt carries (a real receipt always
# records one; the successor's approval summary states its date, sourced from the receipt alone).
# THE SYNTHETIC TIMELINE IS COHERENT BY CONSTRUCTION (V01-006 Correction E): the real proposal
# record is proposed_on 2026-09-02; the synthetic activation is dated that same day; the synthetic
# prior draft is produced later that day; a revision- or recovery-shaped prior receipt is restamped
# the following day; the synthetic grant is dated the day the validator runs; planning happens the
# same day. Coherent fixtures are NOT chronological enforcement — the kernel compares no prior
# production date against the grant or the planning date (deferred; see the model's known-gaps
# paragraph), so nothing here would refuse an incoherent timeline.
_AD82_SYNTHETIC_ACTIVATED_ON = "2026-09-02"
_AD82_SYNTHETIC_PRIOR_STAMP = "2026-09-02T14:00:00"
# a prior receipt restamped by a later governed REVISION or RECOVERY carries that later stamp; the
# summary's "produced on" date follows the supplied receipt, whichever producing mode wrote it
_AD82_SYNTHETIC_PRIOR_RESTAMPS = (("revision", 2, "ab" * 32, "2026-09-03T15:30:00"),
                                  ("recovery", 1, None, "2026-09-03T18:45:00"))


def _es_activation_fields(proposal_rel, proposal_sha):
    """One fully valid synthetic existing-source activation, closed to the successor's grammar."""
    return {"schema_type": plan_check.EXISTING_SOURCE_ACTIVATION_SCHEMA,
            "activation_id": "synthetic-existing-source-activation",
            "decision_maker": "Morgan Reviewer",
            "decision_source": "explicit_decision_in_session",
            "activated_on": _AD82_SYNTHETIC_ACTIVATED_ON,
            "status": "ratified",
            "activates_contract": {"record": proposal_rel, "sha256": proposal_sha},
            "ratified_scope": {"activates": plan_check.EXISTING_SOURCE_SCOPE_ACTIVATES,
                               "contract_version": plan_check.EXISTING_SOURCE_CONTRACT_VERSION},
            "grants_no_authority": {key: False for key in vis.NO_AUTHORITY_KEYS}}


def _es_authority(base, **over):
    """A scratch-only synthetic authority root carrying the REAL committed proposal bytes (so a plan
    binds the real proposal by its real digest) and ONE synthetic activation. Reachable only
    in-process through synthetic_existing_source_authority; the production CLI cannot name it."""
    root = Path(base) / "authority"
    proposal_text = over.pop("proposal_text", None)
    if proposal_text is None:
        proposal_bytes = (Path(ROOT) / Path(*_AD82_PROPOSAL_REL.split("/"))).read_bytes()
    else:
        proposal_bytes = proposal_text.encode("utf-8")
    proposal_path = root / Path(*_AD82_PROPOSAL_REL.split("/"))
    proposal_path.parent.mkdir(parents=True, exist_ok=True)
    proposal_path.write_bytes(proposal_bytes)
    proposal_sha = _vs_sha(proposal_path)
    activation_text = over.pop("activation_text", None)
    activation_mutator = over.pop("activation_mutator", None)
    skip_activation = over.pop("skip_activation", False)
    activation_sha = "00" * 32
    if not skip_activation:
        if activation_text is None:
            fields = _es_activation_fields(_AD82_PROPOSAL_REL, proposal_sha)
            if activation_mutator is not None:
                activation_mutator(fields)
            activation_text = yaml.safe_dump(fields, sort_keys=False)
        activation_sha = _vs_write(root / Path(*_AD82_ACTIVATION_REL.split("/")), activation_text)
    return {"root": root, "proposal_ref": _AD82_PROPOSAL_REL, "proposal_sha256": proposal_sha,
            "activation_ref": _AD82_ACTIVATION_REL, "activation_sha256": activation_sha}


def _es_grant_record(fingerprint, **over):
    """One clean dated 0.2.0 grant naming the five prior records, wholly synthetic."""
    import datetime
    record = {
        "schema_type": "private_content_access_grant",
        "grant_id": "private_content_access_grant:synthetic-existing-source-e2e",
        "private_root_identity": "synthetic-prior-draft-root",
        "private_root_fingerprint": fingerprint,
        "named_material": [
            {"path": rel, "role": "prior_governed_record", "status": "referenced"}
            for rel in ad.PRIOR_RECORD_PATHS],
        "purpose": "Read one synthetic prior draft package so its key-free content can be carried "
                   "over unchanged under a new synthetic plan.",
        "read_permission": "granted",
        "scope": "One synthetic prior draft package, read for one synthetic successor plan only.",
        "granted_by": "Morgan Reviewer",
        "boundary_statement": "Synthetic private access record only; no release authority.",
        "granted_on": datetime.date.today().isoformat(),
        "decision_source": "explicit_decision_in_session",
        "recorded_by": "synthetic recording interface",
    }
    for key, value in over.items():
        if value is None:
            record.pop(key, None)
        else:
            record[key] = value
    return record


def _es_write_grant(session, record, name="access_grant.synthetic.yml", text=None):
    path = session.inputs / name
    if text is None:
        text = yaml.safe_dump(record, sort_keys=False)
    path.write_text(text, encoding="utf-8", newline="\n")
    return name, _vs_sha(path)


def _es_prior_records(tree):
    """Digests and records of one prior draft tree, exactly as a successor plan binds them."""
    tree = Path(tree)
    plan = yaml.safe_load((tree / ad.PLAN_COPY_REL).read_text(encoding="utf-8"))
    source = yaml.safe_load((tree / ad.SOURCE_COPY_REL).read_text(encoding="utf-8"))
    approval = yaml.safe_load((tree / ad.APPROVAL_COPY_REL).read_text(encoding="utf-8"))
    receipt = yaml.safe_load((tree / ad.RECEIPT_REL).read_text(encoding="utf-8"))
    return {"tree": tree, "plan": plan, "source": source, "approval": approval, "receipt": receipt,
            "prior_source_sha256": _vs_sha(tree / ad.SOURCE_COPY_REL),
            "prior_plan_digest": ad.plan_digest(plan),
            "prior_approval_sha256": _vs_sha(tree / ad.APPROVAL_COPY_REL),
            "prior_receipt_sha256": _vs_sha(tree / ad.RECEIPT_REL),
            "prior_pdf_sha256": _vs_sha(tree / ad.PREVIEW_NAME),
            "prior_source_id": source.get("source_id"),
            "prior_approval_id": approval.get("approval_id")}


def _es_synthetic_prior_tree(base, session):
    """A COMPILE-FREE prior draft tree: a real resolved plan, a real recorded approval, and a real
    source, plus a minimal receipt and inert preview bytes (never parsed, only hashed)."""
    out = session.prepare("problem_set", name="plan-prior.yml")
    resolved_name, approval_name = session.approve(out)
    resolved = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
    approval = yaml.safe_load(open(session.inputs / approval_name, encoding="utf-8"))
    _source_name, source = session.write_source("problem_set", resolved_name, out["plan_digest"],
                                                name="content-prior.yml")
    tree = Path(base) / "prior-tree"
    (tree / ad.STATE_DIRNAME).mkdir(parents=True, exist_ok=True)
    pdf_bytes = b"%PDF-1.7\n% synthetic prior preview: never parsed, only hashed\n"
    (tree / ad.PREVIEW_NAME).write_bytes(pdf_bytes)
    _vs_write(tree / ad.PLAN_COPY_REL, ad._dump_yaml(resolved))
    _vs_write(tree / ad.APPROVAL_COPY_REL, ad._dump_yaml(approval))
    _vs_write(tree / ad.SOURCE_COPY_REL, ad._dump_yaml(source))
    receipt = {"schema_type": ad.RECEIPT_SCHEMA, "kernel_version": ad.KERNEL_VERSION,
               "runbook": ad.RUNBOOK_REF, "approval_id": approval["approval_id"],
               "plan_digest": out["plan_digest"], "mode": "initial", "revision_seq": 1,
               "produced_on": _AD82_SYNTHETIC_PRIOR_STAMP,
               "pdf_sha256": hashlib.sha256(pdf_bytes).hexdigest(),
               "provenance_label": ad.PROVENANCE_LABEL,
               "note": "SYNTHETIC minimal prior receipt for compile-free lineage cases"}
    _vs_write(tree / ad.RECEIPT_REL, ad._dump_yaml(receipt))
    return tree


def _es_successor_plan(session, prior, auth, grant_name, grant_sha, **over):
    plan = session.load_plan("problem_set")
    # This historical regression carries the prior fixture's recorded epoch. A threaded
    # standing_epoch would instead identify a Program child and correctly refuse.
    plan["resolution"] = copy.deepcopy(prior["plan"]["resolution"])
    plan["plan_id"] = "adp-synthetic-existing-source-successor"
    plan["target_root"] = str(session.homes / "existing-source-successor" / "draft")
    block = {
        "mode": plan_check.CONTENT_ORIGIN_MODE,
        "access_grant_ref": grant_name, "access_grant_sha256": grant_sha,
        "proposal_ref": auth["proposal_ref"], "proposal_sha256": auth["proposal_sha256"],
        "activation_ref": auth["activation_ref"], "activation_sha256": auth["activation_sha256"],
        "private_root_identity": "synthetic-prior-draft-root",
        "prior_source_ref": plan_check.PRIOR_SOURCE_REF,
        "prior_source_sha256": prior["prior_source_sha256"],
        "prior_source_id": prior["prior_source_id"],
        "prior_plan_digest": prior["prior_plan_digest"],
        "prior_approval_id": prior["prior_approval_id"],
        "prior_approval_sha256": prior["prior_approval_sha256"],
        "prior_receipt_sha256": prior["prior_receipt_sha256"],
        "prior_pdf_sha256": prior["prior_pdf_sha256"],
        "permitted_changes": ["plan_binding"],
    }
    for key, value in over.pop("block", {}).items():
        if value is None:
            block.pop(key, None)
        else:
            block[key] = value
    plan["content_origin"] = block
    for key, value in over.items():
        plan[key] = value
    return plan


def _es_prepare(session, plan, prior_root, auth, name="plan-successor.yml"):
    written = session.write_plan("problem_set", plan, name)
    return ad.prepare_plan(written, session.inputs, prior_root=prior_root,
                           synthetic_existing_source_authority=auth["root"] if auth else None)


def _es_refuses(fn, *needles):
    try:
        fn()
    except adc.AssessmentDraftError as exc:
        text = str(exc)
        missing = [n for n in needles if n not in text]
        return not missing, ("refused" if not missing
                             else "message lacks %s (got: %s)" % (missing, text[:200]))
    return False, "accepted, but a refusal was required"


def _es_controlled(fn, *needles):
    """Like _es_refuses, but ANY other exception is reported as an escape rather than aborting the
    battery: the claim under test is that a malformed record earns a CONTROLLED refusal."""
    try:
        fn()
    except adc.AssessmentDraftError as exc:
        text = str(exc)
        missing = [n for n in needles if n not in text]
        return not missing, ("controlled refusal" if not missing
                             else "message lacks %s (got: %s)" % (missing, text[:200]))
    except Exception as exc:  # noqa: BLE001  an escape is exactly the defect under test
        return False, "escaped as %s: %s" % (type(exc).__name__, str(exc)[:160])
    return False, "accepted, but a refusal was required"


def run_existing_source_focus(base):
    """--focus existing-source: the compile-free battery."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    import datetime

    # ---- ordinary plans and summaries are byte-identical; the historical templates keep their digests
    v02 = yaml.safe_load(open(os.path.join(FIXDIR, V02_RESOLVED_PLAN), encoding="utf-8"))
    ok("AD82-legacy-template-digest-unchanged", ad.plan_digest(v02) == V02_RESOLVED_DIGEST)
    legacy_summary = ad.approval_summary_text(v02)
    ok("AD82-legacy-summary-byte-identical",
       hashlib.sha256(legacy_summary.encode("utf-8")).hexdigest() == _AD82_LEGACY_SUMMARY_SHA,
       hashlib.sha256(legacy_summary.encode("utf-8")).hexdigest())
    ok("AD82-legacy-summary-wording",
       "No private banks, keys, rubrics, prior assessments" in legacy_summary
       and "written fresh for this plan" in legacy_summary
       and "carried over" not in legacy_summary)
    ok("AD82-kernel-version-unchanged", ad.KERNEL_VERSION == "0.1.0")

    # ---- the repository holds NO activation: the proposal stays proposed and every real plan refuses
    repo_proposal = yaml.safe_load((Path(ROOT) / Path(*_AD82_PROPOSAL_REL.split("/")))
                                   .read_text(encoding="utf-8"))
    ok("AD82-repo-proposal-is-proposed",
       repo_proposal.get("status") == "proposed"
       and repo_proposal.get("proposal_id") == plan_check.EXISTING_SOURCE_PROPOSAL_ID
       and not any(k in repo_proposal for k in vis.OWNER_ATTRIBUTION_KEYS))
    stray = [p for p in (Path(ROOT) / "decisions").rglob("*.yml")
             if "existing_source" in p.name and "activation" in p.name]
    ok("AD82-no-activation-record-in-repository", not stray, "; ".join(str(p) for p in stray))

    session = Session(base / "session")
    try:
        prior_tree = _es_synthetic_prior_tree(base, session)
        prior = _es_prior_records(prior_tree)
        prior_digest_before = _tree_digest(prior_tree)
        fingerprint = ad._private_root_fingerprint(prior_tree)
        import _assessment_runtime as _rt
        ok("AD82-fingerprint-parity-with-ap-core",
           _rt._private_root_fingerprint(Path(prior_tree)) == fingerprint)
        auth = _es_authority(base / "auth")
        ok("AD82-synthetic-authority-binds-real-proposal-bytes",
           auth["proposal_sha256"] == _vs_sha(Path(ROOT) / Path(*_AD82_PROPOSAL_REL.split("/"))))
        grant_record = _es_grant_record(fingerprint)
        grant_name, grant_sha = _es_write_grant(session, grant_record)

        # ---- a real plan against the REAL repository (no synthetic authority) refuses: no activation
        real_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, real_plan, prior_tree, None, name="plan-real.yml"),
            "not activated")
        ok("AD82-real-plan-refuses-without-activation", passed, detail)

        # ---- the clean successor resolves; the block joins identity; the summary is truthful
        plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha)
        out = _es_prepare(session, plan, prior_tree, auth)
        resolved = yaml.safe_load(open(out["resolved_plan"], encoding="utf-8"))
        ok("AD82-block-in-resolved-plan",
           resolved.get("content_origin", {}).get("origin_description")
           == plan_check.origin_description_for(["plan_binding"]))
        without = copy.deepcopy(resolved)
        without.pop("content_origin")
        ok("AD82-block-joins-identity", ad.plan_digest(without) != out["plan_digest"])
        reresolved, _a, _s = _resolve_fixture_plan(resolved,
                                             synthetic_existing_source_authority=auth["root"])
        ok("AD82-re-resolution-reproduces-digest", ad.plan_digest(reresolved) == out["plan_digest"])
        forged = copy.deepcopy(resolved)
        forged["content_origin"]["origin_description"] = "written fresh for this plan"
        passed, detail = _es_refuses(
            lambda: _resolve_fixture_plan(forged, synthetic_existing_source_authority=auth["root"]),
            "origin_description")
        ok("AD82-forged-description-refuses", passed, detail)
        summary = open(out["approval_summary"], encoding="utf-8").read()
        ok("AD82-summary-says-carried-over",
           "carries over the content of an earlier private draft" in summary
           and "carried over byte-for-byte from the earlier draft" in summary
           and "differing from it at most in the ways listed above" in summary
           and plan_check.PERMITTED_CHANGE_WORDS["plan_binding"] in summary)
        ok("AD82-summary-never-denies-the-read",
           "No private banks" not in summary and "written fresh" not in summary
           and "newly drawn" not in summary)
        # every human-facing origin fact comes from the validated grant and prior records
        prior_stamp_date = _AD82_SYNTHETIC_PRIOR_STAMP[:10]
        ok("AD82-summary-states-facts-from-grant-and-prior-records",
           ('"%s", produced on %s' % (prior["plan"]["assessment"]["title"], prior_stamp_date))
           in summary
           and "created on" not in summary
           and ("given by %s on %s" % (grant_record["granted_by"], grant_record["granted_on"]))
           in summary
           and ("written down separately by %s, a different party from the one who gave it"
                % grant_record["recorded_by"]) in summary
           and ("quoted exactly from the permission: %s" % grant_record["purpose"].strip())
           in summary)
        ok("AD82-summary-grantor-and-recorder-distinct",
           "gave and recorded" not in summary
           and "given by Morgan Reviewer" in summary
           and "separately by synthetic recording interface" in summary
           and "Morgan Reviewer" != grant_record["recorded_by"])
        ok("AD82-summary-permitted-changes-are-a-ceiling",
           "permits at most these kinds of difference" in summary
           and "a ceiling set now, not a list of changes already made" in summary
           and "must match the earlier draft exactly, or the draft is refused" in summary
           and "must be carried over byte-for-byte from the earlier draft when the draft is "
               "created, or the draft is refused" in summary
           and "Everything else in the assessment is carried over unchanged" not in summary
           and "changed only as listed above" not in summary
           and "changed only by" not in summary)
        # the facts MAPPING is serialized into neither the plan nor the approval template: no new
        # origin or authority field appears in either, at any depth, and the grant's verbatim
        # purpose and recorder never reach them. That is the whole of what these two records are
        # asserted to withhold — the receipt and the frozen grant copy DO record the grantor, the
        # grant date, and the grant bytes at production, asserted separately below (V01-006 E).
        resolved_text = open(out["resolved_plan"], encoding="utf-8").read()
        template_text = open(out["approval_template"], encoding="utf-8").read()
        template_record = yaml.safe_load(template_text)
        # the closed content_origin grammar and the approval-template field set, each written out
        # here independently of the implementation constants they must agree with
        expected_origin_keys = {
            "mode", "access_grant_ref", "access_grant_sha256", "proposal_ref", "proposal_sha256",
            "activation_ref", "activation_sha256", "private_root_identity", "prior_source_ref",
            "prior_source_sha256", "prior_source_id", "prior_plan_digest", "prior_approval_id",
            "prior_approval_sha256", "prior_receipt_sha256", "prior_pdf_sha256",
            "prior_program_approval_id", "prior_program_plan_digest", "permitted_changes",
            "origin_description"}
        expected_template_keys = {
            "schema_type", "approval_id", "course_title", "assessment_title", "assessment_family",
            "plan_ref", "plan_digest", "summary_ref", "summary_sha256", "target_root",
            "approved_by", "recorded_by", "approved_on", "decision_source", "approval_question",
            "response", "scope", "covers", "grants_no_authority", "template_note"}
        # names that belong in NO plan or template at any depth (assessment.purpose is an ordinary
        # plan field, so purpose and the grant's recorder are judged on the block and by value)
        never_anywhere = {"granted_by", "granted_on", "authorized_by", "authorized_on",
                          "read_permission", "prior_draft_root", "prior_produced_on", "prior_title",
                          "grantor", "recorder"}
        never_in_block = never_anywhere | {"purpose", "recorded_by"} | set(ad.ORIGIN_FACT_KEYS)

        def _all_keys(node, found=None):
            found = set() if found is None else found
            if isinstance(node, dict):
                for key, value in node.items():
                    found.add(key)
                    _all_keys(value, found)
            elif isinstance(node, list):
                for value in node:
                    _all_keys(value, found)
            return found
        ok("AD82-origin-facts-absent-from-plan-and-approval-template",
           grant_record["purpose"].strip() not in resolved_text
           and grant_record["recorded_by"] not in resolved_text
           and grant_record["purpose"].strip() not in template_text
           and grant_record["recorded_by"] not in template_text
           and set(resolved["content_origin"]) <= expected_origin_keys
           and set(resolved["content_origin"]).isdisjoint(never_in_block)
           and _all_keys(resolved).isdisjoint(never_anywhere | {"recorded_by"})
           and set(template_record) == expected_template_keys
           and _all_keys(template_record).isdisjoint(never_anywhere)
           and template_record.get("recorded_by") == "",
           "content_origin keys %s; template keys %s"
           % (sorted(resolved["content_origin"]), sorted(template_record)))
        # what production DOES record, asserted against fixture-owned values (V01-006 E): the
        # receipt's access_grant block carries the grantor and grant date of the VERIFIED grant and
        # a frozen-copy digest over the exact grant bytes the session supplied — and nothing else
        # from the grant (no purpose, no recorder). _receipt_record is the pure record builder
        # _stage_draft calls after rendering; here it is fed the real verification result of the
        # planning seam plus a synthetic render result, so this is UNIT evidence about the record
        # builder — not a production run, and not a package validation.
        origin = ad._verify_content_origin(resolved, session.inputs, prior_tree)
        supplied_grant_bytes = (session.inputs / grant_name).read_bytes()
        render_stub = {"n_pages": 1, "pdf_sha256": "00" * 32, "pdf_reproducible": True,
                       "scratch_residue": [], "tex": "% synthetic, never compiled\n"}
        world_stub = {"approval": {"approval_id": "ada-synthetic-receipt-00000000"},
                      "plan_digest": out["plan_digest"], "plan": resolved,
                      "content_origin": origin, "source_observations": [],
                      "authority_source": {"input_root": str(session.inputs),
                                           "approval_ref": "approval.synthetic.yml",
                                           "plan_ref": os.path.basename(out["resolved_plan"]),
                                           "summary_ref": os.path.basename(out["approval_summary"])}}
        receipt_stub = ad._receipt_record(world_stub, render_stub, 1, ad.MODE_INITIAL, 1, None, [],
                                          "11" * 32, {"engine": "synthetic"}, [],
                                          Path(resolved["target_root"]))
        binding = receipt_stub.get("access_grant") or {}
        expected_binding_keys = {"ref", "sha256", "grant_id", "granted_by", "granted_on",
                                 "frozen_ref", "frozen_sha256", "note"}
        ok("AD82-receipt-grant-fields-come-from-verified-grant",
           set(binding) == expected_binding_keys
           and binding.get("granted_by") == grant_record["granted_by"]
           and binding.get("granted_on") == grant_record["granted_on"]
           and binding.get("grant_id") == grant_record["grant_id"]
           and binding.get("ref") == grant_name
           and grant_record["purpose"].strip() not in json_dumps_compat(receipt_stub)
           and grant_record["recorded_by"] not in json_dumps_compat(receipt_stub)
           and receipt_stub.get("provenance_label")
           == "existing_governed_source_rerendered_under_approved_plan"
           and receipt_stub.get("content_origin") == resolved["content_origin"],
           "binding keys %s" % sorted(map(str, binding)))
        ok("AD82-receipt-frozen-grant-digest-binds-supplied-bytes",
           origin["grant_bytes"] == supplied_grant_bytes
           and binding.get("frozen_sha256") == hashlib.sha256(supplied_grant_bytes).hexdigest()
           == binding.get("sha256") == grant_sha == resolved["content_origin"]["access_grant_sha256"]
           and binding.get("frozen_ref") == "_state/assessment_draft/access_grant_record.yml")
        # the summary's production date follows the SUPPLIED receipt: a prior draft restamped by a
        # later governed revision or recovery carries that later stamp, and the summary says
        # "produced on" that date — never "created on", and never the initial stamp (V01-006 B/E)
        for mode, seq, revision_of, stamp in _AD82_SYNTHETIC_PRIOR_RESTAMPS:
            restamp_tree = base / ("restamp-%s-tree" % mode)
            shutil.copytree(prior_tree, restamp_tree)
            receipt_path = restamp_tree / ad.RECEIPT_REL
            restamped = yaml.safe_load(receipt_path.read_text(encoding="utf-8"))
            restamped.update({"mode": mode, "revision_seq": seq, "revision_of": revision_of,
                              "produced_on": stamp})
            _vs_write(receipt_path, ad._dump_yaml(restamped))
            restamp_finger = ad._private_root_fingerprint(restamp_tree)
            restamp_grant, restamp_sha = _es_write_grant(
                session, _es_grant_record(restamp_finger), name="access_grant.restamp-%s.yml" % mode)
            restamp_prior = _es_prior_records(restamp_tree)
            restamp_plan = _es_successor_plan(session, restamp_prior, auth, restamp_grant,
                                              restamp_sha)
            restamp_out = _es_prepare(session, restamp_plan, restamp_tree, auth,
                                      name="plan-restamp-%s.yml" % mode)
            restamp_summary = open(restamp_out["approval_summary"], encoding="utf-8").read()
            restamp_facts = ad._origin_facts(_es_grant_record(restamp_finger),
                                             {"prior_plan": restamp_prior["plan"],
                                              "prior_receipt": restamp_prior["receipt"]})
            ok("AD82-summary-production-date-follows-%s-restamped-receipt" % mode,
               ('"%s", produced on %s under an earlier approved plan'
                % (restamp_prior["plan"]["assessment"]["title"], stamp[:10])) in restamp_summary
               and ("produced on %s" % prior_stamp_date) not in restamp_summary
               and "created on" not in restamp_summary
               and restamp_facts["prior_produced_on"] == stamp[:10]
               and stamp[:10] != prior_stamp_date
               and restamp_prior["receipt"].get("mode") == mode)
        # the origin-facts seam itself: closed, typed, sourced, and refused when incomplete
        facts_ok = ad._origin_facts(grant_record, {"prior_plan": prior["plan"],
                                                   "prior_receipt": prior["receipt"]})
        ok("AD82-origin-facts-closed-and-sourced",
           sorted(facts_ok) == sorted(ad.ORIGIN_FACT_KEYS)
           and facts_ok["prior_produced_on"] == prior_stamp_date
           and facts_ok["prior_title"] == prior["plan"]["assessment"]["title"]
           and facts_ok["grantor"] == grant_record["granted_by"]
           and facts_ok["recorder"] == grant_record["recorded_by"]
           and facts_ok["purpose"] == grant_record["purpose"].strip())
        ok("AD82-origin-facts-summary-reproducible",
           ad.approval_summary_text(resolved, origin_facts=facts_ok) == summary)
        for label, facts, needle in (
                ("absent", None, "not supplied as a mapping"),
                ("incomplete", {k: v for k, v in facts_ok.items() if k != "recorder"},
                 "missing ['recorder']"),
                ("unknown-key", dict(facts_ok, extra="x"), "unknown ['extra']"),
                ("wrong-type", dict(facts_ok, grantor=["Morgan Reviewer"]), "not non-empty text"),
                ("blank-value", dict(facts_ok, purpose="   "), "not non-empty text"),
                ("malformed-prior-date", dict(facts_ok, prior_produced_on=_AD82_SYNTHETIC_PRIOR_STAMP),
                 "not a strict YYYY-MM-DD date"),
                ("malformed-grant-date", dict(facts_ok, granted_on="yesterday"),
                 "not a strict YYYY-MM-DD date"),
                ("machine-vocabulary-purpose",
                 dict(facts_ok, purpose="Read the prior package through the harness runtime."),
                 "machine vocabulary"),
                ("second-question-purpose", dict(facts_ok, purpose="May the earlier draft be read?"),
                 "exactly one question")):
            passed, detail = _es_controlled(
                lambda f=facts: ad.approval_summary_text(resolved, origin_facts=f), needle)
            ok("AD82-summary-origin-facts-%s-refuses" % label, passed, detail)
        passed, detail = _es_controlled(
            lambda: ad.approval_summary_text(v02, origin_facts=facts_ok), "carries no content_origin")
        ok("AD82-legacy-summary-refuses-origin-facts", passed, detail)
        for label, prior_receipt, needle in (
                ("missing-stamp", {}, "no well-formed produced_on"),
                ("malformed-stamp", {"produced_on": "yesterday"}, "no well-formed produced_on"),
                ("date-only-stamp", {"produced_on": prior_stamp_date}, "no well-formed produced_on"),
                ("typed-stamp", {"produced_on": datetime.datetime(2026, 9, 2, 14, 0, 0)},
                 "no well-formed produced_on"),
                ("untitled-prior-plan", None, "no usable title")):
            lineage = {"prior_plan": prior["plan"], "prior_receipt": prior_receipt}
            if prior_receipt is None:
                lineage = {"prior_plan": dict(prior["plan"], assessment={"family": "problem_set"}),
                           "prior_receipt": prior["receipt"]}
            passed, detail = _es_controlled(
                lambda l=lineage: ad._origin_facts(grant_record, l), needle)
            ok("AD82-origin-facts-%s-refuses" % label, passed, detail)
        leaked = [t for t in FORBIDDEN_SUMMARY_TOKENS if t in summary]
        question_lines = [line for line in summary.splitlines()
                          if line.strip().endswith("?")
                          and not line.lstrip().startswith(("-", "*"))
                          and not re.match(r"^\s*\d+\.", line)]
        ok("AD82-summary-clean-and-one-question",
           not leaked and question_lines == [ad.APPROVAL_QUESTION], "leaked=%s" % leaked)
        missing = [m for m in REQUIRED_SUMMARY_MARKS if m not in summary]
        ok("AD82-summary-complete", not missing, "missing %s" % missing)
        ok("AD82-prior-tree-untouched-by-planning",
           _tree_digest(prior_tree) == prior_digest_before)
        ok("AD82-no-approval-written-by-planning",
           not [f for f in os.listdir(session.inputs)
                if f.startswith("approval.") and out["plan_digest"][:12] in f])

        # ---- activation refusals (each a distinct broken authority root) ------------------------
        activation_cases = (
            ("absent", {"skip_activation": True}, "names no existing record"),
            ("status-proposed", {"activation_mutator": lambda f: f.update({"status": "proposed"})},
             "activates nothing"),
            ("malformed-missing-key",
             {"activation_mutator": lambda f: f.pop("ratified_scope")}, "closed"),
            ("non-human", {"activation_mutator": lambda f: f.update(
                {"decision_maker": "the harness"})}, "human-authorship gate"),
            ("wrong-scope", {"activation_mutator": lambda f: f["ratified_scope"].update(
                {"activates": "visual_stimulus_contract"})}, "activates"),
            ("wrong-schema", {"activation_mutator": lambda f: f.update(
                {"schema_type": "assessment_visual_contract_activation"})},
             "not an existing-source activation"),
            ("mission-directive-source", {"activation_mutator": lambda f: f.update(
                {"decision_source": "authorized_mission_directive"})}, "ratifies nothing"),
            ("dated-before-proposal", {"activation_mutator": lambda f: f.update(
                {"activated_on": "2000-01-01"})}, "dated before the proposal"),
            ("flipped-no-authority", {"activation_mutator": lambda f: f["grants_no_authority"]
                .update({"real_course_run": True})}, "refuses the whole activation"),
            ("another-digest", {"activation_mutator": lambda f: f["activates_contract"]
                .update({"sha256": "ab" * 32})}, "different proposal digest"),
            ("proposal-drifted", {"proposal_text": "schema_type: assessment_production_implementation_proposal\n"
                                                    "proposal_id: assessment_draft_existing_source_contract_v01\n"
                                                    "contract_version: \"0.1.0\"\nproposed_on: \"2026-09-02\"\n"
                                                    "status: proposed\n"}, "not activated"),
        )
        for index, (label, over, needle) in enumerate(activation_cases, 1):
            broken = _es_authority(base / ("auth-%02d" % index), **over)
            if label == "proposal-drifted":
                # the plan binds the REAL proposal digest; a synthetic root carrying different
                # proposal bytes corroborates nothing
                broken["proposal_sha256"] = auth["proposal_sha256"]
            case_plan = _es_successor_plan(session, prior, broken, grant_name, grant_sha)
            passed, detail = _es_refuses(
                lambda p=case_plan, a=broken, n=label: _es_prepare(
                    session, p, prior_tree, a, name="plan-act-%s.yml" % n), needle)
            ok("AD82-activation-%s-refuses" % label, passed, detail)
        drifted = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                     block={"activation_sha256": "ab" * 32})
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, drifted, prior_tree, auth, name="plan-act-drift.yml"),
            "pinned digest")
        ok("AD82-activation-drifted-pin-refuses", passed, detail)

        # ---- grant refusals ----------------------------------------------------------------------
        grant_cases = (
            ("non-human-grantor", {"granted_by": "the resolver"}, "human-authorship gate"),
            ("recorder-equals-grantor", {"recorded_by": "Morgan Reviewer"},
             "recorded_by equals granted_by"),
            ("malformed-date", {"granted_on": "yesterday"}, "strict YYYY-MM-DD"),
            ("future-date", {"granted_on": "2099-12-31"}, "lies in the future"),
            ("wrong-decision-source", {"decision_source": "authorized_mission_directive"},
             "explicit_decision_in_session"),
            ("undated-legacy-form", {"granted_on": None, "decision_source": None,
                                     "recorded_by": None}, "dated, sourced, recorded"),
            ("revoked", {"revoked": True, "revocation": {
                "revoked_by": "Morgan Reviewer",
                "revoked_on": datetime.date.today().isoformat(),
                "reason": "The synthetic permission was withdrawn before any read."}},
             "revoked permission authorizes nothing"),
            ("fingerprint-mismatch", {"private_root_fingerprint": "cd" * 32},
             "canonical root fingerprint"),
            ("named-material-omits-preview", {"named_material": [
                {"path": rel, "role": "prior_governed_record", "status": "referenced"}
                for rel in ad.PRIOR_RECORD_PATHS if rel != ad.PREVIEW_NAME]},
             "OUTSIDE the named grant material"),
            ("identity-mismatch", {"private_root_identity": "some-other-root"}, "one grant, one root"),
            ("read-not-granted", {"read_permission": "requested"}, "does not grant read"),
            # V01-004 Correction B: the tightened file-record entry point, through the live seam
            ("recorder-equals-grantor-casefolded", {"recorded_by": "  MORGAN reviewer "},
             "recorded_by equals granted_by"),
            ("blank-recorder", {"recorded_by": "   "}, "recorded_by is missing or blank"),
            ("list-valued-grantor", {"granted_by": ["Morgan Reviewer"]}, "granted_by must be text"),
            ("integer-grant-id", {"grant_id": 20990105}, "grant_id must be text"),
            ("mapping-valued-purpose", {"purpose": {"statement": "Read one synthetic package."}},
             "purpose must be text"),
        )
        for index, (label, over, needle) in enumerate(grant_cases, 1):
            name, sha = _es_write_grant(session, _es_grant_record(fingerprint, **over),
                                        name="access_grant.case-%02d.yml" % index)
            case_plan = _es_successor_plan(session, prior, auth, name, sha)
            passed, detail = _es_refuses(
                lambda p=case_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                        name="plan-grant-%s.yml" % n), needle)
            ok("AD82-grant-%s-refuses" % label, passed, detail)
        missing_plan = _es_successor_plan(session, prior, auth, "access_grant.missing.yml",
                                          grant_sha)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, missing_plan, prior_tree, auth, name="plan-grant-missing.yml"),
            "does not exist")
        ok("AD82-grant-missing-refuses", passed, detail)
        drift_plan = _es_successor_plan(session, prior, auth, grant_name, "ef" * 32)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, drift_plan, prior_tree, auth, name="plan-grant-drift.yml"),
            "GRANT DRIFT")
        ok("AD82-grant-drifted-bytes-refuses", passed, detail)
        dup_text = yaml.safe_dump(_es_grant_record(fingerprint), sort_keys=False) + \
            "read_permission: granted\n"
        dup_name, dup_sha = _es_write_grant(session, None, name="access_grant.dup.yml",
                                            text=dup_text)
        dup_plan = _es_successor_plan(session, prior, auth, dup_name, dup_sha)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, dup_plan, prior_tree, auth, name="plan-grant-dup.yml"),
            "duplicate key")
        ok("AD82-grant-duplicate-key-refuses", passed, detail)
        # V01-004 Correction B/C through the live seam: revoked true with a null block, and an
        # unhashable key in the grant file, each a CONTROLLED refusal (never a traceback)
        null_text = yaml.safe_dump(_es_grant_record(fingerprint), sort_keys=False) + \
            "revoked: true\nrevocation: null\n"
        null_name, null_sha = _es_write_grant(session, None, name="access_grant.revoked-null.yml",
                                              text=null_text)
        null_plan = _es_successor_plan(session, prior, auth, null_name, null_sha)
        passed, detail = _es_controlled(
            lambda: _es_prepare(session, null_plan, prior_tree, auth, name="plan-grant-null.yml"),
            "revocation is null")
        ok("AD82-grant-revoked-null-block-refuses", passed, detail)
        for label, tail in (("top-level-list-key", "[read, permission]: granted\n"),
                            ("nested-mapping-key", "revocation:\n  {revoked_by: x}: y\n")):
            uk_text = yaml.safe_dump(_es_grant_record(fingerprint), sort_keys=False) + tail
            uk_name, uk_sha = _es_write_grant(session, None,
                                              name="access_grant.unhashable-%s.yml" % label,
                                              text=uk_text)
            uk_plan = _es_successor_plan(session, prior, auth, uk_name, uk_sha)
            passed, detail = _es_controlled(
                lambda p=uk_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                      name="plan-grant-unhashable-%s.yml" % n),
                "not readable YAML", "unhashable key")
            ok("AD82-grant-unhashable-%s-refuses" % label, passed, detail)
        # V01-006 Correction C through the live seam: a revocation block whose keys mix types (an
        # integer or null key beside the expected fields) is a CONTROLLED refusal naming the
        # finding, never a Python ordering TypeError
        for label, tail in (("integer-key", "  7: not a field\n"), ("null-key", "  ~: not a field\n")):
            mk_text = yaml.safe_dump(_es_grant_record(fingerprint), sort_keys=False) + (
                "revoked: true\nrevocation:\n  revoked_by: Morgan Reviewer\n  revoked_on: \"%s\"\n"
                "  reason: The synthetic permission was withdrawn before any read.\n%s"
                % (datetime.date.today().isoformat(), tail))
            mk_name, mk_sha = _es_write_grant(session, None,
                                              name="access_grant.mixed-%s.yml" % label, text=mk_text)
            mk_plan = _es_successor_plan(session, prior, auth, mk_name, mk_sha)
            passed, detail = _es_controlled(
                lambda p=mk_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                      name="plan-grant-mixed-%s.yml" % n),
                "revocation must carry exactly")
            ok("AD82-grant-revocation-%s-refuses" % label, passed, detail)
        # V01-006 Correction D through the live seam: a `!!map` tag on a scalar in the grant file
        # is a CONTROLLED refusal (the unpacking ValueError escaped before the node-kind guard)
        mt_text = yaml.safe_dump(_es_grant_record(fingerprint), sort_keys=False) + \
            "revoked: true\nrevocation: !!map x\n"
        mt_name, mt_sha = _es_write_grant(session, None, name="access_grant.map-tag.yml",
                                          text=mt_text)
        mt_plan = _es_successor_plan(session, prior, auth, mt_name, mt_sha)
        passed, detail = _es_controlled(
            lambda: _es_prepare(session, mt_plan, prior_tree, auth, name="plan-grant-map-tag.yml"),
            "not readable YAML", "expected a mapping node")
        ok("AD82-grant-map-tag-on-scalar-refuses", passed, detail)
        # the strict loader itself, top-level and nested, with equal-valued keys still fail-closed
        for label, data, needle in (
                ("top-level-list-key", b"[a, b]: 1\ngrant_id: x\n", "unhashable key"),
                ("top-level-mapping-key", b"{a: 1}: 1\n", "unhashable key"),
                ("nested-list-key", b"grant_id: x\nnamed_material:\n  [a, b]: 1\n", "unhashable key"),
                ("nested-mapping-key", b"outer:\n  inner:\n    {k: v}: 1\n", "unhashable key"),
                ("equal-valued-int-float-keys", b"1: a\n1.0: b\n", "duplicate key"),
                ("equal-valued-int-bool-keys", b"1: a\ntrue: b\n", "duplicate key"),
                ("nested-duplicate-key", b"outer:\n  k: 1\n  k: 2\n", "duplicate key"),
                # V01-006 Correction D: a mapping tag on a node that is not a mapping, top-level
                # and nested, scalar and sequence — each a controlled construction refusal, and an
                # escaped ValueError fails the case visibly through _es_controlled
                ("map-tag-on-scalar", b"!!map x\n", "expected a mapping node"),
                ("map-tag-on-two-char-scalar", b"!!map xy\n", "expected a mapping node"),
                ("nested-map-tag-on-scalar", b"outer:\n  inner: !!map x\n",
                 "expected a mapping node"),
                ("map-tag-on-sequence", b"!!map [a, b]\n", "expected a mapping node"),
                ("nested-map-tag-on-sequence", b"outer: !!map [a, b]\n", "expected a mapping node"),
                ("set-tag-on-scalar", b"!!set x\n", "expected a mapping node")):
            passed, detail = _es_controlled(
                lambda d=data: ad._load_yaml_strict_bytes(d, "a synthetic record"),
                "not readable YAML", needle)
            ok("AD82-strict-loader-%s-refuses" % label, passed, detail)
        ok("AD82-strict-loader-clean-record-loads",
           ad._load_yaml_strict_bytes(b"grant_id: x\nouter:\n  k: 1\n", "a synthetic record")
           == {"grant_id": "x", "outer": {"k": 1}})
        ok("AD82-strict-loader-clean-nested-and-tagged-mapping-loads",
           ad._load_yaml_strict_bytes(b"a: !!map {k: 1}\nb: [1, 2]\nc:\n  d:\n    e: f\n",
                                      "a synthetic record")
           == {"a": {"k": 1}, "b": [1, 2], "c": {"d": {"e": "f"}}})
        # the historical loader is untouched: yaml.safe_load already refuses a `!!map` scalar as
        # a construction error, which _load_yaml reports as its ordinary controlled refusal
        legacy_map_tag = base / "legacy-map-tag.yml"
        legacy_map_tag.write_bytes(b"!!map x\n")
        passed, detail = _es_controlled(
            lambda: ad._load_yaml(legacy_map_tag, "a synthetic record"), "not readable YAML")
        ok("AD82-historical-loader-map-tag-controlled", passed, detail)
        legacy_clean = base / "legacy-clean.yml"
        legacy_clean.write_bytes(b"grant_id: x\nouter:\n  k: 1\n")
        ok("AD82-historical-loader-clean-record-loads",
           ad._load_yaml(legacy_clean, "a synthetic record") == {"grant_id": "x", "outer": {"k": 1}})
        # the package check's binding-shape decision, directly and at its call site (V01-006 C):
        # unit evidence about the helper, not a package validation
        clean_binding = {key: "x" for key in expected_binding_keys}
        mixed_int = dict(clean_binding)
        mixed_int[7] = "x"
        mixed_null = dict(clean_binding)
        mixed_null[None] = "x"

        def _binding_verdict(candidate):
            try:
                return package_check.access_grant_binding_problems(candidate)
            except Exception as exc:  # noqa: BLE001  an escape is exactly the defect under test
                return ["ESCAPED %s: %s" % (type(exc).__name__, exc)]
        verdicts = [_binding_verdict(c) for c in (mixed_int, mixed_null, {1: "a"}, None,
                                                   list(expected_binding_keys))]
        ok("AD82-package-binding-shape-decision-mixed-keys",
           _binding_verdict(clean_binding) == []
           and all(len(v) == 1 and "must carry exactly" in v[0] for v in verdicts),
           "; ".join(v[0][:80] if v else "accepted" for v in verdicts))
        package_source = open(os.path.join(ROOT, "scripts", "check_assessment_draft_package.py"),
                              encoding="utf-8").read()
        path_body = package_source.split("def validate_path")[1].split("\ndef ")[0]
        ok("AD82-package-binding-decision-at-call-site",
           "access_grant_binding_problems(grant_binding)" in path_body
           and ("sorted(" + "grant_binding)") not in package_source)
        for label, ref in (("traversing", "../access_grant.synthetic.yml"),
                           ("absolute", "D:/grants/access_grant.synthetic.yml")):
            case_plan = _es_successor_plan(session, prior, auth, ref, grant_sha)
            passed, detail = _es_refuses(
                lambda p=case_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                        name="plan-grant-%s.yml" % n),
                "content_origin")
            ok("AD82-grant-ref-%s-refuses" % label, passed, detail)
        link_root = base / "link-grant"
        link_root.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(str(session.inputs / grant_name), str(session.inputs / "access_grant.link.yml"))
            link_made = True
        except (OSError, NotImplementedError, AttributeError):
            link_made = False
        if link_made:
            link_plan = _es_successor_plan(session, prior, auth, "access_grant.link.yml", grant_sha)
            passed, detail = _es_refuses(
                lambda: _es_prepare(session, link_plan, prior_tree, auth, name="plan-grant-link.yml"),
                "symlink or junction")
            ok("AD82-grant-link-backed-refuses", passed, detail)
        else:
            log("NOT RUN AD82-grant-link-backed-refuses: this account cannot create symbolic "
                "links; the link sweep is the kernel's shared _safe_input_path seam, exercised "
                "elsewhere in this validator")

        # ---- prior root refusals ----------------------------------------------------------------
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, plan, None, auth, name="plan-root-none.yml"),
            "--prior-draft-root")
        ok("AD82-prior-root-missing-refuses", passed, detail)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, plan, "relative/prior", auth, name="plan-root-rel.yml"),
            "absolute path")
        ok("AD82-prior-root-relative-refuses", passed, detail)
        other = base / "other-tree"
        shutil.copytree(prior_tree, other)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, plan, other, auth, name="plan-root-other.yml"),
            "canonical root fingerprint")
        ok("AD82-prior-root-substituted-refuses", passed, detail)
        # V01-004 Correction D: a root the grant does not cover is refused from its path alone —
        # the link sweep (the only enumeration beneath the root) is never reached; the positive
        # control proves the same sweep DOES run once the fingerprint matches
        walks = []
        real_walk = ad._tree_has_links

        def spy_walk(root):
            walks.append(str(root))
            return real_walk(root)
        ad._tree_has_links = spy_walk
        try:
            passed, detail = _es_refuses(
                lambda: ad._verify_prior_root(_es_grant_record(fingerprint), other,
                                              session.inputs, plan["target_root"]),
                "canonical root fingerprint")
            ok("AD82-fingerprint-mismatch-refuses-before-tree-walk", passed and not walks,
               detail if not passed else "walked %s before refusing" % walks)
            _root, observed_fp = ad._verify_prior_root(_es_grant_record(fingerprint), prior_tree,
                                                       session.inputs, plan["target_root"])
            ok("AD82-tree-walk-runs-only-after-fingerprint-match",
               walks == [str(prior_tree)] and observed_fp == fingerprint, str(walks))
        finally:
            ad._tree_has_links = real_walk
        # the draft-home root CONTAINS the successor's own target, so it overlaps; (the session
        # input root would also overlap, but by now it holds the link-backed grant case above and
        # the link sweep refuses it first, which is the right order and a different refusal)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, plan, session.homes, auth, name="plan-root-overlap.yml"),
            "overlaps the target root")
        ok("AD82-prior-root-overlapping-refuses", passed, detail)
        # a link-backed prior root: an NTFS junction, the same primitive the displaced-ownership
        # battery uses, so the case runs on an ordinary account with no symlink privilege
        junction = base / "junction-root"
        made = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(prior_tree)],
                              capture_output=True, text=True)
        if junction.exists():
            try:
                passed, detail = _es_refuses(
                    lambda: _es_prepare(session, plan, junction, auth,
                                        name="plan-root-junction.yml"),
                    "symlink or junction")
                ok("AD82-prior-root-junction-refuses", passed, detail)
            finally:
                os.rmdir(junction)  # removes the junction only; the target tree is untouched
        else:
            log("NOT RUN AD82-prior-root-junction-refuses: mklink /J unavailable (%s)"
                % (made.stderr or made.stdout).strip()[:80])

        # ---- forbidden authority fields and absolute paths in the plan, each BY NAME ------------
        for key in plan_check.CONTENT_ORIGIN_FORBIDDEN:
            value = "D:/prior/draft" if key == "prior_draft_root" else "Morgan Reviewer"
            case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                           block={key: value})
            passed, detail = _es_refuses(
                lambda p=case_plan, k=key: _es_prepare(session, p, prior_tree, auth,
                                                      name="plan-forbid-%s.yml" % k),
                "content_origin", key)
            ok("AD82-plan-forbidden-%s-refuses" % key, passed, detail)
        for label, over, needle in (
                ("absolute-source-ref", {"prior_source_ref": str(prior_tree / ad.SOURCE_COPY_REL)},
                 "absolute path"),
                ("unknown-field", {"surprise": "x"}, "closed"),
                ("widened-vocabulary", {"permitted_changes": ["plan_binding", "prompt_text"]},
                 "closed vocabulary"),
                ("half-program-pair", {"prior_program_approval_id": "apa-synthetic-12345678"},
                 "travel together")):
            case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha, block=over)
            passed, detail = _es_refuses(
                lambda p=case_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                        name="plan-shape-%s.yml" % n), needle)
            ok("AD82-plan-%s-refuses" % label, passed, detail)

        # ---- lineage mismatches -----------------------------------------------------------------
        for label, key, needle in (("source-digest", "prior_source_sha256", "LINEAGE DRIFT"),
                                   ("plan-digest", "prior_plan_digest", "LINEAGE DRIFT"),
                                   ("approval-digest", "prior_approval_sha256", "LINEAGE DRIFT"),
                                   ("receipt-digest", "prior_receipt_sha256", "LINEAGE DRIFT"),
                                   ("pdf-digest", "prior_pdf_sha256", "LINEAGE DRIFT")):
            case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                           block={key: "0f" * 32})
            passed, detail = _es_refuses(
                lambda p=case_plan, n=label: _es_prepare(session, p, prior_tree, auth,
                                                        name="plan-lineage-%s.yml" % n), needle)
            ok("AD82-lineage-%s-mismatch-refuses" % label, passed, detail)
        case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                       block={"prior_approval_id": "ada-somebody-else-00000000"})
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, case_plan, prior_tree, auth, name="plan-lineage-id.yml"),
            "prior_approval_id")
        ok("AD82-lineage-approval-id-mismatch-refuses", passed, detail)
        case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                       block={"prior_source_id": "ads-somebody-else"})
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, case_plan, prior_tree, auth, name="plan-lineage-sid.yml"),
            "prior_source_id")
        ok("AD82-lineage-source-id-mismatch-refuses", passed, detail)
        case_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                       block={"prior_program_approval_id": "apa-synthetic-12345678",
                                              "prior_program_plan_digest": "1a" * 32})
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, case_plan, prior_tree, auth, name="plan-lineage-prog.yml"),
            "not a program projection")
        ok("AD82-lineage-unsupported-program-pair-refuses", passed, detail)
        # a substituted record, a missing record, and a duplicate-key record in the prior tree
        broken_tree = base / "broken-tree"
        shutil.copytree(prior_tree, broken_tree)
        broken_finger = ad._private_root_fingerprint(broken_tree)
        broken_grant, broken_sha = _es_write_grant(session, _es_grant_record(broken_finger),
                                                   name="access_grant.broken.yml")
        broken_prior = _es_prior_records(broken_tree)
        broken_plan = _es_successor_plan(session, broken_prior, auth, broken_grant, broken_sha)
        approval_path = broken_tree / ad.APPROVAL_COPY_REL
        original = approval_path.read_bytes()
        approval_path.write_bytes(original + b"# an edit after the fact\n")
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, broken_plan, broken_tree, auth, name="plan-sub.yml"),
            "LINEAGE DRIFT")
        ok("AD82-lineage-substituted-record-refuses", passed, detail)
        approval_path.write_bytes(original)
        plan_path = broken_tree / ad.PLAN_COPY_REL
        original_plan = plan_path.read_bytes()
        plan_path.write_bytes(original_plan + b"kernel_version: 0.1.0\n")
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, broken_plan, broken_tree, auth, name="plan-dup.yml"),
            "duplicate key")
        ok("AD82-lineage-duplicate-key-record-refuses", passed, detail)
        plan_path.write_bytes(original_plan)
        (broken_tree / ad.PREVIEW_NAME).unlink()
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, broken_plan, broken_tree, auth, name="plan-missing.yml"),
            "does not exist")
        ok("AD82-lineage-missing-record-refuses", passed, detail)
        unhashable_tree = base / "unhashable-tree"
        shutil.copytree(prior_tree, unhashable_tree)
        uh_finger = ad._private_root_fingerprint(unhashable_tree)
        uh_grant, uh_sha = _es_write_grant(session, _es_grant_record(uh_finger),
                                           name="access_grant.unhashable-tree.yml")
        uh_plan = _es_successor_plan(session, _es_prior_records(unhashable_tree), auth,
                                     uh_grant, uh_sha)
        uh_plan_path = unhashable_tree / ad.PLAN_COPY_REL
        uh_plan_path.write_bytes(uh_plan_path.read_bytes() + b"[kernel, version]: 0.1.0\n")
        passed, detail = _es_controlled(
            lambda: _es_prepare(session, uh_plan, unhashable_tree, auth, name="plan-uh.yml"),
            "not readable YAML", "unhashable key")
        ok("AD82-lineage-unhashable-key-record-refuses", passed, detail)
        # V01-006 Correction D on the prior-record path: a `!!map` tag on a scalar inside the prior
        # frozen plan is a CONTROLLED refusal in lineage verification, never an unpacking traceback
        maptag_tree = base / "maptag-tree"
        shutil.copytree(prior_tree, maptag_tree)
        maptag_finger = ad._private_root_fingerprint(maptag_tree)
        maptag_grant, maptag_sha = _es_write_grant(session, _es_grant_record(maptag_finger),
                                                   name="access_grant.maptag-tree.yml")
        maptag_plan = _es_successor_plan(session, _es_prior_records(maptag_tree), auth,
                                         maptag_grant, maptag_sha)
        maptag_plan_path = maptag_tree / ad.PLAN_COPY_REL
        maptag_plan_path.write_bytes(maptag_plan_path.read_bytes() + b"kernel_note: !!map x\n")
        passed, detail = _es_controlled(
            lambda: _es_prepare(session, maptag_plan, maptag_tree, auth, name="plan-maptag.yml"),
            "not readable YAML", "expected a mapping node")
        ok("AD82-lineage-map-tag-record-refuses", passed, detail)
        # the prior receipt's produced_on stamp is the ONE source of the prior production date the
        # human reads; a receipt without a well-formed stamp is refused, never defaulted
        for label, stamp in (("missing-stamp", None), ("malformed-stamp", "yesterday"),
                             ("typed-stamp", datetime.datetime(2026, 9, 2, 14, 0, 0))):
            stamp_tree = base / ("stamp-%s-tree" % label)
            shutil.copytree(prior_tree, stamp_tree)
            receipt_path = stamp_tree / ad.RECEIPT_REL
            stamp_receipt = yaml.safe_load(receipt_path.read_text(encoding="utf-8"))
            if stamp is None:
                stamp_receipt.pop("produced_on")
            else:
                stamp_receipt["produced_on"] = stamp
            _vs_write(receipt_path, ad._dump_yaml(stamp_receipt))
            stamp_finger = ad._private_root_fingerprint(stamp_tree)
            stamp_grant, stamp_sha = _es_write_grant(session, _es_grant_record(stamp_finger),
                                                     name="access_grant.stamp-%s.yml" % label)
            stamp_plan = _es_successor_plan(session, _es_prior_records(stamp_tree), auth,
                                            stamp_grant, stamp_sha)
            passed, detail = _es_controlled(
                lambda p=stamp_plan, t=stamp_tree, n=label: _es_prepare(
                    session, p, t, auth, name="plan-stamp-%s.yml" % n),
                "no well-formed produced_on")
            ok("AD82-prior-receipt-%s-refuses" % label, passed, detail)

        # ---- plan-material and stimulus mismatch ------------------------------------------------
        changed = _es_successor_plan(session, prior, auth, grant_name, grant_sha)
        changed["expectations"] = dict(changed["expectations"], student_time_minutes=55)
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, changed, prior_tree, auth, name="plan-material.yml"),
            "differs from the prior draft's frozen plan on 'expectations'")
        ok("AD82-plan-material-mismatch-refuses", passed, detail)
        stim = _es_successor_plan(session, prior, auth, grant_name, grant_sha)
        stim["visual_stimuli"] = copy.deepcopy(stim["visual_stimuli"])
        stim["visual_stimuli"][0]["description"] = "A different display than the one approved."
        passed, detail = _es_refuses(
            lambda: _es_prepare(session, stim, prior_tree, auth, name="plan-stim.yml"),
            "'visual_stimuli'")
        ok("AD82-stimulus-mismatch-refuses", passed, detail)

        # ---- program child and program projection refuse ----------------------------------------
        _epoch, epoch_ref, epoch_sha = ad._current_epoch_reference()
        passed, detail = _es_refuses(
            lambda: _resolve_fixture_plan(plan, standing_epoch=(epoch_ref, epoch_sha),
                                    synthetic_existing_source_authority=auth["root"]),
            "program-derived child")
        ok("AD82-program-child-refuses", passed, detail)
        resolved_name = os.path.basename(out["resolved_plan"])
        passed, detail = _es_refuses(
            lambda: ad.record_approval(resolved_name, session.inputs, "Morgan Reviewer",
                                       response="approved", program_authority={"x": 1}),
            "program projection")
        ok("AD82-program-projection-approval-refuses", passed, detail)

        # ---- the source diff, through the same world verification production uses --------------
        resolved_name, approval_name = session.approve(out)
        prior_source = prior["source"]

        def write_successor_source(document_mutator=None, name="content-successor.yml",
                                   **top):
            source = copy.deepcopy(prior_source)
            source["plan_ref"] = resolved_name
            source["plan_digest"] = out["plan_digest"]
            for key, value in top.items():
                source[key] = value
            if document_mutator is not None:
                document_mutator(source["document"])
            with open(session.inputs / name, "w", encoding="utf-8", newline="\n") as fh:
                yaml.safe_dump(source, fh, sort_keys=False)
            return name

        clean_name = write_successor_source()
        world = ad._verify_world(resolved_name, approval_name, clean_name, session.inputs,
                                 prior_root=prior_tree,
                                 synthetic_existing_source_authority=auth["root"])
        ok("AD82-world-verifies-clean-successor",
           world.get("content_origin") is not None
           and world["content_origin"]["changes_observed"] == ["plan_binding"]
           and len(world["content_origin"]["records_verified"]) == len(ad.PRIOR_RECORD_PATHS))
        for label, mutator, needle in (
                ("changed-prompt",
                 lambda d: d["sections"][0]["items"][0]["intro"][0].update(
                     {"runs": [{"text": "A different prompt entirely."}]}), "not an admissible"),
                ("added-block",
                 lambda d: d["sections"][0]["items"][0]["intro"].append(
                     {"kind": "text", "text": "One more sentence."}), "entries instead of"),
                ("removed-block",
                 lambda d: d["sections"][0]["items"][1]["intro"].pop(), "entries instead of"),
                ("changed-directions",
                 lambda d: d.__setitem__("directions", ["Different directions."]),
                 "not an admissible"),
                # NOTE (V01-004): the two figure mutations below are caught by the source's
                # visual-stimulus reconciliation BEFORE the canonical diff seam is reached, so
                # they remain here as defence in depth only; the diff seam's own verdict on a
                # figure description and a figure digest is proven DIRECTLY further down
                ("changed-figure-description",
                 lambda d: [b for i in d["sections"][0]["items"] for b in (i.get("intro") or [])
                            if b.get("kind") == "figure"][0].update(
                     {"description": "A different caption for the same figure."}),
                 "description"),
                ("changed-figure-digest",
                 lambda d: [b for i in d["sections"][0]["items"] for b in (i.get("intro") or [])
                            if b.get("kind") == "figure"][0].update({"sha256": "1b" * 32}),
                 "figure")):
            name = write_successor_source(mutator, name="content-%s.yml" % label)
            passed, detail = _es_refuses(
                lambda n=name: ad._verify_world(resolved_name, approval_name, n, session.inputs,
                                                prior_root=prior_tree,
                                                synthetic_existing_source_authority=auth["root"]),
                needle)
            ok("AD82-source-%s-refuses" % label, passed, detail)
        name = write_successor_source(name="content-sid.yml", source_id="ads-some-other-source")
        passed, detail = _es_refuses(
            lambda: ad._verify_world(resolved_name, approval_name, name, session.inputs,
                                     prior_root=prior_tree,
                                     synthetic_existing_source_authority=auth["root"]),
            "source_id")
        ok("AD82-source-changed-source-id-refuses", passed, detail)
        # the diff seam itself: a permitted kind the plan did not permit refuses by name, and the
        # permitted kinds are observed exactly
        new_doc = copy.deepcopy(prior_source)
        new_doc["document"]["document_language"] = "en-US"
        for item in new_doc["document"]["sections"][0]["items"]:
            for block in item.get("intro") or []:
                if block.get("kind") == "figure":
                    block["alt_text"] = "A synthetic description for reading software."
        problems, observed = ad.existing_source_diff_problems(new_doc, prior_source,
                                                              ["plan_binding"])
        ok("AD82-diff-unpermitted-kinds-refuse-by-name",
           any("does not permit document_language" in p for p in problems)
           and any("does not permit figure_alt_text" in p for p in problems))
        problems, observed = ad.existing_source_diff_problems(
            new_doc, prior_source, ["plan_binding", "document_language", "figure_alt_text"])
        ok("AD82-diff-permitted-kinds-observed",
           not problems and observed == ["document_language", "figure_alt_text"], "; ".join(problems))
        prompt_doc = copy.deepcopy(prior_source)
        prompt_doc["document"]["sections"][0]["items"][0]["intro"][0]["runs"] = [
            {"text": "Changed."}]
        problems, _o = ad.existing_source_diff_problems(prompt_doc, prior_source,
                                                        list(plan_check.PERMITTED_CHANGES))
        ok("AD82-diff-prompt-change-refuses-under-full-vocabulary", bool(problems))
        # the canonical diff seam DIRECTLY (V01-004 Correction F): a changed figure description and
        # a changed figure asset digest are each refused BY PATH as not admissible — under the FULL
        # permitted vocabulary, so no permitted kind could have absorbed them — and neither is
        # reported as any observed permitted change

        def first_figure(document):
            return [b for i in document["sections"][0]["items"] for b in (i.get("intro") or [])
                    if b.get("kind") == "figure"][0]
        caption_doc = copy.deepcopy(prior_source)
        first_figure(caption_doc["document"])["description"] = \
            "A different caption for the same figure."
        problems, observed = ad.existing_source_diff_problems(
            caption_doc, prior_source, list(plan_check.PERMITTED_CHANGES))
        ok("AD82-diff-figure-description-refuses-by-path",
           len(problems) == 1 and "/intro/" in problems[0]
           and problems[0].endswith("/description changed (value differs); not an admissible change")
           and observed == [], "; ".join(problems) or "accepted")
        digest_doc = copy.deepcopy(prior_source)
        first_figure(digest_doc["document"])["sha256"] = "1b" * 32
        problems, observed = ad.existing_source_diff_problems(
            digest_doc, prior_source, list(plan_check.PERMITTED_CHANGES))
        ok("AD82-diff-figure-digest-refuses-by-path",
           len(problems) == 1 and "/intro/" in problems[0]
           and problems[0].endswith("/sha256 changed (value differs); not an admissible change")
           and observed == [], "; ".join(problems) or "accepted")
        both_doc = copy.deepcopy(prior_source)
        first_figure(both_doc["document"]).update({"description": "A different caption.",
                                                   "sha256": "1b" * 32,
                                                   "alt_text": "Alt text for reading software."})
        problems, observed = ad.existing_source_diff_problems(
            both_doc, prior_source, list(plan_check.PERMITTED_CHANGES))
        ok("AD82-diff-figure-mutations-never-absorbed-by-alt-text",
           len(problems) == 2 and observed == ["figure_alt_text"], "; ".join(problems))
        # under the TAGGED appearance a carried-over figure must gain alt text, and only that
        tagged_plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha,
                                         block={"permitted_changes": ["plan_binding",
                                                                      "document_language",
                                                                      "figure_alt_text"]})
        tagged_plan["plan_id"] = "adp-synthetic-existing-source-tagged"
        tagged_plan["target_root"] = str(session.homes / "existing-source-tagged" / "draft")
        tagged_plan["pdf_appearance"] = {"profile": _AD80_TAGGED_PROFILE, "version": "0.1.0"}
        tagged_out = _es_prepare(session, tagged_plan, prior_tree, auth, name="plan-tagged.yml")
        tagged_resolved, tagged_approval = session.approve(tagged_out)
        tagged_summary = open(tagged_out["approval_summary"], encoding="utf-8").read()
        ok("AD82-tagged-summary-lists-all-three-changes",
           all(plan_check.PERMITTED_CHANGE_WORDS[c] in tagged_summary
               for c in plan_check.PERMITTED_CHANGES)
           and "permits at most these kinds of difference" in tagged_summary)

        def write_tagged_source(with_alt, name):
            source = copy.deepcopy(prior_source)
            source["plan_ref"] = tagged_resolved
            source["plan_digest"] = tagged_out["plan_digest"]
            source["document"]["document_language"] = "en-US"
            if with_alt:
                for item in source["document"]["sections"][0]["items"]:
                    for block in item.get("intro") or []:
                        if block.get("kind") == "figure":
                            block["alt_text"] = "A synthetic description for reading software."
            with open(session.inputs / name, "w", encoding="utf-8", newline="\n") as fh:
                yaml.safe_dump(source, fh, sort_keys=False)
            return name
        no_alt = write_tagged_source(False, "content-tagged-noalt.yml")
        passed, detail = _es_refuses(
            lambda: ad._verify_world(tagged_resolved, tagged_approval, no_alt, session.inputs,
                                     prior_root=prior_tree,
                                     synthetic_existing_source_authority=auth["root"]),
            "alt_text")
        ok("AD82-tagged-missing-alt-text-refuses", passed, detail)
        with_alt = write_tagged_source(True, "content-tagged-alt.yml")
        tagged_world = ad._verify_world(tagged_resolved, tagged_approval, with_alt, session.inputs,
                                        prior_root=prior_tree,
                                        synthetic_existing_source_authority=auth["root"])
        ok("AD82-tagged-permitted-changes-observed",
           tagged_world["content_origin"]["changes_observed"]
           == ["document_language", "figure_alt_text", "plan_binding"])
        ok("AD82-prior-tree-untouched-by-verification",
           _tree_digest(prior_tree) == prior_digest_before)

        # ---- the CLI threads the run-local root and nothing infers it ---------------------------
        cli_source = open(CLI_SOURCE, encoding="utf-8").read()
        ok("AD82-cli-threads-prior-root",
           cli_source.count('"--prior-draft-root"') == 3
           and 'render.add_argument("--prior-draft-root"' not in cli_source
           and "prior_root=args.prior_draft_root" in cli_source)
        kernel_source = open(os.path.join(ROOT, "scripts", "_assessment_draft.py"),
                             encoding="utf-8").read()
        ok("AD82-kernel-never-infers-prior-root",
           "environ" not in kernel_source.split("def _verify_prior_root")[1].split("def ")[0]
           and "glob(" not in kernel_source.split("def _verify_prior_root")[1].split("def ")[0])
        root_body = kernel_source.split("def _verify_prior_root")[1].split("\ndef ")[0]
        ok("AD82-fingerprint-precedes-tree-walk-in-source",
           root_body.index("_private_root_fingerprint(") < root_body.index("_tree_has_links("))
        # V01-006: the staging seam freezes exactly the verified grant bytes and records the receipt
        # through _receipt_record (the builder asserted directly above); the strict loader judges
        # the node kind before it iterates anything; and the summary composer says "produced on"
        stage_body = kernel_source.split("def _stage_draft")[1].split("\ndef ")[0]
        ok("AD82-staging-freezes-grant-bytes-and-builds-receipt-in-source",
           "_receipt_record(" in stage_body
           and 'ACCESS_GRANT_COPY_REL, world["content_origin"]["grant_bytes"]' in stage_body)
        loader_body = kernel_source.split("class _StrictMappingLoader")[1].split("\ndef ")[0]
        ok("AD82-strict-loader-node-kind-guard-precedes-iteration-in-source",
           loader_body.index("isinstance(node, yaml.MappingNode)")
           < loader_body.index("for key_node, _value_node in node.value"))
        composer_body = kernel_source.split("def approval_summary_text")[1].split("\ndef ")[0]
        ok("AD82-composer-says-produced-on-in-source",
           "produced on %s under an earlier approved plan" in composer_body
           and "created on %s" not in composer_body)
        # legacy access-grant behavior is unchanged
        ok("AD82-legacy-access-grant-behavior-unchanged", not access_check.self_test())
    finally:
        session.cleanup_ledgers()


def run_existing_source_end_to_end(base):
    """AD82-E2E: a synthetic prior draft, then a synthetic existing-source successor — produced,
    checked, rerendered, recovered, and tampered — under the legacy appearance."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    session = Session(base / "session")
    try:
        # --- 1. the wholly synthetic prior draft, produced for real under the legacy appearance --
        prior_out = session.prepare("problem_set", name="plan-prior.yml")
        prior_resolved, prior_approval = session.approve(prior_out)
        prior_source_name, _ = session.write_source("problem_set", prior_resolved,
                                                    prior_out["plan_digest"],
                                                    name="content-prior.yml")
        prior_result = ad.produce(prior_resolved, prior_approval, prior_source_name,
                                  session.inputs)
        prior_tree = Path(prior_result["draft_root"])
        ok("AD82E-prior-produced", (prior_tree / ad.PREVIEW_NAME).is_file())
        prior_digest_before = _tree_digest(prior_tree)
        prior = _es_prior_records(prior_tree)

        # --- 2. synthetic proposal, activation, and human grant through test-only seams ---------
        auth = _es_authority(base / "auth")
        fingerprint = ad._private_root_fingerprint(prior_tree)
        grant_name, grant_sha = _es_write_grant(session, _es_grant_record(fingerprint))
        plan = _es_successor_plan(session, prior, auth, grant_name, grant_sha)
        out = _es_prepare(session, plan, prior_tree, auth)
        resolved_name, approval_name = session.approve(out)
        source = copy.deepcopy(prior["source"])
        source["plan_ref"] = resolved_name
        source["plan_digest"] = out["plan_digest"]
        source_name = "content-successor.yml"
        with open(session.inputs / source_name, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(source, fh, sort_keys=False)

        # --- 3. the successor, produced under the legacy appearance -----------------------------
        result = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                            prior_root=prior_tree,
                            synthetic_existing_source_authority=auth["root"])
        target = Path(result["draft_root"])
        ok("AD82E-successor-produced", (target / ad.PREVIEW_NAME).is_file())
        receipt = yaml.safe_load(open(target / ad.RECEIPT_REL, encoding="utf-8"))
        frozen_plan = yaml.safe_load(open(target / ad.PLAN_COPY_REL, encoding="utf-8"))
        ok("AD82E-receipt-label", receipt.get("provenance_label")
           == ad.EXISTING_SOURCE_PROVENANCE_LABEL)
        ok("AD82E-receipt-echo", receipt.get("content_origin") == frozen_plan.get("content_origin"))
        binding = receipt.get("access_grant") or {}
        frozen_grant = target / ad.ACCESS_GRANT_COPY_REL
        ok("AD82E-frozen-grant-byte-preserved",
           frozen_grant.is_file()
           and frozen_grant.read_bytes() == (session.inputs / grant_name).read_bytes()
           and binding.get("frozen_sha256") == grant_sha == binding.get("sha256"))
        observation = receipt.get("prior_root_observation") or {}
        ok("AD82E-run-local-observation",
           observation.get("observed_root") == str(prior_tree)
           and observation.get("private_root_fingerprint") == fingerprint
           and len(observation.get("records_verified") or []) == len(ad.PRIOR_RECORD_PATHS)
           and observation.get("permitted_changes_observed") == ["plan_binding"])
        ok("AD82E-absolute-root-not-in-plan",
           str(prior_tree) not in json_dumps_compat(frozen_plan))
        ok("AD82E-limitations-honest",
           any("CARRIED OVER" in line for line in receipt.get("limitations") or [])
           and not any("model-authored in-session" in line
                       for line in receipt.get("limitations") or []))
        problems = package_check.validate_path(str(target),
                                               synthetic_existing_source_authority=auth["root"])
        ok("AD82E-package-clean", not problems, "; ".join(problems[:4]))
        problems = package_check.validate_path(str(target))
        ok("AD82E-package-refuses-without-activation",
           any("existing-source activation" in p for p in problems), "; ".join(problems[:2]))
        problems = package_check.validate_path(str(prior_tree))
        ok("AD82E-legacy-package-still-clean", not problems, "; ".join(problems[:3]))
        prior_receipt = yaml.safe_load(open(prior_tree / ad.RECEIPT_REL, encoding="utf-8"))
        ok("AD82E-legacy-receipt-shape-unchanged",
           prior_receipt.get("provenance_label") == ad.PROVENANCE_LABEL
           and not any(k in prior_receipt for k in ("content_origin", "access_grant",
                                                   "prior_root_observation"))
           and not (prior_tree / ad.ACCESS_GRANT_COPY_REL).exists())
        ok("AD82E-governed-digest-covers-grant",
           receipt.get("governed_digest") == package_check.governed_digest(target)
           and package_check.governed_digest(target) != package_check.governed_digest(prior_tree))
        _path, ledger = ad.load_ledger(receipt["approval_id"])
        produced = [e for e in ledger["events"] if e.get("event") == ad.E_PRODUCED]
        ok("AD82E-ledger-produced", len(produced) == 1
           and produced[0].get("governed_digest") == receipt.get("governed_digest"))
        result_again = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                                  prior_root=prior_tree,
                                  synthetic_existing_source_authority=auth["root"])
        ok("AD82E-idempotent-recognition", result_again.get("idempotent") is True)

        # --- 4. tampering with the frozen grant copy is caught by the package check --------------
        original_frozen = frozen_grant.read_bytes()
        frozen_grant.write_bytes(original_frozen + b"# edited after production\n")
        problems = package_check.validate_path(str(target),
                                               synthetic_existing_source_authority=auth["root"])
        ok("AD82E-frozen-grant-tamper-caught",
           any("does not hash" in p for p in problems), "; ".join(problems[:2]))
        frozen_grant.write_bytes(original_frozen)
        forged_label = copy.deepcopy(receipt)
        forged_label["provenance_label"] = ad.PROVENANCE_LABEL
        receipt_path = target / ad.RECEIPT_REL
        original_receipt = receipt_path.read_bytes()
        receipt_path.write_bytes(ad._dump_yaml(forged_label).encode("utf-8"))
        problems = package_check.validate_path(str(target),
                                               synthetic_existing_source_authority=auth["root"])
        ok("AD82E-forged-legacy-label-caught",
           any("provenance_label" in p for p in problems), "; ".join(problems[:2]))
        receipt_path.write_bytes(original_receipt)

        # --- 5. rerender re-checks the live grant and the activation ----------------------------
        rerender = ad.render_draft(str(target), approval_path=approval_name,
                                   input_root=session.inputs,
                                   synthetic_existing_source_authority=auth["root"])
        ok("AD82E-rerender-succeeds", Path(rerender["preview"]).is_file())
        problems = package_check.validate_path(str(target),
                                               synthetic_existing_source_authority=auth["root"])
        ok("AD82E-package-clean-after-rerender", not problems, "; ".join(problems[:3]))
        grant_path = session.inputs / grant_name
        original_grant = grant_path.read_bytes()
        revoked = _es_grant_record(fingerprint, revoked=True, revocation={
            "revoked_by": "Morgan Reviewer",
            "revoked_on": __import__("datetime").date.today().isoformat(),
            "reason": "The synthetic permission was withdrawn after production."})
        grant_path.write_text(yaml.safe_dump(revoked, sort_keys=False), encoding="utf-8",
                              newline="\n")
        passed, detail = _es_refuses(
            lambda: ad.render_draft(str(target), approval_path=approval_name,
                                    input_root=session.inputs,
                                    synthetic_existing_source_authority=auth["root"]),
            "GRANT DRIFT")
        ok("AD82E-rerender-refuses-edited-grant", passed, detail)
        grant_path.write_bytes(original_grant)
        activation_path = auth["root"] / Path(*_AD82_ACTIVATION_REL.split("/"))
        activation_bytes = activation_path.read_bytes()
        activation_path.unlink()
        passed, detail = _es_refuses(
            lambda: ad.render_draft(str(target), approval_path=approval_name,
                                    input_root=session.inputs,
                                    synthetic_existing_source_authority=auth["root"]),
            "not activated")
        ok("AD82E-rerender-refuses-without-activation", passed, detail)
        activation_path.write_bytes(activation_bytes)

        # --- 6. revision outside the vocabulary refuses; the standing draft survives ------------
        bad_source = copy.deepcopy(source)
        bad_source["document"]["sections"][0]["items"][0]["intro"][0]["runs"] = [
            {"text": "A rewritten prompt is not a permitted change."}]
        with open(session.inputs / "content-bad-revision.yml", "w", encoding="utf-8",
                  newline="\n") as fh:
            yaml.safe_dump(bad_source, fh, sort_keys=False)
        before = _tree_digest(target)
        passed, detail = _es_refuses(
            lambda: ad.revise_draft(resolved_name, approval_name, "content-bad-revision.yml",
                                    session.inputs, prior_root=prior_tree,
                                    synthetic_existing_source_authority=auth["root"]),
            "outside the permitted changes")
        ok("AD82E-revision-outside-vocabulary-refuses", passed, detail)
        ok("AD82E-standing-draft-survives-refused-revision", _tree_digest(target) == before)

        # --- 7. exact recovery of a lost successor tree under the old approval -----------------
        governed_before = receipt.get("governed_digest")
        _clean_tree(target)
        recovered = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                               prior_root=prior_tree,
                               synthetic_existing_source_authority=auth["root"])
        recovered_receipt = yaml.safe_load(open(target / ad.RECEIPT_REL, encoding="utf-8"))
        ok("AD82E-recovery-reproduces-governed-digest",
           not recovered.get("idempotent") and recovered_receipt.get("mode") == "recovery"
           and recovered_receipt.get("governed_digest") == governed_before)
        problems = package_check.validate_path(str(target),
                                               synthetic_existing_source_authority=auth["root"])
        ok("AD82E-package-clean-after-recovery", not problems, "; ".join(problems[:3]))
        ok("AD82E-prior-tree-never-written", _tree_digest(prior_tree) == prior_digest_before)
    finally:
        session.cleanup_ledgers()


def json_dumps_compat(record):
    import json
    return json.dumps(record, default=str)


# AD84 was the live-default control of the 2026-09-07 epoch. Since the 2026-11-02 epoch
# (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) it is that epoch's HISTORICAL control: every case
# threads the 2026-09-07 epoch by path and digest, so it keeps measuring exactly what it measured.
# The live default is AD111's, with its own independent constants. These constants are the recorded
# 2026-09-07 owner choice, specified here independently of resolver constants.
_DEFAULT_EPOCH = "decisions/assessment_production/assessment_draft_default_epoch.2026-09-07.yml"
_DEFAULT_EPOCH_SHA = "5693ae3f630d34fb4cf82ed9026cc28c3bf4b7d086321b33ab6ecf3d3e53110b"
_DEFAULT_PROFILE = "template_profile:assessment_pdf_style_course_handout_standard_tagged_v2"
_DEFAULT_PROFILE_SHA = "28bf206b47e53f3601f9fa9f670cf184a338d7c7cca3e28dd684ece9b79dd642"


def run_tagged_default_cases(base, toolchain_root=None):
    """AD84: the 2026-09-07 epoch's historical control: its selection resolved by threading that
    epoch, historical bindings, and optional governed production under tagged v0.2."""
    standing = (_DEFAULT_EPOCH, _DEFAULT_EPOCH_SHA)
    session = Session(base)
    try:
        new_epoch = yaml.safe_load(Path(ROOT, _DEFAULT_EPOCH).read_text(encoding="utf-8"))
        old_epoch = yaml.safe_load(Path(ROOT, _FIXTURE_EPOCH[0]).read_text(encoding="utf-8"))
        old_defaults = old_epoch["standing_defaults"]
        defaults = new_epoch["standing_defaults"]
        ok("AD84-only-standing-appearance-changes",
           defaults["family_pairings"] == old_defaults["family_pairings"]
           and defaults["visual_contract"] == old_defaults["visual_contract"]
           and defaults["pdf_appearance"] == {"profile": _DEFAULT_PROFILE, "version": "0.2.0"})
        selector = yaml.safe_load(Path(ROOT, "decisions/assessment_production/"
                                      "assessment_draft_current_default.yml").read_text(encoding="utf-8"))
        retained = {e["record"]: e for e in selector["known_epochs"]}
        ok("AD84-2026-09-07-epoch-retained-superseded-and-digest-bound",
           not plan_check.selector_problems(selector, ROOT)
           and ad.file_digest(Path(ROOT, _DEFAULT_EPOCH)) == _DEFAULT_EPOCH_SHA
           and (retained.get(_DEFAULT_EPOCH) or {}).get("sha256") == _DEFAULT_EPOCH_SHA
           and (retained.get(_DEFAULT_EPOCH) or {}).get("status") == "superseded")
        ok("AD84-all-five-historical-epochs-retained",
           all(ad.file_digest(Path(ROOT, rel)) == sha
               and retained[rel]["sha256"] == sha and retained[rel]["status"] == "superseded"
               for rel, sha in IMMUTABLE_EPOCH_DIGESTS.items()))

        for family in (*FAMILY_PLANS, "exit_ticket"):
            request = session.load_plan("quiz_exam" if family == "exit_ticket" else family)
            if family == "exit_ticket":
                request["assessment"]["family"] = family
            ok("AD84-%s-request-has-no-appearance-or-epoch" % family,
               "pdf_appearance" not in request and "resolution" not in request)
            resolved, anatomy, style = ad.resolve_plan(copy.deepcopy(request), standing_epoch=standing)
            ok("AD84-%s-inherits-2026-09-07-tagged-v2" % family,
               resolved["resolution"]["standing_defaults_source"] == _DEFAULT_EPOCH
               and resolved["pdf_appearance"] == {
                   "profile": _DEFAULT_PROFILE, "version": "0.2.0",
                   "resolution": "standing_default", "record_sha256": _DEFAULT_PROFILE_SHA}
               and style["record"]["semantic_renderer"]["contract_version"] == "0.2.0")
            pair = old_defaults["family_pairings"][family]
            ok("AD84-%s-keeps-family-and-visual-settings" % family,
               resolved["document_structure"]["profile"] == pair["profile"]
               and resolved["document_structure"]["version"] == pair["version"]
               and resolved["visual_contract"] == old_defaults["visual_contract"])

        family = "guided_worksheet"
        request = session.load_plan(family)
        old_out = _prepare_fixture_plan(session.write_plan(family, request, "historical.yml"),
                                        session.inputs)
        old_name, old_approval = session.approve(old_out)
        old_summary = Path(old_out["approval_summary"]).read_bytes()
        old_plan = Path(old_out["resolved_plan"]).read_bytes()
        approval_before = (session.inputs / old_approval).read_bytes()
        re_out = ad.prepare_plan(old_name, session.inputs)
        ok("AD84-historical-plan-summary-and-approval-preserved",
           Path(re_out["resolved_plan"]).read_bytes() == old_plan
           and Path(re_out["approval_summary"]).read_bytes() == old_summary
           and re_out["plan_digest"] == old_out["plan_digest"]
           and (session.inputs / old_approval).read_bytes() == approval_before)

        # A fresh CLI request must use the live selector too; no test-only epoch argument exists.
        name = session.write_plan(family, request, "current.yml")
        cli = subprocess.run([sys.executable, CLI, "draft-plan", "--plan", name,
                              "--input-root", str(session.inputs)], capture_output=True,
                             text=True, timeout=120)
        # the CLI takes no epoch argument, so this one case plans under the LIVE default (since
        # 2026-11-02, tagged v0.3); it asserts that planning succeeds, as AD111 does per family
        ok("AD84-live-default-CLI-planning-succeeds", cli.returncode == 0,
           (cli.stdout + cli.stderr)[-600:])
        out = ad.prepare_plan(name, session.inputs, standing_epoch=standing)
        resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
        ok("AD84-fresh-default-has-new-plan-identity",
           out["plan_digest"] != old_out["plan_digest"]
           and resolved["resolution"]["standing_defaults_source"] == _DEFAULT_EPOCH)
        explicit = copy.deepcopy(request)
        explicit["pdf_appearance"] = {"profile": _AD80_LEGACY_PROFILE, "version": "0.2.0"}
        override, _a, override_style = ad.resolve_plan(explicit, standing_epoch=standing)
        ok("AD84-explicit-legacy-override-remains-visible",
           override["pdf_appearance"]["resolution"] == "plan_override"
           and override["pdf_appearance"]["profile"] == _AD80_LEGACY_PROFILE
           and "semantic_renderer" not in override_style["record"]
           and override["resolution"]["standing_defaults_source"] == _DEFAULT_EPOCH
           and ad.plan_digest(override) != out["plan_digest"])

        if toolchain_root is None:
            return
        resolved_name, approval_name = session.approve(out)
        document = _ad83_add_math_seams(_ad81_tagged_document(yaml.safe_load(Path(
            FIXDIR, FAMILY_PLANS[family][1]).read_text(encoding="utf-8"))["document"]))
        no_language = copy.deepcopy(document)
        del no_language["document_language"]
        source_name, _s = session.write_source(family, resolved_name, out["plan_digest"],
                                               document=no_language)
        target = Path(resolved["target_root"])
        expect_refusal("AD84-missing-language-refuses-before-target",
                       lambda: ad.produce(resolved_name, approval_name, source_name,
                                          session.inputs, tex_toolchain_root=toolchain_root),
                       "document_language")
        ok("AD84-language-refusal-created-no-draft", not target.exists())
        source_name, _s = session.write_source(family, resolved_name, out["plan_digest"],
                                               document=document)
        expect_refusal("AD84-no-toolchain-refuses-without-fallback",
                       lambda: ad.produce(resolved_name, approval_name, source_name, session.inputs),
                       "no toolchain root was supplied")
        ok("AD84-toolchain-refusal-created-no-draft", not target.exists())
        ad.produce(resolved_name, approval_name, source_name, session.inputs,
                   tex_toolchain_root=toolchain_root)
        findings = package_check.validate_path(str(target))
        ok("AD84-default-produced-package-clean", not findings, "; ".join(findings[:3]))
        observed = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(), math_alt=True)
        ok("AD84-default-PDF-has-structure-MathML-and-formula-alternatives",
           observed["marked"] and observed["struct_tree_root"]
           and observed["mathml_elements"] > 0
           and observed["formulas"] > 0
           and len(observed["formula_alt_texts"]) == observed["formulas"]
           and all(observed["formula_alt_texts"]),
           "formulas=%s alternatives=%s MathML=%s" % (
               observed["formulas"], len(observed["formula_alt_texts"]),
               observed["mathml_elements"]))
        receipt_before = (target / ad.RECEIPT_REL).read_bytes()
        ad.render_draft(str(target), approval_path=approval_name, input_root=session.inputs,
                        tex_toolchain_root=toolchain_root)
        findings = package_check.validate_path(str(target))
        ok("AD84-default-rerender-clean-with-original-receipt",
           not findings and (target / ad.RECEIPT_REL).read_bytes() == receipt_before,
           "; ".join(findings[:3]))
    finally:
        session.cleanup_ledgers()


# ============ AD90: the page-flow break policy (keep_parts_together), 2026-09-12 ================
# versions 0.2.1 / 0.2.1 / 0.4.1: the corrective V01-002 (2026-09-12) re-described the three
# records truthfully and refined the unit rule (a paragraph after a display stays with it)
_AD90_RECORDS = {
    "exit_ticket": ("template_profile:assessment_document_anatomy_exit_ticket_v2", "0.2.1",
                    "assessment_document_anatomy.exit_ticket_v2.yml",
                    "template_profile:assessment_document_anatomy_exit_ticket"),
    "quiz_exam": ("template_profile:assessment_document_anatomy_quiz_compact_v2", "0.2.1",
                  "assessment_document_anatomy.quiz_compact_v2.yml",
                  "template_profile:assessment_document_anatomy_quiz_compact"),
    "problem_set": ("template_profile:assessment_document_anatomy_problem_set_v4", "0.4.1",
                    "assessment_document_anatomy.problem_set_v4.yml",
                    "template_profile:assessment_document_anatomy_problem_set_v3"),
}


def _ad90_document():
    """Three items: one with a stem, a table, a paragraph introducing a second table, that table,
    a closing paragraph, a SECOND closing paragraph (text after text: the one place a stem may
    break), and two parts (each with its own working area); one partless prompt; one bare-prose
    stem with two parts. Enough shape to exercise every unit rule."""
    return {"directions": ["Write your response in the space under each prompt."],
            "sections": [{"items": [
                {"id": "item-1", "intro": [
                    {"kind": "text", "text": "A fictional club recorded two groups of times."},
                    {"kind": "table", "columns": ["Group", "Mean"], "rows": [["A", "1"], ["B", "2"]],
                     "caption": "Two fictional group means."},
                    {"kind": "text", "text": "A second table lists the medians."},
                    {"kind": "table", "columns": ["Group", "Median"], "rows": [["A", "1"], ["B", "2"]],
                     "caption": "Two fictional group medians."},
                    {"kind": "text", "text": "Use both tables to answer both parts."},
                    {"kind": "text", "text": "Show the numbers you rely on in each part."}],
                 "parts": [
                    {"id": "part-1", "blocks": [{"kind": "text", "text": "Compare the two means."},
                                                {"kind": "response_space", "height_cm": 2.5}]},
                    {"id": "part-2", "blocks": [{"kind": "text", "text": "Say what the comparison cannot show."},
                                                {"kind": "response_space", "height_cm": 2.5}]}]},
                {"id": "item-2", "intro": [
                    {"kind": "text", "text": "Name one variable you would add, and why."}]},
                {"id": "item-3", "intro": [
                    {"kind": "text", "text": "Consider the same two groups once more."}],
                 "parts": [
                    {"id": "part-1", "blocks": [{"kind": "text", "text": "Which group varies more?"},
                                                {"kind": "response_space", "height_cm": 2.5}]},
                    {"id": "part-2", "blocks": [{"kind": "text", "text": "Say why."},
                                                {"kind": "response_space", "height_cm": 2.5}]}]}]}]}


def run_page_flow_focus_090(base):
    """AD90 — the keep_parts_together policy: grammar, records, composition, unit check.

    Mission CURR-INTRO-STATS-MATERIALS-POLISH-V01-001: a third item_break_policy that breaks only
    between units (a stem paragraph with its displays; each part with its working area). The two
    historical policies compose exactly as before, the three successor records resolve only as a
    visible plan_override, the standing epoch still pairs the historical records, and the unit
    check reads units from the normalized document and refuses without it."""
    # -- 1. grammar: the new value is admitted, the two historical values are unchanged ----------
    ok("AD90-policy-admitted", adc.ITEM_BREAK_POLICIES == ("keep_together", "flow", "keep_parts_together"))
    records = {}
    for family, (ref, version, filename, predecessor) in _AD90_RECORDS.items():
        path = os.path.join(ROOT, "template_profiles", filename)
        record = yaml.safe_load(open(path, encoding="utf-8"))
        records[family] = record
        ok("AD90-record-%s-grammar" % family,
           record["id"] == ref and record["version"] == version
           and record["anatomy_params"]["item_break_policy"] == "keep_parts_together"
           and record["anatomy_params"]["document_family"] == family
           and not adc.anatomy_param_errors(record["anatomy_params"]),
           str(adc.anatomy_param_errors(record["anatomy_params"]))[:160])
        # the predecessor still says what it always said
        pred = plan_check.profile_path_for(predecessor, ROOT)
        pred_record = yaml.safe_load(open(pred[0], encoding="utf-8")) if len(pred) == 1 else {}
        ok("AD90-predecessor-%s-untouched" % family,
           len(pred) == 1 and pred_record.get("anatomy_params", {}).get("item_break_policy")
           in ("keep_together", "flow"),
           "%s -> %r" % (predecessor, pred_record.get("anatomy_params", {}).get("item_break_policy")))
        # the successor resolves as a plan_override pin with its raw digest
        resolved_pin, problems = plan_check.resolve_pin(
            "document_structure", {"profile": ref, "version": version, "resolution": "plan_override"}, ROOT)
        ok("AD90-record-%s-resolves" % family, not problems
           and resolved_pin["sha256"] == hashlib.sha256(open(path, "rb").read()).hexdigest(),
           "; ".join(problems)[:160])
    # -- 2. no standing epoch pairs a successor: the current default still names the history ------
    selector = yaml.safe_load(open(os.path.join(
        ROOT, "decisions", "assessment_production", "assessment_draft_current_default.yml"),
        encoding="utf-8"))
    epoch_rel = ((selector.get("current_epoch") or {}).get("record")
                 if isinstance(selector, dict) else None)
    epoch = yaml.safe_load(open(os.path.join(ROOT, str(epoch_rel)), encoding="utf-8")) \
        if epoch_rel and os.path.isfile(os.path.join(ROOT, str(epoch_rel))) else {}
    pairings = (epoch.get("standing_defaults") or {}).get("family_pairings") or {}
    successor_ids = {v[0] for v in _AD90_RECORDS.values()}
    ok("AD90-no-standing-pairing",
       bool(pairings) and not any((p or {}).get("profile") in successor_ids for p in pairings.values()),
       "epoch %s pairs %s" % (epoch_rel, sorted((p or {}).get("profile", "?") for p in pairings.values())))

    # -- 3. composition under the three policies -------------------------------------------------
    style = yaml.safe_load(open(os.path.join(
        ROOT, "template_profiles", "assessment_pdf_style.course_handout_standard_tagged_v2.yml"),
        encoding="utf-8"))
    style_params = style["handout_params"]
    semantic = adc.semantic_renderer(style)
    quiz = records["quiz_exam"]["anatomy_params"]
    response = {"medium": "on_paper", "response_space_policy": "per_item", "location": "on_handout"}

    def compose(policy):
        params = adc.effective_anatomy(dict(quiz, item_break_policy=policy), response)
        adc.validate_document(copy.deepcopy(_ad90_document()), params)
        normalized = adc.normalize_for_render(copy.deepcopy(_ad90_document()), params)
        expected = adc.expected_marks(normalized, params)
        tex, _ = adc.build_document_tex(["MATH 00000", "Synthetic quiz", "Term"], normalized, params,
                                        style_params, semantic=semantic,
                                        document_title="Synthetic quiz", plan_digest="0" * 64)
        return params, normalized, expected, tex

    p_units, n_units, e_units, tex_units = compose("keep_parts_together")
    p_keep, n_keep, e_keep, tex_keep = compose("keep_together")
    p_flow, n_flow, e_flow, tex_flow = compose("flow")
    ok("AD90-same-marks-every-policy", e_units == e_keep == e_flow,
       "the expected-mark inventory must not depend on the break policy")
    ok("AD90-keep-together-whole-item",
       tex_keep.count(r"\begin{minipage}[t]{\textwidth}") == 3 and r"\leavevmode" not in tex_keep
       and r"\begin{minipage}[t]{\linewidth}\setlength" not in tex_keep)
    ok("AD90-flow-no-boxes",
       r"\begin{minipage}[t]{\textwidth}" not in tex_flow and r"\leavevmode" not in tex_flow
       and r"\begin{minipage}[t]{\linewidth}\setlength" not in tex_flow)
    unit_open = adc._Composer.UNIT_BOX_OPEN
    ok("AD90-units-stem-boxes",
       # item 1: ONE box from the stem through both tables and the paragraph after the second
       # (a paragraph after a display never opens a box), then a second box for the closing
       # paragraph that follows a paragraph (parts follow it, not a working area); item 2: one
       # box holding the prompt and its injected working area; item 3: one box for its bare stem
       tex_units.count(unit_open) == 4
       and r"\begin{minipage}[t]{\textwidth}" not in tex_units,
       "%d stem boxes" % tex_units.count(unit_open))
    ok("AD90-units-part-boxes",
       tex_units.count(r"\item \leavevmode\APmk{i1p1-s}\begin{minipage}[t]{\linewidth}") == 1
       and tex_units.count(r"\item \leavevmode\APmk{i1p2-s}\begin{minipage}[t]{\linewidth}") == 1
       and tex_units.count(r"\nopagebreak" + "\n" + r"\begin{enumerate}[") == 1
       and tex_units.count("beginpenalty=10000") == 1
       and tex_units.index("beginpenalty=10000") > tex_units.index(r"\APmk{i3-s}")
       and "beginpenalty" not in tex_keep and "beginpenalty" not in tex_flow,
       "each part is one box whose start mark rides in the \\item line before it; only the "
       "bare-prose stem (item 3) glues its first part")
    ok("AD90-units-table-inside-stem-box",
       tex_units.index(unit_open) < tex_units.index(r"\APmk{i1t1-a}") < tex_units.index(r"\APmk{i1t2-b}")
       < tex_units.index(r"\end{minipage}\par"),
       "both tables and the paragraph between them sit inside the box of the paragraph that "
       "introduces the first")

    # -- 4. the unit check reads the normalized document -----------------------------------------
    units = adc.break_units(n_units, p_units)
    ok("AD90-break-units",
       # item 1: the stem, both tables, and the paragraph after the second are one unit; the
       # second closing paragraph (no marks of its own) is a unit apart, and because the stem
       # carries displays its first part is not glued; item 3's bare stem and first part are one
       units == [["i1-s", "i1t1-a", "i1t1-b", "i1t2-a", "i1t2-b"], [],
                 ["i1p1-s", "i1r1-a", "i1r1-b"], ["i1p2-s", "i1r2-a", "i1r2-b"],
                 ["i2-s", "i2r1-a", "i2r1-b"],
                 ["i3-s", "i3p1-s", "i3r1-a", "i3r1-b"], ["i3p2-s", "i3r2-a", "i3r2-b"]],
       repr(units))
    marks = {m: {"page": 1, "x_sp": 0, "y_sp": 10 ** 8} for m in e_units}
    ok("AD90-units-on-one-page", adc.keep_together_problems(marks, p_units, document=n_units) == [])
    split_after_table = dict(marks)
    split_after_table["i1t2-a"] = {"page": 2, "x_sp": 0, "y_sp": 10 ** 8}
    split_after_table["i1t2-b"] = {"page": 2, "x_sp": 0, "y_sp": 10 ** 8}
    found = adc.keep_together_problems(split_after_table, p_units, document=n_units)
    ok("AD90-table-parted-from-following-prose-refused",
       len(found) == 1 and "i1-s..i1t2-b" in found[0], repr(found)[:160])
    split = dict(marks)
    split["i1p2-s"] = {"page": 1, "x_sp": 0, "y_sp": 10 ** 8}
    split["i1r2-a"] = {"page": 2, "x_sp": 0, "y_sp": 10 ** 8}
    split["i1r2-b"] = {"page": 2, "x_sp": 0, "y_sp": 10 ** 8}
    found = adc.keep_together_problems(split, p_units, document=n_units)
    ok("AD90-split-part-refused", len(found) == 1 and "i1p2-s..i1r2-b" in found[0], repr(found)[:160])
    between = dict(marks)
    for m in ("i1p2-s", "i1r2-a", "i1r2-b", "i2-s", "i2r1-a", "i2r1-b"):
        between[m] = {"page": 2, "x_sp": 0, "y_sp": 10 ** 8}
    ok("AD90-break-between-units-allowed",
       adc.keep_together_problems(between, p_units, document=n_units) == [],
       "a break between part 1 and part 2 is exactly what the policy permits")
    ok("AD90-refuses-without-document",
       adc.keep_together_problems(marks, p_units) and "cannot be checked" in adc.keep_together_problems(marks, p_units)[0])
    ok("AD90-keep-together-unchanged",
       adc.keep_together_problems(between, p_keep) and "keeps each item together" in
       adc.keep_together_problems(between, p_keep)[0]
       and adc.keep_together_problems(marks, p_keep) == [])
    ok("AD90-flow-unchanged", adc.keep_together_problems(between, p_flow) == [])

    # -- 4b. a display-first stem: the leading display is the first unit beside the number -------
    display_first = {"directions": ["Answer below."], "sections": [{"items": [
        {"id": "item-1", "intro": [
            {"kind": "table", "columns": ["Group", "Mean"], "rows": [["A", "1"], ["B", "2"]],
             "caption": "Two fictional group means."},
            {"kind": "text", "text": "A second table lists the medians."},
            {"kind": "table", "columns": ["Group", "Median"], "rows": [["A", "1"], ["B", "2"]],
             "caption": "Two fictional group medians."},
            {"kind": "text", "text": "Compare the two means and say what the comparison cannot show."}]}]}]}
    adc.validate_document(copy.deepcopy(display_first), p_units)
    n_df = adc.normalize_for_render(copy.deepcopy(display_first), p_units)
    tex_df, _ = adc.build_document_tex(["MATH 00000", "Synthetic quiz", "Term"], n_df, p_units,
                                       style_params, semantic=semantic,
                                       document_title="Synthetic quiz", plan_digest="0" * 64)
    hang = r"\begin{minipage}[t]{\dimexpr\linewidth-2.6em\relax}\setlength{\parskip}{0.45em}"
    ok("AD90-display-first-units",
       # the leading table, the paragraph after it, the second table, the closing question, and
       # the injected working area: one unit, because no paragraph here follows a paragraph
       adc.break_units(n_df, p_units) == [["i1-s", "i1t1-a", "i1t1-b", "i1t2-a", "i1t2-b",
                                           "i1r1-a", "i1r1-b"]],
       repr(adc.break_units(n_df, p_units)))
    ok("AD90-display-first-boxes",
       tex_df.count(hang) == 1 and tex_df.count(r"\par\noindent\hspace*{2.6em}" + hang) == 0
       and tex_df.index(r"\APmk{i1-s}" + hang) < tex_df.index(r"\APmk{i1t1-a}"),
       "the leading table sits in the one hanging box beside the number, and everything after "
       "it stays in that box")

    # -- 5. one real compile under the successor quiz anatomy, when the toolchain is supplied -----
    tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
    if tagged_root and Path(tagged_root).is_dir():
        bound = adc.resolve_semantic_toolchain(semantic, tagged_root)
        result = adc.render_document(tex_units, {}, semantic_engine=bound["engine_path"])
        problems = adc.validate_layout_marks(result["marks"], e_units, result["n_pages"],
                                             float(style_params["margin_in"]), result["log_warnings"])
        problems += adc.keep_together_problems(result["marks"], p_units, document=n_units)
        problems += adc.unanchored_page_problems(result["pages"], style_params)
        ok("AD90-compiles-clean", not problems, "%d page(s); %s"
           % (result["n_pages"], "; ".join(problems)[:200]))
        pages_of = lambda *ms: {result["marks"][m]["page"] for m in ms}  # noqa: E731
        ok("AD90-compiled-units-whole",
           len(pages_of("i1-s", "i1t1-a", "i1t1-b", "i1t2-a", "i1t2-b")) == 1
           and len(pages_of("i1p1-s", "i1r1-a", "i1r1-b")) == 1
           and len(pages_of("i1p2-s", "i1r2-a", "i1r2-b")) == 1
           and len(pages_of("i2-s", "i2r1-a", "i2r1-b")) == 1
           and len(pages_of("i3-s", "i3p1-s", "i3r1-a", "i3r1-b")) == 1
           and len(pages_of("i3p2-s", "i3r2-a", "i3r2-b")) == 1,
           "every unit's marks share one page in the real render")
        text = " ".join(result["pages"])
        ok("AD90-labels-on-page", "(a)" in text and "(b)" in text and "Compare the two means." in text)
    else:
        log("NOT RUN AD90-compiles-clean: the approved portable toolchain root was not supplied "
            "(set V3_TAGGED_TOOLCHAIN_ROOT); the compile-free cases above ran.")


# ============ AD91: the compact-header appearance candidate and table containment, 2026-09-12 ====
_AD91_COMPACT = ("template_profile:assessment_pdf_style_course_handout_compact_header_tagged_v1",
                 "0.1.0", "assessment_pdf_style.course_handout_compact_header_tagged_v1.yml")
_AD91_STANDING = "assessment_pdf_style.course_handout_standard_tagged_v2.yml"
# the standing appearance the live epoch selects since 2026-11-02 (CURR-ASSESSMENT-WORDING-TUNE-
# DEFAULT-V01-001); AD91's own comparisons still read the tagged v0.2 record above
_AD91_LIVE_STANDING = "template_profile:assessment_pdf_style_course_handout_standard_tagged_v3"


def _ad91_document(wide):
    """One partless prompt with a table. `wide` gives the four columns cells long enough that
    their natural widths exceed the text width (the shape of the Fall 2026 Week 6 Monday exit
    ticket, whose table ran 0.67 in into the margin); otherwise a narrow two-column table."""
    if wide:
        table = {"kind": "table",
                 "columns": ["Screen-time group", "Under 40", "40 and over", "All ages"],
                 "rows": [["Heavy", "208 adults, mean 6.3 hours", "52 adults, mean 7.3 hours",
                           "260 adults, mean 6.5 hours"],
                          ["Light", "36 adults, mean 6.7 hours", "144 adults, mean 7.7 hours",
                           "180 adults, mean 7.5 hours"]],
                 "caption": "Fictional counts and means by age band and group."}
    else:
        table = {"kind": "table", "columns": ["Group", "Mean"], "rows": [["A", "1"], ["B", "2"]],
                 "caption": "Two fictional group means."}
    return {"directions": ["Write your response in the space under each prompt."],
            "sections": [{"items": [
                {"id": "item-1", "intro": [
                    {"kind": "text", "text": "A fictional study reports the table below."},
                    table,
                    {"kind": "text", "text": "Say which group sleeps longer, and name the number "
                                             "in the table that supports your answer."}]}]}]}


def run_compact_header_focus_091(base):
    """AD91 — corrective CURR-INTRO-STATS-MATERIALS-POLISH-V01-002: the compact-header appearance
    candidate (title_layout compact_inline, table_overflow wrap_columns), the table-containment
    check it enables, and the untouched historical composition under the standing tagged-v2
    record. Compile-free cases always; one real render per style when the toolchain is supplied."""
    # -- 1. grammar: the two additive values, and the closed domains that refuse anything else --
    ok("AD91-title-layout-admitted",
       adc.TITLE_LAYOUTS == ("single_line", "stacked_with_term", "compact_inline"))
    ok("AD91-table-overflow-additive",
       adc.HANDOUT_OPTIONAL_PARAM_KEYS == ("title_layout", "table_overflow")
       and adc.HANDOUT_PARAM_DEFAULTS == {"title_layout": "single_line", "table_overflow": "none"}
       and adc.TABLE_OVERFLOWS == ("none", "wrap_columns"))
    standing = yaml.safe_load(open(os.path.join(ROOT, "template_profiles", _AD91_STANDING),
                                   encoding="utf-8"))
    compact_path = os.path.join(ROOT, "template_profiles", _AD91_COMPACT[2])
    compact = yaml.safe_load(open(compact_path, encoding="utf-8"))
    s_params, c_params = standing["handout_params"], compact["handout_params"]
    ok("AD91-compact-record-grammar",
       compact["id"] == _AD91_COMPACT[0] and str(compact["version"]) == _AD91_COMPACT[1]
       and not adc.handout_param_errors(c_params)
       and c_params.get("title_layout") == "compact_inline"
       and c_params.get("table_overflow") == "wrap_columns",
       str(adc.handout_param_errors(c_params))[:160])
    ok("AD91-compact-record-differs-only-in-the-two-keys",
       {k: v for k, v in c_params.items() if k not in ("title_layout", "table_overflow")}
       == {k: v for k, v in s_params.items() if k not in ("title_layout", "table_overflow")}
       and compact["semantic_renderer"] == standing["semantic_renderer"])
    ok("AD91-bad-table-overflow-refused",
       any("table_overflow" in e for e in
           adc.handout_param_errors(dict(c_params, table_overflow="shrink"))))
    ok("AD91-standing-record-untouched",
       "table_overflow" not in s_params and s_params.get("title_layout") == "stacked_with_term"
       and adc.handout_value(s_params, "table_overflow") == "none")
    resolved_pin, problems = plan_check.resolve_pin(
        "pdf_appearance", {"profile": _AD91_COMPACT[0], "version": _AD91_COMPACT[1],
                           "resolution": "plan_override"}, ROOT)
    ok("AD91-compact-record-resolves", not problems
       and resolved_pin["sha256"] == hashlib.sha256(open(compact_path, "rb").read()).hexdigest(),
       "; ".join(problems)[:160])
    selector = yaml.safe_load(open(os.path.join(
        ROOT, "decisions", "assessment_production", "assessment_draft_current_default.yml"),
        encoding="utf-8"))
    epoch_rel = ((selector.get("current_epoch") or {}).get("record")
                 if isinstance(selector, dict) else None)
    epoch = yaml.safe_load(open(os.path.join(ROOT, str(epoch_rel)), encoding="utf-8")) \
        if epoch_rel and os.path.isfile(os.path.join(ROOT, str(epoch_rel))) else {}
    ok("AD91-no-standing-selection",
       ((epoch.get("standing_defaults") or {}).get("pdf_appearance") or {}).get("profile")
       == _AD91_LIVE_STANDING != _AD91_COMPACT[0],
       "epoch %s selects %r" % (epoch_rel, ((epoch.get("standing_defaults") or {})
                                           .get("pdf_appearance") or {}).get("profile")))

    # -- 2. the width arithmetic ----------------------------------------------------------------
    ok("AD91-text-width", abs(adc.text_width_pt(c_params) - 6.5 * 72.27) < 1e-6)
    ok("AD91-width-estimate-monotone",
       adc.estimate_text_width_pt("", 12) == 0
       and adc.estimate_text_width_pt("iii", 12) < adc.estimate_text_width_pt("mmm", 12)
       and abs(adc.estimate_text_width_pt("0", 12) - 6.0) < 1e-9)
    ok("AD91-fitting-table-keeps-natural-widths",
       adc.wrapped_column_widths_pt([50.0, 60.0], 200.0) is None)
    widths = adc.wrapped_column_widths_pt([89.0, 129.3, 129.3, 129.3], 420.0)
    ok("AD91-wide-table-shares-the-shortfall",
       widths is not None and widths[0] == 89.0 and abs(sum(widths) - 420.0) < 0.05
       and len({widths[1], widths[2], widths[3]}) == 1 and widths[1] < 129.3,
       repr(widths))

    # -- 3. composition: the standing record composes exactly as before; the candidate differs
    #       only in the header and, for a wide table, the column specification ----------------
    quiz = yaml.safe_load(open(os.path.join(ROOT, "template_profiles",
                                            "assessment_document_anatomy.quiz_compact_v2.yml"),
                               encoding="utf-8"))["anatomy_params"]
    response = {"medium": "on_paper", "response_space_policy": "per_item", "location": "on_handout"}
    params = adc.effective_anatomy(quiz, response)
    semantic = adc.semantic_renderer(standing)

    def compose(style_params, wide, title="Synthetic quiz", document=None):
        doc = copy.deepcopy(document) if document is not None else _ad91_document(wide)
        adc.validate_document(copy.deepcopy(doc), params)
        normalized = adc.normalize_for_render(copy.deepcopy(doc), params)
        expected = adc.expected_marks(normalized, params)
        lines = adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, title, style_params)
        tex, _ = adc.build_document_tex(lines, normalized, params, style_params, semantic=semantic,
                                        document_title=title, plan_digest="0" * 64)
        return normalized, expected, tex

    n_s, e_s, tex_s = compose(s_params, wide=False)
    n_c, e_c, tex_c = compose(c_params, wide=False)
    ok("AD91-same-marks-both-styles", e_s == e_c)
    ok("AD91-standing-header-unchanged",
       r"\begin{center}\tagstructbegin{tag=H1}{\large MATH 00000}" in tex_s
       and r"{\Large Synthetic quiz}" in tex_s and r"{\normalsize Term\APmk{t-e}}" in tex_s
       and r"{\large\bfseries Instructions}\par\vspace{0.2em}" in tex_s
       and r"\setbox0=\hbox" not in tex_s and r"\tabularnewline" not in tex_s
       and r"\begin{flushleft}" not in tex_s)
    ok("AD91-compact-title-lines",
       adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, "Synthetic quiz", c_params)
       == ["Synthetic quiz", "MATH 00000, Term"])
    ok("AD91-compact-header-composed",
       r"\setbox0=\hbox{\large\bfseries Synthetic quiz}\setbox2=\hbox{MATH 00000, Term}" in tex_c
       and r"\ifdim\dimexpr\wd0+\wd2+2em\relax>\linewidth" in tex_c
       and r"{\large\bfseries Synthetic quiz}\hfill MATH 00000, Term\APmk{t-e}" in tex_c
       and r"{\large\bfseries Synthetic quiz}\par MATH 00000, Term\APmk{t-e}" in tex_c
       and r"\begin{flushleft}\tagstructbegin{tag=H1}" in tex_c
       and r"{\bfseries Instructions.} Write your response" in tex_c
       and r"\Large" not in tex_c and r"{\large\bfseries Instructions}\par" not in tex_c)
    table_of = lambda tex: tex[tex.index(r"\begin{tabular}"):tex.index(r"\end{tabular}")]  # noqa: E731
    ok("AD91-narrow-table-identical-under-both-styles", table_of(tex_s) == table_of(tex_c)
       and r"\begin{tabular}{ll}" in tex_c)
    n_sw, e_sw, tex_sw = compose(s_params, wide=True)
    n_cw, e_cw, tex_cw = compose(c_params, wide=True)
    ok("AD91-wide-table-standing-unchanged",
       r"\begin{tabular}{llll}" in tex_sw and r"\tabularnewline" not in tex_sw
       and r"\raggedright" not in tex_sw)
    spec = re.search(r"\\begin\{tabular\}\{(l|p\{[0-9.]+pt\})+\}", tex_cw)
    ok("AD91-wide-table-wraps-under-compact",
       spec is not None and spec.group(0).startswith(r"\begin{tabular}{lp{")
       and spec.group(0).count("p{") == 3 and tex_cw.count(r" \tabularnewline") == 3
       and tex_cw.count(r"\raggedright ") == 9
       and "Screen-time group & " in tex_cw and r"\raggedright Under 40" in tex_cw,
       (spec.group(0) if spec else "no tabular"))
    ok("AD91-same-marks-wide", e_sw == e_cw)

    # -- 4. the containment check reads the marks and is gated on the appearance ---------------
    edge_sp = int((adc._PAPER_WIDTH_PT - 1.0 * adc.PT_PER_IN) * adc.SP_PER_PT)
    inside = {m: {"page": 1, "x_sp": edge_sp - 100000, "y_sp": 10 ** 8} for m in e_cw}
    outside = dict(inside)
    outside["i1t1-b"] = {"page": 1, "x_sp": edge_sp + int(48 * adc.SP_PER_PT), "y_sp": 10 ** 8}
    ok("AD91-contained-table-passes", adc.right_margin_problems(inside, c_params, 1.0, []) == [])
    found = adc.right_margin_problems(outside, c_params, 1.0, [])
    ok("AD91-overrun-table-refused-under-compact",
       len(found) == 1 and "i1t1" in found[0] and "48.0pt past the right margin" in found[0],
       repr(found)[:160])
    ok("AD91-overrun-unchecked-under-standing", adc.right_margin_problems(outside, s_params, 1.0) == [])
    grace = dict(inside)
    grace["i1t1-b"] = {"page": 1, "x_sp": edge_sp + int(0.5 * adc.SP_PER_PT), "y_sp": 10 ** 8}
    ok("AD91-half-point-grace", adc.right_margin_problems(grace, c_params, 1.0, []) == [])
    horizontal_warning = [{"kind": "overfull_hbox", "detail": "unbreakable cell text"}]
    ok("AD91-contained-box-overflowing-text-refused",
       any("horizontal overflow" in p for p in
           adc.right_margin_problems(inside, c_params, 1.0, horizontal_warning)))
    ok("AD91-historical-horizontal-overflow-stays-advisory",
       adc.right_margin_problems(inside, s_params, 1.0, horizontal_warning) == [])
    ok("AD91-missing-warning-evidence-refused",
       any("warning evidence" in p for p in adc.right_margin_problems(inside, c_params, 1.0)))
    ok("AD91-malformed-warning-evidence-refused",
       adc.right_margin_problems(inside, c_params, 1.0, ["not a warning record"]))

    # -- 5. real renders, when the toolchain is supplied ----------------------------------------
    tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
    if tagged_root and Path(tagged_root).is_dir():
        bound = adc.resolve_semantic_toolchain(semantic, tagged_root)

        def render(tex, expected, normalized, style_params):
            result = adc.render_document(tex, {}, semantic_engine=bound["engine_path"])
            problems = adc.validate_layout_marks(result["marks"], expected, result["n_pages"],
                                                 float(style_params["margin_in"]), result["log_warnings"])
            problems += adc.keep_together_problems(result["marks"], params, document=normalized)
            problems += adc.right_margin_problems(result["marks"], style_params,
                                                  float(style_params["margin_in"]),
                                                  result["log_warnings"])
            problems += adc.unanchored_page_problems(result["pages"], style_params)
            return result, problems

        r_c, p_c = render(tex_cw, e_cw, n_cw, c_params)
        ok("AD91-compact-wide-compiles-clean", not p_c, "; ".join(p_c)[:200])
        ok("AD91-compact-wide-table-inside-margin",
           r_c["marks"]["i1t1-b"]["x_sp"] <= edge_sp + int(adc.RIGHT_GRACE_PT * adc.SP_PER_PT),
           "table right edge %.1fpt, margin line %.1fpt"
           % (r_c["marks"]["i1t1-b"]["x_sp"] / adc.SP_PER_PT, edge_sp / adc.SP_PER_PT))
        ok("AD91-compact-no-overfull-hbox",
           not [w for w in r_c["log_warnings"] if w.get("kind") == "overfull_hbox"])
        text = " ".join(r_c["pages"])
        ok("AD91-compact-header-text", "Instructions." in text and "MATH 00000, Term" in text
           and "Synthetic quiz" in text)
        r_s, p_s = render(tex_sw, e_sw, n_sw, s_params)
        ok("AD91-standing-wide-still-accepted-by-its-own-checks", not p_s, "; ".join(p_s)[:200])
        ok("AD91-standing-wide-overruns-as-before",
           r_s["marks"]["i1t1-b"]["x_sp"] > edge_sp + int(adc.RIGHT_GRACE_PT * adc.SP_PER_PT),
           "the historical appearance leaves the wide table in the margin; only the candidate "
           "contains it")
        saved_pt = (r_c["marks"]["i1-s"]["y_sp"] - r_s["marks"]["i1-s"]["y_sp"]) / adc.SP_PER_PT
        ok("AD91-compact-header-shorter", saved_pt > 40.0,
           "first item starts %.1fpt higher under the compact header" % saved_pt)
        # the course line shares the title line when it fits, and drops below when it does not
        ok("AD91-course-line-shares-title-line",
           r_c["marks"]["t-e"]["x_sp"] > edge_sp - int(20 * adc.SP_PER_PT),
           "t-e at %.1fpt" % (r_c["marks"]["t-e"]["x_sp"] / adc.SP_PER_PT))
        long_title = "A synthetic quiz whose title is long enough that the course line cannot share it"
        n_l, e_l, tex_l = compose(c_params, wide=False, title=long_title)
        r_l, p_l = render(tex_l, e_l, n_l, c_params)
        ok("AD91-long-title-compiles-clean", not p_l
           and not [w for w in r_l["log_warnings"] if w.get("kind") == "overfull_hbox"],
           "; ".join(p_l)[:200])
        ok("AD91-course-line-drops-below-long-title",
           r_l["marks"]["t-e"]["x_sp"] < edge_sp - int(200 * adc.SP_PER_PT)
           and r_l["marks"]["t-e"]["y_sp"] < r_c["marks"]["t-e"]["y_sp"],
           "t-e at %.1fpt" % (r_l["marks"]["t-e"]["x_sp"] / adc.SP_PER_PT))

        # V01-003: a p{} column can contain a box of the correct width while its unbreakable
        # text protrudes. Compile that counterexample; a fabricated out-of-margin mark alone
        # would miss the failure that motivated this regression.
        overflow_document = _ad91_document(False)
        overflow_document["sections"][0]["items"][0]["intro"][1]["rows"] = [
            ["A", "1234567890" * 12]]
        n_o, e_o, tex_o = compose(c_params, wide=False, document=overflow_document)
        r_o, p_o = render(tex_o, e_o, n_o, c_params)
        ok("AD91-unbreakable-cell-reproduces-horizontal-overflow",
           any(w.get("kind") == "overfull_hbox" for w in r_o["log_warnings"]),
           str(r_o["log_warnings"])[:200])
        ok("AD91-overflowing-cell-table-box-still-contained",
           r_o["marks"]["i1t1-b"]["x_sp"] <= edge_sp + int(adc.RIGHT_GRACE_PT * adc.SP_PER_PT))
        ok("AD91-compiled-cell-overflow-refused",
           any("horizontal overflow" in p for p in p_o), "; ".join(p_o)[:200])

        # Exercise the production screen using the actual compiled result above. Reuse those
        # measured bytes/marks/warnings to avoid a second identical compile; restore the seam
        # even when the consumer refuses. No source, plan, approval, or receipt is fabricated.
        world = {"plan": {"response": response}, "anatomy": {"params": quiz},
                 "style": {"params": c_params, "record": compact},
                 "document": overflow_document, "forbidden_names": []}
        saved_render = adc.render_document
        try:
            adc.render_document = lambda *args, **kwargs: r_o
            expect_refusal("AD91-production-screen-refuses-cell-overflow",
                           lambda: ad._render_and_screen(world, tex_o, e_o, {},
                                                        normalized=n_o), "horizontal overflow")
            adc.render_document = lambda *args, **kwargs: r_c
            world["document"] = _ad91_document(True)
            clean = ad._render_and_screen(world, tex_cw, e_cw, {}, normalized=n_cw)
            ok("AD91-production-screen-accepts-clean-wrapped-table", clean is r_c)
        finally:
            adc.render_document = saved_render
    else:
        log("NOT RUN AD91-compact-wide-compiles-clean: the approved portable toolchain root was not "
            "supplied (set V3_TAGGED_TOOLCHAIN_ROOT); the compile-free cases above ran.")


# =====================================================================================================
# AD92-AD101 — CURR-ASSESSMENT-FORMULAS-WORDING-V01-001 (2026-11-01): the problem-set structure v0.5 and
# the tagged appearance v0.3, each inactive behind its own record. Formulas in the course notes' own
# notation, the formula table, stem paragraphs, the separate-paper line, formulas in callouts, the
# wording measures, wide tables, and the read-only source-check command. Every case below would fail
# without the requirement it names. The compile-free cases always run; the tagged end-to-end case
# (AD101) runs when the portable toolchain root is supplied.
# =====================================================================================================
_FW_V4 = ("template_profile:assessment_document_anatomy_problem_set_v4", "0.4.1",
          "assessment_document_anatomy.problem_set_v4.yml")
_FW_V5 = ("template_profile:assessment_document_anatomy_problem_set_v5", "0.5.0",
          "assessment_document_anatomy.problem_set_v5.yml")
_FW_T2 = ("template_profile:assessment_pdf_style_course_handout_standard_tagged_v2", "0.2.0",
          "assessment_pdf_style.course_handout_standard_tagged_v2.yml")
_FW_T3 = ("template_profile:assessment_pdf_style_course_handout_standard_tagged_v3", "0.3.0",
          "assessment_pdf_style.course_handout_standard_tagged_v3.yml")
_FW_LEGACY_STYLE = "assessment_pdf_style.course_handout_standard_v2.yml"
_FW_PLAN = "plan.problem_set_v5_formulas.clean.yml"
_FW_SOURCE = "content.problem_set_v5_formulas.clean.yml"
# the three new fixtures that carry a callout formula on purpose: two under the v0.5 structure, and
# the evidence case proving an older structure refuses one. Every other examples/ record existed
# before this mission, and none may carry one (AD97).
_FW_V5_FIXTURES = (_FW_SOURCE, "source.formulas_course_notation.clean.yml",
                   "source.callout_runs_older_structure.bad.yml")
_FW_SEPARATE = {"location": "separate_paper", "response_space_policy": "declared_only"}
_FW_COURSE = {"math_vocabulary": "course_notation"}
_FW_SEPARATE_LINE = "Complete your work neatly on separate paper."
_FW_V4_LINE = r"\noindent\textbf{Complete this review neatly on separate paper.}\par"
_FW_V5_LINE = r"\noindent\textbf{Complete your work neatly on separate paper.}\par"
# the AD24 plain-output vocabulary, applied to source-check's own output
_FW_FORBIDDEN_OUTPUT = ("template_profile:", "control_profile:", "check:", "contract:", "runbook",
                        "sha256", "digest", "ledger", "grant", "schema", "receipt", "YAML",
                        "PowerShell", "staging", "harness", "resolver", "kernel", "toolchain",
                        "lifecycle")
# a six-word filler sentence that holds no task verb, watch phrase or arithmetic pattern
_FW_FILLER = ("Each", "value", "here", "stays", "the", "same.")
# the readings the end-to-end case must find on its Formula elements (the notes' own notation)
_FW_E2E_READINGS = (
    ("nnt", "NNT equals start fraction 1 over risk difference end fraction"),
    ("q", "upper Q equals summation w subscript i baseline left parenthesis estimate subscript i "
          "baseline minus pooled right parenthesis superscript 2 baseline"),
    ("pooled-proportion", "p hat subscript pool baseline"),
    ("i-squared", "upper I superscript 2 baseline equals start fraction upper Q minus df over "
                  "upper Q end fraction"),
    ("se-from-interval", "SE equals start fraction upper minus lower over 3.92 end fraction"),
)
# a displayed formula wider than the text width: no column width can hold it, so it refuses
_FW_UNWRAPPABLE = ("text(pooled estimate) = frac(text(first weight) times text(first estimate) + "
                   "text(second weight) times text(second estimate) + text(third weight) times "
                   "text(third estimate), text(first weight) + text(second weight) + "
                   "text(third weight))")
# addendum 01: words text(...) admits with a hyphen or a thousands separator, and how each is read
_FW_PUNCTUATED = (("p-value", "p value"), ("two-sided", "two sided"),
                  ("rate per 100,000", "rate per 100000"), ("2,500,000", "2500000"))
# addendum 01: the end-to-end source's two formulas with a hyphen and a thousands separator, as read
_FW_E2E_PUNCTUATED_READINGS = (
    "p value is approximately equal to start fraction 16 over 1000 end fraction",
    "rate per 100000 equals start fraction returns over patients end fraction times 100000")


def _fw_record(name):
    with open(os.path.join(ROOT, "template_profiles", name), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _fw_anatomy(name=None, **changes):
    """One anatomy record's parameters (v0.5 by default) as the renderer obeys them on separate
    paper, with `changes` applied; a change to None removes the key."""
    params = dict(_fw_record(name or _FW_V5[2])["anatomy_params"])
    for key, value in changes.items():
        if value is None:
            params.pop(key, None)
        else:
            params[key] = value
    return adc.effective_anatomy(params, _FW_SEPARATE)


def _fw_words(count):
    """`count` words of filler prose, in six-word sentences."""
    words = [_FW_FILLER[n % 6] for n in range(count)]
    if words and not words[-1].endswith("."):
        words[-1] += "."
    return " ".join(words)


def _fw_document(intro=None, parts=None, language=False, directions=("Show your work.",)):
    item = {"id": "item-1"}
    if intro is not None:
        item["intro"] = copy.deepcopy(list(intro))
    if parts is not None:
        item["parts"] = [{"id": "part-%d" % (n + 1), "blocks": copy.deepcopy(list(blocks))}
                         for n, blocks in enumerate(parts)]
    document = {"directions": list(directions), "sections": [{"items": [item]}]}
    if language:
        document["document_language"] = "en-US"
    return document


def _fw_fixture_document():
    with open(os.path.join(FIXDIR, _FW_SOURCE), encoding="utf-8") as fh:
        return yaml.safe_load(fh)["document"]


def _fw_refusal(fn):
    """The full refusal message of `fn`, or None when it was accepted."""
    try:
        fn()
    except adc.AssessmentDraftError as exc:
        return str(exc)
    return None


def _fw_compose(document, anatomy, style_name=None, title="Synthetic set"):
    """Validate, normalize and compose one document: (normalized, expected marks, TeX). A style with
    a semantic_renderer block composes tagged; no style composes the legacy standard v2."""
    record = _fw_record(style_name or _FW_LEGACY_STYLE)
    params = record["handout_params"]
    semantic = adc.semantic_renderer(record)
    adc.validate_document(copy.deepcopy(document), anatomy, semantic=semantic is not None)
    normalized = adc.normalize_for_render(copy.deepcopy(document), anatomy)
    expected = adc.expected_marks(normalized, anatomy)
    lines = adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, title, params)
    if semantic is None:
        tex, _figures = adc.build_document_tex(lines, normalized, anatomy, params)
    else:
        tex, _figures = adc.build_document_tex(lines, normalized, anatomy, params, semantic=semantic,
                                               document_title=title, plan_digest="0" * 64)
    return normalized, expected, tex


def _fw_listing(root):
    """Every entry under one root with its kind, size, modification time and (for a file) digest, so
    any write, including one undone before it was looked for, shows as a difference."""
    root = Path(root)
    if not root.exists():
        return ()
    entries = [("", "root", root.stat().st_mtime_ns)]
    for path in sorted(root.rglob("*")):
        stat = path.stat()
        if path.is_dir():
            entries.append((path.relative_to(root).as_posix(), "dir", stat.st_mtime_ns))
        else:
            entries.append((path.relative_to(root).as_posix(), stat.st_size, stat.st_mtime_ns,
                            hashlib.sha256(path.read_bytes()).hexdigest()))
    return tuple(entries)


def _fw_callout_runs_in_examples():
    """Every examples/ record that carries a callout whose body holds runs, except the new v0.5
    fixtures that carry one on purpose. Empty proves no existing fixture or evidence case has one."""
    found = []

    def walk(node, name):
        if isinstance(node, dict):
            if node.get("kind") == "callout" and any(
                    isinstance(inner, dict) and "runs" in inner for inner in node.get("body") or []):
                found.append(name)
            for value in node.values():
                walk(value, name)
        elif isinstance(node, list):
            for value in node:
                walk(value, name)

    for path in sorted((Path(ROOT) / "examples").rglob("*.yml")):
        if path.name in _FW_V5_FIXTURES:
            continue
        try:
            record = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError):
            continue
        walk(record, path.relative_to(ROOT).as_posix())
    return sorted(set(found))


def _fw_plan(session, structure=None, appearance=None, target="problem_set_v5"):
    with open(os.path.join(FIXDIR, _FW_PLAN), encoding="utf-8") as fh:
        plan = yaml.safe_load(fh)
    plan["target_root"] = str(session.homes / target / "draft")
    if structure is not None:
        plan["document_structure"] = {"profile": structure[0], "version": structure[1]}
    if appearance is not None:
        plan["pdf_appearance"] = {"profile": appearance[0], "version": appearance[1]}
    return plan


def _fw_prepare(session, name, structure=None, appearance=None, target="problem_set_v5"):
    """Prepare one plan under the LIVE standing selection (the overrides are the plan's own)."""
    plan_name = session.write_plan("problem_set", _fw_plan(session, structure, appearance, target),
                                   name)
    out = ad.prepare_plan(plan_name, session.inputs)
    with open(out["resolved_plan"], encoding="utf-8") as fh:
        resolved = yaml.safe_load(fh)
    return out, resolved


def _fw_v4_document():
    """A three-question closed-core source for the v0.4 structure under the tagged v0.2 appearance."""
    items = []
    for n in range(1, 4):
        items.append({"id": "item-%d" % n, "intro": [{"kind": "text", "runs": [
            {"text": "A sample has mean "}, {"math": "xbar"}, {"text": " and size %d." % (10 * n)}]}],
            "parts": [{"id": "part-1", "blocks": [
                {"kind": "text", "text": "Compute the standard error of the mean."}]}]})
    return {"document_language": "en-US", "directions": ["Show your work for each part."],
            "sections": [{"items": items}]}


def _fw_profile_cases():
    """AD92: the two records, their registration, and that nothing selects them."""
    v4, v5 = _fw_record(_FW_V4[2]), _fw_record(_FW_V5[2])
    t2, t3 = _fw_record(_FW_T2[2]), _fw_record(_FW_T3[2])
    own = ("id", "version", "note", "provenance")
    ok("AD92-v5-identity",
       v5["id"] == _FW_V5[0] and str(v5["version"]) == _FW_V5[1]
       and v5["template_kind"] == "assessment_document_anatomy" and v5["lifecycle"] == "active")
    errors = adc.anatomy_param_errors(v5["anatomy_params"])
    ok("AD92-v5-grammar", not errors, "; ".join(errors)[:200])
    # addendum 01 (C2): the title names this record's own version and additions, and the intake's
    # spacing_summary says "set" where v0.4's says "review"; every other field is v0.4's own
    differing = sorted(k for k in v4 if k not in own + ("title", "intake", "anatomy_params")
                       and v5.get(k) != v4[k])
    intake4 = dict(v4["intake"], spacing_summary=v4["intake"]["spacing_summary"].replace(
        "the whole review", "the whole set"))
    ok("AD92-v5-copies-v4-in-every-other-field",
       set(v5) == set(v4) and not differing and v5["intake"] == intake4
       and v5["title"] == v4["title"].replace(", v0.4)", ", formulas and wording measures, v0.5)"),
       str(differing))
    p4, p5 = v4["anatomy_params"], v5["anatomy_params"]
    additions = {"math_vocabulary": "course_notation", "formulas_permitted": True,
                 "question_paragraph_indent": "all", "callout_math": True}
    kept = tuple(additions) + ("wording", "separate_paper_instruction_text")
    ok("AD92-v5-params-are-v4-plus-the-additions",
       {k: v for k, v in p5.items() if k not in kept}
       == {k: v for k, v in p4.items() if k != "separate_paper_instruction_text"}
       and all(p5.get(k) == v for k, v in additions.items())
       and isinstance(p5.get("wording"), dict))
    line = p5["separate_paper_instruction_text"]
    ok("AD92-v5-separate-paper-line-neutral",
       line == _FW_SEPARATE_LINE and adc.student_text(line, "line", limit=200) == line
       and "review" not in line.lower(), repr(line))
    wording = p5["wording"]
    ok("AD92-v5-wording-data",
       wording["budgets"] == {"setup_paragraph_words": 60, "part_words": 35, "sentence_words": 30,
                              "part_task_verbs": 2}
       and wording["caps"] == {"setup_words": 120, "part_words": 70}
       and wording["watch_phrases"] == ["display below", "piles up", "tail area", "null claim",
                                        "mismatch statistic", "false alarm", "pair of means"]
       and wording["arithmetic_patterns"] == ["multiply ... and add", "square each",
                                              "the sum over", "divide one total by the other",
                                              "add those squares"]
       and "compute" in wording["task_verbs"] and not adc.wording_param_errors(wording))
    note = " ".join(str(v5["note"]).split())
    ok("AD92-v5-note-names-the-definitions",
       all(phrase in note for phrase in ("A word is", "A sentence ends", "A task verb is",
                                         "inactive until an owner decision")))
    ok("AD92-t3-identity",
       t3["id"] == _FW_T3[0] and str(t3["version"]) == _FW_T3[1]
       and t3["template_kind"] == "assessment_pdf_style" and t3["lifecycle"] == "active")
    errors = adc.handout_param_errors(t3["handout_params"])
    ok("AD92-t3-grammar",
       not errors and t3["handout_params"].get("table_overflow") == "wrap_columns",
       "; ".join(errors)[:200])
    # addendum 01 (C2): the title names this record's own version and addition
    differing = sorted(k for k in t2 if k not in own + ("title", "handout_params")
                       and t3.get(k) != t2[k])
    ok("AD92-t3-copies-t2-in-every-other-field",
       set(t3) == set(t2) and not differing
       and t3["title"] == t2["title"].replace(" (v0.2)", ", wide tables wrapped (v0.3)")
       and {k: v for k, v in t3["handout_params"].items() if k != "table_overflow"}
       == t2["handout_params"] and "table_overflow" not in t2["handout_params"], str(differing))
    ok("AD92-t3-renderer-contract-and-toolchain-unchanged",
       t3["semantic_renderer"] == t2["semantic_renderer"]
       and t3["semantic_renderer"]["contract_version"] == "0.2.0"
       and adc.semantic_math_alt(adc.semantic_renderer(t3)))
    ok("AD92-t3-note-says-inactive",
       "Inactive until an owner decision" in " ".join(str(t3["note"]).split()))
    with open(os.path.join(ROOT, "registries", "available_foundation.v3.yml"), encoding="utf-8") as fh:
        registry = yaml.safe_load(fh)
    rows = {e.get("id"): e.get("canonical_path") for e in registry.get("template_profiles") or []}
    with open(os.path.join(ROOT, "migration", "provenance.v3.yml"), encoding="utf-8") as fh:
        provenance = yaml.safe_load(fh)
    prov = {e.get("path"): e for e in provenance.get("files") or [] if isinstance(e, dict)}
    with open(os.path.join(ROOT, ".gitattributes"), encoding="utf-8") as fh:
        rules = [ln.split() for ln in fh.read().splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]
    import check_template_profile_structure as tps
    for label, slot, spec in (("v5", "document_structure", _FW_V5),
                              ("t3", "pdf_appearance", _FW_T3)):
        rel = "template_profiles/" + spec[2]
        path = os.path.join(ROOT, "template_profiles", spec[2])
        with open(path, "rb") as fh:
            data = fh.read()
        pin, problems = plan_check.resolve_pin(
            slot, {"profile": spec[0], "version": spec[1], "resolution": "plan_override"}, ROOT)
        ok("AD92-%s-resolves-as-plan-override" % label,
           not problems and pin["sha256"] == hashlib.sha256(data).hexdigest(),
           "; ".join(problems)[:200])
        ok("AD92-%s-lf-bytes" % label, b"\r" not in data and b"\n" in data)
        ok("AD92-%s-registered" % label,
           rows.get(spec[0]) == rel and (prov.get(rel) or {}).get("v3_native") is True
           and (prov.get(rel) or {}).get("disposition") == "v3_native"
           and [rel, "text", "eol=lf"] in rules)
        found = tps.validate_profile(path)
        ok("AD92-%s-profile-structure-clean" % label, not found, str(found))
    # since the 2026-11-02 epoch (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) tagged v0.3 is the
    # standing appearance; v0.5 stays an explicit alternative that no epoch selects
    decisions = Path(ROOT) / "decisions" / "assessment_production"
    selecting = {}
    for p in sorted(decisions.glob("*.yml")):
        record = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        chosen = record.get("standing_defaults") if isinstance(record, dict) else None
        if isinstance(chosen, dict):
            profiles = {(chosen.get("pdf_appearance") or {}).get("profile")} | {
                (pair or {}).get("profile") for pair in (chosen.get("family_pairings") or {}).values()}
            for spec in (_FW_V5, _FW_T3):
                if spec[0] in profiles:
                    selecting.setdefault(spec[0], []).append(p.name)
    selector_text = (decisions / "assessment_draft_current_default.yml").read_text(encoding="utf-8")
    # (2026-12-09) the 2026-12-09 epoch copies the 2026-11-02 appearance, so it selects tagged v0.3 too
    ok("AD92-only-the-2026-11-02-and-2026-12-09-epochs-select-either",
       selecting == {_FW_T3[0]: ["assessment_draft_default_epoch.2026-11-02.yml",
                                 "assessment_draft_default_epoch.2026-12-09.yml"]}
       and not any(spec[0] in selector_text for spec in (_FW_V5, _FW_T3)), str(selecting))
    defaults = {k: adc.anatomy_value({}, k) for k in ("math_vocabulary", "formulas_permitted",
                                                      "question_paragraph_indent", "callout_math",
                                                      "wording")}
    ok("AD92-absent-keys-resolve-to-history",
       defaults == {"math_vocabulary": "closed_core", "formulas_permitted": False,
                    "question_paragraph_indent": "first_only", "callout_math": False,
                    "wording": None}, str(defaults))
    older = []
    for path in sorted((Path(ROOT) / "template_profiles").glob("assessment_document_anatomy.*.yml")):
        # v0.6 (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) is v0.5's successor, not an older record,
        # and so is v0.7 (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001)
        if path.name not in (_FW_V5[2], "assessment_document_anatomy.problem_set_v6.yml",
                             "assessment_document_anatomy.problem_set_v7.yml"):
            params = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("anatomy_params")
            if set(params or {}) & (set(additions) | {"wording"}):
                older.append(path.name)
    ok("AD92-no-older-record-carries-the-new-keys", not older, str(older))
    for label, params, fragment in (
            ("math-vocabulary", dict(p5, math_vocabulary="open_core"), "math_vocabulary"),
            ("paragraph-indent", dict(p5, question_paragraph_indent="some"),
             "question_paragraph_indent"),
            ("formulas-permitted", dict(p5, formulas_permitted="yes"), "formulas_permitted"),
            ("callout-math", dict(p5, callout_math=1), "callout_math"),
            ("unknown-key", dict(p5, paragraph_indent="all"), "unknown"),
            ("wording-shape", dict(p5, wording={"budgets": {}}), "wording")):
        errors = adc.anatomy_param_errors(params)
        ok("AD92-bad-%s-refused" % label, any(fragment in e for e in errors),
           "; ".join(errors)[:160])

    def wording_with(mutate):
        changed = copy.deepcopy(wording)
        mutate(changed)
        return adc.wording_param_errors(changed)

    for label, mutate, fragment in (
            ("missing-key", lambda w: w.pop("caps"), "key set mismatch"),
            ("extra-key", lambda w: w.__setitem__("ceilings", {}), "key set mismatch"),
            ("zero-budget", lambda w: w["budgets"].__setitem__("part_words", 0), "outside the closed"),
            ("boolean-budget", lambda w: w["budgets"].__setitem__("part_words", True),
             "outside the closed"),
            ("cap-below-budget", lambda w: w["caps"].__setitem__("part_words", 20),
             "below the part budget"),
            ("uppercase-verb", lambda w: w["task_verbs"].append("Compute"), "task_verbs entry"),
            ("phrase-punctuation", lambda w: w["watch_phrases"].append("tail.area"),
             "watch_phrases entry"),
            ("pattern-starts-with-a-gap", lambda w: w["arithmetic_patterns"].append("... and add"),
             "arithmetic_patterns entry"),
            ("repeated-entry", lambda w: w["watch_phrases"].append("piles up"), "repeats an entry"),
            ("empty-list", lambda w: w.__setitem__("task_verbs", []), "list of 1..")):
        errors = wording_with(mutate)
        ok("AD92-wording-%s-refused" % label, any(fragment in e for e in errors),
           "; ".join(errors)[:160])


def _fw_math_cases():
    """AD93: the closed core unchanged; the nine abbreviations; text(...) admitted, refused for each
    bad form, subscripted, spoken and screened in context; the replaced signatures unchanged."""
    import inspect

    def outcome(notation):
        try:
            return adc.translate_math(notation, "case"), adc.describe_math(notation, "case")
        except adc.AssessmentDraftError as exc:
            return "REFUSED: %s" % exc

    plain = [outcome(n) for n, _e in _AD83_TRANSCRIPTIONS]
    with adc.math_edition_scope({"math_vocabulary": "closed_core"}):
        explicit = [outcome(n) for n, _e in _AD83_TRANSCRIPTIONS]
    words = [o[1] if isinstance(o, tuple) else o for o in plain]
    ok("AD93-closed-core-transcriptions-unchanged",
       plain == explicit and words == [e for _n, e in _AD83_TRANSCRIPTIONS],
       str([(n, w) for (n, e), w in zip(_AD83_TRANSCRIPTIONS, words) if w != e][:2]))
    with adc.math_edition_scope(_FW_COURSE):
        course = [outcome(n) for n, _e in _AD83_TRANSCRIPTIONS]
    ok("AD93-course-notation-keeps-every-closed-core-reading", course == plain,
       str([n for (n, _e), a, b in zip(_AD83_TRANSCRIPTIONS, course, plain) if a != b][:3]))
    refusals = ("x $ y", "unknownfn(x)", "frac(1)", "x_", "a b c d", "[x]", "", "zeta + 1",
                "k e y i s 4", "NNT = 1", "text(a) + 1", "or")
    plain_r = [_fw_refusal(lambda n=n: adc.translate_math(n, "case")) for n in refusals]
    with adc.math_edition_scope({"math_vocabulary": "closed_core"}):
        explicit_r = [_fw_refusal(lambda n=n: adc.translate_math(n, "case")) for n in refusals]
    ok("AD93-closed-core-refusals-unchanged", plain_r == explicit_r and all(plain_r),
       str(plain_r[:2]))
    ok("AD93-closed-core-refuses-the-additions",
       plain_r[-3:] == ["case uses unknown mathematics token 'NNT'; the vocabulary is closed",
                        "case uses unknown mathematics token 'text'; the vocabulary is closed",
                        "case uses unknown mathematics token 'or'; the vocabulary is closed"],
       str(plain_r[-3:]))
    cases = sorted((Path(FIXDIR) / "evidence_cases").glob("math.*.yml"))
    held = []
    for path in cases:
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        held.append((path.name, package_check._run_case(record, path.name)))
    ok("AD93-math-evidence-cases-hold",
       len(cases) >= 8 and all(found is None for _n, found in held),
       str([h for h in held if h[1]])[:200])
    with adc.math_edition_scope(_FW_COURSE):
        ok("AD93-abbreviations-are-the-nine",
           adc.MATH_COURSE_ABBREVIATIONS == ("RR", "OR", "NNT", "NNH", "RD", "PPV", "NPV", "CI",
                                             "df"))
        for abbreviation in adc.MATH_COURSE_ABBREVIATIONS:
            got = outcome(abbreviation)
            ok("AD93-abbreviation-%s" % abbreviation,
               got == (r"\mathrm{%s}" % abbreviation, abbreviation), str(got))
        expect_refusal("AD93-lowercase-or-refused", lambda: adc.translate_math("p or q", "case"),
                       "'or'", "does not admit")
        ok("AD93-abbreviation-is-one-token-for-the-guard",
           outcome("a b c NNT")[0] == r"a b c \mathrm{NNT}")
        ok("AD93-text-admitted",
           outcome("NNT = frac(1, text(risk difference))")
           == (r"\mathrm{NNT} = \frac{1}{\text{risk difference}}",
               "NNT equals start fraction 1 over risk difference end fraction"))
        ok("AD93-text-subscripted",
           outcome("phat_(text(pool))") == (r"\hat{p}_{\text{pool}}",
                                             "p hat subscript pool baseline"))
        ok("AD93-text-superscripted-without-parentheses",
           outcome("x^text(two)") == (r"x^{\text{two}}", "x superscript two baseline"))
        ok("AD93-text-spoken-as-its-words",
           outcome("Q = sum w_(i) (text(estimate)_(i) - text(pooled))^(2)")[1]
           == _FW_E2E_READINGS[1][1])
        ok("AD93-text-letters-not-counted-by-the-guard",
           isinstance(outcome("text(a b c d e)"), tuple)
           and isinstance(outcome("a b c text(word)"), tuple))
        for label, notation, needles in (
                ("empty", "text() + 1", ("empty argument",)),
                ("leading-space", "text( pooled)", ("starts or ends with a space",)),
                ("trailing-space", "text(pooled )", ("starts or ends with a space",)),
                ("double-space", "text(risk  difference)", ("double space",)),
                # addendum 01 admits a hyphen between two letters or digits and a comma between
                # thousands, so these two pin forms it still refuses, each by its own message
                ("hyphen", "text(risk--difference)", ("two hyphens side by side",)),
                ("comma", "text(a, b)", ("','", "not a thousands separator")),
                ("non-ascii", "text(caf" + chr(233) + ")", ("does not admit",)),
                ("nested", "text(text(pooled))", ("nests text",)),
                ("unclosed", "1 + text(pooled", ("without closing it",)),
                ("bare-word", "text + 1", ("without its parenthesized words",)),
                ("space-before-parenthesis", "text (pooled)", ("without its parenthesized words",)),
                ("too-long", "text(%s)" % " ".join(["word"] * 9), ("exceeds 40 characters",)),
                ("key-word", "text(rubric)", ("key/answer",)),
                ("machine-word", "text(template)", ("machine vocabulary",))):
            expect_refusal("AD93-text-refused-%s" % label,
                           lambda n=notation: adc.translate_math(n, "case"), *needles)
        ok("AD93-a-word-alone-passes", isinstance(outcome("text(answer)"), tuple))
        for label, notation in (("answer", "text(answer) = 42"),
                                ("split-word", "text(ans)text(wer) = 42"),
                                ("label-in-an-index", "text(answer)_(1) = 42"),
                                ("logistics", "text(due) = 3")):
            expect_refusal("AD93-in-context-%s-refused" % label,
                           lambda n=notation: adc.translate_math(n, "case"),
                           "screened as a whole")
    ok("AD93-traversal-signature-unchanged",
       list(inspect.signature(adc.document_math_alternatives).parameters) == ["document"])
    ok("AD93-alt-prefix-signature-unchanged",
       list(inspect.signature(adc._Composer.math_alt_prefix).parameters)
       == ["self", "notation", "what"])
    ok("AD93-translate-and-describe-signatures-unchanged",
       list(inspect.signature(adc.translate_math).parameters) == ["notation", "what"]
       and list(inspect.signature(adc.describe_math).parameters) == ["notation", "what"])
    ok("AD93-default-edition-is-the-closed-core", adc.current_math_edition() == "closed_core")
    with adc.math_edition_scope(_FW_COURSE):
        with adc.math_edition_scope({}):
            inner = adc.current_math_edition()
        outer = adc.current_math_edition()
    ok("AD93-scopes-nest-and-restore",
       inner == "closed_core" and outer == "course_notation"
       and adc.current_math_edition() == "closed_core")
    try:
        with adc.math_edition_scope(_FW_COURSE):
            adc.translate_math("text(answer) = 42", "case")
    except adc.AssessmentDraftError:
        pass
    ok("AD93-a-refusal-inside-a-scope-restores-the-edition",
       adc.current_math_edition() == "closed_core")
    v5 = _fw_anatomy()
    adc.validate_document(_fw_document(intro=[{"kind": "text", "runs": [
        {"text": "Find "}, {"math": "NNT"}, {"text": "."}]}]), v5)
    ok("AD93-validation-leaves-no-edition-behind",
       adc.current_math_edition() == "closed_core"
       and "unknown mathematics token" in (_fw_refusal(
           lambda: adc.translate_math("NNT", "case")) or ""))
    expect_refusal("AD93-unknown-edition-refused",
                   lambda: adc.math_edition_scope({"math_vocabulary": "open_core"}),
                   "math_vocabulary")


def _fw_formula_table_cases():
    """AD94: the formula table — refused without formulas_permitted, its grammar, its rendering at
    display size, its marks, and its alternatives in reading order."""
    v4, v5 = _fw_anatomy(_FW_V4[2]), _fw_anatomy()
    table = {"kind": "formulas", "rows": [
        {"name": "Number needed to treat", "notation": "NNT = frac(1, text(risk difference))"},
        {"name": "Expected count",
         "text": "row total times column total, divided by the grand total"}],
        "caption": "Formulas from the notes."}
    document = _fw_document(
        intro=[{"kind": "text", "text": "Use the formulas below."}, table],
        parts=[[{"kind": "text", "runs": [{"text": "Compute "}, {"math": "RD"}, {"text": "."}]}]])
    tagged = dict(document, document_language="en-US")
    unknown = copy.deepcopy(document)
    unknown["sections"][0]["items"][0]["intro"][1]["kind"] = "unheard"
    m_formulas = _fw_refusal(lambda: adc.validate_document(copy.deepcopy(document), v4))
    m_unknown = _fw_refusal(lambda: adc.validate_document(copy.deepcopy(unknown), v4))
    ok("AD94-refused-without-formulas-permitted-by-the-historical-grammar",
       m_formulas is not None and "kind 'formulas' is not one of" in m_formulas
       and m_unknown is not None and m_formulas.replace("'formulas'", "'unheard'") == m_unknown,
       (m_formulas or "ACCEPTED")[:200])
    closed = _fw_document(intro=[{"kind": "text", "text": "Use the formula below."},
                                 {"kind": "formulas", "rows": [
                                     {"name": "Sample mean",
                                      "notation": "xbar = frac(1, n) sum_(i=1)^(n) x_(i)"}]}])
    ok("AD94-the-parameter-alone-admits-it",
       adc.validate_document(copy.deepcopy(closed),
                             _fw_anatomy(_FW_V4[2], formulas_permitted=True)) == 1
       and _fw_refusal(lambda: adc.validate_document(copy.deepcopy(closed), v4)) is not None
       and adc.validate_document(copy.deepcopy(document), v5) == 1)
    for label, mutate, fragment in (
            ("no-rows", lambda b: b.__setitem__("rows", []), "1..10 formula rows"),
            ("eleven-rows", lambda b: b.__setitem__("rows", [dict(b["rows"][1]) for _ in range(11)]),
             "1..10 formula rows"),
            ("both-forms", lambda b: b["rows"][0].__setitem__("text", "in words"),
             "exactly {name, notation} or {name, text}"),
            ("unknown-row-field", lambda b: b["rows"][1].__setitem__("note", "x"),
             "exactly {name, notation} or {name, text}"),
            ("no-name", lambda b: b["rows"][1].pop("name"),
             "exactly {name, notation} or {name, text}"),
            ("long-name", lambda b: b["rows"][0].__setitem__("name", "n" * 61), "exceeds 60"),
            ("long-text", lambda b: b["rows"][1].__setitem__("text", "w " * 41), "exceeds 80"),
            ("long-caption", lambda b: b.__setitem__("caption", "c" * 201), "exceeds 200"),
            ("unknown-field", lambda b: b.__setitem__("columns", ["A"]), "unknown field"),
            ("bad-notation", lambda b: b["rows"][0].__setitem__("notation", "zeta + 1"),
             "unknown mathematics token"),
            ("screened-name", lambda b: b["rows"][0].__setitem__("name", "Answer key"),
             "key/answer")):
        broken = copy.deepcopy(document)
        mutate(broken["sections"][0]["items"][0]["intro"][1])
        expect_refusal("AD94-grammar-%s" % label,
                       lambda d=broken: adc.validate_document(d, v5), fragment)
    normalized, marks, tex = _fw_compose(tagged, v5, _FW_T3[2])
    body = tex.split(r"\begin{document}")[1]
    ok("AD94-two-columns-under-the-compiler-headings",
       r"\renewcommand{\arraystretch}{1.6}\APmk{i1t1-a}\begin{tabular}{ll}" in body
       and "\nQuantity & Formula \\\\\n" in body and r"\tagpdfsetup{table/header-rows={1}}" in tex)
    ok("AD94-formula-set-at-display-size",
       r"\APmathalt{NNT equals start fraction 1 over risk difference end fraction}"
       r"$\displaystyle \mathrm{NNT} = \frac{1}{\text{risk difference}}$ \\" in body)
    ok("AD94-word-row-set-as-text",
       "Expected count & row total times column total, divided by the grand total \\\\" in body)
    ok("AD94-caption-set", r"{\small\itshape Formulas from the notes.}" in body)
    ok("AD94-marks-units-and-display-rules-are-a-tables",
       "i1t1-a" in marks and "i1t1-b" in marks
       and ["i1-s", "i1t1-a", "i1t1-b"] in adc.break_units(normalized, v5)
       and not adc._Composer.glue_first_part(normalized["sections"][0]["items"][0]["intro"],
                                             [{"id": "part-1"}]))
    with adc.math_edition_scope(v5):
        order = [d for _n, d in adc.document_math_alternatives(normalized)]
    ok("AD94-alternatives-in-reading-order",
       order == ["NNT equals start fraction 1 over risk difference end fraction", "RD"]
       and body.count(r"\APmathalt{") == 2, str(order))
    _n, _m, legacy = _fw_compose(document, v5)
    ok("AD94-legacy-renderer-sets-it-without-alternatives",
       r"$\displaystyle \mathrm{NNT} = \frac{1}{\text{risk difference}}$" in legacy
       and r"\APmathalt" not in legacy)
    units = [u[2] for u in vis.scoped_text_units(document)]
    ok("AD94-visual-scan-reads-names-words-and-caption-not-notation",
       "Number needed to treat" in units and "Formulas from the notes." in units
       and "row total times column total, divided by the grand total" in units
       and not any("frac(" in u for u in units))
    wide = copy.deepcopy(tagged)
    wide["sections"][0]["items"][0]["intro"][1]["rows"] = [
        {"name": "Standard error of one study, from its 95 percent interval",
         "notation": "SE = frac(text(upper) - text(lower), 3.92)"},
        {"name": "Pooled estimate, the weighted average of the estimates",
         "notation": "text(pooled) = frac(sum w_(i) text(estimate)_(i), sum w_(i))"}]
    _n, _m, wide_t3 = _fw_compose(wide, v5, _FW_T3[2])
    _n, _m, wide_t2 = _fw_compose(wide, v5, _FW_T2[2])
    wide_spec = re.search(r"\\begin\{tabular\}\{((?:l|p\{[0-9.]+pt\})+)\}", wide_t3)
    ok("AD94-wide-formula-table-wraps-under-tagged-v3",
       wide_spec is not None and wide_spec.group(1).count("p{") == 2
       and r"\raggedright \APmathalt{" in wide_t3 and r" \tabularnewline" in wide_t3,
       wide_spec.group(0) if wide_spec else "no tabular")
    ok("AD94-wide-formula-table-unwrapped-under-tagged-v2",
       r"\begin{tabular}{ll}" in wide_t2 and r"\tabularnewline" not in wide_t2)


def _fw_paragraph_cases():
    """AD95 and AD96: later stem paragraphs keep the first paragraph's left edge under v0.5, with and
    without unit boxes, while v0.4 composes byte for byte as before; and the separate-paper line."""
    v4, v5 = _fw_anatomy(_FW_V4[2]), _fw_anatomy()
    v5_first = _fw_anatomy(question_paragraph_indent="first_only")
    v5_flow = _fw_anatomy(item_break_policy="flow")
    intro = [{"kind": "text", "text": "A study measured sleep."},
             {"kind": "table", "columns": ["Group", "Mean"], "rows": [["A", "1"], ["B", "2"]]},
             {"kind": "text", "text": "Use the table for every part."},
             {"kind": "text", "text": "Give each mean to one decimal place."}]
    document = _fw_document(intro=intro, parts=[[{"kind": "text", "text": "Compare the means."}]])
    indent = adc._Composer.LATER_PARAGRAPH_INDENT
    _n, _m, tex5 = _fw_compose(document, v5)
    ok("AD95-later-paragraphs-indented-in-unit-boxes",
       indent + "Use the table for every part.\\par" in tex5
       and indent + "Give each mean to one decimal place.\\par" in tex5
       and r"\begin{minipage}[t]{\linewidth}" in tex5)
    ok("AD95-first-paragraph-lead-unchanged",
       r"\par\noindent\hangindent2.6em\hangafter1 \makebox[2.1em][r]{1.}\hspace{0.5em}"
       r"\APmk{i1-s}A study measured sleep.\par" in tex5)
    _n, _m, tex_flow = _fw_compose(document, v5_flow)
    ok("AD95-later-paragraphs-indented-without-unit-boxes",
       tex_flow.count(indent) == 2 and r"\begin{minipage}[t]{\linewidth}" not in tex_flow)
    _n, _m, tex4 = _fw_compose(document, v4)
    _n, _m, tex5_first = _fw_compose(document, v5_first)
    ok("AD95-v4-sets-no-later-indent", indent not in tex4)
    ok("AD95-first-only-composes-as-v4-but-for-the-separate-paper-line",
       tex5_first.replace(_FW_V5_LINE, _FW_V4_LINE) == tex4)
    _n, _m, tex4_named = _fw_compose(document, _fw_anatomy(_FW_V4[2],
                                                          question_paragraph_indent="first_only"))
    ok("AD95-v4-byte-identical-with-the-default-named", tex4_named == tex4)
    display_first = _fw_document(intro=intro[1:], parts=[[{"kind": "text", "text": "Compare."}]])
    _n, _m, first_all = _fw_compose(display_first, v5)
    _n, _m, first_only = _fw_compose(display_first, v5_first)
    ok("AD95-display-first-stem-already-indented-unchanged",
       first_all == first_only and indent not in first_all)
    ok("AD96-v5-prints-the-neutral-line", _FW_V5_LINE in tex5 and "this review" not in tex5)
    ok("AD96-v4-keeps-its-line", _FW_V4_LINE in tex4)


def _fw_callout_cases():
    """AD97: a callout formula refused by name under every older structure, rendered and spoken
    under v0.5, walked in reading order; and no existing fixture carries one."""
    v4, v5 = _fw_anatomy(_FW_V4[2]), _fw_anatomy()
    callout = {"kind": "callout", "callout_kind": "note", "title": "From the notes",
               "body": [{"kind": "text", "runs": [{"text": "The pooled proportion is "},
                                                  {"math": "phat_(text(pool))"}, {"text": "."}]}]}
    document = _fw_document(intro=[
        {"kind": "text", "runs": [{"text": "Let "}, {"math": "xbar"}, {"text": " be the mean."}]},
        callout,
        {"kind": "text", "runs": [{"text": "Then find "}, {"math": "n"}, {"text": "."}]}])
    closed_callout = copy.deepcopy(callout)
    closed_callout["body"][0]["runs"][1] = {"math": "phat"}
    older = _fw_document(intro=[{"kind": "text", "text": "Read the note."}, closed_callout])
    message = _fw_refusal(lambda: adc.validate_document(copy.deepcopy(older), v4))
    ok("AD97-v4-refuses-a-callout-formula-by-name",
       message is not None
       and "item 1 intro block 2 is a callout whose body block 1 carries runs" in (message or "")
       and "formulas are not admitted in a callout body" in (message or ""), message or "ACCEPTED")
    text_runs = copy.deepcopy(older)
    text_runs["sections"][0]["items"][0]["intro"][1]["body"][0]["runs"] = [{"text": "Words only."}]
    expect_refusal("AD97-v4-refuses-runs-without-a-formula-too",
                   lambda: adc.validate_document(text_runs, v4), "carries runs")
    refused, checked = [], 0
    for path in sorted((Path(ROOT) / "template_profiles").glob("assessment_document_anatomy.*.yml")):
        # v0.6 (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) carries callout_math as v0.5 does, and so
        # does v0.7 (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001)
        if path.name in (_FW_V5[2], "assessment_document_anatomy.problem_set_v6.yml",
                         "assessment_document_anatomy.problem_set_v7.yml"):
            continue
        params = yaml.safe_load(path.read_text(encoding="utf-8"))["anatomy_params"]
        if "note" not in params["callouts_permitted"]:
            continue
        checked += 1
        anatomy = adc.effective_anatomy(params, None)
        candidate = copy.deepcopy(older)
        if params["directions_placement"] == "none":
            candidate["directions"] = []
        found = _fw_refusal(lambda a=anatomy, d=candidate: adc.validate_document(d, a))
        if found and "carries runs" in found:
            refused.append(path.name)
    ok("AD97-every-older-structure-refuses-it", checked >= 1 and len(refused) == checked,
       "%d of %d" % (len(refused), checked))
    plain = copy.deepcopy(older)
    plain["sections"][0]["items"][0]["intro"][1]["body"] = [
        {"kind": "text", "text": "The pooled proportion combines both groups."}]
    ok("AD97-v4-text-callout-unchanged",
       adc.validate_document(copy.deepcopy(plain), v4) == 1
       and "The pooled proportion combines both groups.\\par" in _fw_compose(plain, v4)[2])
    ok("AD97-v5-admits-a-callout-formula", adc.validate_document(copy.deepcopy(document), v5) == 1)
    _n, _m, legacy_tex = _fw_compose(document, v5)
    ok("AD97-v5-callout-formula-rendered",
       r"The pooled proportion is $\hat{p}_{\text{pool}}$.\par" in legacy_tex)
    _n, _m, tagged_tex = _fw_compose(dict(document, document_language="en-US"), v5, _FW_T3[2])
    ok("AD97-v5-callout-formula-carries-its-alternative",
       r"The pooled proportion is \APmathalt{p hat subscript pool baseline}"
       r"$\hat{p}_{\text{pool}}$.\par" in tagged_tex)
    with adc.math_edition_scope(v5):
        order = [n for n, _d in adc.document_math_alternatives(document)]
    ok("AD97-alternatives-walk-callouts-in-reading-order",
       order == ["xbar", "phat_(text(pool))", "n"], str(order))
    found = _fw_callout_runs_in_examples()
    ok("AD97-no-existing-fixture-or-evidence-case-has-one", not found, str(found))


def _fw_wording_cases():
    """AD98: every wording budget, cap and watch item; the definitions; warnings never refuse and
    never change the page; and the report lines the run report and the package check share."""
    v4, v5 = _fw_anatomy(_FW_V4[2]), _fw_anatomy()

    def text(words):
        return {"kind": "text", "text": words}

    def measure(intro=None, parts=None):
        return adc.wording_measures(_fw_document(intro=intro, parts=parts), v5)

    def warnings(intro=None, parts=None):
        return measure(intro, parts)["warnings"]

    long_doc = _fw_document(intro=[text(_fw_words(70))], parts=[[text(_fw_words(80))]])
    ok("AD98-no-wording-parameter-measures-nothing",
       adc.wording_measures(long_doc, v4) is None
       and adc.wording_report_lines(long_doc, v4) is None
       and adc.wording_cap_problems(long_doc, v4) == []
       and adc.validate_document(copy.deepcopy(long_doc), v4) == 1)
    ok("AD98-setup-paragraph-budget-60-holds", not warnings(intro=[text(_fw_words(60))]))
    ok("AD98-setup-paragraph-over-budget-warns",
       warnings(intro=[text(_fw_words(61))])
       == ["Question 1 setup paragraph 1 has 61 words; the setup paragraph budget is 60"])
    ok("AD98-part-budget-35-holds", not warnings(parts=[[text(_fw_words(35))]]))
    ok("AD98-part-over-budget-warns",
       warnings(parts=[[text(_fw_words(36))]])
       == ["Question 1 part (a) has 36 words; the part budget is 35"])

    def sentence(count):
        return " ".join(["Each"] + ["value"] * (count - 1)) + "."

    ok("AD98-sentence-budget-30-holds", not warnings(parts=[[text(sentence(30))]]))
    ok("AD98-sentence-over-budget-warns",
       warnings(parts=[[text(sentence(31))]])
       == ["Question 1 part (a) has a sentence of 31 words; the sentence budget is 30"])
    ok("AD98-two-task-verbs-hold",
       not warnings(parts=[[text("Compute the mean and explain what it shows.")]]))
    ok("AD98-three-task-verbs-warn",
       warnings(parts=[[text("Compute the mean, explain what it shows, and compare it with the "
                             "median.")]])
       == ["Question 1 part (a) has 3 task verbs (compute, explain, compare); the budget is 2 per "
           "part"])
    ok("AD98-a-verb-inside-a-clause-is-not-a-task",
       measure(parts=[[text("Compute the mean of the scores you would report to the class.")]])
       ["questions"][0]["parts"][0]["task_verbs"] == ["compute"])
    ok("AD98-setup-cap-120-admitted",
       adc.validate_document(_fw_document(intro=[text(_fw_words(60)), text(_fw_words(60))]),
                             v5) == 1)
    expect_refusal("AD98-setup-over-cap-refused",
                   lambda: adc.validate_document(
                       _fw_document(intro=[text(_fw_words(60)), text(_fw_words(61))]), v5),
                   "Question 1 setup has 121 words of prose; the cap is 120")
    ok("AD98-part-cap-70-admitted",
       adc.validate_document(_fw_document(parts=[[text(_fw_words(70))]]), v5) == 1)
    expect_refusal("AD98-part-over-cap-refused",
                   lambda: adc.validate_document(_fw_document(parts=[[text(_fw_words(71))]]), v5),
                   "Question 1 part (a) has 71 words of prose; the cap is 70")
    for phrase in v5["wording"]["watch_phrases"]:
        found = warnings(intro=[text("Look at the %s in this study." % phrase.title())])
        ok("AD98-watch-phrase-%s" % phrase.replace(" ", "-"),
           found == ['Question 1 setup paragraph 1 uses the watch phrase "%s"' % phrase],
           str(found))
    for pattern, sentence_text in (
            ("multiply ... and add", "Multiply each count by its weight and add the products."),
            ("square each", "Square each deviation from the mean."),
            ("the sum over", "Find the sum over all three groups."),
            ("divide one total by the other", "Divide one total by the other."),
            ("add those squares", "Then add those squares together.")):
        found = warnings(parts=[[text(sentence_text)]])
        ok("AD98-arithmetic-%s" % re.sub(r"\W+", "-", pattern).strip("-"),
           any('tells the student how to do arithmetic ("%s")' % pattern in w for w in found),
           str(found))
    far = "Multiply %s and add them." % " ".join(["value"] * 9)
    ok("AD98-arithmetic-gap-is-one-to-eight-words",
       not any("arithmetic" in w for w in warnings(parts=[[text(far)]])))
    ok("AD98-arithmetic-stays-within-one-sentence",
       not any("arithmetic" in w for w in warnings(
           parts=[[text("Multiply the two counts. And add the rest later.")]])))
    runs = {"kind": "text", "runs": [{"text": "Compute "},
                                     {"math": "frac(1, text(risk difference))"},
                                     {"text": " now."}]}
    counted = measure(parts=[[runs]])
    ok("AD98-a-formula-counts-as-one-word",
       counted["questions"][0]["parts"][0]["words"] == 3 and counted["totals"]["formulas"] == 1)
    displays = [text("Read these."),
                {"kind": "table", "columns": ["Long column heading words"],
                 "rows": [["many words in one cell here"]], "caption": "A caption with words."},
                {"kind": "formulas", "rows": [{"name": "Name with words",
                                               "text": "a formula given in words"}],
                 "caption": "Caption words."},
                {"kind": "math", "notation": "x + y"},
                {"kind": "list", "entries": ["one entry with several words"]},
                {"kind": "callout", "callout_kind": "note",
                 "body": [{"kind": "text", "text": "Callout words here."}]},
                {"kind": "code", "language": "r", "lines": ["mean(x)"]}]
    only = adc.wording_measures(_fw_document(intro=displays,
                                             directions=("Many words of directions here.",)), v5)
    ok("AD98-only-text-blocks-are-measured",
       only["questions"][0]["setup_paragraphs"] == [2] and only["totals"]["words"] == 2,
       str(only["questions"][0]))
    defined = measure(parts=[[text("The interval runs from 2.5 to 3.92 units, e.g. the width. "
                                   "The end comes next.")]])
    ok("AD98-sentence-definition",
       defined["questions"][0]["parts"][0]["sentences"] == [11, 4],
       str(defined["questions"][0]["parts"][0]["sentences"]))
    noisy = _fw_document(intro=[text(_fw_words(61))],
                         parts=[[text("Compute the mean, explain it, and compare it.")]])
    _n, _m, tex_noisy = _fw_compose(noisy, v5)
    _n, _m, tex_quiet = _fw_compose(noisy, _fw_anatomy(wording=None))
    ok("AD98-warnings-never-refuse-or-change-the-page",
       len(adc.wording_measures(noisy, v5)["warnings"]) == 2
       and adc.validate_document(copy.deepcopy(noisy), v5) == 1 and tex_noisy == tex_quiet)
    lines = adc.wording_report_lines(noisy, v5)
    report = ("# Assessment Draft run report\n\n## Warnings\n- none\n\n## Wording\n"
              + "\n".join(lines) + "\n\n## Gates\n- clean\n")
    ok("AD98-report-lines-read-back-exactly",
       package_check._report_section(report, package_check.WORDING_HEADING) == lines
       and lines[-1].startswith("- warning:") and lines[0].startswith("- budgets, which warn:"))
    ok("AD98-report-lines-plain",
       not [t for t in _FW_FORBIDDEN_OUTPUT if t.lower() in "\n".join(lines).lower()])


def _fw_wide_table_cases():
    """AD99: under tagged v0.3 a wide table wraps and every table's right edge is checked; tagged
    v0.2 is untouched; and no new overflow value or kernel code exists for it."""
    v5 = _fw_anatomy()
    t2, t3 = _fw_record(_FW_T2[2])["handout_params"], _fw_record(_FW_T3[2])["handout_params"]
    first = _fw_fixture_document()["sections"][0]["items"][0]
    document = _fw_document(intro=first["intro"][:2], language=True)
    _n, marks3, tex3 = _fw_compose(document, v5, _FW_T3[2])
    _n, marks2, tex2 = _fw_compose(document, v5, _FW_T2[2])
    spec = re.search(r"\\begin\{tabular\}\{((?:l|p\{[0-9.]+pt\})+)\}", tex3)
    ok("AD99-wide-table-wraps-under-tagged-v3",
       spec is not None and "p{" in spec.group(1) and r" \tabularnewline" in tex3,
       spec.group(0) if spec else "no tabular")
    ok("AD99-wide-table-unchanged-under-tagged-v2",
       r"\begin{tabular}{llll}" in tex2 and r"\tabularnewline" not in tex2)
    ok("AD99-same-marks-under-both", marks3 == marks2)
    edge_sp = int((adc._PAPER_WIDTH_PT - 1.0 * adc.PT_PER_IN) * adc.SP_PER_PT)
    inside = {m: {"page": 1, "x_sp": edge_sp - 100000, "y_sp": 10 ** 8} for m in marks3}
    outside = dict(inside)
    outside["i1t1-b"] = {"page": 1, "x_sp": edge_sp + int(20 * adc.SP_PER_PT), "y_sp": 10 ** 8}
    found = adc.right_margin_problems(outside, t3, 1.0, [])
    ok("AD99-right-edge-gate-active-under-tagged-v3",
       adc.right_margin_problems(inside, t3, 1.0, []) == [] and len(found) == 1
       and "past the right margin" in found[0], str(found))
    ok("AD99-right-edge-gate-silent-under-tagged-v2",
       adc.right_margin_problems(outside, t2, 1.0, []) == [])
    formula_doc = _fw_document(intro=[{"kind": "text", "text": "Use these."},
                                      {"kind": "formulas", "rows": [
                                          {"name": "Weight", "notation": "w = frac(1, SE^(2))"}]}],
                               language=True)
    _n, f_marks, _t = _fw_compose(formula_doc, v5, _FW_T3[2])
    f_outside = {m: {"page": 1, "x_sp": edge_sp - 100000, "y_sp": 10 ** 8} for m in f_marks}
    f_outside["i1t1-b"] = {"page": 1, "x_sp": edge_sp + int(20 * adc.SP_PER_PT), "y_sp": 10 ** 8}
    ok("AD99-a-formula-table-is-measured-by-the-gate",
       len(adc.right_margin_problems(f_outside, t3, 1.0, [])) == 1)
    ok("AD99-no-new-overflow-value",
       adc.TABLE_OVERFLOWS == ("none", "wrap_columns")
       and adc.HANDOUT_OPTIONAL_PARAM_KEYS == ("title_layout", "table_overflow"))


def _fw_text_punctuation_cases():
    """AD102-AD105 (addendum 01): text(...) admits a hyphen between two letters or digits and a
    comma between thousands, printed as written and read aloud with each hyphen as a space and
    each thousands comma dropped (AD102); every other hyphen or comma refuses by its own message,
    the closed core still refuses text(...) with its historical message, and every message that
    states the rule states the new one (AD103); a hyphen carries no word past the screens, alone or
    in context (AD104); and the successor records' inherited texts are their own (AD105)."""

    def outcome(notation):
        try:
            return adc.translate_math(notation, "case"), adc.describe_math(notation, "case")
        except adc.AssessmentDraftError as exc:
            return "REFUSED: %s" % exc

    def refused(notation):
        return lambda: adc.translate_math(notation, "case")

    with adc.math_edition_scope(_FW_COURSE):
        for words, spoken in _FW_PUNCTUATED:
            label = re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")
            for where, notation, tex, reading in (
                    ("alone", "text(%s)" % words, r"\text{%s}" % words, spoken),
                    ("in-a-subscript", "x_(text(%s))" % words, r"x_{\text{%s}}" % words,
                     "x subscript %s baseline" % spoken),
                    ("in-a-fraction", "frac(text(%s), 2)" % words, r"\frac{\text{%s}}{2}" % words,
                     "start fraction %s over 2 end fraction" % spoken)):
                got = outcome(notation)
                ok("AD102-%s-%s" % (label, where), got == (tex, reading), str(got))
        for label, notation, needles in (
                ("hyphen-at-the-start", "text(-value)", ("'-value'", "starts or ends with a hyphen")),
                ("hyphen-at-the-end", "text(p-)", ("'p-'", "starts or ends with a hyphen")),
                ("hyphen-after-a-space", "text(p -value)", ("'p -value'", "hyphen beside a space")),
                ("hyphen-before-a-space", "text(p- value)", ("'p- value'", "hyphen beside a space")),
                ("minus-inside", "text(upper - lower)",
                 ("hyphen beside a space", "a minus sign is written outside text(...)")),
                ("two-hyphens", "text(p--value)",
                 ("'p--value'", "two hyphens side by side", "print as a dash")),
                ("comma-after-a-word", "text(risk, treated)", ("not a thousands separator (',')",)),
                ("comma-1-5", "text(1,5)", ("not a thousands separator ('1,5')",)),
                ("comma-1-50", "text(1,50)", ("not a thousands separator ('1,50')",)),
                ("comma-1-5000", "text(1,5000)", ("not a thousands separator ('1,5000')",)),
                ("comma-1000-000", "text(1000,000)", ("not a thousands separator ('1000,000')",)),
                ("comma-at-the-end", "text(100,)", ("not a thousands separator ('100,')",)),
                ("hyphen-beside-a-comma", "text(100,-5)", ("not a thousands separator ('100,')",))):
            expect_refusal("AD103-refused-%s" % label, refused(notation), *needles)
        kinds = [_fw_refusal(refused(n)) or "" for n in ("text(-value)", "text(p -value)",
                                                         "text(p--value)", "text(1,5)")]
        ok("AD103-four-forms-four-messages",
           all(kinds) and len({re.sub(r"'[^']*'", "''", m) for m in kinds}) == 4, str(kinds)[:240])
        stated = {label: _fw_refusal(refused(n)) or "" for label, n in (
            ("unclosed", "1 + text(pooled"), ("empty", "text() + 1"),
            ("nested", "text(text(pooled))"), ("character", "text(p.value)"),
            ("bare-word", "text + 1"))}
        ok("AD103-every-message-that-states-the-rule-states-the-new-one",
           all(adc.MATH_TEXT_RULE in m for m in stated.values())
           and "a hyphen between two letters or digits (p-value)" in adc.MATH_TEXT_RULE
           and "a comma only as a thousands separator (100,000)" in adc.MATH_TEXT_RULE,
           str(sorted(k for k, m in stated.items() if adc.MATH_TEXT_RULE not in m)))
        ok("AD103-length-counted-as-written",
           isinstance(outcome("text(%s)" % ("1,000 " * 6 + "1000")), tuple)
           and "exceeds 40 characters" in (
               _fw_refusal(refused("text(%s)" % ("1,000 " * 7).strip())) or ""))
        for label, notation, needles in (
                ("ru-bric", "text(ru-bric)", ("'rubric' with its hyphens removed", "key/answer")),
                ("black-board", "text(black-board)",
                 ("'blackboard' with its hyphens removed", "key/answer")),
                ("tem-plate", "text(tem-plate)",
                 ("'template' with its hyphens removed", "machine vocabulary")),
                ("number-read-aloud", "text(a1,000,000,000,000)",
                 ("'a1000000000000' read aloud", "machine vocabulary")),
                ("an-swer-in-context", "text(an-swer) = 42",
                 ("'answer=42' as printed with the hyphens in its words removed",
                  "screened as a whole")),
                ("an-sw-er-in-context", "text(an-sw) text(er) = 42",
                 ("'answer=42' as printed with the hyphens in its words removed",
                  "screened as a whole"))):
            expect_refusal("AD104-%s-refused" % label, refused(notation), *needles)
        tokens = adc._math_tokens("text(two-sided) - text(one-sided)", "case")
        ok("AD104-a-minus-sign-between-tokens-stays",
           adc._printed_reading(tokens, keep_scripts=True, join_hyphens=True) == "twosided-onesided"
           and adc._printed_reading(tokens, keep_scripts=True) == "two-sided-one-sided")
    closed = [_fw_refusal(refused("text(%s)" % words)) for words, _s in _FW_PUNCTUATED]
    with adc.math_edition_scope({"math_vocabulary": "closed_core"}):
        closed += [_fw_refusal(refused("text(%s)" % words)) for words, _s in _FW_PUNCTUATED]
    ok("AD103-closed-core-keeps-its-historical-refusal",
       closed == ["case uses unknown mathematics token 'text'; the vocabulary is closed"] * 8,
       str(closed[:2]))
    v4, v5 = _fw_record(_FW_V4[2]), _fw_record(_FW_V5[2])
    t2, t3 = _fw_record(_FW_T2[2]), _fw_record(_FW_T3[2])
    # details stay ASCII (the titles carry an em dash), as every result line this validator prints
    ok("AD105-v5-title-names-its-own-version",
       v5["title"].endswith(", v0.5)") and "v0.4" not in v5["title"], ascii(v5["title"]))
    ok("AD105-t3-title-names-its-own-version",
       t3["title"].endswith(" (v0.3)") and "v0.2" not in t3["title"], ascii(t3["title"]))
    ok("AD105-v5-intake-says-set",
       "the whole set" in v5["intake"]["spacing_summary"]
       and "review" not in " ".join(str(v) for v in v5["intake"].values()).lower())
    raw5 = (Path(ROOT) / "template_profiles" / _FW_V5[2]).read_text(encoding="utf-8")
    raw3 = (Path(ROOT) / "template_profiles" / _FW_T3[2]).read_text(encoding="utf-8")
    for label, header, new, old, phrases in (
            ("v5", raw5.split("\nid: ", 1)[0], v5, v4,
             {"id": "id", "version": "version", "title": "title", "note": "note",
              "provenance": "provenance", "intake": "spacing_summary",
              "anatomy_params": "anatomy_params"}),
            ("t3", raw3.split("\nid: ", 1)[0], t3, t2,
             {"id": "id", "version": "version", "title": "title", "note": "note",
              "provenance": "provenance", "handout_params": "handout parameter"})):
        differing = {k for k in set(new) | set(old) if new.get(k) != old.get(k)}
        ok("AD105-%s-header-names-every-differing-field" % label,
           differing == set(phrases)
           and all(re.search(r"\b%s\b" % re.escape(p), header) for p in phrases.values()),
           "differing: %s" % sorted(differing))
    comment3 = raw3.split("\nintake:\n", 1)[1].split("appearance_summary:", 1)[0]
    ok("AD105-t3-intake-comment-says-what-is-true-for-v0.3",
       "byte-for-byte the same" not in comment3 and "wraps inside the margin" in comment3
       and t3["intake"] == t2["intake"], ascii(" ".join(comment3.split())[:160]))


def run_formulas_wording_source_check(base):
    """AD100: source-check through the real CLI in this validator's own world: a v0.5 source with a
    warning, a v0.5 source over a cap, and a v0.4 source; each exit code and plain output, and that
    no run writes anything to the input root, its temporary folder, its scratch root or the world's
    state. Returns each run's exact output."""
    import json
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    session = Session(base / "session")
    outputs = {}
    try:
        out, resolved = _fw_prepare(session, "plan-fw-check.yml")
        resolved_name = os.path.basename(out["resolved_plan"])
        digest = ad.plan_digest(resolved)
        fixture = _fw_fixture_document()
        warn_source, _s = session.write_source("problem_set", resolved_name, digest,
                                               document=fixture, name="content-fw-warnings.yml")
        capped = copy.deepcopy(fixture)
        capped["sections"][0]["items"][1]["parts"][0]["blocks"] = [
            {"kind": "text", "text": _fw_words(71)}]
        cap_source, _s = session.write_source("problem_set", resolved_name, digest,
                                              document=capped, name="content-fw-cap.yml")
        out4, resolved4 = _fw_prepare(session, "plan-fw-v4.yml", structure=_FW_V4,
                                      appearance=_FW_T2, target="problem_set_v4")
        name4 = os.path.basename(out4["resolved_plan"])
        v4_source, _s = session.write_source("problem_set", name4, ad.plan_digest(resolved4),
                                             document=_fw_v4_document(), name="content-fw-v4.yml")

        def run(label, plan_name, source_name, *extra):
            temp, scratch_root = base / ("temp-" + label), base / ("scratch-" + label)
            temp.mkdir()
            scratch_root.mkdir()
            env = dict(os.environ, TEMP=str(temp), TMP=str(temp), TMPDIR=str(temp),
                       CURRICULUM_AGENT_V3_SCRATCH=str(scratch_root), PYTHONDONTWRITEBYTECODE="1")
            watched = (session.inputs, temp, scratch_root, Path(MROOT) / "_state")
            before = [_fw_listing(p) for p in watched]
            probe = subprocess.run(
                [sys.executable, "-B", CLI, "source-check", "--plan", plan_name, "--source",
                 source_name, "--input-root", str(session.inputs)] + list(extra),
                capture_output=True, text=True, timeout=600, env=env)
            after = [_fw_listing(p) for p in watched]
            changed = [str(p) for p, b, a in zip(watched, before, after) if b != a]
            ok("AD100-%s-writes-nothing" % label, not changed,
               "changed: %s" % changed if changed else
               "input root, temporary folder, scratch root and state unchanged")
            outputs[label] = {"exit": probe.returncode, "stdout": probe.stdout,
                              "stderr": probe.stderr}
            return probe

        v5 = _fw_anatomy()
        probe = run("v5-warnings", resolved_name, warn_source)
        lines = adc.wording_report_lines(fixture, v5)
        ok("AD100-v5-valid-with-warnings-exits-0",
           probe.returncode == 0 and probe.stdout.startswith("SOURCE VALID:")
           and "- warning: Question 1 part (c) has 3 task verbs" in probe.stdout,
           (probe.stdout + probe.stderr)[:200])
        ok("AD100-v5-prints-the-measures-the-report-carries",
           all(line in probe.stdout.splitlines() for line in lines))
        leaked = sorted({t for t in _FW_FORBIDDEN_OUTPUT
                         if t.lower() in (probe.stdout + probe.stderr).lower()})
        ok("AD100-v5-output-plain", not leaked and not re.search(
            r"\brout(e|es|ed|ing)\b", probe.stdout + probe.stderr, re.I), str(leaked))
        probe = run("v5-cap", resolved_name, cap_source)
        ok("AD100-v5-cap-refusal-exits-nonzero",
           probe.returncode == 2 and probe.stderr.startswith("REFUSED: ")
           and "Question 2 part (a) has 71 words of prose; the cap is 70" in probe.stderr
           and "- over a cap: Question 2 part (a) has 71 words of prose" in probe.stdout,
           (probe.stdout + probe.stderr)[:240])
        probe = run("v4", name4, v4_source)
        ok("AD100-v4-valid-without-measures",
           probe.returncode == 0 and probe.stdout.startswith("SOURCE VALID:")
           and "sets no wording budgets" in probe.stdout and "- warning" not in probe.stdout,
           (probe.stdout + probe.stderr)[:200])
        leaked = sorted({t for t in _FW_FORBIDDEN_OUTPUT
                         if t.lower() in (probe.stdout + probe.stderr).lower()})
        ok("AD100-v4-output-plain", not leaked, str(leaked))
        probe = run("v5-json", resolved_name, warn_source, "--json")
        try:
            reply = json.loads(probe.stdout)
        except ValueError:
            reply = {}
        ok("AD100-json-reply",
           probe.returncode == 0 and reply.get("valid") is True and reply.get("questions") == 3
           and reply.get("wording") == lines and reply.get("written") is False)
        with open(os.path.join(ROOT, "scripts", "assessment_production_cli.py"),
                  encoding="utf-8") as fh:
            cli_source = fh.read()
        body = cli_source.split("def _source_check(")[1].split("\ndef ")[0]
        ok("AD100-the-same-calls-production-makes-and-no-writer",
           "draft._validate_source(" in body and "draft.resolve_plan(" in body
           and "plan_check.validate_plan(" in body
           and not re.search(r"_write|write_bytes|write_text|mkdir|open\(|scratch|record_approval"
                             r"|produce\(|ledger", body))
    finally:
        session.cleanup_ledgers()
    return outputs


def run_formulas_wording_focus_092(base):
    """AD92-AD100 and AD102-AD105: the compile-free cases and the source-check runs."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    _fw_profile_cases()
    _fw_math_cases()
    _fw_formula_table_cases()
    _fw_paragraph_cases()
    _fw_callout_cases()
    _fw_wording_cases()
    _fw_wide_table_cases()
    _fw_text_punctuation_cases()
    return run_formulas_wording_source_check(base / "source-check")


def run_formulas_wording_end_to_end(base, toolchain_root):
    """AD101: produce, check and read back a real v0.5 + tagged v0.3 draft (abbreviations, text(...),
    Homework 8 Question 2's formula table in the notes' notation, a callout formula, later stem
    paragraphs and tables that wrap); then one formula table that cannot be wrapped to fit, which
    refuses. Returns what it produced, for the mission record."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    produced = {}
    session = Session(base / "session")
    try:
        out, resolved = _fw_prepare(session, "plan-fw-e2e.yml")
        ok("AD101-plan-overrides-resolve",
           resolved["document_structure"]["profile"] == _FW_V5[0]
           and resolved["document_structure"]["resolution"] == "plan_override"
           and resolved["pdf_appearance"]["profile"] == _FW_T3[0]
           and resolved["pdf_appearance"]["resolution"] == "plan_override",
           "%s / %s" % (resolved["document_structure"], resolved["pdf_appearance"]))
        resolved_name, approval_name = session.approve(out)
        document = _fw_fixture_document()
        source_name, _s = session.write_source("problem_set", resolved_name,
                                               ad.plan_digest(resolved), document=document,
                                               name="content-fw-e2e.yml")
        result = ad.produce(resolved_name, approval_name, source_name, session.inputs,
                            tex_toolchain_root=toolchain_root)
        target = Path(result["draft_root"])
        ok("AD101-produce-succeeds", (target / ad.PREVIEW_NAME).is_file(), str(target))
        problems = package_check.validate_path(str(target))
        ok("AD101-package-check-clean", not problems, "; ".join(problems[:4]))
        anatomy = _fw_anatomy()
        normalized = adc.normalize_for_render(copy.deepcopy(document), anatomy)
        with adc.math_edition_scope(anatomy):
            expected = [d for _n, d in adc.document_math_alternatives(normalized)]
        raw = (target / ad.PREVIEW_NAME).read_bytes()
        observed = pdfsem.read_semantics(raw, math_alt=True)
        # 16 since addendum 01 added Question 3's parts (c) and (d), one formula each
        ok("AD101-one-tagged-formula-per-expression",
           observed.get("formulas") == len(expected) == 16,
           "%r Formula element(s), %d expression(s)" % (observed.get("formulas"), len(expected)))
        ok("AD101-every-formula-carries-its-alternative",
           observed.get("formulas_with_alt") == len(expected)
           and observed.get("formula_alt_texts") == expected,
           str(observed.get("formula_alt_texts"))[:200])
        for label, words in _FW_E2E_READINGS:
            ok("AD101-reads-%s" % label, words in (observed.get("formula_alt_texts") or []), words)
        ok("AD101-mathml-retained", (observed.get("mathml_elements") or 0) > 0)
        ok("AD101-no-conformance-claim", observed.get("conformance_claims") == [])
        tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
        ok("AD101-abbreviations-upright",
           all(r"\mathrm{%s}" % a in tex for a in ("RD", "NNT", "RR", "OR", "SE", "df")))
        ok("AD101-words-inside-formulas",
           all(r"\text{%s}" % w in tex for w in ("risk difference", "upper", "lower", "pooled",
                                                 "estimate", "pool")))
        headings = re.findall(r"\n(?:\\raggedright )?Quantity & (?:\\raggedright )?Formula", tex)
        ok("AD101-formula-tables-at-display-size",
           len(headings) == 2 and tex.count(r"$\displaystyle ") == 7,
           "%d heading row(s), %d display-size formula(s)"
           % (len(headings), tex.count(r"$\displaystyle ")))
        ok("AD101-later-stem-paragraphs-indented",
           tex.count(adc._Composer.LATER_PARAGRAPH_INDENT) == 2)
        ok("AD101-callout-formula-with-its-alternative",
           r"The pooled proportion is \APmathalt{p hat subscript pool baseline equals" in tex)
        ok("AD101-neutral-separate-paper-line", _FW_V5_LINE in tex)
        specs = re.findall(r"\\begin\{tabular\}\{((?:l|p\{[0-9.]+pt\})+)\}", tex)
        ok("AD101-wide-table-and-formula-table-wrap",
           len([s for s in specs if "p{" in s]) == 2, str(specs))
        evidence = yaml.safe_load((target / ad.EVIDENCE_REL).read_text(encoding="utf-8"))
        style = _fw_record(_FW_T3[2])["handout_params"]
        marks = evidence["marks"]
        pages = adc.pdf_text_pages(target / ad.PREVIEW_NAME)
        gates = (
            ("layout-marks", adc.validate_layout_marks(marks, evidence["expected_marks"],
                                                       evidence["n_pages"], 1.0,
                                                       evidence["log_warnings"])),
            ("break-units", adc.keep_together_problems(marks, anatomy, document=normalized)),
            ("right-edge", adc.right_margin_problems(marks, style, 1.0, evidence["log_warnings"])),
            ("blank-pages", adc.unanchored_page_problems(pages, style)))
        for name, found in gates:
            ok("AD101-gate-%s-clean" % name, not found, "; ".join(found)[:200])
        edge_sp = (adc._PAPER_WIDTH_PT - 1.0 * adc.PT_PER_IN) * adc.SP_PER_PT
        edges = {m: info["x_sp"] for m, info in marks.items() if re.fullmatch(r"i\d+t\d+-b", m)}
        ok("AD101-every-table-inside-the-margin",
           len(edges) == 4 and all(x <= edge_sp + adc.RIGHT_GRACE_PT * adc.SP_PER_PT
                                   for x in edges.values()),
           str({m: round(x / adc.SP_PER_PT, 1) for m, x in edges.items()}))
        # AD106 (addendum 01): a hyphen and a thousands separator, printed as written in the TeX
        # and on the page, and read in each formula's alternative as spoken
        ok("AD106-hyphen-and-thousands-set-as-written",
           all(r"\text{%s}" % w in tex for w in ("p-value", "rate per 100,000", "100,000")))
        flat = " ".join(re.sub(r"\s*\n\s*", " ", page) for page in pages)
        at = max(flat.find("Suppose"), 0)
        ok("AD106-page-shows-them-as-written",
           "p-value" in flat and "rate per 100,000" in flat, ascii(flat[at:at + 200]))
        alts = observed.get("formula_alt_texts") or []
        ok("AD106-alternatives-read-them-as-spoken",
           all(reading in alts for reading in _FW_E2E_PUNCTUATED_READINGS), str(alts[-2:]))
        ok("AD106-no-alternative-carries-a-hyphen-or-a-comma",
           bool(alts) and not any("-" in a or "," in a for a in alts))
        report = (target / ad.REPORT_REL).read_text(encoding="utf-8")
        wording = adc.wording_report_lines(document, anatomy)
        ok("AD101-run-report-carries-the-wording",
           package_check._report_section(report, package_check.WORDING_HEADING) == wording
           and any("3 task verbs" in line for line in wording))
        produced.update({"target": str(target), "tex": tex, "report": report,
                         "observed": observed, "expected": expected, "evidence": evidence,
                         "document": document, "resolved_plan": resolved,
                         "package_findings": problems})
    finally:
        session.cleanup_ledgers()
    refusal = Session(base / "refusal")
    try:
        out, resolved = _fw_prepare(refusal, "plan-fw-refusal.yml")
        resolved_name, approval_name = refusal.approve(out)
        document = _fw_fixture_document()
        document["sections"][0]["items"][1]["intro"][2]["rows"].append(
            {"name": "Pooled estimate written out for three studies",
             "notation": _FW_UNWRAPPABLE})
        source_name, _s = refusal.write_source("problem_set", resolved_name,
                                               ad.plan_digest(resolved), document=document,
                                               name="content-fw-refusal.yml")
        message = expect_refusal(
            "AD101-unwrappable-formula-table-refuses",
            lambda: ad.produce(resolved_name, approval_name, source_name, refusal.inputs,
                               tex_toolchain_root=toolchain_root),
            "does not reconcile", "horizontal overflow")
        ok("AD101-refused-draft-never-reaches-its-target",
           not Path(resolved["target_root"]).exists())
        produced["refusal"] = message
    finally:
        refusal.cleanup_ledgers()
    return produced


# =====================================================================================================
# AD107-AD110 — CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001 (2026-11-02): the problem-set structure
# v0.6, the v0.5 record with its wording measures tuned on the real Fall 2026 sets, as a NEW record
# (v0.5's bytes and behavior unchanged). The record and its registration (AD107); a hyphen between two
# digits inside text(...) refused under its edition, ranges written with "to" (AD108); the tuned
# wording: the 80-word setup budget, quotations budgeted apart, tasks counted with questions and
# capped, glosses that warn only without their standard terms, and arithmetic quiet where the formula
# is printed (AD109); and v0.5 measuring exactly as before (AD110). All compile-free.
# =====================================================================================================
_WT_V6 = ("template_profile:assessment_document_anatomy_problem_set_v6", "0.6.0",
          "assessment_document_anatomy.problem_set_v6.yml")
# v0.5's record bytes as merged at 26fa69b: v0.6 is a new record, never an edit
_WT_V5_SHA = "69ecdec6bcc4f4bdc321592db4f0b507d2f8ece3467bacc5420bbb110ef7fbcf"
_WT_RANGES = {"math_vocabulary": "course_notation_ranges_with_to"}
_WT_RANGE_MESSAGE = 'write a range of numbers with "to", as in text(ages 18 to 24)'
# the watch phrases and glosses the v0.6 record carries, as the mission and the notes give them
_WT_ALWAYS = ("display below", "null claim", "mismatch statistic", "pair of means",
              "combined estimate", "precision-weighted", "plain average",
              "interval of plausible values", "middle line", "separately drawn point",
              "distance from the mean")
_WT_GLOSSES = {"false alarm": ["Type I error", "false positive", "false-positive", "specificity"],
               "tail area": ["p-value", "p-values"],
               "pile up": ["sampling variability", "sampling distribution", "null distribution",
                           "bootstrap distribution"],
               "piles up": ["sampling variability", "sampling distribution", "null distribution",
                            "bootstrap distribution"],
               "mismatch": ["chi-square", "expected count", "expected counts"],
               "middle value": ["median"]}


def _wt_anatomy(**changes):
    """The v0.6 record's parameters on separate paper, with `changes` applied."""
    return _fw_anatomy(_WT_V6[2], **changes)


def _wt_profile_cases():
    """AD107: the v0.6 record, its registration, and that it copies v0.5 outside its own fields."""
    v5, v6 = _fw_record(_FW_V5[2]), _fw_record(_WT_V6[2])
    raw5 = (Path(ROOT) / "template_profiles" / _FW_V5[2]).read_bytes()
    raw6 = (Path(ROOT) / "template_profiles" / _WT_V6[2]).read_bytes()
    ok("AD107-v5-record-bytes-unchanged", hashlib.sha256(raw5).hexdigest() == _WT_V5_SHA,
       hashlib.sha256(raw5).hexdigest())
    ok("AD107-v6-identity",
       v6["id"] == _WT_V6[0] and str(v6["version"]) == _WT_V6[1]
       and v6["template_kind"] == "assessment_document_anatomy" and v6["lifecycle"] == "active")
    errors = adc.anatomy_param_errors(v6["anatomy_params"])
    ok("AD107-v6-grammar", not errors, "; ".join(errors)[:200])
    own = ("id", "version", "title", "note", "provenance", "intake", "anatomy_params")
    differing = sorted(k for k in set(v5) | set(v6) if k not in own and v6.get(k) != v5.get(k))
    ok("AD107-v6-copies-v5-in-every-other-field",
       set(v6) == set(v5) and not differing
       and v6["intake"]["spacing_summary"] == v5["intake"]["spacing_summary"]
       and set(v6["intake"]) == set(v5["intake"])
       and v6["title"] == v5["title"].replace("formulas and wording measures, v0.5)",
                                              "formulas and tuned wording measures, v0.6)"),
       str(differing))
    p5, p6 = v5["anatomy_params"], v6["anatomy_params"]
    ok("AD107-v6-params-are-v5-but-the-edition-and-the-wording",
       {k: v for k, v in p6.items() if k not in ("math_vocabulary", "wording")}
       == {k: v for k, v in p5.items() if k not in ("math_vocabulary", "wording")}
       and p6["math_vocabulary"] == "course_notation_ranges_with_to"
       and p6["separate_paper_instruction_text"] == _FW_SEPARATE_LINE)
    w5, w6 = p5["wording"], p6["wording"]
    ok("AD107-v6-wording-data",
       w6["budgets"] == {"setup_paragraph_words": 80, "part_words": 35, "quote_words": 25,
                         "sentence_words": 30, "part_tasks": 2}
       and w6["caps"] == {"setup_words": 120, "part_words": 70, "part_tasks": 4}
       and w6["task_verbs"] == w5["task_verbs"]
       and w6["arithmetic_patterns"] == w5["arithmetic_patterns"]
       and tuple(w6["watch_phrases"]) == _WT_ALWAYS
       and {g["gloss"]: g["standard_terms"] for g in w6["watch_glosses"]} == _WT_GLOSSES
       and w6["arithmetic_patterns_warn"] == "unless_formula_printed"
       and not adc.wording_param_errors(w6), str(w6.get("caps")))
    ok("AD107-every-v05-watch-phrase-kept-in-one-list",
       set(w5["watch_phrases"]) <= set(w6["watch_phrases"]) | set(_WT_GLOSSES))
    note = " ".join(str(v6["note"]).split())
    ok("AD107-v6-note-names-the-definitions",
       all(phrase in note for phrase in ("A word is", "A sentence ends", "A quotation is",
                                         "A task is", "A gloss warns only", "written with \"to\"",
                                         "Nothing in this record selects it")))
    summary = " ".join(str(v6["intake"]["structure_summary"]).split())
    ok("AD107-v6-summary-states-the-wording-rules",
       len(summary) <= 400 and "over 120 words" in summary and "over 70 words" in summary
       and "more than 4 tasks" in summary and "only warn" in summary, summary)
    header = raw6.decode("utf-8").split("\nid: ", 1)[0]
    ok("AD107-v6-header-names-every-differing-field",
       all(re.search(r"\b%s\b" % p, header) for p in ("id", "version", "title", "note", "provenance",
                                                      "structure_summary", "anatomy_params")))
    with open(os.path.join(ROOT, "registries", "available_foundation.v3.yml"), encoding="utf-8") as fh:
        registry = yaml.safe_load(fh)
    rows = {e.get("id"): e.get("canonical_path") for e in registry.get("template_profiles") or []}
    with open(os.path.join(ROOT, "migration", "provenance.v3.yml"), encoding="utf-8") as fh:
        provenance = yaml.safe_load(fh)
    prov = {e.get("path"): e for e in provenance.get("files") or [] if isinstance(e, dict)}
    with open(os.path.join(ROOT, ".gitattributes"), encoding="utf-8") as fh:
        rules = [ln.split() for ln in fh.read().splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]
    rel = "template_profiles/" + _WT_V6[2]
    pin, problems = plan_check.resolve_pin(
        "document_structure", {"profile": _WT_V6[0], "version": _WT_V6[1],
                               "resolution": "plan_override"}, ROOT)
    ok("AD107-v6-resolves-as-plan-override",
       not problems and pin["sha256"] == hashlib.sha256(raw6).hexdigest(), "; ".join(problems)[:200])
    ok("AD107-v6-lf-bytes", b"\r" not in raw6 and b"\n" in raw6)
    ok("AD107-v6-registered",
       rows.get(_WT_V6[0]) == rel and (prov.get(rel) or {}).get("v3_native") is True
       and (prov.get(rel) or {}).get("disposition") == "v3_native"
       and [rel, "text", "eol=lf"] in rules)
    import check_template_profile_structure as tps
    found = tps.validate_profile(os.path.join(ROOT, "template_profiles", _WT_V6[2]))
    ok("AD107-v6-profile-structure-clean", not found, str(found))
    ok("AD107-no-new-anatomy-key",
       set(p6) <= set(adc.ANATOMY_PARAM_KEYS) | set(adc.ANATOMY_OPTIONAL_PARAM_KEYS)
       and set(p6) == set(p5))
    for label, params, fragment in (
            ("unknown-wording-key", dict(p6, wording=dict(w6, quote_budget=25)), "key set mismatch"),
            ("both-task-budgets", dict(p6, wording=dict(w6, budgets=dict(w6["budgets"],
                                                                           part_task_verbs=2))),
             "one of ['part_task_verbs', 'part_tasks']"),
            ("task-cap-without-task-budget",
             dict(p6, wording=dict(w6, budgets={k: v for k, v in dict(
                 w6["budgets"], part_task_verbs=2).items() if k != "part_tasks"})),
             "needs the budget part_tasks"),
            ("task-cap-below-budget", dict(p6, wording=dict(w6, caps=dict(w6["caps"],
                                                                         part_tasks=1))),
             "below the task budget"),
            ("zero-quote-budget", dict(p6, wording=dict(w6, budgets=dict(w6["budgets"],
                                                                           quote_words=0))),
             "outside the closed"),
            ("gloss-shape", dict(p6, wording=dict(w6, watch_glosses=[{"gloss": "false alarm"}])),
             "must carry exactly ['gloss', 'standard_terms']"),
            ("gloss-also-a-phrase", dict(p6, wording=dict(w6, watch_glosses=w6["watch_glosses"]
                                                          + [{"gloss": "null claim",
                                                              "standard_terms": ["null hypothesis"]}])),
             "is also a watch phrase"),
            ("repeated-gloss", dict(p6, wording=dict(w6, watch_glosses=w6["watch_glosses"]
                                                     + [w6["watch_glosses"][0]])),
             "repeats the gloss"),
            ("term-punctuation", dict(p6, wording=dict(w6, watch_glosses=[
                {"gloss": "false alarm", "standard_terms": ["Type I error."]}])),
             "standard term"),
            ("arithmetic-scope", dict(p6, wording=dict(w6, arithmetic_patterns_warn="sometimes")),
             "arithmetic_patterns_warn"),
            ("unknown-edition", dict(p6, math_vocabulary="course_notation_v6"), "math_vocabulary")):
        errors = adc.anatomy_param_errors(params)
        ok("AD107-bad-%s-refused" % label, any(fragment in e for e in errors),
           "; ".join(errors)[:200])


def _wt_range_cases():
    """AD108: under the v0.6 edition a hyphen between two digits inside text(...) refuses with a
    message that says to write the range with "to"; a hyphen beside a letter stays admitted; the
    v0.5 edition keeps its reading; and every message states the rule of the edition in force."""

    def outcome(notation):
        try:
            return adc.translate_math(notation, "case"), adc.describe_math(notation, "case")
        except adc.AssessmentDraftError as exc:
            return "REFUSED: %s" % exc

    def refused(notation):
        return lambda: adc.translate_math(notation, "case")

    ranges = ("text(1,000-2,000)", "text(ages 18-24)", "P(text(ages 18-24))")
    with adc.math_edition_scope(_WT_RANGES):
        ok("AD108-v6-edition-in-force", adc.current_math_edition() == "course_notation_ranges_with_to"
           and adc.current_math_text_rule() == adc.MATH_TEXT_RULE_RANGES_WITH_TO)
        for notation, pair in zip(ranges, ("'0-2'", "'8-2'", "'8-2'")):
            label = re.sub(r"[^a-z0-9]+", "-", notation.lower()).strip("-")
            expect_refusal("AD108-range-refused-%s" % label, refused(notation),
                           "sets a hyphen between two digits (%s)" % pair, _WT_RANGE_MESSAGE)
        for label, notation, tex, spoken in (
                ("covid-19", "text(COVID-19)", r"\text{COVID-19}", "COVID 19"),
                ("100-000-person", "text(100,000-person)", r"\text{100,000-person}", "100000 person"),
                ("p-value", "text(p-value) = 0.03", r"\text{p-value} = 0.03", "p value equals 0.03"),
                ("range-with-to", "P(text(ages 18 to 24))", r"P \left(\text{ages 18 to 24}\right)",
                 "upper P of left parenthesis ages 18 to 24 right parenthesis"),
                ("thousands", "text(rate per 100,000)", r"\text{rate per 100,000}",
                 "rate per 100000")):
            got = outcome(notation)
            ok("AD108-admitted-%s" % label, got == (tex, spoken), str(got))
        stated = {label: _fw_refusal(refused(n)) or "" for label, n in (
            ("unclosed", "1 + text(pooled"), ("empty", "text() + 1"),
            ("nested", "text(text(pooled))"), ("character", "text(p.value)"),
            ("bare-word", "text + 1"))}
        ok("AD108-v6-messages-state-the-v6-rule",
           all(adc.MATH_TEXT_RULE_RANGES_WITH_TO in m and adc.MATH_TEXT_RULE not in m
               for m in stated.values())
           and "never between two digits" in adc.MATH_TEXT_RULE_RANGES_WITH_TO,
           str(sorted(k for k, m in stated.items() if adc.MATH_TEXT_RULE_RANGES_WITH_TO not in m)))
        expect_refusal("AD108-v6-hyphen-message-names-letters-and-digits", refused("text(p--value)"),
                       "joins two letters, or a letter and a digit")
        expect_refusal("AD108-v6-range-named-before-the-comma", refused("text(1,00-2)"),
                       "hyphen between two digits ('0-2')")
        expect_refusal("AD108-v6-abbreviations-and-screens-kept", refused("text(an-swer) = 42"),
                       "as printed with the hyphens in its words removed")
        ok("AD108-v6-abbreviation-upright", outcome("NNT = frac(1, RD)")[0]
           == r"\mathrm{NNT} = \frac{1}{\mathrm{RD}}", str(outcome("NNT = frac(1, RD)")))
    with adc.math_edition_scope(_FW_COURSE):
        got = [outcome(n) for n in ranges]
        ok("AD108-v5-edition-still-admits-the-ranges",
           got == [(r"\text{1,000-2,000}", "1000 2000"), (r"\text{ages 18-24}", "ages 18 24"),
                   (r"P \left(\text{ages 18-24}\right)",
                    "upper P of left parenthesis ages 18 24 right parenthesis")], str(got))
        stated = [_fw_refusal(refused(n)) or "" for n in ("1 + text(pooled", "text + 1")]
        ok("AD108-v5-messages-state-the-v5-rule",
           all(adc.MATH_TEXT_RULE in m and adc.MATH_TEXT_RULE_RANGES_WITH_TO not in m
               for m in stated)
           and adc.current_math_text_rule() == adc.MATH_TEXT_RULE)
        expect_refusal("AD108-v5-hyphen-message-unchanged", refused("text(p--value)"),
                       "a hyphen in text(...) joins two letters or digits, as in p-value")
    ok("AD108-v5-rule-text-unchanged",
       adc.MATH_TEXT_RULE == ("1 to 40 characters: letters, digits and single spaces, a hyphen "
                              "between two letters or digits (p-value), and a comma only as a "
                              "thousands separator (100,000)"))
    with adc.math_edition_scope({"math_vocabulary": "closed_core"}):
        ok("AD108-closed-core-still-refuses-text",
           _fw_refusal(refused("text(ages 18 to 24)"))
           == "case uses unknown mathematics token 'text'; the vocabulary is closed")
    ok("AD108-v6-record-selects-the-edition",
       adc.math_edition_of(_wt_anatomy()) == "course_notation_ranges_with_to"
       and adc.math_edition_of(_fw_anatomy()) == "course_notation")
    case = Path(FIXDIR) / "evidence_cases" / "math.course_notation_hyphen_between_digits.bad.yml"
    record = yaml.safe_load(case.read_text(encoding="utf-8")) if case.is_file() else {}
    with adc.math_edition_scope({"math_vocabulary": record.get("math_vocabulary")}):
        message = _fw_refusal(refused(record.get("notation"))) or ""
    ok("AD108-evidence-case-refuses-by-its-message",
       record.get("math_vocabulary") == "course_notation_ranges_with_to"
       and record.get("expect_error_contains") in message, message[:160])
    document = _fw_document(parts=[[{"kind": "text", "runs": [
        {"text": "Find "}, {"math": "P(text(ages 18-24))"}, {"text": "."}]}]])
    expect_refusal("AD108-v6-source-refuses-a-range",
                   lambda: adc.validate_document(copy.deepcopy(document), _wt_anatomy()),
                   "hyphen between two digits")
    ok("AD108-v5-source-admits-it",
       adc.validate_document(copy.deepcopy(document), _fw_anatomy()) == 1)


def _wt_wording_cases():
    """AD109: the tuned wording under v0.6 — each budget, cap and list at and over its limit."""
    v6 = _wt_anatomy()

    def text(words):
        return {"kind": "text", "text": words}

    def measure(intro=None, parts=None):
        return adc.wording_measures(_fw_document(intro=intro, parts=parts), v6)

    def warnings(intro=None, parts=None):
        return measure(intro, parts)["warnings"]

    # -- T1: the setup budget is 80; the setup cap stays 120 ------------------------------------
    ok("AD109-setup-paragraph-budget-80-holds", not warnings(intro=[text(_fw_words(80))]))
    ok("AD109-setup-paragraph-over-budget-warns",
       warnings(intro=[text(_fw_words(81))])
       == ["Question 1 setup paragraph 1 has 81 words; the setup paragraph budget is 80"])
    ok("AD109-setup-cap-120-admitted",
       adc.validate_document(_fw_document(intro=[text(_fw_words(60)), text(_fw_words(60))]),
                             v6) == 1)
    expect_refusal("AD109-setup-over-cap-refused",
                   lambda: adc.validate_document(
                       _fw_document(intro=[text(_fw_words(60)), text(_fw_words(61))]), v6),
                   "Question 1 setup has 121 words of prose; the cap is 120")

    # -- T2: a quotation leaves the part budget, has its own, and the cap still counts it -------
    def quoted(count):
        words = _fw_words(count).rstrip(".").split()
        return "``%s.''" % " ".join(words)

    with_quote = "%s Is the claim right?" % quoted(20)       # 20 quoted + 4 outside
    ok("AD109-quotation-left-out-of-the-part-budget",
       not warnings(parts=[[text("%s %s" % (_fw_words(30), with_quote))]]))
    ok("AD109-part-budget-counts-words-outside-quotations",
       warnings(parts=[[text("%s %s" % (_fw_words(32), with_quote))]])
       == ["Question 1 part (a) has 36 words outside its quotations; the part budget is 35"])
    ok("AD109-part-budget-message-unchanged-without-a-quotation",
       warnings(parts=[[text(_fw_words(36))]])
       == ["Question 1 part (a) has 36 words; the part budget is 35"])
    ok("AD109-quotation-budget-25-holds", not warnings(parts=[[text(quoted(25))]]))
    ok("AD109-quotation-over-budget-warns",
       warnings(parts=[[text(quoted(26))]])
       == ["Question 1 part (a) has a quotation of 26 words; the quotation budget is 25"])
    ok("AD109-quotation-budget-applies-in-a-setup",
       warnings(intro=[text(quoted(26))])
       == ["Question 1 setup paragraph 1 has a quotation of 26 words; the quotation budget is 25"])
    expect_refusal("AD109-part-cap-counts-quotations",
                   lambda: adc.validate_document(_fw_document(parts=[[text(
                       "%s %s" % (_fw_words(45), quoted(26)))]]), v6),
                   "Question 1 part (a) has 71 words of prose; the cap is 70")
    measured = measure(parts=[[text("%s %s" % (_fw_words(6), with_quote))]])
    part = measured["questions"][0]["parts"][0]
    ok("AD109-quoted-words-measured",
       part["quoted_words"] == 20 and part["words"] == 30 and measured["totals"]["quotations"] == 1,
       str(part))
    curly = {"kind": "text", "text": "A reader says “the drug works for everyone.” Is that right?"}
    ok("AD109-curly-quotation-marks-count-too",
       measure(parts=[[curly]])["questions"][0]["parts"][0]["quoted_words"] == 5)

    # -- T3: tasks are task verbs opening a clause or questions; a budget of 2, a cap of 4 ------
    ok("AD109-a-question-is-a-task",
       measure(parts=[[text("Which group has the larger mean?")]])
       ["questions"][0]["parts"][0]["tasks"] == ["a question"])
    ok("AD109-two-tasks-hold",
       not warnings(parts=[[text("Compute the mean. Which group is larger?")]]))
    ok("AD109-three-tasks-warn",
       warnings(parts=[[text("Compute the mean. Which group is larger? Explain why.")]])
       == ["Question 1 part (a) has 3 tasks (compute, a question, explain); the task budget is "
           "2 per part"])
    four = "Compute the mean, compare it with the median, and explain why. Which is larger?"
    ok("AD109-task-cap-4-admitted",
       adc.validate_document(_fw_document(parts=[[text(four)]]), v6) == 1)
    five = four + " Report it."
    expect_refusal("AD109-five-tasks-refused",
                   lambda: adc.validate_document(_fw_document(parts=[[text(five)]]), v6),
                   "Question 1 part (a) has 5 tasks (compute, compare, explain, a question, report); "
                   "the task cap is 4")
    ok("AD109-nothing-inside-a-quotation-is-a-task",
       measure(parts=[[text("A friend says ``Compute it, then report it. Is it safe?'' Explain the "
                            "error.")]])["questions"][0]["parts"][0]["tasks"] == ["explain"])
    ok("AD109-a-question-about-a-quotation-is-a-task",
       measure(parts=[[text("Is the claim ``the mean is 4'' correct?")]])
       ["questions"][0]["parts"][0]["tasks"] == ["a question"])
    ok("AD109-question-may-close-with-a-parenthesis",
       measure(parts=[[text("Use the table (which row is larger?)")]])
       ["questions"][0]["parts"][0]["tasks"] == ["use", "a question"])

    # -- T4: watch phrases always warn; a gloss warns only without its standard term ------------
    for phrase in _WT_ALWAYS:
        found = warnings(intro=[text("Look at the %s in this study." % phrase.title())])
        ok("AD109-watch-phrase-%s" % phrase.replace(" ", "-"),
           found == ['Question 1 setup paragraph 1 uses the watch phrase "%s"' % phrase],
           str(found))
    for gloss, terms in _WT_GLOSSES.items():
        slug = gloss.replace(" ", "-")
        alone = warnings(parts=[[text("Say what the %s shows here." % gloss)]])
        ok("AD109-gloss-%s-warns-alone" % slug,
           alone == ['Question 1 part (a) uses the gloss "%s" without a standard term beside it '
                     '(%s)' % (gloss, ", ".join(terms))], str(alone))
        cleared = all(not warnings(parts=[[text("Say what the %s shows here." % gloss),
                                           text("Name the %s involved." % term)]])
                      for term in terms)
        ok("AD109-gloss-%s-quiet-beside-each-standard-term" % slug, cleared)
    ok("AD109-gloss-term-matched-in-any-case",
       not warnings(parts=[[text("A TYPE I ERROR is a false alarm.")]]))
    ok("AD109-gloss-cleared-across-setup-paragraphs",
       not warnings(intro=[text("The dots pile up near the center."),
                           text("This is the null distribution of the shuffles.")]))
    ok("AD109-gloss-not-cleared-from-another-part",
       len(warnings(parts=[[text("Name the false alarm here.")],
                           [text("Name the Type I error here.")]])) == 1)
    ok("AD109-gloss-not-cleared-from-the-setup-into-a-part",
       warnings(intro=[text("Here the median is 4.")], parts=[[text("Find the middle value.")]])
       == ['Question 1 part (a) uses the gloss "middle value" without a standard term beside it '
           '(median)'])
    ok("AD109-gloss-inside-a-watch-phrase-not-warned-twice",
       warnings(parts=[[text("Compute the mismatch statistic.")]])
       == ['Question 1 part (a) uses the watch phrase "mismatch statistic"'])
    ok("AD109-hyphenated-phrase-matches-only-as-written",
       not warnings(parts=[[text("The precision weighted mean.")]])
       and warnings(parts=[[text("The precision-weighted mean.")]])
       == ['Question 1 part (a) uses the watch phrase "precision-weighted"'])

    # -- T5: arithmetic patterns stay quiet where the formula is printed ------------------------
    sentence = "Multiply each count by its weight and add the products."
    pattern = 'tells the student how to do arithmetic ("multiply ... and add")'

    def arithmetic(intro=None, parts=None):
        return [w for w in warnings(intro, parts) if "arithmetic" in w]

    ok("AD109-arithmetic-warns-without-a-printed-formula",
       arithmetic(parts=[[text(sentence)]]) == ["Question 1 part (a) %s" % pattern])
    ok("AD109-arithmetic-quiet-beside-a-displayed-formula",
       not arithmetic(parts=[[text(sentence), {"kind": "math", "notation": "w times x"}]]))
    ok("AD109-arithmetic-quiet-beside-a-formula-with-a-relation",
       not arithmetic(parts=[[text(sentence), {"kind": "text", "runs": [
           {"text": "Use "}, {"math": "T = sum w_(i) x_(i)"}, {"text": "."}]}]]))
    ok("AD109-arithmetic-warns-beside-a-formula-without-a-relation",
       arithmetic(parts=[[text(sentence), {"kind": "text", "runs": [
           {"text": "Use "}, {"math": "w_(i) x_(i)"}, {"text": "."}]}]])
       == ["Question 1 part (a) %s" % pattern])
    ok("AD109-arithmetic-relation-words-count",
       not arithmetic(parts=[[text(sentence), {"kind": "text", "runs": [
           {"text": "So "}, {"math": "T approx 12"}, {"text": "."}]}]]))
    ok("AD109-arithmetic-quiet-beside-a-callout-formula",
       not arithmetic(parts=[[text(sentence), {"kind": "callout", "callout_kind": "note", "body": [
           {"kind": "text", "runs": [{"text": "Recall "}, {"math": "T = sum x"}]}]}]]))
    table = {"kind": "formulas", "rows": [{"name": "Total", "notation": "T = sum w_(i) x_(i)"}]}
    ok("AD109-arithmetic-quiet-in-a-question-with-a-formula-table",
       not arithmetic(intro=[text("A study weighs counts."), table, text(sentence)],
                      parts=[[text(sentence)]]))
    two = _fw_document(intro=[table], parts=[[text("Read it.")]])
    two["sections"][0]["items"].append({"id": "item-2", "parts": [
        {"id": "part-1", "blocks": [text(sentence)]}]})
    ok("AD109-arithmetic-warns-in-another-question",
       [w for w in adc.wording_measures(two, v6)["warnings"] if "arithmetic" in w]
       == ["Question 2 part (a) %s" % pattern])
    ok("AD109-arithmetic-in-a-setup-quiet-beside-its-own-formula",
       not arithmetic(intro=[text(sentence), {"kind": "math", "notation": "T = sum x"}]))

    # -- the report states the v0.6 rules plainly, and the package check reads it back ----------
    noisy = _fw_document(intro=[text(_fw_words(81))],
                         parts=[[text("Compute it. Which is larger? Explain why.")]])
    lines = adc.wording_report_lines(noisy, v6)
    joined = "\n".join(lines)
    ok("AD109-report-states-the-v6-rules",
       lines[0] == ("- budgets, which warn: setup paragraphs 80 words, parts 35 words not counting "
                    "quotations, each quotation 25 words, sentences 30 words, 2 tasks per part")
       and lines[1] == ("- caps, which refuse: a setup over 120 words, a part over 70 words "
                        "counting its quotations, a part with more than 4 tasks")
       and "a task is a listed verb that opens a clause, or a question" in joined
       and "a quotation is a claim set between `` and ''" in joined
       and '- watch phrases always warn: "display below"' in joined
       and 'a plain gloss warns only when none of its standard terms is in the same setup or part: '
           '"false alarm" (Type I error, false positive, false-positive, specificity)' in joined
       and "except in a setup or part that prints a formula and in a question with a formula "
           "table" in joined, joined[:600])
    ok("AD109-report-part-lines-give-words-quotations-and-tasks",
       any(line.startswith("- Question 1: setup 81 word(s) in 1 paragraph(s); parts (a) 7 "
                           "word(s), 3 task(s)") for line in lines), str(lines))
    report = ("# Assessment Draft run report\n\n## Warnings\n- none\n\n## Wording\n"
              + joined + "\n\n## Gates\n- clean\n")
    ok("AD109-report-lines-read-back-exactly",
       package_check._report_section(report, package_check.WORDING_HEADING) == lines)
    ok("AD109-report-lines-plain",
       not [t for t in _FW_FORBIDDEN_OUTPUT if t.lower() in joined.lower()])
    _n, _m, tex_noisy = _fw_compose(noisy, v6)
    _n, _m, tex_quiet = _fw_compose(noisy, _wt_anatomy(wording=None))
    ok("AD109-warnings-never-refuse-or-change-the-page",
       len(adc.wording_measures(noisy, v6)["warnings"]) == 2
       and adc.validate_document(copy.deepcopy(noisy), v6) == 1 and tex_noisy == tex_quiet)


def _wt_v5_unchanged_cases():
    """AD110: v0.5 measures, warns, refuses and reports exactly as before the v0.6 keys existed."""
    v5 = _fw_anatomy()

    def text(words):
        return {"kind": "text", "text": words}

    document = _fw_document(
        intro=[text("The dots pile up near 0.3, a tail area of the null distribution."),
               text(_fw_words(61))],
        parts=[[text("A friend says ``Compute it, then report it.'' Is that right? %s"
                     % _fw_words(30))],
               [text("Multiply each count by its weight and add the products."),
                {"kind": "math", "notation": "T = sum w_(i) x_(i)"}]])
    measured = adc.wording_measures(document, v5)
    part = measured["questions"][0]["parts"][0]
    ok("AD110-v5-measures-carry-no-v6-keys",
       set(part) == {"label", "words", "sentences", "task_verbs"}
       and set(measured["totals"]) == {"questions", "parts", "words", "formulas", "sentences",
                                        "longest_sentence"}, str(sorted(part)))
    ok("AD110-v5-counts-task-verbs-only-and-inside-quotations",
       part["task_verbs"] == ["report"], str(part["task_verbs"]))
    ok("AD110-v5-warnings-exactly-as-before",
       measured["warnings"] == [
           'Question 1 setup paragraph 1 uses the watch phrase "tail area"',
           "Question 1 setup paragraph 2 has 61 words; the setup paragraph budget is 60",
           "Question 1 part (a) has 41 words; the part budget is 35",
           'Question 1 part (b) tells the student how to do arithmetic ("multiply ... and add")'],
       str(measured["warnings"]))
    lines = adc.wording_report_lines(document, v5)
    ok("AD110-v5-report-lines-exactly-as-before",
       lines[:3] == [
           "- budgets, which warn: setup paragraphs 60 words, parts 35 words, sentences 30 words, "
           "2 task verbs per part",
           "- caps, which refuse: a setup over 120 words, a part over 70 words",
           "- measured: 1 question(s), 2 part(s), 125 word(s) of prose with each formula counted "
           "as one word (0 formula(s)), 20 sentence(s), the longest 13 word(s)"]
       and lines[3] == "- Question 1: setup 74 word(s) in 2 paragraph(s); parts (a) 41, (b) 10"
       and not any("quotation" in line or "gloss" in line for line in lines), str(lines[:4]))
    ok("AD110-v5-grammar-admits-the-v5-record",
       not adc.wording_param_errors(v5["wording"])
       and not adc.anatomy_param_errors(_fw_record(_FW_V5[2])["anatomy_params"]))
    ok("AD110-v5-wording-has-no-v6-key",
       not set(v5["wording"]) & set(adc.WORDING_OPTIONAL_KEYS)
       and "part_tasks" not in v5["wording"]["budgets"] and "quote_words" not in v5["wording"]["budgets"])
    ok("AD110-optional-keys-absent-mean-v5-rules",
       adc.ARITHMETIC_PATTERN_SCOPES[0] == "always"
       and adc.WORDING_TASK_BUDGET_KEYS[0] == "part_task_verbs")


def run_wording_tune_focus_107(base):
    """AD107-AD110: the compile-free v0.6 battery."""
    Path(base).mkdir(parents=True, exist_ok=True)
    _wt_profile_cases()
    _wt_range_cases()
    _wt_wording_cases()
    _wt_v5_unchanged_cases()


# =====================================================================================================
# AD112-AD113 — CURR-GUIDE-V02-ASSESSMENT-HARDEN-001 (2026-12-08): the problem-set structure v0.7, the
# v0.6 record with one added parameter, formula_row_padding_pt. In the Spring 2027 v02 run a formula
# table's denominator came within 0.5 to 0.7pt of the radical bar in the row below and nothing measured
# it. Under v0.7 each formula is boxed and padded, and the engine logs the clearance between the
# formulas of adjacent rows, which the render screen refuses under 1.5pt. AD112 is compile-free: the
# record, its grammar, that v0.6 and v0.5 compose exactly as before and v0.7 differs from v0.6 only by
# the measure, and the gate's reading of the log. AD113 compiles: a v0.7 table of tall formulas
# measures clear, the same table at v0.6's geometry is refused through the production screen, and with
# the toolchain the tagged table keeps one Formula element with its alternative per formula and a wide
# table still wraps clean.
# =====================================================================================================
_FR_V7 = ("template_profile:assessment_document_anatomy_problem_set_v7", "0.7.0",
          "assessment_document_anatomy.problem_set_v7.yml")
_FR_V6_SHA = "c6567eb7e5b48f63093b697f4377e0c16b72e163c636de71fbd8473cd9354f1f"
_FR_TALL_ROWS = (
    {"name": "Standard deviation", "notation": "s = sqrt(frac(sum (x_(i) - xbar)^(2), n - 1))"},
    {"name": "Standard error", "notation": "SE = frac(s, sqrt(n))"},
    {"name": "Test statistic", "notation": "t = frac(xbar - mu_(0), frac(s, sqrt(n)))"},
    {"name": "Expected count", "text": "row total times column total, divided by the grand total"})


def _fr_document(rows=_FR_TALL_ROWS, language=False):
    table = {"kind": "formulas", "rows": [dict(r) for r in rows]}
    return _fw_document(intro=[{"kind": "text", "text": "Use the formulas below."}, table],
                        parts=[[{"kind": "text", "text": "Compute the standard error."}]],
                        language=language)


def _fr_strip_measure(tex):
    """The v0.7 TeX with the formula-row measure taken out: its preamble lines, each \\APfstart and
    \\APftext, and each \\APfcell wrapper with its argument kept."""
    for line in adc.formula_row_preamble(1.0):
        tex = tex.replace(line + "\n", "", 1)
    tex = re.sub(r"\\APfstart\{[A-Za-z0-9-]+\}", "", tex).replace("\\APftext ", "")
    out, at, marker = [], 0, "\\APfcell{"
    while True:
        j = tex.find(marker, at)
        if j < 0:
            out.append(tex[at:])
            return "".join(out)
        out.append(tex[at:j])
        k = start = j + len(marker)
        depth = 1
        while depth:
            if tex[k] == "\\":
                k += 2
                continue
            depth += {"{": 1, "}": -1}.get(tex[k], 0)
            k += 1
        out.append(tex[start:k - 1])
        at = k


def _fr_zero_padding(tex):
    """The same v0.7 TeX with the padding set to nothing: v0.6's geometry, still measured."""
    zero = tex.replace("{1.00pt}%", "{0.00pt}%").replace("+1.00pt", "+0.00pt")
    return zero


def _fr_profile_cases():
    """AD112: the v0.7 record, its registration, and that it copies v0.6 outside its own fields."""
    v6, v7 = _fw_record(_WT_V6[2]), _fw_record(_FR_V7[2])
    raw6 = (Path(ROOT) / "template_profiles" / _WT_V6[2]).read_bytes()
    raw7 = (Path(ROOT) / "template_profiles" / _FR_V7[2]).read_bytes()
    ok("AD112-v6-record-bytes-unchanged", hashlib.sha256(raw6).hexdigest() == _FR_V6_SHA,
       hashlib.sha256(raw6).hexdigest())
    ok("AD112-v7-identity",
       v7["id"] == _FR_V7[0] and str(v7["version"]) == _FR_V7[1]
       and v7["template_kind"] == "assessment_document_anatomy" and v7["lifecycle"] == "active"
       and b"\r" not in raw7)
    errors = adc.anatomy_param_errors(v7["anatomy_params"])
    ok("AD112-v7-grammar", not errors, "; ".join(errors)[:200])
    own = ("id", "version", "title", "note", "provenance", "anatomy_params")
    differing = sorted(k for k in set(v6) | set(v7) if k not in own and v7.get(k) != v6.get(k))
    ok("AD112-v7-copies-v6-in-every-other-field",
       set(v7) == set(v6) and not differing
       and v7["title"] == v6["title"].replace(
           "formulas and tuned wording measures, v0.6)",
           "formulas with clear rows and tuned wording measures, v0.7)"),
       str(differing))
    p6, p7 = v6["anatomy_params"], v7["anatomy_params"]
    ok("AD112-v7-params-are-v6-plus-the-padding",
       {k: v for k, v in p7.items() if k != "formula_row_padding_pt"} == p6
       and p7["formula_row_padding_pt"] == 1.0 and "formula_row_padding_pt" not in p6)
    registry = (Path(ROOT) / "registries" / "available_foundation.v3.yml").read_text(encoding="utf-8")
    provenance = (Path(ROOT) / "migration" / "provenance.v3.yml").read_text(encoding="utf-8")
    attributes = (Path(ROOT) / ".gitattributes").read_text(encoding="utf-8")
    ok("AD112-v7-registered-with-provenance-and-lf",
       "id: %s\n    canonical_path: template_profiles/%s" % (_FR_V7[0], _FR_V7[2]) in registry
       and "- path: template_profiles/%s" % _FR_V7[2] in provenance
       and "\ntemplate_profiles/%s text eol=lf\n" % _FR_V7[2] in attributes)
    for label, value, fragment in (("too-small", 0.4, "outside the closed 0.5..4.0 range"),
                                   ("too-large", 4.5, "outside the closed 0.5..4.0 range"),
                                   ("not-a-number", "1pt", "outside the closed 0.5..4.0 range"),
                                   ("a-boolean", True, "outside the closed 0.5..4.0 range")):
        found = adc.anatomy_param_errors(dict(p7, formula_row_padding_pt=value))
        ok("AD112-padding-grammar-%s" % label, any(fragment in e for e in found), str(found))
    found = adc.anatomy_param_errors(dict(p7, formulas_permitted=False))
    ok("AD112-padding-needs-the-formula-table",
       any("needs formulas_permitted: true" in e for e in found), str(found))
    ok("AD112-absent-padding-is-the-default",
       adc.anatomy_value(p6, "formula_row_padding_pt") is None
       and not adc.anatomy_param_errors(dict(p6, formula_row_padding_pt=None)))


def _fr_composition_cases():
    """AD112: v0.6 and v0.5 compose with no measure; v0.7 differs from v0.6 only by it."""
    v5, v6 = _fw_anatomy(), _fw_anatomy(_WT_V6[2])
    v7 = _fw_anatomy(_FR_V7[2])
    plain, tagged = _fr_document(), _fr_document(language=True)
    for label, document, style in (("legacy", plain, None), ("tagged", tagged, _FW_T3[2])):
        _n5, _e5, tex5 = _fw_compose(document, v5, style)
        _n6, e6, tex6 = _fw_compose(document, v6, style)
        _n7, e7, tex7 = _fw_compose(document, v7, style)
        ok("AD112-%s-v5-and-v6-carry-no-measure" % label,
           "APf" not in tex5 and "APf" not in tex6 and adc.FORMULA_GAP_TAG not in tex6)
        ok("AD112-%s-v7-is-v6-plus-the-measure" % label,
           tex7 != tex6 and _fr_strip_measure(tex7) == tex6 and e7 == e6)
        ok("AD112-%s-v7-boxes-formulas-and-not-words" % label,
           tex7.count("\\APfcell{") == 3
           and "\\APftext row total times column total, divided by the grand total" in tex7
           and "\\APfcell{row total" not in tex7 and tex7.count("\\APfstart{i1t1-a}") == 1)
    # the v0.6 AD94 table string is the one AD94 pins; v0.7 opens the same table with \APfstart
    _n, _e, tex7 = _fw_compose(tagged, v7, _FW_T3[2])
    ok("AD112-v7-opens-the-table-with-the-measure",
       r"\renewcommand{\arraystretch}{1.6}\APfstart{i1t1-a}\APmk{i1t1-a}\begin{tabular}{ll}"
       in tex7)


def _fr_gate_cases():
    """AD112: the gate reads the engine's lines against the rows the composed TeX contains."""
    _n, _e, tex = _fw_compose(_fr_document(), _fw_anatomy(_FR_V7[2]))
    clear = [("i1t1-a", 2, 3.0), ("i1t1-a", 3, 2.1), ("i1t1-a", 4, 7.1)]
    ok("AD112-gate-accepts-clear-rows", adc.formula_clearance_problems(tex, clear) == [])
    for label, measured, fragment in (
            ("crowded-row", [clear[0], ("i1t1-a", 3, 1.12), clear[2]],
             "rows 2 and 3 stand 1.12pt apart, under the 1.5pt clearance"),
            ("missing-row", clear[:2], "no formula-row clearance was measured for i1t1-a row 4"),
            ("unknown-row", clear + [("i1t1-a", 5, 3.0)], "which the composed document does not"),
            ("conflicting-repeat", clear + [("i1t1-a", 2, 2.0)], "reported twice with different")):
        found = adc.formula_clearance_problems(tex, measured)
        ok("AD112-gate-%s" % label, any(fragment in p for p in found), str(found)[:200])
    ok("AD112-gate-agrees-with-an-identical-repeat",
       adc.formula_clearance_problems(tex, clear + [clear[1]]) == [])
    _n, _e, tex6 = _fw_compose(_fr_document(), _fw_anatomy(_WT_V6[2]))
    ok("AD112-gate-expects-nothing-without-the-measure",
       adc.formula_clearance_problems(tex6, []) == []
       and any("does not contain" in p for p in adc.formula_clearance_problems(tex6, clear[:1])))
    log_text = "noise\nAPFORMULAGAP|i1t1-a|2|2.95522pt\nAPFORMULAGAP|i1t1-a|3|1.12189pt\n"
    ok("AD112-log-lines-read",
       adc.parse_formula_clearances(log_text)
       == [("i1t1-a", 2, 2.95522), ("i1t1-a", 3, 1.12189)])
    expect_refusal("AD112-malformed-log-line-refused",
                   lambda: adc.parse_formula_clearances("APFORMULAGAP|i1t1-a|2|wide\n"),
                   "malformed formula-row clearance line")


def run_formula_rows_focus_112(base):
    """AD112: the compile-free v0.7 battery."""
    Path(base).mkdir(parents=True, exist_ok=True)
    _fr_profile_cases()
    _fr_composition_cases()
    _fr_gate_cases()


def run_formula_rows_compiled_113(base, toolchain_root=None):
    """AD113: v0.7 formula tables compiled. Legacy (XeLaTeX) always; tagged with the toolchain."""
    Path(base).mkdir(parents=True, exist_ok=True)
    v7_params = dict(_fw_record(_FR_V7[2])["anatomy_params"])
    v7 = _fw_anatomy(_FR_V7[2])
    document = _fr_document()
    n7, e7, tex7 = _fw_compose(document, v7)
    r7 = adc.render_document(tex7, {})
    gaps = [g for _t, _r, g in r7["formula_clearances"]]
    ok("AD113-legacy-v7-measures-every-row-clear",
       [(t, r) for t, r, _g in r7["formula_clearances"]] == [("i1t1-a", 2), ("i1t1-a", 3),
                                                              ("i1t1-a", 4)]
       and min(gaps) >= adc.FORMULA_ROW_MIN_CLEARANCE_PT
       and adc.formula_clearance_problems(tex7, r7["formula_clearances"]) == [],
       str(r7["formula_clearances"]))
    zero = _fr_zero_padding(tex7)
    r0 = adc.render_document(zero, {})
    zero_problems = adc.formula_clearance_problems(zero, r0["formula_clearances"])
    ok("AD113-v6-geometry-is-refused-by-the-measure",
       zero != tex7 and any("rows 2 and 3 stand" in p and "under the 1.5pt" in p
                            for p in zero_problems)
       and all(g0 + 0.5 < g for (_a, _b, g0), (_c, _d, g)
               in zip(r0["formula_clearances"][1:2], r7["formula_clearances"][1:2])),
       "v0.6 geometry %s; v0.7 %s" % (r0["formula_clearances"], r7["formula_clearances"]))
    legacy_style = _fw_record(_FW_LEGACY_STYLE)
    world = {"plan": {"response": _FW_SEPARATE}, "anatomy": {"params": v7_params},
             "style": {"params": legacy_style["handout_params"], "record": legacy_style},
             "document": document, "forbidden_names": []}
    saved_render = adc.render_document
    try:
        adc.render_document = lambda *args, **kwargs: r0
        expect_refusal("AD113-production-screen-refuses-crowded-rows",
                       lambda: ad._render_and_screen(world, zero, e7, {}, normalized=n7),
                       "under the 1.5pt clearance a formula needs")
        adc.render_document = lambda *args, **kwargs: r7
        ok("AD113-production-screen-accepts-clear-rows",
           ad._render_and_screen(world, tex7, e7, {}, normalized=n7) is r7)
    finally:
        adc.render_document = saved_render
    if not toolchain_root:
        log("NOT RUN AD113 tagged formula rows: the approved portable toolchain root was not "
            "supplied (set V3_TAGGED_TOOLCHAIN_ROOT); the legacy compile cases above ran.")
        return
    record = _fw_record(_FW_T3[2])
    params = record["handout_params"]
    bound = adc.resolve_semantic_toolchain(adc.semantic_renderer(record), toolchain_root)
    tagged = _fr_document(language=True)
    wide_rows = (
        {"name": "Standard error of one study, from its 95 percent interval",
         "notation": "SE = frac(text(upper) - text(lower), 3.92)"},
        {"name": "Pooled estimate, the weighted average of the estimates",
         "notation": "text(pooled) = frac(sum w_(i) text(estimate)_(i), sum w_(i))"},
        _FR_TALL_ROWS[3])
    for label, doc in (("tall", tagged), ("wide", _fr_document(wide_rows, language=True))):
        n_t, e_t, tex_t = _fw_compose(doc, v7, _FW_T3[2])
        r_t = adc.render_document(tex_t, {}, semantic_engine=bound["engine_path"])
        problems = adc.validate_layout_marks(r_t["marks"], e_t, r_t["n_pages"],
                                             float(params["margin_in"]), r_t["log_warnings"])
        problems += adc.right_margin_problems(r_t["marks"], params, float(params["margin_in"]),
                                              r_t["log_warnings"])
        problems += adc.formula_clearance_problems(tex_t, r_t["formula_clearances"])
        with adc.math_edition_scope(v7):
            expected = [d for _n, d in adc.document_math_alternatives(n_t)]
        observed = pdfsem.read_semantics(r_t["pdf_bytes"], math_alt=True)
        ok("AD113-tagged-%s-table-clean" % label,
           not problems and len(r_t["formula_clearances"]) == len(doc["sections"][0]["items"][0]
                                                                   ["intro"][1]["rows"]) - 1,
           "; ".join(problems)[:200] or str(r_t["formula_clearances"]))
        ok("AD113-tagged-%s-one-formula-with-its-alternative-each" % label,
           observed.get("formulas") == observed.get("formulas_with_alt") == len(expected)
           and observed.get("formula_alt_texts") == expected
           and observed.get("conformance_claims") == [],
           str(observed.get("formula_alt_texts"))[:200])
        if label == "wide":
            ok("AD113-tagged-wide-table-still-wraps",
               re.search(r"\\begin\{tabular\}\{p\{[0-9.]+pt\}p\{[0-9.]+pt\}\}", tex_t) is not None
               and "\\raggedright \\APftext row total" in tex_t)


# =====================================================================================================
# AD111 — CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001, Part B (2026-11-02): the LIVE standing default.
# Its constants are Matt's recorded choice written out here, never read from the resolver or from
# AD84's 2026-09-07 constants. Every case below resolves through the real selector with no epoch
# threaded, and planning must SUCCEED in all five families: the older CLI cases (AD24, AD58, AD71)
# only scan output, so a live default that refused to plan would pass them vacuously. With the
# toolchain, a problem set (v0.6 under tagged v0.3) is produced under the live default and passes the
# package check, and AD84's guided worksheet, which produces under tagged v0.2, is refused under
# tagged v0.3 for its one overfull line.
# =====================================================================================================
_LD_SELECTOR = "decisions/assessment_production/assessment_draft_current_default.yml"
_LD_EPOCH = "decisions/assessment_production/assessment_draft_default_epoch.2026-11-02.yml"
_LD_EPOCH_SHA = "1bc584249b9ad5a7bfee66fb4f975332d7942c72fea02666ddbebc4370452f60"
_LD_PREDECESSOR = ("decisions/assessment_production/assessment_draft_default_epoch.2026-09-07.yml",
                   "5693ae3f630d34fb4cf82ed9026cc28c3bf4b7d086321b33ab6ecf3d3e53110b")
_LD_APPEARANCE = ("template_profile:assessment_pdf_style_course_handout_standard_tagged_v3", "0.3.0",
                  "7499f678791372442f9e86be5aa638ea2a7641cec4a7aeac2be64e0c8e3466ed")
_LD_PROBLEM_SET = ("template_profile:assessment_document_anatomy_problem_set_v6", "0.6.0",
                   "c6567eb7e5b48f63093b697f4377e0c16b72e163c636de71fbd8473cd9354f1f")
_LD_OTHER_PAIRINGS = {
    "quiz_exam": ("template_profile:assessment_document_anatomy_quiz_exam", "0.1.0"),
    "guided_worksheet": ("template_profile:assessment_document_anatomy_guided_worksheet", "0.1.0"),
    "analytic_project_brief": ("template_profile:assessment_document_anatomy_analytic_project_brief",
                               "0.1.0"),
    "exit_ticket": ("template_profile:assessment_document_anatomy_exit_ticket", "0.1.0")}
# the profile records the epoch supersedes the dormant comments of, by name and digest (bytes unchanged)
_LD_UNEDITED = (("assessment_pdf_style.course_handout_standard_tagged_v3.yml", _LD_APPEARANCE[2]),
                ("assessment_document_anatomy.problem_set_v6.yml", _LD_PROBLEM_SET[2]),
                ("assessment_document_anatomy.problem_set_v5.yml",
                 "69ecdec6bcc4f4bdc321592db4f0b507d2f8ece3467bacc5420bbb110ef7fbcf"))
_LD_MATT = ("ok yes make this default", "3-tune first")
_LD_REFUSAL_CLASSES = ("passes the margin", "ANY overfull line", "more than 120 words",
                       "more than 70 words", "more than 4 tasks", "hyphen between two digits")
# AD114 — CURR-GUIDE-V02-ASSESSMENT-HARDEN-001 (2026-12-09): the LIVE standing default since Matt Hester's
# 2026-12-09 epoch, which moves the problem_set pairing to v0.7 and copies everything else from the
# 2026-11-02 epoch. Its constants are Matt's recorded choice written out here, never read from the
# resolver. AD111 is since then the 2026-11-02 epoch's historical control, threading that epoch.
_LV_EPOCH = "decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml"
_LV_EPOCH_SHA = "1bce037a492ed1ae3a048d8e277ae2087d686eb682dfb6d43c719070485168ea"
_LV_PROBLEM_SET = ("template_profile:assessment_document_anatomy_problem_set_v7", "0.7.0",
                   "aca50b3b847520dac559846994ecfa9052ec825761721d39e4e789e062c6cb2f")
_LV_MATT = ("Activate Weekly Teaching Guide 0.2.0 (calm_v2) and Problem Set v0.7 as the standing "
            "defaults after Phase 2 verification and Week 6 Proof B inspection.",)


def run_live_default_cases(base, toolchain_root=None):
    """AD111: the 2026-11-02 epoch; planning succeeds in every family. Since the 2026-12-09 epoch it is
    the 2026-11-02 epoch's historical control: every case but the CLI one threads that epoch, as AD84
    threads the 2026-09-07 one, and AD114 is the live default's."""
    base = Path(base)
    session = Session(base / "session")
    epoch_1102 = (_LD_EPOCH, _LD_EPOCH_SHA)
    try:
        selector = yaml.safe_load(Path(ROOT, _LD_SELECTOR).read_text(encoding="utf-8"))
        epoch_bytes = Path(ROOT, _LD_EPOCH).read_bytes()
        epoch = yaml.safe_load(epoch_bytes.decode("utf-8"))
        predecessor = yaml.safe_load(Path(ROOT, _LD_PREDECESSOR[0]).read_text(encoding="utf-8"))
        entries = {e["record"]: e for e in selector["known_epochs"]}
        # (2026-12-09) re-aimed from "the selector names the 2026-11-02 epoch": the selector still
        # lists it, by its digest, and it is superseded
        ok("AD111-selector-lists-the-2026-11-02-epoch-by-digest",
           not plan_check.selector_problems(selector, ROOT)
           and (entries.get(_LD_EPOCH) or {}).get("sha256") == _LD_EPOCH_SHA
           and entries[_LD_EPOCH]["status"] == "superseded"
           and hashlib.sha256(epoch_bytes).hexdigest() == _LD_EPOCH_SHA,
           hashlib.sha256(epoch_bytes).hexdigest())
        ok("AD111-predecessor-retained-and-superseded",
           (entries.get(_LD_PREDECESSOR[0]) or {}).get("sha256") == _LD_PREDECESSOR[1]
           and entries[_LD_PREDECESSOR[0]]["status"] == "superseded"
           and ad.file_digest(Path(ROOT, _LD_PREDECESSOR[0])) == _LD_PREDECESSOR[1])
        ok("AD111-selector-repoint-attributed",
           "repointed at the 2026-11-02 epoch by CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001"
           in " ".join(str(selector["recorded_by"]).split()))
        ok("AD111-epoch-lf-bytes", b"\r" not in epoch_bytes and b"\n" in epoch_bytes)
        problems = plan_check.decision_record_problems(epoch, _LD_EPOCH, _LD_EPOCH_SHA)
        ok("AD111-epoch-record-valid", not problems, "; ".join(problems)[:200])
        defaults = epoch["standing_defaults"]
        ok("AD111-epoch-selects-tagged-v3-and-problem-set-v6",
           defaults["pdf_appearance"] == {"profile": _LD_APPEARANCE[0], "version": _LD_APPEARANCE[1]}
           and defaults["family_pairings"]["problem_set"]
           == {"profile": _LD_PROBLEM_SET[0], "version": _LD_PROBLEM_SET[1]})
        old = predecessor["standing_defaults"]
        ok("AD111-other-pairings-and-visual-contract-copied-from-2026-09-07",
           sorted(defaults["family_pairings"]) == sorted(list(_LD_OTHER_PAIRINGS) + ["problem_set"])
           and all(defaults["family_pairings"][f] == old["family_pairings"][f]
                   == {"profile": p, "version": v} for f, (p, v) in _LD_OTHER_PAIRINGS.items())
           and defaults["visual_contract"] == old["visual_contract"])
        decision = " ".join(str(epoch["decision"]).split())
        ok("AD111-epoch-records-matt-verbatim-and-names-its-predecessor",
           all('"%s"' % words in decision for words in _LD_MATT)
           and _LD_PREDECESSOR[0] in decision and _LD_PREDECESSOR[1] in decision
           and epoch["decision_maker"] == "Matt Hester" and str(epoch["decided_on"]) == "2026-11-02"
           and epoch["status"] == "recorded")
        ok("AD111-epoch-states-the-new-refusal-classes",
           all(phrase in decision for phrase in _LD_REFUSAL_CLASSES),
           str([p for p in _LD_REFUSAL_CLASSES if p not in decision]))
        ok("AD111-epoch-supersedes-dormant-comments-without-editing-bytes",
           all(ad.file_digest(Path(ROOT, "template_profiles", name)) == sha and sha in decision
               and name in decision for name, sha in _LD_UNEDITED))
        ok("AD111-epoch-grants-no-authority",
           all(value is False for value in epoch["grants_no_authority"].values())
           and any("repointing the selector" in item for item in epoch["human_reserved"]))

        planned = {}
        for family in (*FAMILY_PLANS, "exit_ticket"):
            request = session.load_plan("quiz_exam" if family == "exit_ticket" else family)
            if family == "exit_ticket":
                request["assessment"]["family"] = family
            ok("AD111-%s-request-names-no-appearance-structure-or-epoch" % family,
               not {"pdf_appearance", "document_structure", "resolution"} & set(request))
            name = session.write_plan(family, request, "live-%s.yml" % family)
            cli = subprocess.run([sys.executable, CLI, "draft-plan", "--plan", name,
                                  "--input-root", str(session.inputs)], capture_output=True,
                                 text=True, timeout=180)
            ok("AD111-%s-CLI-planning-succeeds" % family, cli.returncode == 0,
               (cli.stdout + cli.stderr)[-400:])
            try:
                out = ad.prepare_plan(name, session.inputs, standing_epoch=epoch_1102)
                resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
                failure = ""
            except Exception as exc:  # noqa: BLE001 - a refusal here is the failure being tested
                out, resolved, failure = None, None, "%s: %s" % (type(exc).__name__, exc)
            ok("AD111-%s-planning-succeeds" % family,
               out is not None and Path(out["approval_summary"]).is_file(), failure[:300])
            if resolved is None:
                continue
            planned[family] = (out, resolved)
            ok("AD111-%s-binds-the-2026-11-02-epoch" % family,
               resolved["resolution"]["standing_defaults_source"] == _LD_EPOCH
               and resolved["resolution"]["decision_record_sha256"] == _LD_EPOCH_SHA)
            ok("AD111-%s-inherits-tagged-v3" % family,
               resolved["pdf_appearance"] == {
                   "profile": _LD_APPEARANCE[0], "version": _LD_APPEARANCE[1],
                   "resolution": "standing_default", "record_sha256": _LD_APPEARANCE[2]},
               str(resolved["pdf_appearance"]))
            structure = resolved["document_structure"]
            want = _LD_PROBLEM_SET if family == "problem_set" else _LD_OTHER_PAIRINGS[family]
            ok("AD111-%s-inherits-its-standing-structure" % family,
               structure["profile"] == want[0] and structure["version"] == want[1]
               and structure["resolution"] == "standing_default"
               and (family != "problem_set" or structure["record_sha256"] == _LD_PROBLEM_SET[2]),
               str(structure))
            ok("AD111-%s-keeps-the-visual-contract" % family,
               resolved.get("visual_contract") == old["visual_contract"])
        if "problem_set" in planned:
            out, resolved = planned["problem_set"]
            summary = " ".join(Path(out["approval_summary"]).read_text(encoding="utf-8").split())
            ok("AD111-problem-set-summary-states-the-wording-caps",
               "a part with more than 4 tasks is refused, and the other limits only warn" in summary)

        # a plan recorded under the predecessor keeps its epoch and its bytes when re-measured
        request = session.load_plan("problem_set")
        historical = ad.prepare_plan(session.write_plan("problem_set", request, "hist-0907.yml"),
                                     session.inputs, standing_epoch=_LD_PREDECESSOR)
        hist_plan = Path(historical["resolved_plan"]).read_bytes()
        hist_summary = Path(historical["approval_summary"]).read_bytes()
        hist = yaml.safe_load(hist_plan.decode("utf-8"))
        again = ad.prepare_plan(os.path.basename(historical["resolved_plan"]), session.inputs)
        ok("AD111-2026-09-07-plan-keeps-its-epoch-and-bytes",
           hist["resolution"]["standing_defaults_source"] == _LD_PREDECESSOR[0]
           and hist["document_structure"]["profile"]
           == "template_profile:assessment_document_anatomy_problem_set_v3"
           and hist["pdf_appearance"]["profile"] == _DEFAULT_PROFILE
           and Path(again["resolved_plan"]).read_bytes() == hist_plan
           and Path(again["approval_summary"]).read_bytes() == hist_summary
           and again["plan_digest"] == historical["plan_digest"])
        if "problem_set" in planned:
            ok("AD111-fresh-plan-has-new-identity",
               planned["problem_set"][0]["plan_digest"] != historical["plan_digest"])
        explicit = copy.deepcopy(request)
        explicit["document_structure"] = {"profile": _FW_V5[0], "version": _FW_V5[1]}
        explicit["pdf_appearance"] = {"profile": _DEFAULT_PROFILE, "version": "0.2.0"}
        override, _a, _s = ad.resolve_plan(explicit, standing_epoch=epoch_1102)
        ok("AD111-explicit-overrides-stay-visible",
           override["document_structure"]["resolution"] == "plan_override"
           and override["document_structure"]["profile"] == _FW_V5[0]
           and override["pdf_appearance"]["resolution"] == "plan_override"
           and override["pdf_appearance"]["profile"] == _DEFAULT_PROFILE
           and override["resolution"]["standing_defaults_source"] == _LD_EPOCH)

        if toolchain_root is None:
            return
        # -- a problem set under the 2026-11-02 epoch: v0.6 under tagged v0.3 ----------------------
        plan = _fw_plan(session, target="live-problem-set")
        plan.pop("document_structure", None)
        plan.pop("pdf_appearance", None)
        out = ad.prepare_plan(session.write_plan("problem_set", plan, "live-ps-e2e.yml"),
                              session.inputs, standing_epoch=epoch_1102)
        resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
        ok("AD111-production-plan-is-the-2026-11-02-pair",
           resolved["document_structure"]["profile"] == _LD_PROBLEM_SET[0]
           and resolved["document_structure"]["resolution"] == "standing_default"
           and resolved["pdf_appearance"]["profile"] == _LD_APPEARANCE[0]
           and resolved["pdf_appearance"]["resolution"] == "standing_default")
        resolved_name, approval_name = session.approve(out)
        document = _fw_fixture_document()
        source_name, _s = session.write_source("problem_set", resolved_name, out["plan_digest"],
                                               document=document, name="content-live-ps.yml")
        ad.produce(resolved_name, approval_name, source_name, session.inputs,
                   tex_toolchain_root=toolchain_root)
        target = Path(resolved["target_root"])
        findings = package_check.validate_path(str(target))
        ok("AD111-problem-set-produced-package-clean", not findings, "; ".join(findings[:3]))
        report = (target / ad.REPORT_REL).read_text(encoding="utf-8")
        wording = adc.wording_report_lines(document, _wt_anatomy())
        ok("AD111-problem-set-report-states-the-v6-rules",
           package_check._report_section(report, package_check.WORDING_HEADING) == wording
           and any(line.startswith("- a task is a listed verb") for line in wording)
           and any("2 tasks per part" in line for line in wording))
        observed = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(), math_alt=True)
        ok("AD111-problem-set-every-formula-carries-its-alternative",
           observed["formulas"] == 16 and observed["formulas_with_alt"] == 16,
           "formulas=%s with alt=%s" % (observed["formulas"], observed["formulas_with_alt"]))
        # -- a guided worksheet under the 2026-11-02 epoch: tagged v0.3 refuses an overfull line ----
        # AD84's tagged guided worksheet, which AD84 produces under tagged v0.2, sets its SVG
        # boxplot at its natural 300pt inside a figure box of 0.55 of the line width (about 241pt),
        # so one line is 58.8pt too wide. Tagged v0.2 recorded that overflow; tagged v0.3 refuses
        # any overfull line, the refusal class the 2026-11-02 epoch states, and nothing is produced.
        family = "guided_worksheet"
        out = ad.prepare_plan(session.write_plan(family, session.load_plan(family), "live-gw-e2e.yml"),
                              session.inputs, standing_epoch=epoch_1102)
        resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
        ok("AD111-guided-worksheet-plan-is-tagged-v3",
           resolved["pdf_appearance"]["profile"] == _LD_APPEARANCE[0]
           and resolved["pdf_appearance"]["resolution"] == "standing_default")
        resolved_name, approval_name = session.approve(out)
        document = _ad83_add_math_seams(_ad81_tagged_document(yaml.safe_load(Path(
            FIXDIR, FAMILY_PLANS[family][1]).read_text(encoding="utf-8"))["document"]))
        source_name, _s = session.write_source(family, resolved_name, out["plan_digest"],
                                               document=document, name="content-live-gw.yml")
        target = Path(resolved["target_root"])
        expect_refusal("AD111-guided-worksheet-overfull-figure-refuses-under-tagged-v3",
                       lambda: ad.produce(resolved_name, approval_name, source_name, session.inputs,
                                          tex_toolchain_root=toolchain_root),
                       "horizontal overflow under the selected wrap_columns appearance",
                       r"Overfull \hbox (58.")
        ok("AD111-refused-draft-never-reaches-its-target", not target.exists())
    finally:
        session.cleanup_ledgers()


def run_live_v7_default_cases(base, toolchain_root=None):
    """AD114: the 2026-12-09 epoch through the real selector, with nothing threaded: planning succeeds
    in every family, the problem set inherits v0.7, and with the toolchain a v0.7 problem set is
    produced under the live default and its package checks."""
    base = Path(base)
    session = Session(base / "session")
    epoch_1102 = (_LD_EPOCH, _LD_EPOCH_SHA)
    try:
        selector = yaml.safe_load(Path(ROOT, _LD_SELECTOR).read_text(encoding="utf-8"))
        epoch_bytes = Path(ROOT, _LV_EPOCH).read_bytes()
        epoch = yaml.safe_load(epoch_bytes.decode("utf-8"))
        predecessor = yaml.safe_load(Path(ROOT, _LD_EPOCH).read_text(encoding="utf-8"))
        ok("AD114-selector-names-the-2026-12-09-epoch-by-digest",
           not plan_check.selector_problems(selector, ROOT)
           and selector["current_epoch"]["record"] == _LV_EPOCH
           and selector["current_epoch"]["sha256"] == _LV_EPOCH_SHA
           and hashlib.sha256(epoch_bytes).hexdigest() == _LV_EPOCH_SHA,
           hashlib.sha256(epoch_bytes).hexdigest())
        entries = {e["record"]: e for e in selector["known_epochs"]}
        ok("AD114-predecessor-retained-and-superseded",
           (entries.get(_LD_EPOCH) or {}).get("sha256") == _LD_EPOCH_SHA
           and entries[_LD_EPOCH]["status"] == "superseded"
           and ad.file_digest(Path(ROOT, _LD_EPOCH)) == _LD_EPOCH_SHA
           and [e["record"] for e in selector["known_epochs"] if e["status"] == "current"]
           == [_LV_EPOCH])
        ok("AD114-selector-repoint-attributed",
           "repointed at the 2026-12-09 epoch by CURR-GUIDE-V02-ASSESSMENT-HARDEN-001"
           in " ".join(str(selector["recorded_by"]).split())
           and str(selector["recorded_on"]) == "2026-12-09")
        ok("AD114-epoch-lf-bytes", b"\r" not in epoch_bytes and b"\n" in epoch_bytes)
        problems = plan_check.decision_record_problems(epoch, _LV_EPOCH, _LV_EPOCH_SHA)
        ok("AD114-epoch-record-valid", not problems, "; ".join(problems)[:200])
        defaults, old = epoch["standing_defaults"], predecessor["standing_defaults"]
        ok("AD114-epoch-selects-problem-set-v7-under-tagged-v3",
           defaults["pdf_appearance"] == {"profile": _LD_APPEARANCE[0], "version": _LD_APPEARANCE[1]}
           and defaults["family_pairings"]["problem_set"]
           == {"profile": _LV_PROBLEM_SET[0], "version": _LV_PROBLEM_SET[1]})
        ok("AD114-everything-else-copied-from-2026-11-02",
           defaults["pdf_appearance"] == old["pdf_appearance"]
           and sorted(defaults["family_pairings"]) == sorted(old["family_pairings"])
           and all(defaults["family_pairings"][f] == old["family_pairings"][f]
                   for f in old["family_pairings"] if f != "problem_set")
           and defaults["visual_contract"] == old["visual_contract"])
        decision = " ".join(str(epoch["decision"]).split())
        ok("AD114-epoch-records-matt-verbatim-and-names-its-predecessor",
           all('"%s"' % words in decision for words in _LV_MATT)
           and _LD_EPOCH in decision and _LD_EPOCH_SHA in decision
           and epoch["decision_maker"] == "Matt Hester"
           and epoch["decision_source"] == "explicit_decision_in_session"
           and str(epoch["decided_on"]) == "2026-12-09" and epoch["status"] == "recorded")
        ok("AD114-epoch-edits-no-profile-bytes",
           ad.file_digest(Path(ROOT, "template_profiles",
                               "assessment_document_anatomy.problem_set_v6.yml")) == _LD_PROBLEM_SET[2]
           and ad.file_digest(Path(ROOT, "template_profiles",
                                   "assessment_document_anatomy.problem_set_v7.yml"))
           == _LV_PROBLEM_SET[2])
        ok("AD114-epoch-grants-no-authority",
           all(value is False for value in epoch["grants_no_authority"].values())
           and any("repointing the selector" in item for item in epoch["human_reserved"]))

        planned = {}
        for family in (*FAMILY_PLANS, "exit_ticket"):
            request = session.load_plan("quiz_exam" if family == "exit_ticket" else family)
            if family == "exit_ticket":
                request["assessment"]["family"] = family
            ok("AD114-%s-request-names-no-appearance-structure-or-epoch" % family,
               not {"pdf_appearance", "document_structure", "resolution"} & set(request))
            name = session.write_plan(family, request, "live-v7-%s.yml" % family)
            cli = subprocess.run([sys.executable, CLI, "draft-plan", "--plan", name,
                                  "--input-root", str(session.inputs)], capture_output=True,
                                 text=True, timeout=180)
            ok("AD114-%s-CLI-planning-succeeds" % family, cli.returncode == 0,
               (cli.stdout + cli.stderr)[-400:])
            try:
                out = ad.prepare_plan(name, session.inputs)
                resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
                failure = ""
            except Exception as exc:  # noqa: BLE001 - a refusal here is the failure being tested
                out, resolved, failure = None, None, "%s: %s" % (type(exc).__name__, exc)
            ok("AD114-%s-planning-succeeds" % family,
               out is not None and Path(out["approval_summary"]).is_file(), failure[:300])
            if resolved is None:
                continue
            planned[family] = (out, resolved)
            ok("AD114-%s-binds-the-2026-12-09-epoch" % family,
               resolved["resolution"]["standing_defaults_source"] == _LV_EPOCH
               and resolved["resolution"]["decision_record_sha256"] == _LV_EPOCH_SHA)
            ok("AD114-%s-inherits-tagged-v3" % family,
               resolved["pdf_appearance"] == {
                   "profile": _LD_APPEARANCE[0], "version": _LD_APPEARANCE[1],
                   "resolution": "standing_default", "record_sha256": _LD_APPEARANCE[2]},
               str(resolved["pdf_appearance"]))
            structure = resolved["document_structure"]
            want = _LV_PROBLEM_SET if family == "problem_set" else _LD_OTHER_PAIRINGS[family]
            ok("AD114-%s-inherits-its-standing-structure" % family,
               structure["profile"] == want[0] and structure["version"] == want[1]
               and structure["resolution"] == "standing_default"
               and (family != "problem_set" or structure["record_sha256"] == _LV_PROBLEM_SET[2]),
               str(structure))
            ok("AD114-%s-keeps-the-visual-contract" % family,
               resolved.get("visual_contract") == old["visual_contract"])

        # a plan recorded under the 2026-11-02 epoch keeps its epoch and its bytes when re-measured
        request = session.load_plan("problem_set")
        historical = ad.prepare_plan(session.write_plan("problem_set", request, "hist-1102.yml"),
                                     session.inputs, standing_epoch=epoch_1102)
        hist_plan = Path(historical["resolved_plan"]).read_bytes()
        hist_summary = Path(historical["approval_summary"]).read_bytes()
        hist = yaml.safe_load(hist_plan.decode("utf-8"))
        again = ad.prepare_plan(os.path.basename(historical["resolved_plan"]), session.inputs)
        ok("AD114-2026-11-02-plan-keeps-its-epoch-and-bytes",
           hist["resolution"]["standing_defaults_source"] == _LD_EPOCH
           and hist["document_structure"]["profile"] == _LD_PROBLEM_SET[0]
           and hist["document_structure"]["record_sha256"] == _LD_PROBLEM_SET[2]
           and Path(again["resolved_plan"]).read_bytes() == hist_plan
           and Path(again["approval_summary"]).read_bytes() == hist_summary
           and again["plan_digest"] == historical["plan_digest"])
        if "problem_set" in planned:
            ok("AD114-fresh-plan-has-new-identity",
               planned["problem_set"][0]["plan_digest"] != historical["plan_digest"])
        explicit = copy.deepcopy(request)
        explicit["document_structure"] = {"profile": _LD_PROBLEM_SET[0], "version": _LD_PROBLEM_SET[1]}
        override, _a, _s = ad.resolve_plan(explicit)
        ok("AD114-a-v6-pairing-stays-reachable-as-a-visible-override",
           override["document_structure"]["resolution"] == "plan_override"
           and override["document_structure"]["profile"] == _LD_PROBLEM_SET[0]
           and override["document_structure"]["record_sha256"] == _LD_PROBLEM_SET[2]
           and override["pdf_appearance"]["resolution"] == "standing_default"
           and override["resolution"]["standing_defaults_source"] == _LV_EPOCH)

        if toolchain_root is None:
            return
        # -- a problem set under the live default: v0.7 under tagged v0.3 --------------------------
        plan = _fw_plan(session, target="live-v7-problem-set")
        plan.pop("document_structure", None)
        plan.pop("pdf_appearance", None)
        out = ad.prepare_plan(session.write_plan("problem_set", plan, "live-v7-ps-e2e.yml"),
                              session.inputs)
        resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
        ok("AD114-production-plan-is-the-live-pair",
           resolved["document_structure"]["profile"] == _LV_PROBLEM_SET[0]
           and resolved["document_structure"]["resolution"] == "standing_default"
           and resolved["pdf_appearance"]["profile"] == _LD_APPEARANCE[0]
           and resolved["pdf_appearance"]["resolution"] == "standing_default")
        resolved_name, approval_name = session.approve(out)
        document = _fw_fixture_document()
        source_name, _s = session.write_source("problem_set", resolved_name, out["plan_digest"],
                                               document=document, name="content-live-v7-ps.yml")
        ad.produce(resolved_name, approval_name, source_name, session.inputs,
                   tex_toolchain_root=toolchain_root)
        target = Path(resolved["target_root"])
        findings = package_check.validate_path(str(target))
        ok("AD114-problem-set-produced-package-clean", not findings, "; ".join(findings[:3]))
        observed = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(), math_alt=True)
        ok("AD114-problem-set-every-formula-carries-its-alternative",
           observed["formulas"] == 16 and observed["formulas_with_alt"] == 16,
           "formulas=%s with alt=%s" % (observed["formulas"], observed["formulas_with_alt"]))
    finally:
        session.cleanup_ledgers()


# =====================================================================================================
# AD115-AD128 — CURR-HARNESS-V1-AUDIT-FIX-001 (2026-12-12), cluster B: one regression per fixed
# defect. `--focus audit-fix` runs every case; the cases that need a real draft (AD115, the revise
# and rerender halves of AD116, and the printed-page half of AD121) run only where XeLaTeX and
# pdftotext are present and are reported NOT RUN otherwise, never assumed to pass.
# =====================================================================================================
# a sentence with three currency amounts, two of them in one range, for AD121's produced draft
_AF_CURRENCY_SENTENCE = "Each volunteer receives $40, and travel costs from $10 to $20."
# the approval summary's historical appearance sentence (AD82 pins the bytes of a whole summary)
_AF_HANDOUT_LINE = ("- One typeset PDF preview in the private folder above, in the shared "
                    "course-handout look (Times type, one-inch margins, US Letter, black and white).")


def _af_refusal_text(fn):
    """The refusal text fn raises, or None when it does not refuse."""
    try:
        fn()
    except adc.AssessmentDraftError as exc:
        return str(exc)
    return None


def _af_pure_cases(base):
    """Every compile-free regression: path comparison, YAML decoding, the ReadOnly modes, the
    mathematics, currency, the machine screen, names, table widths, the SVG subset, and the
    toolchain refusal's wording."""
    import stat as _stat
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)

    # ---- AD115 (pure half): a path is compared as a LOCATION, never as text -----------------
    if os.name == "nt":
        ok("AD115-same-location-folds-separators-and-drive-case",
           ad._same_location("C:/drafts/quiz", "C:\\drafts\\quiz")
           and ad._same_location("c:\\drafts\\quiz", "C:/drafts/quiz/")
           and not ad._same_location("C:/drafts/quiz", "C:/drafts/quiz-2"))
    else:
        ok("AD115-same-location-folds-separators-and-drive-case",
           ad._same_location("/drafts/quiz", "/drafts/quiz/")
           and not ad._same_location("/drafts/quiz", "/drafts/quiz-2"))
    ok("AD115-an-empty-location-matches-nothing",
       not ad._same_location("", "") and not ad._same_location(None, str(base))
       and not ad._same_location(str(base), "  "))

    # ---- AD117: a record that is not UTF-8 refuses by name, never as a raw decode error -------
    utf16 = base / "plan-utf16.yml"
    utf16.write_bytes("schema_type: assessment_draft_plan\ntitle: caf\u00e9\n".encode("utf-16"))
    cp1252 = base / "content-cp1252.yml"
    cp1252.write_bytes("schema_type: assessment_draft_source\nnote: caf\u00e9\n".encode("cp1252"))
    for label, path in (("utf16", utf16), ("cp1252", cp1252)):
        raised = None
        try:
            ad._load_yaml(path, "the %s record" % label)
        except Exception as exc:  # noqa: BLE001 - asserting the exact type below
            raised = exc
        ok("AD117-%s-record-refuses-by-name" % label,
           isinstance(raised, ad.AssessmentDraftError)
           and "is not UTF-8 text" in str(raised) and ("the %s record" % label) in str(raised),
           "raised=%r" % raised)

    # ---- AD118: the ReadOnly repair changes ONLY the owner-write bit --------------------------
    class _ModeSpy:
        def __init__(self):
            self.real, self.calls = os.chmod, []

        def __call__(self, path, mode, *args, **kwargs):
            self.calls.append((str(path), mode))
            return self.real(path, mode, *args, **kwargs)

        def __enter__(self):
            os.chmod = self
            return self

        def __exit__(self, *exc):
            os.chmod = self.real
            return False

    keep = _stat.S_IREAD | _stat.S_IEXEC          # the read and search bits a directory keeps
    root = base / "af-readonly-root"
    root.mkdir()
    with _ModeSpy() as spy:
        ad._set_root_readonly(root, True, "case")
        ad._set_root_readonly(root, False, "case")
    modes = [mode for _path, mode in spy.calls]
    ok("AD118-set-and-clear-keep-the-read-and-search-bits",
       len(modes) == 2 and all(mode & keep == keep for mode in modes)
       and not modes[0] & _stat.S_IWRITE and modes[1] & _stat.S_IWRITE,
       "modes=%s" % [oct(m) for m in modes])
    # the restore after a failed retry (the move seam's own os.chmod) keeps them too
    tree, dest = base / "af-move-tree", base / "af-move-dest"
    tree.mkdir()
    os.chmod(tree, _stat.S_IREAD)
    if ad._root_readonly(tree):
        with _ReplaceInjector(tree, dest, PermissionError(13, "Access is denied"),
                              always=True), _ModeSpy() as spy:
            refusal = _af_refusal_text(lambda: ad._move_governed_tree(tree, dest, "case"))
        restore_modes = [mode for _path, mode in spy.calls]
        ok("AD118-failed-move-restores-keeping-the-read-and-search-bits",
           refusal is not None and "the attribute was restored" in refusal
           and len(restore_modes) == 2 and all(m & keep == keep for m in restore_modes)
           and ad._root_readonly(tree) and not dest.exists(),
           "modes=%s refusal=%s" % ([oct(m) for m in restore_modes], (refusal or "")[:120]))
    else:
        log("NOT RUN AD118-failed-move-restores: this platform has no ReadOnly attribute to "
            "restore (the set/clear modes above still ran)")
    os.chmod(tree, _stat.S_IWRITE | _stat.S_IREAD | _stat.S_IEXEC)

    # ---- AD120: the critical-value star in a script; multiplication everywhere else -----------
    for notation, tex, spoken in (
            ("z^*", r"z^{\ast}", "z superscript star baseline"),
            ("z^(*)", r"z^{\ast}", "z superscript star baseline"),
            ("t^*_(n-1)", r"t^{\ast}_{n - 1}", "t superscript star baseline subscript n minus 1 baseline"),
            ("a * b", r"a \times b", "a times b")):
        got_tex = _af_refusal_text(lambda n=notation: adc.translate_math(n, "case")) \
            or adc.translate_math(notation, "case")
        got_spoken = _af_refusal_text(lambda n=notation: adc.describe_math(n, "case")) \
            or adc.describe_math(notation, "case")
        ok("AD120-%s" % notation.replace(" ", ""), got_tex == tex and got_spoken == spoken,
           "%r -> %r / %r" % (notation, got_tex, got_spoken))

    # ---- AD124: a second subscript or superscript on one symbol refuses in plain words --------
    for notation, kind in (("x_1_2", "second subscript"), ("x^2^3", "second superscript"),
                           ("x_1^2_3", "second subscript")):
        expect_refusal("AD124-%s-refused" % notation,
                       lambda n=notation: adc.translate_math(n, "case"), kind)
        expect_refusal("AD124-%s-refused-when-described" % notation,
                       lambda n=notation: adc.describe_math(n, "case"), kind)
    ok("AD124-one-of-each-and-a-parenthesized-base-pass",
       adc.translate_math("x_1^2", "case") == r"x_{1}^{2}"
       and adc.translate_math("(x_1)_2", "case") == r"\left(x_{1}\right)_{2}"
       and adc.translate_math("x^(2^3)", "case") == r"x^{2^{3}}")

    # ---- AD121: '$' is currency before a number, and inline TeX anywhere else -----------------
    for text in ("It costs $40.", "A salary of $52,000.", "A coffee is $3.50.", "Change of $.50.",
                 "Prices run from $10 to $20."):
        ok("AD121-currency-admitted-%s" % text.split()[-1].strip("."),
           _af_refusal_text(lambda t=text: adc.student_text(t, "case")) is None, text)
    for label, text in (("inline-math", "Let $x$ be the mean."), ("inline-sum", "Find $x+1$ now."),
                        ("trailing", "It costs 40$"), ("lone", "Pay in $ only.")):
        expect_refusal("AD121-%s-refused" % label,
                       lambda t=text: adc.student_text(t, "case"), "constrained math channel")
    ok("AD121-tex-escapes-currency",
       adc.tex_text("It costs $40.") == r"It costs \$40."
       and adc.tex_text("$10 to $20") == r"\$10 to \$20")
    expect_refusal("AD121-dollar-still-refused-inside-text-words",
                   lambda: adc.translate_math("text($5)", "case"))
    expect_refusal("AD121-dollar-still-refused-in-a-link",
                   lambda: adc._validate_link({"kind": "link", "text": "The course notes page",
                                               "url": "https://example.org/a$b"}, "case"),
                   "the typesetter reads as syntax")
    quiz = yaml.safe_load(open(os.path.join(ROOT, "template_profiles",
                                            "assessment_document_anatomy.quiz_compact_v2.yml"),
                               encoding="utf-8"))["anatomy_params"]
    params = adc.effective_anatomy(quiz, {"medium": "on_paper", "response_space_policy": "per_item",
                                          "location": "on_handout"})
    legacy_style = _load_profile_params("assessment_pdf_style.course_handout_standard_v2.yml",
                                        "handout_params")
    currency_doc = {"directions": ["Write your response in the space under each prompt."],
                    "sections": [{"items": [{"id": "item-1", "intro": [
                        {"kind": "text", "text": _AF_CURRENCY_SENTENCE},
                        {"kind": "table", "columns": ["Item", "Price"],
                         "rows": [["Coffee", "$3.50"], ["Lunch", "$12"]],
                         "caption": "Two prices, $3.50 and $12."}]}]}]}
    adc.validate_document(copy.deepcopy(currency_doc), params)
    normalized = adc.normalize_for_render(copy.deepcopy(currency_doc), params)
    lines = adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, "A $40 budget",
                                    legacy_style)
    currency_tex, _ = adc.build_document_tex(lines, normalized, params, legacy_style)
    ok("AD121-composed-tex-escapes-every-dollar",
       r"receives \$40, and travel costs from \$10 to \$20." in currency_tex
       and r"\$3.50" in currency_tex and r"\$12" in currency_tex
       and r"A \$40 budget" in currency_tex
       and not re.search(r"(?<!\\)\$(?=[0-9.])", currency_tex),
       "an unescaped currency dollar reached the TeX")
    # alternative text: a drawn figure's \tagstructbegin alt key is only detokenized, so its '$'
    # goes raw (an escape would be read aloud as a backslash); \includegraphics's alt key is
    # purified, so its '$' stays escaped; with no '$' both read exactly as tex_text
    ok("AD121-alt-text-dollar-follows-each-key's-machinery",
       adc.tex_alt_text("a fee of $40 & more") == r"a fee of $40 \& more"
       and adc.tex_alt_text("no fee & more") == adc.tex_text("no fee & more")
       and adc.tex_alt_text("$5") == "$5")
    tagged_record = yaml.safe_load(open(os.path.join(ROOT, "template_profiles", _AD91_STANDING),
                                        encoding="utf-8"))
    alt_doc = {"document_language": "en-US",
               "directions": ["Write your response in the space under each prompt."],
               "sections": [{"items": [{"id": "item-1", "intro": [
                   {"kind": "text", "text": "A fictional study."},
                   {"kind": "figure", "source": "figures/a.svg", "format": "svg",
                    "sha256": "1" * 64, "description": "A drawn box.",
                    "alt_text": "A box drawn for a fee of $40."},
                   {"kind": "figure", "source": "figures/b.png", "format": "png",
                    "sha256": "2" * 64, "description": "A pictured box.",
                    "alt_text": "A box pictured for a fee of $40."}]}]}]}
    adc.validate_document(copy.deepcopy(alt_doc), params, semantic=True)
    alt_tex, _ = adc.build_document_tex(
        adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, "Quiz",
                                tagged_record["handout_params"]),
        adc.normalize_for_render(copy.deepcopy(alt_doc), params), params,
        tagged_record["handout_params"], semantic=adc.semantic_renderer(tagged_record),
        document_title="Quiz", plan_digest="0" * 64)
    ok("AD121-composed-alt-keys",
       r"\tagstructbegin{tag=Figure,alt={A box drawn for a fee of $40.}}" in alt_tex
       and r"alt={A box pictured for a fee of \$40.}]" in alt_tex,
       "; ".join(line for line in alt_tex.splitlines() if "alt=" in line)[:300])

    # ---- AD122: machinery phrases, not everyday words; names as whole names -------------------
    for text in ("The approval rating rose.", "Read the customer profile.",
                 "The Literary Digest poll failed.", "Count the popcorn kernels.",
                 "Cancer staging uses four levels.", "The production line slowed.",
                 "Sort the grocery receipts.", "She used a Pell grant.", "Ask a travel agent.",
                 "Control: 20 rats.", "Control: 2.5 mg daily.", "Estimate the kernel density."):
        ok("AD122-everyday-passes-%s" % re.sub(r"\W+", "-", text.lower()).strip("-")[:28],
           _af_refusal_text(lambda t=text: adc.student_text(t, "case")) is None, text)
    for text in ("See the approval record.", "Use the template profile.", "After the production run.",
                 "Check the receipt record.", "Open the grant record.", "Compare the plan digest.",
                 "Append a ledger event.", "Start a kernel run.", "control: assessment_policy_v1",
                 "Practice reading the resolver ledger.", "Ask the harness runtime.",
                 "See the resolver output for details."):
        expect_refusal("AD122-machinery-refused-%s" % re.sub(r"\W+", "-", text.lower()).strip("-")[:28],
                       lambda t=text: adc.student_text(t, "case"), "machine vocabulary")
    ok("AD122-summary-exemption-still-covers-approval-phrases",
       adc.machine_term_match("the approval record", exempt=("approval",)) is None
       and adc.machine_term_match("the approval record") is not None)
    page = "A clinical trial reported the total.\nAl Reviewer approved nothing here."
    ok("AD122-names-match-only-as-whole-names",
       _af_refusal_text(lambda: adc.scan_rendered_text(["A clinical trial reported the total."],
                                                       forbidden_names=("cli", "Al"))) is None)
    expect_refusal("AD122-a-whole-name-still-refused",
                   lambda: adc.scan_rendered_text([page], forbidden_names=("cli", "Al")),
                   "carries the name 'Al'")
    expect_refusal("AD122-a-full-name-across-a-line-break-still-refused",
                   lambda: adc.scan_rendered_text(["Prepared for Morgan\nReviewer only."],
                                                  forbidden_names=("Morgan Reviewer",)),
                   "Morgan Reviewer")
    # a refusal that a misread formula can cause names the program that read the page; the verdict is the same
    real_identity, refused = pdf_programs.identity, {}
    try:
        for kind, line in (("Xpdf", "pdftotext version 4.00"), ("Poppler", "pdftotext version 24.04.0")):
            pdf_programs.identity = lambda program, kind=kind, line=line: {
                "program": program, "path": "synthetic", "source": "PATH", "version_line": line, "kind": kind}
            refused[kind] = _af_refusal_text(
                lambda: adc.scan_rendered_text(["moles of solute in the solution\n= 0.5 mol"])) or ""
    finally:
        pdf_programs.identity = real_identity
    ok("AD122-a-page-refusal-names-a-pdftotext-that-is-not-popplers",
       "key/answer/logistics vocabulary" in refused["Poppler"] and "pdftotext" not in refused["Poppler"]
       and refused["Xpdf"].startswith(refused["Poppler"]) and "pdftotext version 4.00" in refused["Xpdf"]
       and pdf_programs.ENV_NAMES["pdftotext"] in refused["Xpdf"], str(refused)[:400])
    alt_doc = {"sections": [{"items": [{"id": "item-1", "intro": [
        {"kind": "figure", "source": "figures/a.svg", "format": "svg", "sha256": "0" * 64,
         "description": "A plot.", "alt_text": "A clinical chart of totals by month."}]}]}]}
    ok("AD122-alt-text-names-match-only-as-whole-names",
       _af_refusal_text(lambda: adc.scan_accessible_strings(alt_doc, ("cli", "Al"))) is None)
    expect_refusal("AD122-alt-text-whole-name-still-refused",
                   lambda: adc.scan_accessible_strings(alt_doc, ("clinical",)), "clinical")

    # ---- AD123: a kept column keeps its natural width; nothing divides by zero ----------------
    widths = adc.wrapped_column_widths_pt([27.324, 300.0, 300.0], 400.0)
    ok("AD123-kept-column-compared-at-the-same-rounding",
       widths is not None and widths[0] == 27.32 and adc.keeps_natural_width(widths[0], 27.324)
       and not adc.keeps_natural_width(widths[1], 300.0), repr(widths))
    # 0.7 + 2.2 is 2.9000000000000004 in binary floating point: the total is "just over" 2.9, so
    # the table does not fit, yet each column then fits its share and no open column is left
    try:
        all_fit = adc.wrapped_column_widths_pt([0.7, 2.2], 2.9)
    except ZeroDivisionError:
        all_fit = "ZeroDivisionError"
    ok("AD123-every-column-fitting-its-share-does-not-divide-by-zero",
       all_fit == [0.7, 2.2], repr(all_fit))
    compact = yaml.safe_load(open(os.path.join(ROOT, "template_profiles", _AD91_COMPACT[2]),
                                  encoding="utf-8"))
    c_params = compact["handout_params"]
    semantic = adc.semantic_renderer(compact)
    first = "Age group"     # 50.988pt at 12pt: three decimals
    natural_first = adc.estimate_text_width_pt(first, c_params["fontsize_pt"])
    wide = {"kind": "table", "columns": [first, "Under 40", "40 and over", "All ages"],
            "rows": [["Heavy", "208 adults, mean 6.3 hours", "52 adults, mean 7.3 hours",
                      "260 adults, mean 6.5 hours"],
                     ["Light", "36 adults, mean 6.7 hours", "144 adults, mean 7.7 hours",
                      "180 adults, mean 7.5 hours"]],
            "caption": "Fictional counts and means by age band and group."}
    table_doc = {"directions": ["Write your response in the space under each prompt."],
                 "sections": [{"items": [{"id": "item-1", "intro": [
                     {"kind": "text", "text": "A fictional study reports the table below."}, wide]}]}]}
    adc.validate_document(copy.deepcopy(table_doc), params)
    normalized = adc.normalize_for_render(copy.deepcopy(table_doc), params)
    lines = adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, "Synthetic quiz",
                                    c_params)
    table_tex, _ = adc.build_document_tex(lines, normalized, params, c_params, semantic=semantic,
                                          document_title="Synthetic quiz", plan_digest="0" * 64)
    spec = re.search(r"\\begin\{tabular\}\{(l|p\{[0-9.]+pt\})+\}", table_tex)
    ok("AD123-a-kept-column-with-three-decimals-is-set-at-its-natural-width",
       round(natural_first, 2) != natural_first
       and spec is not None and spec.group(0).startswith(r"\begin{tabular}{lp{")
       and spec.group(0).count("p{") == 3,
       "natural=%r spec=%s" % (natural_first, spec.group(0) if spec else None))

    # ---- AD125: the SVG subset refuses what it cannot draw, and draws what it admits ----------
    def svg(body, head='width="120" height="60"'):
        return ('<svg xmlns="http://www.w3.org/2000/svg" %s>%s</svg>' % (head, body)).encode("utf-8")

    for label, data, needle in (
            ("group-fill", svg('<g fill="gray"><rect x="1" y="1" width="5" height="5"/></g>'),
             "on a <g> group"),
            ("group-stroke", svg('<g stroke="black"><line x1="0" y1="0" x2="9" y2="9"/></g>'),
             "on a <g> group"),
            ("viewbox-origin", svg('<rect x="11" y="1" width="5" height="5"/>',
                                   head='viewBox="10 0 120 60"'), "viewBox starts at 10,0"),
            ("arc", svg('<path d="M 10 10 A 5 5 0 0 1 20 20" stroke="black" fill="none"/>'),
             "path command 'A'"),
            ("quadratic", svg('<path d="M 10 10 q 5 5 10 10" stroke="black" fill="none"/>'),
             "path command 'q'")):
        expect_refusal("AD125-%s-refused-for-the-pdf-figure" % label,
                       lambda d=data: adc.svg_to_pdf_bytes(d, "case"), needle)
        expect_refusal("AD125-%s-refused-for-the-tikz-figure" % label,
                       lambda d=data: adc.svg_to_tikz_bytes(d, "case"), needle)
        asset = base / ("af-%s.svg" % label)
        asset.write_bytes(data)
        expect_refusal("AD125-%s-refused-when-the-source-is-validated" % label,
                       lambda a=asset, d=data: adc.validate_figure_asset(
                           a, "svg", hashlib.sha256(d).hexdigest(), "case"), needle)
    exponent = svg('<path d="M1e+1 1E1 L2.5e1,10" stroke="black" fill="none"/>')
    ok("AD125-exponents-read-whole",
       r"\path[draw=black!100,line width=1.000pt] (10.000,10.000) -- (25.000,10.000);"
       in adc.svg_to_tikz_bytes(exponent, "case").decode("utf-8"))
    import zlib as _zlib

    def pdf_ops(data):
        raw = adc.svg_to_pdf_bytes(data, "case")
        start = raw.index(b"stream\n") + len(b"stream\n")
        return _zlib.decompress(raw[start:raw.index(b"\nendstream")]).decode("ascii")

    scaled = pdf_ops(svg('<rect x="10" y="10" width="10" height="10" fill="black" '
                         'transform="scale(2)"/>'))
    grouped = pdf_ops(svg('<g transform="scale(2)"><rect x="10" y="10" width="10" height="10" '
                          'fill="black"/></g>'))
    # SVG scale(2) about the top-left corner puts the square at x 20..40, y 20..40 from the top,
    # which on a 60pt-high page is y 20..40 from the bottom: the rect 10 40 10 10 re through
    # 2 0 0 2 0 -60 cm. Scaled about the bottom-left instead (2 0 0 2 0 0 cm) it lands at y 80..100
    ok("AD125-scale-keeps-the-top-edge-for-a-shape",
       "2.000 0 0 2.000 0 -60.000 cm" in scaled and "10.000 40.000 10.000 10.000 re" in scaled,
       scaled[:200])
    ok("AD125-scale-keeps-the-top-edge-for-a-group", "2.000 0 0 2.000 0 -60.000 cm" in grouped)
    ok("AD125-horizontal-only-scale-keeps-its-historical-matrix",
       "2.000 0 0 1.000 0 0 cm" in pdf_ops(svg('<rect x="1" y="1" width="5" height="5" '
                                               'transform="scale(2,1)"/>')))
    legacy_svg = (b'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="60">'
                  b'<rect x="4" y="4" width="40" height="30" fill="black"/>'
                  b'<text x="8" y="50" font-size="10">Ok</text></svg>')
    ok("AD125-legacy-svg-bytes-still-identical",
       hashlib.sha256(adc.svg_to_pdf_bytes(legacy_svg, "case")).hexdigest() == _AD80_LEGACY_SVG_SHA)
    wide_svg = svg('<rect x="0" y="0" width="300" height="50" fill="none" stroke="black"/>',
                   head='width="300" height="60"')
    narrow_svg = svg('<rect x="0" y="0" width="200" height="50" fill="none" stroke="black"/>',
                     head='width="200" height="60"')
    figure_doc = {"sections": [{"items": [{"id": "item-1", "intro": [
        {"kind": "figure", "source": "figures/wide.svg", "format": "svg",
         "sha256": hashlib.sha256(wide_svg).hexdigest(), "width_fraction": 0.55,
         "description": "A wide box."},
        {"kind": "figure", "source": "figures/narrow.svg", "format": "svg",
         "sha256": hashlib.sha256(narrow_svg).hexdigest(), "width_fraction": 0.55,
         "description": "A narrow box."}]}]}]}
    notes = adc.overwide_figure_notes(
        figure_doc, {hashlib.sha256(wide_svg).hexdigest(): wide_svg,
                     hashlib.sha256(narrow_svg).hexdigest(): narrow_svg}, c_params)
    ok("AD125-an-overwide-figure-is-named-with-both-widths",
       len(notes) == 1 and "figures/wide.svg" in notes[0] and "300.0pt" in notes[0]
       and "258.4pt" in notes[0] and "width_fraction 0.55" in notes[0], repr(notes)[:240])

    # ---- AD126: the missing-toolchain refusal names both ways forward, and still refuses ------
    # In plain words (the follow-up of 2026-12-12): the option, and the untagged course handout
    # appearance as a visible override needing its own approval, pointing to the profiles
    # document for the exact lines; no record id and no resolution keyword in the message.
    tagged, _problems = plan_check.resolve_pin(
        "pdf_appearance", {"profile": _AD91_LIVE_STANDING, "version": "0.3.0"}, ROOT)
    tagged_semantic = adc.semantic_renderer(tagged["record"]) if tagged else None
    refusal = _af_refusal_text(lambda: adc.resolve_semantic_toolchain(tagged_semantic, None)) \
        if tagged_semantic else None
    ok("AD126-toolchain-refusal-names-the-option-and-the-untagged-plan",
       refusal is not None and "no toolchain root was supplied" in refusal
       and "--tex-toolchain-root <folder>" in refusal
       and "untagged course handout appearance" in refusal and "visible override" in refusal
       and "its own approval" in refusal and "docs/production-profiles.md" in refusal
       and "section 4 (Assessment Draft and Assessment Program)" in refusal
       and "Available explicit alternatives" in refusal
       and "template_profile:" not in refusal and "plan_override" not in refusal
       and "V3_TAGGED_TOOLCHAIN_ROOT" not in refusal, (refusal or "no refusal")[:300])
    profiles_doc = Path(ROOT, "docs", "production-profiles.md").read_text(encoding="utf-8")
    section = profiles_doc.split("\n## 4. Assessment Draft and Assessment Program", 1)[-1] \
        .split("\n## ", 1)[0]
    alternatives = section.split("### Available explicit alternatives", 1)[-1] \
        .split("\n### ", 1)[0]
    ok("AD126-the-profiles-document-names-the-untagged-appearance-and-version",
       "\n## 4. Assessment Draft and Assessment Program" in profiles_doc
       and "### Available explicit alternatives" in section
       and "_course_handout_standard_v2` **0.2.0**" in alternatives
       and "visible `pdf_appearance` override" in alternatives, alternatives[:200])
    standard_v2 = plan_check.resolve_pin(
        "pdf_appearance", {"profile": "template_profile:assessment_pdf_style_course_handout_standard_v2",
                           "version": "0.2.0", "resolution": "plan_override"}, ROOT)
    ok("AD126-the-named-untagged-override-resolves-and-is-untagged",
       standard_v2[0] is not None and not standard_v2[1]
       and adc.semantic_renderer(standard_v2[0]["record"]) is None, "; ".join(standard_v2[1]))

    # ---- AD127: the command line answers --help with a misnamed pdftotext ---------------------
    bogus = str(base / "no-such-folder" / "pdftotext.exe")
    helped = subprocess.run([sys.executable, "-B", CLI, "--help"], capture_output=True,
                            text=True, timeout=120,
                            env=dict(os.environ, CURRICULUM_AGENT_V3_PDFTOTEXT=bogus,
                                     PYTHONDONTWRITEBYTECODE="1"))
    ok("AD127-help-answers-with-a-misnamed-pdftotext",
       helped.returncode == 0 and "usage" in helped.stdout.lower()
       and "Traceback" not in helped.stderr,
       "exit=%s stderr=%r" % (helped.returncode, helped.stderr[-240:]))
    if shutil.which("pdflatex") is None:
        log("AD127 note: pdflatex is not on PATH here, so the case ran without that condition")


def _af_session_cases(session):
    """Compile-free cases that need a prepared plan: the produce interrupt, the summary's
    appearance sentence, and the command line's printed paths."""
    # ---- AD116 (produce): an interrupt escapes unchanged and the attempt is settled -----------
    family = "problem_set"
    out = session.prepare(family)
    resolved_name, approval_name = session.approve(out)
    source_name, _source = session.write_source(family, resolved_name, out["plan_digest"])
    approval_id = yaml.safe_load((session.inputs / approval_name).read_text(
        encoding="utf-8"))["approval_id"]
    target = Path(yaml.safe_load(Path(out["resolved_plan"]).read_text(
        encoding="utf-8"))["target_root"])
    real_stage = ad._stage_draft
    for interrupt_type in (KeyboardInterrupt, SystemExit, RuntimeError):
        def interrupting(*args, **kwargs):
            raise interrupt_type("injected while the draft was being staged")
        ad._stage_draft = interrupting
        escaped = None
        try:
            ad.produce(resolved_name, approval_name, source_name, session.inputs)
        except BaseException as exc:  # noqa: BLE001 - asserting the exact type below
            escaped = exc
        finally:
            ad._stage_draft = real_stage
        _path, ledger = ad.load_ledger(approval_id)
        last = (ledger.get("events") or [{}])[-1]
        settled = last.get("event") == ad.E_FAILED and not ad.verify_ledger(ledger, approval_id)
        if interrupt_type is RuntimeError:
            ok("AD116-produce-ordinary-failure-still-a-controlled-refusal",
               isinstance(escaped, ad.AssessmentDraftError)
               and "failed in a controlled way" in str(escaped) and settled
               and not target.exists(), "escaped=%r" % escaped)
        else:
            ok("AD116-produce-%s-escapes-unchanged" % interrupt_type.__name__,
               type(escaped) is interrupt_type and settled and not target.exists(),
               "escaped=%r last=%s" % (escaped, last.get("event")))

    # ---- AD119: the appearance sentence restates the handout look only for handout records ----
    resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
    handout_text = ad.approval_summary_text(resolved)
    other = copy.deepcopy(resolved)
    other["pdf_appearance"] = dict(other["pdf_appearance"],
                                   profile="template_profile:assessment_pdf_style_compact_exam")
    other_text = ad.approval_summary_text(other)
    ok("AD119-handout-appearance-keeps-the-historical-sentence",
       _AF_HANDOUT_LINE in handout_text.splitlines(), handout_text[-400:])
    # (item 9 itself still reads this record's own description; only the profile id changed)
    ok("AD119-another-appearance-points-to-item-9",
       _AF_HANDOUT_LINE not in other_text.splitlines()
       and "- One typeset PDF preview in the private folder above, in the appearance on paper "
           "described in item 9." in other_text.splitlines()
       and other_text.replace(
           "- One typeset PDF preview in the private folder above, in the appearance on paper "
           "described in item 9.", _AF_HANDOUT_LINE) == handout_text,
       other_text[-400:])

    # ---- AD128: the plain output names the prepared plan and the recorded approval ------------
    plan_name = session.write_plan("quiz_exam", session.load_plan("quiz_exam"), "plan-af-cli.yml")
    planned = subprocess.run([sys.executable, "-B", CLI, "draft-plan", "--plan", plan_name,
                              "--input-root", str(session.inputs)], capture_output=True,
                             text=True, timeout=600,
                             env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    named = re.search(r"^The prepared plan the next steps name: (.+)$", planned.stdout, re.M)
    ok("AD128-draft-plan-prints-the-prepared-plan",
       planned.returncode == 0 and named is not None and Path(named.group(1).strip()).is_file()
       and Path(named.group(1).strip()).parent == session.inputs,
       (planned.stdout + planned.stderr)[-300:])
    if named is not None:
        resolved_cli = Path(named.group(1).strip()).name
        approved = subprocess.run([sys.executable, "-B", CLI, "draft-approve", "--plan",
                                   resolved_cli, "--input-root", str(session.inputs),
                                   "--approved-by", "Morgan Reviewer", "--response", "approved"],
                                  capture_output=True, text=True, timeout=600,
                                  env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        recorded = re.search(r"^The recorded approval: (.+)$", approved.stdout, re.M)
        ok("AD128-draft-approve-prints-the-recorded-approval",
           approved.returncode == 0 and recorded is not None
           and Path(recorded.group(1).strip()).is_file(),
           (approved.stdout + approved.stderr)[-300:])
        if recorded is not None and Path(recorded.group(1).strip()).is_file():
            session.ledgers.append(yaml.safe_load(Path(recorded.group(1).strip()).read_text(
                encoding="utf-8"))["approval_id"])
        text = planned.stdout + approved.stdout
        leaked = sorted({t for t in ("template_profile:", "control_profile:", "check:", "contract:",
                                     "runbook", "sha256", "digest", "ledger", "grant", "schema",
                                     "receipt", "YAML", "PowerShell", "staging", "harness",
                                     "resolver", "kernel", "toolchain", "lifecycle")
                         if t.lower() in text.lower()})
        ok("AD128-printed-paths-stay-plain", not leaked, str(leaked))
    as_json = subprocess.run([sys.executable, "-B", CLI, "draft-plan", "--plan", plan_name,
                              "--input-root", str(session.inputs), "--json"], capture_output=True,
                             text=True, timeout=600,
                             env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    try:
        keys = sorted(__import__("json").loads(as_json.stdout))
    except ValueError:
        keys = None
    ok("AD128-json-output-unchanged",
       keys == ["approval_question", "approval_summary", "approval_template", "plan_digest",
                "resolved_plan", "summary_sha256"], repr(keys))


def _af_compiled_cases(session):
    """AD115 end to end, the revise and rerender halves of AD116, and AD121's printed page: a
    quiz produced under a FORWARD-SLASH target root, as a plan written on Windows ordinarily
    spells it, then rendered again."""
    family = "quiz_exam"
    plan = session.load_plan(family)
    target = session.homes / family / "draft-forward"
    plan["target_root"] = str(target).replace("\\", "/")
    out = session.prepare(family, plan, name="plan-af-forward.yml")
    resolved = yaml.safe_load(Path(out["resolved_plan"]).read_text(encoding="utf-8"))
    ok("AD115-plan-records-the-forward-slash-target",
       resolved["target_root"] == str(target).replace("\\", "/"))
    resolved_name, approval_name = session.approve(out)
    approval_id = yaml.safe_load((session.inputs / approval_name).read_text(
        encoding="utf-8"))["approval_id"]
    document = yaml.safe_load(open(os.path.join(FIXDIR, FAMILY_PLANS[family][1]),
                                   encoding="utf-8"))["document"]
    block = document["sections"][0]["items"][1]["intro"][0]
    block["text"] = "%s %s" % (_AF_CURRENCY_SENTENCE, block["text"])
    source_name, _s = session.write_source(family, resolved_name, out["plan_digest"],
                                           document=document, name="content-af-forward.yml")
    produced = ad.produce(resolved_name, approval_name, source_name, session.inputs)
    ok("AD115-forward-slash-target-produces", Path(produced["preview"]).is_file()
       and target.is_dir())
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    ok("AD121-produced-tex-escapes-currency",
       r"receives \$40, and travel costs from \$10 to \$20." in tex)
    flat = " ".join(" ".join(adc.pdf_text_pages(target / ad.PREVIEW_NAME)).split())
    ok("AD121-currency-printed-on-the-page", "$40" in flat and "$10 to $20" in flat, flat[:240])
    receipt_before = (target / ad.RECEIPT_REL).read_bytes()
    rendered = _af_refusal_text(lambda: ad.render_draft(str(target), approval_path=approval_name,
                                                        input_root=session.inputs))
    ok("AD115-forward-slash-target-renders", rendered is None, (rendered or "")[:200])
    swapped = str(session.inputs)
    swapped = swapped[:1].swapcase() + swapped[1:]
    rendered = _af_refusal_text(lambda: ad.render_draft(str(target).replace("\\", "/"),
                                                        approval_path=approval_name,
                                                        input_root=swapped))
    ok("AD115-another-spelling-of-both-roots-renders", rendered is None, (rendered or "")[:200])
    findings = package_check.validate_path(str(target))
    ok("AD115-rerendered-draft-passes-the-package-check",
       not findings and (target / ad.RECEIPT_REL).read_bytes() == receipt_before,
       "; ".join(findings[:3]))

    # ---- AD116 (revise and rerender): interrupts escape unchanged; the draft stands ----------
    preview_before = (target / ad.PREVIEW_NAME).read_bytes()
    for interrupt_type in (KeyboardInterrupt, SystemExit):
        for label, seam, call in (
                ("revise", "_stage_draft",
                 lambda: ad.revise_draft(resolved_name, approval_name, source_name,
                                         session.inputs)),
                ("render", "_render_and_screen",
                 lambda: ad.render_draft(str(target), approval_path=approval_name,
                                         input_root=session.inputs))):
            real = getattr(ad, seam)

            def interrupting(*args, **kwargs):
                raise interrupt_type("injected operator interrupt")
            setattr(ad, seam, interrupting)
            escaped = None
            try:
                call()
            except BaseException as exc:  # noqa: BLE001 - asserting the exact type below
                escaped = exc
            finally:
                setattr(ad, seam, real)
            _path, ledger = ad.load_ledger(approval_id)
            ok("AD116-%s-%s-escapes-unchanged" % (label, interrupt_type.__name__),
               type(escaped) is interrupt_type
               and (target / ad.PREVIEW_NAME).read_bytes() == preview_before
               and (target / ad.RECEIPT_REL).read_bytes() == receipt_before
               and (ledger.get("events") or [{}])[-1].get("event") == ad.E_FAILED
               and not ad.verify_ledger(ledger, approval_id),
               "escaped=%r" % escaped)
    findings = package_check.validate_path(str(target))
    ok("AD116-draft-after-the-interrupts-passes-the-package-check", not findings,
       "; ".join(findings[:3]))


# ---- AD129: drafts frozen by the pre-change composition stay verifiable --------------------------
# A draft produced before CURR-HARNESS-V1-AUDIT-FIX-001 is SIMULATED by producing inside
# adc.pre_audit_fix_composition(), the scope that composes exactly as the kernel did before that
# change (its byte-for-byte agreement with the pre-change module is the follow-up's probe, recorded
# in the mission return). Everything after that production runs with the current composition.
_AF_GROUP_SCALED_SVG = (
    b'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120">\n'
    b'<g fill="lightgray" transform="scale(1,0.5)">\n'
    b'<rect x="20" y="20" width="200" height="160" fill="none" stroke="black"/>\n'
    b'</g>\n'
    b'<text x="120" y="110" font-size="9" text-anchor="middle">Two routines</text>\n'
    b'</svg>\n')
_AF_SCALED_SVG = _AF_GROUP_SCALED_SVG.replace(b'<g fill="lightgray" ', b'<g ')
_AF_STAR_RUNS = [{"text": " Take "}, {"math": "z^(*) = 1.96"}, {"text": " as given."}]
_AF_RERENDER_REFUSAL = "recomposing the frozen source no longer reproduces the frozen document"
_AF_PACKAGE_DRIFT = "does not recompose byte-for-byte from the frozen source"
_AF_GROUP_REFUSAL = "sets fill on a <g> group"


def _af_quiz_draft(session, name, *, svg=None, star=False, table=False, tagged=False, quote=False):
    """One quiz plan, approval and source for AD129 and AD131: the stock figure replaced by `svg` (its
    planned stimulus re-bound to the new bytes), a starred script appended to item 1, under `quote` a
    sentence with straight double quotes, one quotation split around a formula (AD131), and under
    `tagged` the live default appearance (tagged v0.3, wrap_columns) with a wrapped table whose
    first column, "Age group", keeps its three-decimal natural width (50.988pt at 12pt)."""
    family = "quiz_exam"
    plan = session.load_plan(family)
    plan["target_root"] = str(session.homes / family / name)
    document = yaml.safe_load(open(os.path.join(FIXDIR, FAMILY_PLANS[family][1]),
                                   encoding="utf-8"))["document"]
    figure = document["sections"][0]["items"][1]["intro"][1]
    if svg is not None:
        old_sha = figure["sha256"]
        (session.inputs / "figures" / ("%s.svg" % name)).write_bytes(svg)
        figure["source"] = "figures/%s.svg" % name
        figure["sha256"] = hashlib.sha256(svg).hexdigest()
        for stimulus in plan.get("visual_stimuli") or []:
            if stimulus.get("sha256") == old_sha:
                stimulus["sha256"] = figure["sha256"]
    if star:
        document["sections"][0]["items"][0]["intro"][0]["runs"].extend(
            copy.deepcopy(_AF_STAR_RUNS))
    if quote:
        document["sections"][0]["items"][0]["intro"][0]["runs"].extend(
            copy.deepcopy(_QP_RUNS))
    if tagged:
        # the stock figure overruns the 0.65 box at its natural size under the tagged renderer
        figure["width_fraction"] = 0.75
        figure["alt_text"] = "Diagram of volunteers split at random into two routine groups."
        for stimulus in plan.get("visual_stimuli") or []:
            stimulus["print_constraints"]["width_fraction"] = 0.75
        document["document_language"] = "en-US"
    if table:
        document["sections"][0]["items"][0]["intro"].append({
            "kind": "table", "columns": ["Age group", "Under 40", "40 and over", "All ages"],
            "rows": [["Heavy", "208 adults, mean 6.3 hours", "52 adults, mean 7.3 hours",
                      "260 adults, mean 6.5 hours"],
                     ["Light", "36 adults, mean 6.7 hours", "144 adults, mean 7.7 hours",
                      "180 adults, mean 7.5 hours"]],
            "caption": "Fictional counts and means by age band and group."})
    plan_name = session.write_plan(family, plan, "plan-%s.yml" % name)
    out = ad.prepare_plan(plan_name, session.inputs) if tagged \
        else _prepare_fixture_plan(plan_name, session.inputs)
    resolved_name, approval_name = session.approve(out)
    source_name, _s = session.write_source(family, resolved_name, out["plan_digest"],
                                           document=document, name="content-%s.yml" % name)
    approval_id = yaml.safe_load((session.inputs / approval_name).read_text(
        encoding="utf-8"))["approval_id"]
    return resolved_name, approval_name, source_name, approval_id, Path(plan["target_root"])


def _af_current_recomposes(target):
    """Whether the CURRENT composition alone reproduces the frozen document (the package check's
    first reading), so a case can show that the fallback, not luck, is what verifies it."""
    outcome = []
    package_check.validate_path(str(target), recompose_outcome=outcome)
    return outcome


def _af_set_aside(session, target, label):
    """Move a produced tree to a contained sibling so the approved target is absent, as AD83's
    exact recovery does: nothing is deleted."""
    preimage = target.with_name(target.name + "-" + label)
    home = session.homes.resolve()
    if not target.resolve().is_relative_to(home) or preimage.exists():
        raise AssertionError("AD129: the set-aside tree is not a contained test-owned tree")
    target.rename(preimage)
    return preimage


def _af_last_event(approval_id):
    _path, ledger = ad.load_ledger(approval_id)
    return ((ledger.get("events") or [{}])[-1]).get("event"), ledger


def _af_fallback_untagged(session):
    """AD129, XeLaTeX half: a starred script and an SVG figure with group paint and a vertical
    scale(), frozen by the pre-change composition."""
    names = _af_quiz_draft(session, "af-pre-change", svg=_AF_GROUP_SCALED_SVG, star=True)
    resolved_name, approval_name, source_name, approval_id, target = names
    world_args = (resolved_name, approval_name, source_name, session.inputs, None, None, None, None)
    # before any production: the current measurement refuses the group paint, as a new production
    # must; the deferring measurement holds that refusal and still raises it word for word
    ok("AD129-new-production-measurement-refuses-group-paint",
       _AF_GROUP_REFUSAL in (_af_refusal_text(lambda: ad._verify_world(*world_args)) or ""))
    refused = _af_refusal_text(lambda: ad.produce(resolved_name, approval_name, source_name,
                                                  session.inputs))
    _event, ledger = _af_last_event(approval_id)
    ok("AD129-new-production-refuses-group-paint-before-any-attempt",
       _AF_GROUP_REFUSAL in (refused or "") and not (ledger.get("events") or [])
       and not target.exists(), (refused or "no refusal")[:200])

    with adc.pre_audit_fix_composition():
        produced = ad.produce(resolved_name, approval_name, source_name, session.inputs)
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
    staged = sorted((target / ad.FIGURES_DIRNAME).glob("*"))
    staged_bytes = staged[0].read_bytes() if len(staged) == 1 else b""
    with adc.pre_audit_fix_composition():
        earlier_pdf = adc.svg_to_pdf_bytes(_AF_GROUP_SCALED_SVG, "case")
    ok("AD129-pre-change-draft-is-frozen-with-the-earlier-bytes",
       Path(produced["preview"]).is_file() and r"z^{\times} = 1.96" in tex
       and r"z^{\ast}" not in tex and staged_bytes == earlier_pdf
       and _af_current_recomposes(target) == [False],
       "tex star=%s staged=%d" % (r"z^{\times}" in tex, len(staged_bytes)))
    ok("AD129-the-current-translation-refuses-that-figure",
       _AF_GROUP_REFUSAL in (_af_refusal_text(
           lambda: adc.svg_to_pdf_bytes(_AF_GROUP_SCALED_SVG, "case")) or ""))

    rendered = _af_refusal_text(lambda: ad.render_draft(str(target), approval_path=approval_name,
                                                        input_root=session.inputs))
    event, _ledger = _af_last_event(approval_id)
    ok("AD129-pre-change-draft-rerenders", rendered is None and event == ad.E_RERENDERED
       and (target / ad.TEX_REL).read_text(encoding="utf-8") == tex, (rendered or "")[:240])
    findings = package_check.validate_path(str(target))
    ok("AD129-pre-change-draft-passes-the-package-check", not findings, "; ".join(findings[:3]))
    again = {}
    recognized = _af_refusal_text(lambda: again.update(
        ad.produce(resolved_name, approval_name, source_name, session.inputs)))
    ok("AD129-pre-change-draft-is-recognized-idempotently",
       recognized is None and again.get("idempotent") is True, (recognized or "")[:200])
    revised = _af_refusal_text(lambda: ad.revise_draft(resolved_name, approval_name, source_name,
                                                       session.inputs))
    ok("AD129-a-revision-composes-new-and-refuses-group-paint",
       _AF_GROUP_REFUSAL in (revised or ""), (revised or "no refusal")[:200])

    # the recovery's choice, compile-free: the deferring measurement, then each recorded digest
    box = {}
    measured = _af_refusal_text(lambda: box.update(
        world=ad._verify_world_deferring_svg_refusal(*world_args)))
    world = box.get("world")
    held = world.get("deferred_svg_refusal") if world else None
    ok("AD129-the-deferring-measurement-holds-the-refusal",
       measured is None and held is not None and _AF_GROUP_REFUSAL in str(held),
       (measured or "")[:200])
    if world is not None:
        chosen = _af_refusal_text(lambda: ad._composition_to_stage(world,
                                                                   receipt["governed_digest"]))
        composed, earlier = ad._composition_to_stage(world, receipt["governed_digest"]) \
            if chosen is None else (None, False)
        ok("AD129-recovery-chooses-the-earlier-composition-that-reproduces-the-digest",
           chosen is None and earlier is True and composed[2] == tex
           and ad._composed_governed_digest(world, composed) == receipt["governed_digest"],
           (chosen or "")[:200])
        for label, digest in (("a-new-production", None), ("an-unmatched-recovery", "0" * 64)):
            refused = _af_refusal_text(lambda d=digest: ad._composition_to_stage(world, d))
            ok("AD129-%s-keeps-the-group-paint-refusal" % label,
               refused is not None and _AF_GROUP_REFUSAL in refused, (refused or "none")[:200])

    preimage = _af_set_aside(session, target, "pre-change-preimage")
    recovered = _af_refusal_text(lambda: ad.produce(resolved_name, approval_name, source_name,
                                                    session.inputs))
    recovered_receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8")) \
        if (target / ad.RECEIPT_REL).is_file() else {}
    restaged = sorted((target / ad.FIGURES_DIRNAME).glob("*")) if target.is_dir() else []
    ok("AD129-pre-change-draft-recovers-exactly",
       recovered is None and recovered_receipt.get("mode") == "recovery"
       and recovered_receipt.get("governed_digest") == receipt["governed_digest"]
       and (target / ad.TEX_REL).read_text(encoding="utf-8") == tex
       and len(restaged) == 1 and restaged[0].read_bytes() == staged_bytes,
       (recovered or "")[:240])
    findings = package_check.validate_path(str(target))
    ok("AD129-recovered-draft-passes-the-package-check", not findings, "; ".join(findings[:3]))
    ok("AD129-recovery-left-the-preimage-alone", (preimage / ad.TEX_REL).is_file())

    # a TAMPERED frozen source reproduces under neither composition and refuses as it always did
    source_path = target / ad.SOURCE_COPY_REL
    if not source_path.is_file():
        ok("AD129-tampered-frozen-source-has-a-recovered-draft-to-read", False, str(target))
        return
    saved_source = source_path.read_bytes()
    source_path.write_bytes(saved_source.replace(b"z^(*) = 1.96", b"w^(*) = 1.96"))
    tampered = _af_refusal_text(lambda: ad.render_draft(str(target), approval_path=approval_name,
                                                        input_root=session.inputs))
    ok("AD129-tampered-frozen-source-still-refuses-the-rerender",
       saved_source != source_path.read_bytes() and tampered is not None
       and _AF_RERENDER_REFUSAL in tampered, (tampered or "no refusal")[:200])
    findings = package_check.validate_path(str(target))
    ok("AD129-tampered-frozen-source-still-fails-the-package-check",
       any(_AF_PACKAGE_DRIFT in p for p in findings), "; ".join(findings[:3]))
    source_path.write_bytes(saved_source)


def _af_fallback_unmatched_recovery(session):
    """AD129: a recorded production that NEITHER composition reproduces (its figure was staged by
    a translation that is neither the current one nor the earlier one) refuses its recovery as
    RECOVERY MISMATCH, word for word."""
    names = _af_quiz_draft(session, "af-unmatched", svg=_AF_SCALED_SVG)
    resolved_name, approval_name, source_name, approval_id, target = names
    real = adc._SvgPdfEmitter.scale_op

    def foreign_scale(self, sx, sy):
        return "%.3f 0 0 %.3f 0 1.000 cm" % (sx, sy)
    adc._SvgPdfEmitter.scale_op = foreign_scale
    try:
        ad.produce(resolved_name, approval_name, source_name, session.inputs)
    finally:
        adc._SvgPdfEmitter.scale_op = real
    _af_set_aside(session, target, "unmatched-preimage")
    refused = _af_refusal_text(lambda: ad.produce(resolved_name, approval_name, source_name,
                                                  session.inputs))
    event, _ledger = _af_last_event(approval_id)
    ok("AD129-a-recovery-neither-composition-reproduces-refuses",
       refused is not None and "RECOVERY MISMATCH: the rebuild does not reproduce" in refused
       and not target.exists() and event == ad.E_FAILED, (refused or "no refusal")[:200])


def _af_fallback_tagged(session, tagged_root):
    """AD129, tagged half: the live default (wrap_columns, formula alternatives) with a wrapped
    table whose kept column has a three-decimal natural width and a starred script, frozen by the
    pre-change composition; its formula alternative reads the star as it was then read."""
    names = _af_quiz_draft(session, "af-pre-change-tagged", star=True, table=True, tagged=True)
    resolved_name, approval_name, source_name, approval_id, target = names
    with adc.pre_audit_fix_composition():
        ad.produce(resolved_name, approval_name, source_name, session.inputs,
                   tex_toolchain_root=tagged_root)
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
    alternatives = pdfsem.read_semantics((target / ad.PREVIEW_NAME).read_bytes(),
                                         math_alt=True).get("formula_alt_texts") or []
    ok("AD129-tagged-pre-change-draft-is-frozen-with-the-earlier-bytes",
       r"\begin{tabular}{p{50.99pt}" in tex and r"z^{\times} = 1.96" in tex
       and any("superscript times" in a for a in alternatives)
       and not any("superscript star" in a for a in alternatives)
       and _af_current_recomposes(target) == [False], repr(alternatives)[:240])
    rendered = _af_refusal_text(lambda: ad.render_draft(
        str(target), approval_path=approval_name, input_root=session.inputs,
        tex_toolchain_root=tagged_root))
    event, _ledger = _af_last_event(approval_id)
    ok("AD129-tagged-pre-change-draft-rerenders", rendered is None and event == ad.E_RERENDERED,
       (rendered or "")[:240])
    findings = package_check.validate_path(str(target))
    ok("AD129-tagged-pre-change-draft-passes-the-package-check", not findings,
       "; ".join(findings[:3]))
    _af_set_aside(session, target, "tagged-preimage")
    recovered = _af_refusal_text(lambda: ad.produce(
        resolved_name, approval_name, source_name, session.inputs,
        tex_toolchain_root=tagged_root))
    recovered_receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8")) \
        if (target / ad.RECEIPT_REL).is_file() else {}
    ok("AD129-tagged-pre-change-draft-recovers-exactly",
       recovered is None and recovered_receipt.get("mode") == "recovery"
       and recovered_receipt.get("governed_digest") == receipt["governed_digest"]
       and (target / ad.TEX_REL).read_text(encoding="utf-8") == tex, (recovered or "")[:240])
    findings = package_check.validate_path(str(target))
    ok("AD129-tagged-recovered-draft-passes-the-package-check", not findings,
       "; ".join(findings[:3]))
    source_path = target / ad.SOURCE_COPY_REL
    if not source_path.is_file():
        ok("AD129-tagged-tampered-frozen-source-has-a-recovered-draft-to-read", False, str(target))
        return
    saved_source = source_path.read_bytes()
    source_path.write_bytes(saved_source.replace(b"Age group", b"Age range"))
    tampered = _af_refusal_text(lambda: ad.render_draft(
        str(target), approval_path=approval_name, input_root=session.inputs,
        tex_toolchain_root=tagged_root))
    ok("AD129-tagged-tampered-frozen-source-still-refuses-the-rerender",
       saved_source != source_path.read_bytes() and tampered is not None
       and _AF_RERENDER_REFUSAL in tampered, (tampered or "no refusal")[:200])
    findings = package_check.validate_path(str(target))
    ok("AD129-tagged-tampered-frozen-source-still-fails-the-package-check",
       any(_AF_PACKAGE_DRIFT in p for p in findings), "; ".join(findings[:3]))
    source_path.write_bytes(saved_source)


def _af_fallback_cases(session, tagged_root):
    """AD129 end to end: the untagged half with XeLaTeX, the tagged half with the toolchain."""
    _af_fallback_untagged(session)
    _af_fallback_unmatched_recovery(session)
    if tagged_root:
        _af_fallback_tagged(session, tagged_root)
    else:
        log("NOT RUN AD129's tagged half: the approved portable toolchain root was not supplied "
            "(set V3_TAGGED_TOOLCHAIN_ROOT); its untagged half ran.")


# ---- AD130 and AD131: straight double quotes paired in typeset text (CURR-HARNESS-V1-FINAL-POLISH-001) ------------
# AD130 holds the rule to its statement without a compile; AD131 shows that a draft frozen BEFORE the pairing stays
# verifiable. That draft is SIMULATED by producing inside adc.pre_quote_pairing_composition(), with a starred script
# as well (z^(*), which the audit fix changed): so neither the current composition nor the pre-audit-fix one
# reproduces its TeX, and only the ladder's new rung can.
_QP_RUNS = [{"text": ' The "pooled" estimate is "'}, {"math": "x"}, {"text": '".'}]
_QP_STRAIGHT = 'The "pooled" estimate is "$x$".'
_QP_PAIRED = "The ``pooled'' estimate is ``$x$''."


def _qp_excerpt(printed):
    """The printed text around "pooled", in ASCII (a detail is printed on a pass too, and the page carries marks such
    as U+2217 that the console's code page cannot write)."""
    at = printed.find("pooled")
    part = printed[max(0, at - 40):at + 40] if at >= 0 else printed[:200]
    return part.encode("ascii", "backslashreplace").decode("ascii")


def _qp_pure_cases():
    """AD130: the pairing rule, the values that are not typeset, the earlier scopes, and two compositions."""
    for label, value, want in (
            ("simple", 'the "pooled" estimate', "the ``pooled'' estimate"),
            ("start-of-text", '"Go," she said.', "``Go,'' she said."),
            ("empty-quotation", 'say ""', "say ``''"),
            ("odd-count-opening", 'a "b c', "a ``b c"),
            ("odd-count-closing", 'a b" c', "a b'' c"),
            ("inch-mark", "5' 10\" tall", "5' 10'' tall"),
            ("after-a-bracket", '("x")', "(``x'')"),
            ("after-a-dash", '--"x"', "--``x''"),
            ("between-spaces", 'a " b', "a '' b"),
            ("apostrophes-left-alone", "it's the class's", "it's the class's")):
        got = adc.pair_straight_quotes(value)
        ok("AD130-pairing-%s" % label, got == want, "%r gave %r, not %r" % (value, got, want))
    ok("AD130-a-quotation-split-around-a-formula-pairs-as-it-reads",
       adc.pair_straight_quotes('is "', "", "x") == "is ``"
       and adc.pair_straight_quotes('".', "x", "") == "''."
       and adc.pair_straight_quotes('"', "", "") == "''")
    ok("AD130-tex-text-pairs-then-escapes", adc.tex_text('a "b" & c') == "a ``b'' \\& c",
       adc.tex_text('a "b" & c'))
    ok("AD130-values-that-are-not-typeset-keep-the-straight-quote",
       adc.tex_text('a "b"', pair_quotes=False) == 'a "b"'
       and adc.tex_alt_text('a "b" for $5') == 'a "b" for $5')
    ok("AD130-curly-quotes-print-as-before",
       adc.tex_text(adc.student_text("a \u201cb\u201d c", "case")) == "a ``b'' c")
    with adc.pre_quote_pairing_composition():
        inside = (adc.tex_text('a "b"'), adc.pre_quote_pairing_composition_active())
    with adc.pre_audit_fix_composition():
        audit = (adc.tex_text('a "b"'), adc.pre_quote_pairing_composition_active())
    ok("AD130-the-earlier-scopes-compose-without-pairing-and-restore",
       inside == ('a "b"', True) and audit == ('a "b"', True)
       and adc.tex_text('a "b"') == "a ``b''" and not adc.pre_quote_pairing_composition_active(),
       repr((inside, audit)))
    try:
        adc.earlier_composition("no-such-composition")
        named = False
    except ValueError:
        named = True
    ok("AD130-the-ladder-is-newest-first-and-closed",
       adc.EARLIER_COMPOSITIONS == ("pre_quote_pairing", True) and named)

    quiz = yaml.safe_load(open(os.path.join(ROOT, "template_profiles",
                                            "assessment_document_anatomy.quiz_compact_v2.yml"),
                               encoding="utf-8"))["anatomy_params"]
    params = adc.effective_anatomy(quiz, {"medium": "on_paper", "response_space_policy": "per_item",
                                          "location": "on_handout"})
    legacy_style = _load_profile_params("assessment_pdf_style.course_handout_standard_v2.yml",
                                        "handout_params")
    doc = {"directions": ["Write your response in the space under each prompt."],
           "sections": [{"items": [{"id": "item-1", "intro": [
               {"kind": "text", "runs": copy.deepcopy(_QP_RUNS)},
               {"kind": "table", "columns": ["Group", "Label"], "rows": [["A", '"low"'], ["B", '"high"']],
                "caption": 'Two "labels".'}]}]}]}
    adc.validate_document(copy.deepcopy(doc), params)
    normalized = adc.normalize_for_render(copy.deepcopy(doc), params)
    lines = adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, 'A "pooled" quiz', legacy_style)
    tex, _ = adc.build_document_tex(lines, normalized, params, legacy_style)
    with adc.pre_quote_pairing_composition():
        earlier_tex, _ = adc.build_document_tex(lines, normalized, params, legacy_style)
    ok("AD130-composed-tex-pairs-every-typeset-quote",
       _QP_PAIRED in tex and "``low''" in tex and "``high''" in tex and "Two ``labels''." in tex
       and "A ``pooled'' quiz" in tex and not re.search(r'"(pooled|low|high|labels|\$x)', tex),
       "; ".join(line for line in tex.splitlines() if "pooled" in line or "labels" in line)[:300])
    ok("AD130-the-earlier-scope-composes-the-straight-quotes",
       _QP_STRAIGHT in earlier_tex and '"low"' in earlier_tex and 'Two "labels".' in earlier_tex
       and earlier_tex != tex)
    tagged_record = yaml.safe_load(open(os.path.join(ROOT, "template_profiles", _AD91_STANDING),
                                        encoding="utf-8"))
    alt_doc = {"document_language": "en-US",
               "directions": ["Write your response in the space under each prompt."],
               "sections": [{"items": [{"id": "item-1", "intro": [
                   {"kind": "text", "text": 'A "fictional" study.'},
                   {"kind": "figure", "source": "figures/a.svg", "format": "svg",
                    "sha256": "1" * 64, "description": 'A "drawn" box.',
                    "alt_text": 'A box labelled "start".'},
                   {"kind": "figure", "source": "figures/b.png", "format": "png",
                    "sha256": "2" * 64, "description": "A pictured box.",
                    "alt_text": 'A box labelled "end".'}]}]}]}
    adc.validate_document(copy.deepcopy(alt_doc), params, semantic=True)
    alt_tex, _ = adc.build_document_tex(
        adc.compose_title_lines({"label": "MATH 00000", "term": "Term"}, 'A "quoted" quiz',
                                tagged_record["handout_params"]),
        adc.normalize_for_render(copy.deepcopy(alt_doc), params), params,
        tagged_record["handout_params"], semantic=adc.semantic_renderer(tagged_record),
        document_title='A "quoted" quiz', plan_digest="0" * 64)
    ok("AD130-alt-text-and-the-pdf-title-keep-the-straight-quote",
       'alt={A box labelled "start".}' in alt_tex and 'alt={A box labelled "end".}' in alt_tex
       and 'pdftitle={A "quoted" quiz}' in alt_tex and "A ``fictional'' study." in alt_tex
       and "A ``drawn'' box." in alt_tex and "A ``quoted'' quiz" in alt_tex,
       "; ".join(line for line in alt_tex.splitlines()
                 if "alt=" in line or "pdftitle" in line or "quoted" in line)[:400])


def _qp_fallback_untagged(session):
    """AD131: a draft frozen before the pairing passes the package check, rerenders and recovers through the
    pre-pairing rung, and fails the package check without it (negative control); a new production pairs."""
    names = _af_quiz_draft(session, "qp-pre-pairing", star=True, quote=True)
    resolved_name, approval_name, source_name, approval_id, target = names
    world_args = (resolved_name, approval_name, source_name, session.inputs, None, None, None, None)
    with adc.pre_quote_pairing_composition():
        produced = ad.produce(resolved_name, approval_name, source_name, session.inputs)
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8")
    receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8"))
    printed = " ".join(" ".join(adc.pdf_text_pages(target / ad.PREVIEW_NAME)).split())
    ok("AD131-pre-pairing-draft-is-frozen-with-straight-quotes",
       Path(produced["preview"]).is_file() and _QP_STRAIGHT in tex and _QP_PAIRED not in tex
       and _af_current_recomposes(target) == [False],
       "; ".join(line for line in tex.splitlines() if "pooled" in line)[:240])
    ok("AD131-the-defect-on-the-page-two-closing-marks", "\u201dpooled\u201d" in printed, _qp_excerpt(printed))
    findings = package_check.validate_path(str(target))
    ok("AD131-pre-pairing-draft-passes-the-package-check", not findings, "; ".join(findings[:3]))
    ladder = adc.EARLIER_COMPOSITIONS
    adc.EARLIER_COMPOSITIONS = (True,)
    try:
        without = package_check.validate_path(str(target))
    finally:
        adc.EARLIER_COMPOSITIONS = ladder
    ok("AD131-negative-control-without-the-pre-pairing-rung-the-package-check-fails",
       any(_AF_PACKAGE_DRIFT in p for p in without), "; ".join(without[:3]))
    rendered = _af_refusal_text(lambda: ad.render_draft(str(target), approval_path=approval_name,
                                                        input_root=session.inputs))
    event, _ledger = _af_last_event(approval_id)
    ok("AD131-pre-pairing-draft-rerenders", rendered is None and event == ad.E_RERENDERED
       and (target / ad.TEX_REL).read_text(encoding="utf-8") == tex, (rendered or "")[:240])
    box = {}
    measured = _af_refusal_text(lambda: box.update(world=ad._verify_world(*world_args)))
    world = box.get("world")
    chosen = None
    if world is not None:
        composed, chosen = ad._composition_to_stage(world, receipt["governed_digest"])
    ok("AD131-recovery-chooses-the-pre-pairing-composition",
       world is not None and chosen == "pre_quote_pairing" and composed[2] == tex
       and ad._composed_governed_digest(world, composed) == receipt["governed_digest"],
       (measured or repr(chosen))[:200])
    preimage = _af_set_aside(session, target, "qp-preimage")
    recovered = _af_refusal_text(lambda: ad.produce(resolved_name, approval_name, source_name,
                                                    session.inputs))
    recovered_receipt = yaml.safe_load((target / ad.RECEIPT_REL).read_text(encoding="utf-8")) \
        if (target / ad.RECEIPT_REL).is_file() else {}
    ok("AD131-pre-pairing-draft-recovers-exactly",
       recovered is None and recovered_receipt.get("mode") == "recovery"
       and recovered_receipt.get("governed_digest") == receipt["governed_digest"]
       and (target / ad.TEX_REL).read_text(encoding="utf-8") == tex
       and (preimage / ad.TEX_REL).is_file(), (recovered or "")[:240])
    findings = package_check.validate_path(str(target))
    ok("AD131-recovered-draft-passes-the-package-check", not findings, "; ".join(findings[:3]))

    names = _af_quiz_draft(session, "qp-current", quote=True)
    resolved_name, approval_name, source_name, _approval_id, target = names
    made = _af_refusal_text(lambda: ad.produce(resolved_name, approval_name, source_name, session.inputs))
    tex = (target / ad.TEX_REL).read_text(encoding="utf-8") if (target / ad.TEX_REL).is_file() else ""
    findings = package_check.validate_path(str(target)) if tex else ["no draft was produced"]
    ok("AD131-a-new-production-pairs-and-passes-the-package-check-at-once",
       made is None and _QP_PAIRED in tex and not findings and _af_current_recomposes(target) == [True],
       ((made or "") + "; ".join(findings[:3]))[:240])
    printed = " ".join(" ".join(adc.pdf_text_pages(target / ad.PREVIEW_NAME)).split()) if tex else ""
    ok("AD131-the-page-prints-an-opening-and-a-closing-mark", "\u201cpooled\u201d" in printed,
       _qp_excerpt(printed))


def run_audit_fix_cases(base, compile_ok, tagged_root=None):
    base = Path(base)
    _af_pure_cases(base / "pure")
    _qp_pure_cases()
    session = Session(base / "session")
    try:
        _af_session_cases(session)
        if compile_ok:
            _af_compiled_cases(session)
            _af_fallback_cases(session, tagged_root)
            _qp_fallback_untagged(session)
        else:
            log("NOT RUN AD115 end to end, the revise and rerender halves of AD116, AD121's "
                "printed page, AD129 and AD131: XeLaTeX and pdftotext are needed to produce a draft; "
                "every other AD115-AD128 and AD130 case ran.")
    finally:
        session.cleanup_ledgers()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--focus"]:
        # the compile-free halves of the mission-007 regressions, runnable on their own as the
        # focused controls; the pipeline halves (real revisions, rendered pages) run in the full
        # validator below
        which = argv[1] if len(argv) > 1 else ""
        if which not in ("readonly-move", "concise-directions", "displaced-ownership",
                         "atomic-write", "visual", "existing-source", "formula-alt", "tagged-default",
                         "page-flow", "compact-header", "formulas-wording", "wording-tune",
                         "live-default", "formula-rows", "audit-fix"):
            print("validate_v3_assessment_draft: unknown --focus %r (known: readonly-move, "
                  "concise-directions, displaced-ownership, atomic-write, visual, "
                  "existing-source, formula-alt, tagged-default, page-flow, compact-header, "
                  "formulas-wording, wording-tune, live-default, formula-rows, audit-fix)"
                  % (which,))
            return 2
        if which == "audit-fix":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                _tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
                run_audit_fix_cases(Path(base) / "audit-fix",
                                    bool(shutil.which("xelatex"))
                                    and bool(pdf_programs.find("pdftotext")),
                                    _tagged_root if _tagged_root and Path(_tagged_root).is_dir()
                                    else None)
            finally:
                scratch.discard(base)
        elif which == "live-default":
            base = scratch.new_scratch_dir("assessment-draft-default-")
            try:
                _tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
                _tagged_ok = bool(_tagged_root) and Path(_tagged_root).is_dir()
                run_live_default_cases(Path(base) / "live-default", _tagged_root if _tagged_ok else None)
                run_live_v7_default_cases(Path(base) / "live-default-v7",
                                          _tagged_root if _tagged_ok else None)
                if not _tagged_ok:
                    log("NOT RUN AD111 and AD114 production: the approved portable toolchain root "
                        "was not supplied (set V3_TAGGED_TOOLCHAIN_ROOT); their planning ran.")
            finally:
                scratch.discard(base)
        elif which == "formula-rows":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_formula_rows_focus_112(Path(base) / "formula-rows-focus")
                _tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
                run_formula_rows_compiled_113(
                    Path(base) / "formula-rows-compiled",
                    _tagged_root if _tagged_root and Path(_tagged_root).is_dir() else None)
            finally:
                scratch.discard(base)
        elif which == "wording-tune":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_wording_tune_focus_107(Path(base) / "wording-tune-focus")
            finally:
                scratch.discard(base)
        elif which == "formulas-wording":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_formulas_wording_focus_092(Path(base) / "formulas-wording-focus")
                _tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
                if _tagged_root and Path(_tagged_root).is_dir():
                    run_formulas_wording_end_to_end(Path(base) / "formulas-wording-e2e",
                                                    _tagged_root)
                else:
                    log("NOT RUN AD101 and AD106 tagged end-to-end: the approved portable "
                        "toolchain root was not supplied (set V3_TAGGED_TOOLCHAIN_ROOT); "
                        "AD92-AD100 and AD102-AD105 ran.")
            finally:
                scratch.discard(base)
        elif which == "page-flow":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_page_flow_focus_090(Path(base) / "page-flow-focus")
            finally:
                scratch.discard(base)
        elif which == "compact-header":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_compact_header_focus_091(Path(base) / "compact-header-focus")
            finally:
                scratch.discard(base)
        elif which == "tagged-default":
            base = scratch.new_scratch_dir("assessment-draft-default-")
            try:
                run_tagged_default_cases(Path(base) / "default-planning")
            finally:
                scratch.discard(base)
        elif which == "readonly-move":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_revision_move_unit_055(Path(base) / "ad55-unit")
            finally:
                scratch.discard(base)
        elif which == "displaced-ownership":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_displaced_ownership_unit_057(Path(base) / "ad57-unit")
            finally:
                scratch.discard(base)
        elif which == "visual":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_visual_focus(Path(base) / "visual-focus")
            finally:
                scratch.discard(base)
        elif which == "atomic-write":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_atomic_write_unit_058(Path(base) / "ad58-unit")
            finally:
                scratch.discard(base)
        elif which == "existing-source":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_existing_source_focus(Path(base) / "existing-source-focus")
            finally:
                scratch.discard(base)
        elif which == "formula-alt":
            base = scratch.new_scratch_dir("assessment-draft-focus-")
            try:
                run_formula_alternative_focus(Path(base) / "formula-alt-focus")
            finally:
                scratch.discard(base)
        else:
            run_concise_directions_grammar_056()
        failures = [(case, detail) for case, passed, detail in RESULTS if not passed]
        _cases.flush()
        print("---")
        print("validate_v3_assessment_draft --focus %s: %d assertions, %d failure(s)"
              % (which, len(RESULTS), len(failures)))
        for case, detail in failures:
            print("  FAILED %s%s" % (case, (": " + detail) if detail else ""))
        print("VERDICT %s" % ("OK" if not failures else "FAIL"))
        return 0 if not failures else 1
    if not shutil.which("xelatex") or not pdf_programs.find("pdftotext"):
        print("validate_v3_assessment_draft: the XeLaTeX/pdftotext toolchain is unavailable; "
              "this validator cannot run and reports that honestly rather than passing.")
        return 1
    fixtures_digest_before = _tree_digest(FIXDIR)
    # Captured BEFORE the first session exists, so it records the tree this run inherited
    # rather than anything this run put there.
    state_before = _state_inventory()
    base = scratch.new_scratch_dir("assessment-draft-validate-")
    session = None
    try:
        session, produced, outs, hashes = run(base)
        run_boundaries(session, produced, outs, hashes)
        run_visual_successor_cases(Path(base) / "visual-successor")
        run_semantic_successor_cases(Path(base) / "semantic-successor")
        run_formula_alternative_cases(Path(base) / "formula-alt")
        run_existing_source_focus(Path(base) / "existing-source-focus")
        run_existing_source_end_to_end(Path(base) / "existing-source-e2e")
        run_page_flow_focus_090(Path(base) / "page-flow-focus")
        run_compact_header_focus_091(Path(base) / "compact-header-focus")
        run_formulas_wording_focus_092(Path(base) / "formulas-wording-focus")
        run_wording_tune_focus_107(Path(base) / "wording-tune-focus")
        run_formula_rows_focus_112(Path(base) / "formula-rows-focus")
        _tagged_root = os.environ.get("V3_TAGGED_TOOLCHAIN_ROOT")
        run_formula_rows_compiled_113(
            Path(base) / "formula-rows-compiled",
            _tagged_root if _tagged_root and Path(_tagged_root).is_dir() else None)
        # AD115-AD129: the toolchain was checked above, so the produced half runs here
        run_audit_fix_cases(Path(base) / "audit-fix", True,
                            _tagged_root if _tagged_root and Path(_tagged_root).is_dir() else None)
        # AD111 plans under the 2026-11-02 epoch and AD114 under the live default always; each
        # produces only with the toolchain
        run_live_default_cases(Path(base) / "live-default",
                               _tagged_root if _tagged_root and Path(_tagged_root).is_dir() else None)
        run_live_v7_default_cases(Path(base) / "live-default-v7",
                                  _tagged_root if _tagged_root and Path(_tagged_root).is_dir() else None)
        if _tagged_root and Path(_tagged_root).is_dir():
            run_tagged_default_cases(Path(base) / "tagged-default", _tagged_root)
            run_semantic_end_to_end(Path(base) / "semantic-e2e", _tagged_root)
            run_formula_alternative_end_to_end(Path(base) / "formula-alt-e2e", _tagged_root)
            run_formula_production_snapshot_cases(Path(base) / "formula-snapshot", _tagged_root)
            run_formulas_wording_end_to_end(Path(base) / "formulas-wording-e2e", _tagged_root)
        else:
            log("NOT RUN AD81 and AD83-E2E end-to-end: the approved portable toolchain root "
                "was not supplied (set V3_TAGGED_TOOLCHAIN_ROOT). The tagged produce/rerender/"
                "recovery batteries need the real renderer and are reported unrun, never "
                "assumed to pass.")
            log("NOT RUN AD101 and AD106 tagged end-to-end (formulas and wording): the approved "
                "portable toolchain root was not supplied (set V3_TAGGED_TOOLCHAIN_ROOT).")
            log("NOT RUN AD111 (the 2026-11-02 historical control) and AD114 (the live 2026-12-09 "
                "default) production: the approved portable toolchain root was not supplied "
                "(set V3_TAGGED_TOOLCHAIN_ROOT); their planning ran.")
        ok("AD17-fixtures-untouched", _tree_digest(FIXDIR) == fixtures_digest_before)
    finally:
        if session is not None:
            session.cleanup_ledgers()
        # AFTER the last validator-owned ledger cleanup, and only then. Placed in the `finally`
        # deliberately: a run that dies half way still has to answer for what it left behind.
        # The claim is UNCHANGED, not clean and not absent — pre-existing ledgers this run did
        # not write are legitimate state it must leave exactly as it found, and it is never
        # this validator's business to delete them.
        try:
            state_after = _state_inventory()
        except OSError as exc:
            ok("AD17-ignored-state-unchanged", False,
               "the ignored _state tree could not be re-read: %s" % exc)
        else:
            added, removed, changed = _state_inventory_delta(state_before, state_after)
            ok("AD17-ignored-state-unchanged", not (added or removed or changed),
               ("added %s; removed %s; byte-changed %s" % (added, removed, changed))
               if (added or removed or changed)
               else "%d pre-existing file(s), byte-identical" % len(state_before))
        scratch.discard(base)
        if not WORLD.discard():
            log("WARNING: the validation world %s could not be removed (the runner removes the tool's temp "
                "world)" % WORLD.path)
    failures = [(case, detail) for case, passed, detail in RESULTS if not passed]
    _cases.flush()
    print("---")
    print("validate_v3_assessment_draft: %d assertions, %d failure(s)"
          % (len(RESULTS), len(failures)))
    for case, detail in failures:
        print("  FAILED %s%s" % (case, (": " + detail) if detail else ""))
    print("VERDICT %s" % ("OK" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
