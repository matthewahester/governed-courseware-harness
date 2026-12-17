"""The Assessment Program kernel v0.1 — the course-program Assessment Production workflow.

ONE course-program orchestrator above the established single-document Assessment Draft path,
exactly as the Course Draft kernel sits above one course: an official syllabus in, ONE
plain-language question out, and — after the named human answers it — every approved
student-facing draft produced privately through the existing hardened renderer and the currently
selected presentation profiles.

The division of labor:

- program-plan BYTE-BINDS the official syllabus (SHA-256 over its raw bytes) and reads it
  DETERMINISTICALLY (pdftotext for a PDF, a strict UTF-8 decode otherwise; the extracted text is
  itself digest-bound), verifies every declared syllabus assessment fact by whitespace-normalized
  verbatim quote against that extraction, verifies the declared calendar arithmetically from its
  quote-evidenced term boundaries, expands the declared families into the explicit artifact
  inventory, derives ONE child Assessment Draft plan per produce-disposition artifact through the
  established child path, binds every child's resolved-plan digest into the program plan, and emits
  the
  digest-scoped resolved program plan, the plain-language program summary, and the unfilled
  approval template.
- program-approve RECORDS the one affirmative decision a named human already made — it never
  decides, infers, defaults, or auto-confirms one, and any other response writes nothing.
- program-produce re-measures the whole approved world from fresh reads, derives one child
  approval per artifact as a PROJECTION of the one program approval (decision_source
  program_approval_projection; the recorded question is the PROGRAM question, because that is the
  question the human answered; everything the projection authorizes was fixed by digest inside
  the approved program plan at the decision moment), and produces every child through the
  established child path into <target>/assessments/<artifact_id>/. The program manifest reconciles
  planned == produced + held + deferred EXACTLY; the receipt binds the manifest by digest; the
  hash-chained program attempt history lives in the harness repository's own private state.

Source roles stay separated end to end: assessment authority is the byte-bound syllabus alone
(families, weights, cadence, dates, and resource conditions exist only in quote-verified
syllabus_declarations); public sources carry alignment roles only; presentation profiles are
digest-pinned per child and control structure and appearance only.

What does NOT exist here: no key, solution, rubric, scoring, secure-variant, student-final,
delivery, LMS, publication, or release path; no approval minting (a projection carries the one
recorded human decision and refuses without it); no program-level revision or rerender (a
material program change is a NEW program plan and a fresh approval at a new target; child
revision and rerender remain available per child under each recorded child approval through the
established draft-revise / draft-render seams).
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _assessment_draft as ad  # noqa: E402  (the governed child-document producer)
import _assessment_draft_content as adc  # noqa: E402
import _authoring_runtime as art  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402
import _assessment_program_cadence as cadence_model  # noqa: E402
import _assessment_program_doctrine as doctrine_model  # noqa: E402
import _assessment_visual as vis  # noqa: E402
import check_assessment_program_package as pkg_check  # noqa: E402
import check_assessment_program_plan_structure as prog_plan  # noqa: E402
import check_assessment_program_approval_structure as prog_appr  # noqa: E402
from _gch import locks as _locks  # noqa: E402  (the lock file _ProgramLock creates and removes; D4)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KERNEL_VERSION = "0.1.0"
RUNBOOK_REF = "runbook:assessment_production:assessment_program"
PROGRAM_STATE_DIRNAME = os.path.join("_state", "assessment_program")
LEDGER_DIRNAME = os.path.join("_state", "assessment_program", "approval_exercises")
LOCK_SUFFIX = ".lock"
EXERCISE_SCHEMA = "assessment_program_approval_exercise"
LEDGER_VERSION = "0.1.0"
_CHAIN_SEED = "assessment_program_approval_exercise/0.1.0"
_chain_link = _adg._chain_link

E_ATTEMPT = "attempt_started"
E_PRODUCED = "produced"
E_FAILED = "attempt_failed"
E_RECOGNIZED = "recognized_prior_success"
EVENTS = (E_ATTEMPT, E_PRODUCED, E_FAILED, E_RECOGNIZED)
MODES = ("initial", "resume")

MANIFEST_SCHEMA = "assessment_program_manifest"
RECEIPT_SCHEMA = "assessment_program_receipt"
PROGRAM_RECORDER = ("assessment program recording interface "
                    "(assessment_production_cli program-produce)")

CHILD_DIR = "children"
ASSESSMENTS_DIRNAME = "assessments"

_RESOLVED_NAME_RX = re.compile(r"\.resolved\.([0-9a-f]{12})\.yml$")


class AssessmentProgramError(Exception):
    """The one controlled-refusal type of the program orchestrator."""


def _refuse(message):
    raise AssessmentProgramError(message)


# =====================================================================================================
# DETERMINISTIC SYLLABUS READING — byte-bound, digest-bound extraction, verbatim quote verification
# =====================================================================================================
def extract_syllabus_text(path):
    """The deterministic text of one syllabus file: pdftotext page text for a PDF (a pure function
    of the file bytes and the installed tool), a STRICT UTF-8 decode otherwise. Returns
    (method, text). A byte the extraction cannot represent refuses rather than being silently
    replaced — a fact verified against mangled text would be a fact verified against nothing."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        try:
            pages = adc.pdf_text_pages(path)
        except adc.AssessmentDraftError as exc:
            _refuse("the syllabus PDF could not be read deterministically: %s" % exc)
        return "pdf_text", "\f".join(pages)
    data = path.read_bytes()
    try:
        return "plain_text", data.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("the syllabus at %s is not valid UTF-8 text and is not a PDF; a deterministic "
                "reading needs one of the two" % path.name)


def _normalize_ws(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _verify_quotes(entries, haystack_normalized, what):
    for n, quote in enumerate(entries or [], 1):
        if _normalize_ws(quote) not in haystack_normalized:
            _refuse("SYLLABUS EVIDENCE MISMATCH: %s quote %d (%r) does not appear in the bound "
                    "syllabus text; every declared assessment fact rests on words the official "
                    "syllabus actually says" % (what, n, str(quote)[:120]))


def _syllabus_status_problems(plan, synthetic_fixture_scope):
    """Ordinary production requires an OFFICIAL syllabus. `syllabus_like` exists only so the
    synthetic regression fixtures can exercise the machinery without inventing a fake official
    document, and it is unreachable through the ordinary command surface: only an explicit
    in-process synthetic-fixture acknowledgement admits it, exactly as the legacy course path
    gates its retired seam."""
    status = (plan.get("syllabus") or {}).get("status")
    if status == "syllabus_like":
        if not synthetic_fixture_scope:
            _refuse("this program plan binds a syllabus_like document, not an official syllabus. "
                    "Ordinary program production reads the OFFICIAL syllabus — the assessment "
                    "authority — and the syllabus_like mode exists only for synthetic regression "
                    "fixtures, which declare that scope explicitly and never reach this command")
    elif status != "syllabus":
        _refuse("the syllabus status %r is not recognized; ordinary production binds an official "
                "syllabus" % status)


def verify_syllabus(plan, input_root):
    """Byte-bind, deterministically extract, and quote-verify the official syllabus. Returns the
    extraction record. A resolved plan's recorded extraction digest must reproduce exactly."""
    syllabus = plan.get("syllabus") or {}
    path = ad._safe_input_path(input_root, syllabus.get("path"), "the official syllabus")
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != syllabus.get("sha256"):
        _refuse("SYLLABUS DRIFT: the official syllabus no longer matches the digest the plan "
                "bound. The syllabus is the assessment authority; a changed syllabus is a "
                "materially different program and takes a re-derived plan and a fresh approval")
    method, text = extract_syllabus_text(path)
    text_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    recorded = (syllabus.get("extraction") or {})
    if recorded:
        if recorded.get("method") != method:
            _refuse("SYLLABUS EXTRACTION DRIFT: the recorded extraction method %r is not the "
                    "deterministic method %r for this file" % (recorded.get("method"), method))
        if recorded.get("text_sha256") != text_sha:
            _refuse("SYLLABUS EXTRACTION DRIFT: re-extracting the bound syllabus no longer "
                    "reproduces the recorded text digest. The extraction tool or environment "
                    "changed; nothing is produced against an unverified reading")
    normalized = _normalize_ws(text)
    declarations = plan.get("syllabus_declarations") or {}
    # EVERY FACT'S OWN QUOTE is checked against the bound syllabus text, fact by fact — a weight's
    # quote, a cadence's quote, each excluded date's quote, each term boundary. What this proves
    # is exactly two mechanical things: the passage really is in the syllabus, and (in the
    # structural checker) the fact's own tokens really are in the passage. It does NOT prove the
    # passage MEANS what the declaration says; a cadence that cannot be corroborated
    # mechanically is carried as human_interpreted and shown to the human as an interpretation.
    for family in declarations.get("families") or []:
        label = "declared family %r" % family.get("family_key")
        weight = family.get("weight") or {}
        if weight.get("evidence"):
            _verify_quotes([weight.get("evidence")], normalized, "%s weight" % label)
        cadence = family.get("cadence") or {}
        if cadence.get("evidence"):
            _verify_quotes([cadence.get("evidence")], normalized, "%s cadence" % label)
        if cadence.get("interpretation_note"):
            _verify_quotes([cadence.get("interpretation_note")], normalized,
                           "%s cadence interpretation passage" % label)
        # the SETTING (in class or outside class) rests on quoted syllabus words exactly like a
        # weight or a cadence; a declaration whose passage is not in the syllabus refuses
        setting = family.get("setting") or {}
        if setting.get("evidence"):
            _verify_quotes([setting.get("evidence")], normalized, "%s setting" % label)
    calendar = declarations.get("calendar") or {}
    _verify_quotes(calendar.get("term_evidence"), normalized, "the course calendar")
    for note in calendar.get("no_class_dates") or []:
        _verify_quotes([note.get("evidence")], normalized,
                       "the no-class date %r" % str(note.get("date"))[:20])
    return {"method": method, "text_sha256": text_sha}


# =====================================================================================================
# CHILD PLAN DERIVATION — one pure function from program artifact to child request plan
# =====================================================================================================
def _child_plan_id(program_plan_id, artifact_id):
    base = re.sub(r"^app-", "", str(program_plan_id or "")).strip("-")
    room = 60 - len(artifact_id) - 1
    if room < 3:
        _refuse("artifact id %r leaves no room for a child plan id; shorten the artifact id"
                % artifact_id)
    stem = base[:room].strip("-") or "program"
    candidate = "adp-%s-%s" % (stem, artifact_id)
    if not re.fullmatch(r"^adp-[a-z0-9][a-z0-9-]{2,60}$", candidate):
        _refuse("the derived child plan id %r is outside the safe vocabulary" % candidate)
    return candidate


def _child_target_root(program_target, artifact_id):
    """The child's FINAL home, spelled the way the platform spells an absolute path.

    NOT a hand-built forward-slash string. The child kernel's rerender gate compares
    str(Path(os.path.abspath(draft_root))) against the approval's recorded target_root as RAW
    TEXT, so on Windows a forward-slash spelling of the very same directory refuses with "this
    draft does not stand at the approved target root" — a child standing exactly where it was
    approved to stand would have been unable to rerender, while this program's approval claims
    that lifecycle. Normalizing here makes the recorded text identical to what the child kernel
    derives at every later seam."""
    base = os.path.abspath(str(program_target))
    return os.path.abspath(os.path.join(base, ASSESSMENTS_DIRNAME, str(artifact_id)))


def derive_child_plan(program, artifact):
    """The child Assessment Draft REQUEST plan for one produce-disposition artifact. PURE: the
    same program plan and artifact entry always derive byte-identical output, which is what lets
    the program approval bind every child by digest and lets every later seam re-derive and
    compare."""
    families = {f["family_key"]: f
                for f in (program.get("syllabus_declarations") or {}).get("families") or []}
    family = families.get(artifact.get("family_key"))
    if not isinstance(family, dict):
        _refuse("artifact %r names the undeclared family %r"
                % (artifact.get("artifact_id"), artifact.get("family_key")))
    wanted = list(artifact.get("alignment_source_ids") or [])
    sources = []
    for source in program.get("public_sources") or []:
        if source.get("source_id") in wanted:
            entry = {k: v for k, v in source.items() if k != "verification"}
            sources.append(entry)
    if len(sources) != len(wanted):
        missing = sorted(set(wanted) - {s.get("source_id") for s in sources})
        _refuse("artifact %r names undeclared alignment source(s) %s"
                % (artifact.get("artifact_id"), missing))
    child = {
        "schema_type": "assessment_draft_plan",
        "plan_id": _child_plan_id(program.get("plan_id"), artifact["artifact_id"]),
        "kernel_version": "0.1.0",
        "course": dict(program["course"]),
        "public_sources": sources,
        "assessment": {"family": family["document_family"], "title": artifact["title"],
                       "purpose": artifact["purpose"]},
        "coverage": {key: list(artifact["coverage"][key]) for key in ("units", "topics",
                                                                      "outcomes")},
        "expectations": dict(artifact["expectations"]),
        "balance": dict(artifact["balance"]),
        "allowed_resources": list(artifact.get("allowed_resources") or []),
        "response": dict(artifact["response"]),
        "adjustments": [],
        "target_root": _child_target_root(program["target_root"], artifact["artifact_id"]),
        "ceiling": {key: True for key in prog_plan.plan_check.CEILING_KEYS},
    }
    for slot in ("document_structure", "pdf_appearance"):
        if slot in artifact:
            child[slot] = dict(artifact[slot])
    # the visual-stimulus successor rides into the child EXACTLY as the program declared
    # it, so the one program approval fixes every child's visual obligations by digest
    if vis.active(program):
        child["visual_contract"] = dict(program["visual_contract"])
        if vis.STIMULI_KEY in artifact:
            child[vis.STIMULI_KEY] = [dict(entry) for entry in artifact[vis.STIMULI_KEY]]
        if vis.WAIVER_KEY in artifact:
            child[vis.WAIVER_KEY] = dict(artifact[vis.WAIVER_KEY])
    return child


# =====================================================================================================
# PROGRAM PLAN RESOLUTION — request in, resolved program plan + child packet out
# =====================================================================================================
def _course_length_weeks(resolved):
    """Derived from the governed calendar, never asserted by a caller."""
    calendar = (resolved.get("syllabus_declarations") or {}).get("calendar") or {}
    return len(calendar.get("weeks") or [])


def _unbound_families(inventory, doctrine):
    """The families with produce-disposition artifacts that no declared outcome names as its
    covering family, in the order the inventory first lists them (for the refusal's words only;
    the retained checker is what refuses)."""
    coverage = (doctrine or {}).get("coverage") if isinstance(doctrine, dict) else None
    outcomes = (coverage or {}).get("outcomes") if isinstance(coverage, dict) else None
    covered = {str(o.get("covered_by_family") or "") for o in (outcomes or [])
               if isinstance(o, dict)}
    out = []
    for artifact in inventory or []:
        if not isinstance(artifact, dict) or artifact.get("disposition") != "produce":
            continue
        family = str(artifact.get("family_key") or "")
        if family and family not in covered and family not in out:
            out.append(family)
    return out


def _run_plan_time_doctrine(resolved):
    """THE PLAN-TIME GATE. Runs after the occurrence universe is derived and every artifact
    carries its governed occurrence data, and BEFORE any child packet directory or child plan is
    written — so a program the retained doctrine refuses never creates a single file. It runs
    again during world remeasurement, so an approved plan cannot later resolve differently.

    Warnings are preserved and surfaced, never upgraded to errors, never hidden, never called
    clean."""
    inventory = resolved.get("artifacts") or []
    doctrine = resolved.get("doctrine")
    try:
        findings, report = doctrine_model.evaluate_plan_time(
            inventory, doctrine, course_length_weeks=_course_length_weeks(resolved))
    except doctrine_model.DoctrineProjectionError as exc:
        _refuse("the retained course-level doctrine cannot be projected from this program: %s"
                % exc)
    blocking = doctrine_model.blocking(findings)
    if blocking:
        _refuse("the retained course-level doctrine refuses this program: %s. Nothing was "
                "written: no child packet, no child plan, no approval artifact"
                % "; ".join(blocking[:4]))
    # THE COVERAGE BINDING, BEFORE THE APPROVAL (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001). The
    # retained coverage checker, run over the artifacts this plan will produce, refuses here what
    # it would otherwise refuse only after every child was produced. It adds nothing to the
    # recorded evidence report.
    try:
        coverage = doctrine_model.blocking(
            doctrine_model.evaluate_plan_time_coverage_binding(inventory, doctrine))
    except doctrine_model.DoctrineProjectionError as exc:
        _refuse("the retained course-level doctrine cannot be projected from this program: %s"
                % exc)
    if coverage:
        families = _unbound_families(inventory, doctrine)
        _refuse("the program's coverage map binds no declared outcome to %s, so %d planned "
                "assessment(s) would be produced with no coverage entry and the package would be "
                "refused after every child was produced (%s). Give each of these families at least "
                "one outcome in doctrine.coverage.outcomes (covered_by_family), or hold or defer "
                "its assessments. Nothing was written: no child packet, no child plan, no approval "
                "artifact"
                % (("the %s %s" % (_join_words(families),
                                   "family" if len(families) == 1 else "families"))
                   if families else "every family it produces",
                   len(coverage), "; ".join(coverage[:3])))
    return {"report": report,
            "warnings": sorted(msg for sev, msg in findings if sev != "error")}


def _legacy_children_epoch(resolved, input_root):
    """The epoch a pre-epoch-recording resolved program measured, recovered from its own bound
    resolved children and corroborated against the CLOSED pre-visual list. Recognition of
    specific recorded history, never a permissive fallback: a legacy-shaped resolution block
    whose children are missing, disagree, or record anything but one admitted pre-visual epoch
    refuses plainly."""
    pairs = set()
    for entry in resolved.get("artifacts") or []:
        if not isinstance(entry, dict) or entry.get("disposition") != "produce":
            continue
        binding = entry.get("child_plan") if isinstance(entry.get("child_plan"), dict) else {}
        reference = str(binding.get("resolved_ref") or "")
        if not reference:
            _refuse("this program plan carries the pre-epoch resolution grammar but artifact %r "
                    "binds no resolved child, so the epoch it measured cannot be corroborated; "
                    "the legacy grammar is recognition of specific recorded history, never an "
                    "opt-out" % entry.get("artifact_id"))
        child_path = ad._resolve_under(input_root, reference, "the bound resolved child plan",
                                       must_exist=True)
        child = ad._load_yaml(child_path, "the bound resolved child plan")
        resolution = child.get("resolution") if isinstance(child.get("resolution"), dict) else {}
        pairs.add((str(resolution.get("standing_defaults_source") or ""),
                   str(resolution.get("decision_record_sha256") or "")))
    if len(pairs) != 1:
        _refuse("this program plan carries the pre-epoch resolution grammar but its bound "
                "children record %d standing epoch(s); a program measures exactly one epoch, so "
                "this record cannot be re-measured" % len(pairs))
    reference, sha = pairs.pop()
    if not prog_plan.plan_check.is_pre_visual_epoch(reference, sha):
        _refuse("this program plan carries the pre-epoch resolution grammar but its children "
                "record %r, which is not an admitted pre-visual epoch; the legacy grammar is "
                "recognition of specific recorded history, never an opt-out from the standing "
                "visual arrangement" % reference)
    return ad._standing_defaults(reference, sha)


def resolve_program(plan, input_root, *, synthetic_fixture_scope=False,
                    synthetic_visual_authority=None, synthetic_standing_epoch=None):
    """Resolve one program plan: verify the syllabus and its quotes, label and re-derive the
    public sources, derive and resolve every child plan through the established child path, and bind
    the children by digest. Unlike the single-document resolver this WRITES — the digest-scoped
    child packet artifacts land beside the plan under children/ — but every write is
    scoped-immutable, so resolution is idempotent: unchanged inputs reproduce identical bytes and
    a drifted regeneration refuses at the scoped name.

    synthetic_standing_epoch is an in-process (reference, sha256) pair the regressions use to
    resolve a program against a specific recorded epoch; like the other synthetic postures it is
    reachable from no CLI surface, and the pair is digest-verified exactly like a recorded one."""
    if not isinstance(plan, dict):
        _refuse("the program plan is not a mapping")
    # an underscore-prefixed key is REFUSED, not quietly dropped: silently stripping a field
    # someone wrote would let a note they meant a human to read vanish without a word, and would
    # let text outside the approved identity ride into the frozen record a human later reads
    hidden = sorted(str(k) for k in plan if str(k).startswith("_"))
    if hidden:
        _refuse("the program plan carries underscore-prefixed key(s) %s; the program grammar "
                "admits no field outside its own identity, and nothing here is silently dropped"
                % hidden)
    resolved = dict(plan)
    input_root = Path(input_root)

    # THE STANDING EPOCH, program level. A resolved program plan re-measures the epoch its own
    # resolution block records (digest-verified); a resolved plan carrying the pre-epoch
    # resolution grammar — the produced 2026-08-18 program — re-measures the epoch its bound
    # children recorded, corroborated against the CLOSED pre-visual list; a fresh program
    # follows the mutable selector. The chosen pair is threaded into EVERY child resolution
    # below, so a program and its children always measure ONE epoch and repointing the selector
    # can never invalidate an approved program.
    recorded = resolved.get("resolution") if isinstance(resolved.get("resolution"), dict) \
        else None
    if recorded is not None and recorded.get("standing_defaults_source"):
        epoch, epoch_ref, epoch_sha = ad._standing_defaults(
            recorded.get("standing_defaults_source"),
            recorded.get("decision_record_sha256"))
    elif recorded is not None:
        epoch, epoch_ref, epoch_sha = _legacy_children_epoch(resolved, input_root)
    elif synthetic_standing_epoch is not None:
        epoch, epoch_ref, epoch_sha = ad._standing_defaults(*synthetic_standing_epoch)
    else:
        epoch, epoch_ref, epoch_sha = ad._current_epoch_reference()
    # a pre-visual epoch keeps the exact historical resolution grammar; a visual-bearing epoch
    # records itself on the plan and binds the standing visual arrangement below
    legacy_grammar = prog_plan.plan_check.is_pre_visual_epoch(epoch_ref, epoch_sha)

    # THE STANDING VISUAL ARRANGEMENT (the 2026-08-20 epoch), program level: omission inherits
    # the epoch's recorded pair, an explicit null refuses, and a replaced pair refuses below
    # AFTER the activation gate has corroborated whatever the program declared. The synthetic
    # authority exercises the contract machinery against synthetic records, so inheritance is
    # measured only under the governed root.
    standing_visual = ((epoch.get("standing_defaults") or {}).get("visual_contract")
                       if synthetic_visual_authority is None else None)
    if isinstance(standing_visual, dict):
        if vis.CONTRACT_KEY in resolved and resolved[vis.CONTRACT_KEY] is None:
            _refuse("this program writes visual_contract as null, but its standing epoch binds "
                    "the visual-stimulus arrangement for every new program; the standing "
                    "arrangement is inherited, never opted out of, so a null declaration "
                    "refuses rather than silently dropping the arrangement")
        if resolved.get(vis.CONTRACT_KEY) is None:
            resolved[vis.CONTRACT_KEY] = {key: standing_visual[key]
                                          for key in vis.CONTRACT_KEYS}

    problems = prog_plan.pre_resolution_problems(resolved)
    if problems:
        _refuse("the program plan does not validate: %s" % "; ".join(problems))
    # the activation gate, program-level: a visual contract — declared by the program or
    # inherited from the standing epoch — corroborates against the governed root (or the
    # in-process synthetic authority, unreachable from any CLI)
    if vis.active(resolved):
        authority_root = synthetic_visual_authority or ROOT
        found = vis.authority_problems(resolved[vis.CONTRACT_KEY], authority_root,
                                       is_link=art._is_link_like)
        if found:
            _refuse("the visual-stimulus successor is not activated for this program: %s"
                    % "; ".join(found))
    if isinstance(standing_visual, dict):
        standing_pair = {key: standing_visual[key] for key in vis.CONTRACT_KEYS}
        if resolved.get(vis.CONTRACT_KEY) != standing_pair:
            _refuse("this program declares a visual arrangement different from the standing one "
                    "its epoch binds; the ratified visual-stimulus contract v0.2 is the sole "
                    "standing visual arrangement for new programs, so a replaced or drifted "
                    "declaration refuses — a different arrangement is a new owner decision and "
                    "a new default epoch, never a program-level substitution")

    _syllabus_status_problems(resolved, synthetic_fixture_scope)
    extraction = verify_syllabus(resolved, input_root)
    syllabus = dict(resolved["syllabus"])
    syllabus["extraction"] = extraction
    resolved["syllabus"] = syllabus

    sources = []
    for source in resolved.get("public_sources") or []:
        entry = dict(source)
        entry["verification"] = (prog_plan.plan_check.VERIFICATION_BYTE_BOUND
                                 if entry.get("access") in prog_plan.plan_check.BYTE_BOUND_ACCESS
                                 else prog_plan.plan_check.VERIFICATION_UNVERIFIED)
        sources.append(entry)
    resolved["public_sources"] = sources
    ad.verify_public_sources(resolved, input_root)

    problems = ad._target_problems(resolved["target_root"], input_root)
    if problems:
        _refuse("the program target root cannot be used: %s" % "; ".join(problems))

    # THE OCCURRENCE UNIVERSE IS DERIVED, NEVER ACCEPTED. Each artifact is stamped with the week
    # and date its own derived occurrence carries, so a caller cannot move a sitting, invent one,
    # or quietly drop one — the structural checker then re-derives the same universe and requires
    # the exact one-artifact-per-occurrence correspondence.
    universe, exclusions = cadence_model.expand_universe(resolved["syllabus_declarations"])
    derived = {o["occurrence_id"]: o for o in universe}
    stamped = []
    for artifact in resolved["artifacts"]:
        entry = {k: v for k, v in artifact.items() if k not in ("child_plan", "occurrence")}
        occurrence = derived.get(str(entry.get("occurrence_id") or ""))
        if occurrence is None:
            _refuse("artifact %r claims the occurrence %r, which no declared cadence derives from "
                    "the governed calendar; an assessment exists because the syllabus and "
                    "calendar produced it"
                    % (entry.get("artifact_id"), entry.get("occurrence_id")))
        entry["occurrence"] = {"week": occurrence.get("week"), "date": occurrence.get("date"),
                               "unresolved": bool(occurrence.get("unresolved"))}
        if occurrence.get("unresolved") and entry.get("disposition") == "produce":
            _refuse("artifact %r fills an UNRESOLVED slot (%s) and cannot be produced: the "
                    "syllabus does not pin that assessment down, so it is held or deferred with "
                    "a reason until a human resolves it"
                    % (entry.get("artifact_id"), entry.get("occurrence_id")))
        stamped.append(entry)
    resolved["artifacts"] = stamped

    # THE PLAN-TIME DOCTRINE GATE RUNS HERE: the universe is derived and every artifact carries
    # its governed occurrence, and NOT ONE child file has been written yet. A program the
    # retained doctrine refuses never creates a packet directory, a child plan, or an artifact.
    gate = _run_plan_time_doctrine(resolved)

    children_dir = input_root / CHILD_DIR
    if art._is_link_like(children_dir):
        _refuse("the child packet directory %s is a symlink or junction; the program's own "
                "working files are written directly, never through links" % children_dir)
    if children_dir.exists() and not children_dir.is_dir():
        _refuse("the child packet path %s exists and is not a directory; the program needs that "
                "name for its own child working files" % children_dir)
    try:
        children_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        _refuse("the child packet directory %s could not be prepared: %s" % (children_dir, exc))

    artifacts_out = []
    produced = 0
    for entry in stamped:
        if entry.get("disposition") == "produce":
            child = derive_child_plan(resolved, entry)
            rel = "%s/%s.plan.yml" % (CHILD_DIR, entry["artifact_id"])
            try:
                ad._write_scoped(input_root / CHILD_DIR
                                 / ("%s.plan.yml" % entry["artifact_id"]),
                                 ad._dump_yaml(child))
            except adc.AssessmentDraftError as exc:
                _refuse("this session already holds a DIFFERENT planned assessment named %r "
                        "(%s). One session folder holds one program: re-planning a changed "
                        "program starts a new session folder, so the artifacts a human already "
                        "read about are never rewritten underneath them. Underlying refusal: %s"
                        % (entry["artifact_id"], rel, exc))
            try:
                result = ad.prepare_plan(
                    rel, input_root,
                    synthetic_visual_authority=synthetic_visual_authority,
                    standing_epoch=(epoch_ref, epoch_sha))
            except adc.AssessmentDraftError as exc:
                _refuse("the child plan for artifact %r does not resolve: %s"
                        % (entry["artifact_id"], exc))
            entry["child_plan"] = {
                "ref": rel,
                "resolved_ref": "%s/%s" % (CHILD_DIR,
                                           os.path.basename(result["resolved_plan"])),
                "plan_digest": result["plan_digest"],
            }
            produced += 1
        artifacts_out.append(entry)
    resolved["artifacts"] = artifacts_out
    if legacy_grammar:
        # the EXACT bytes the pre-epoch grammar wrote, so a recorded program re-measures
        # byte-for-byte no matter where the mutable selector points today
        resolved["resolution"] = {
            "children_resolved": produced,
            "note": "every produced assessment is bound here by its child plan's canonical "
                    "digest, resolved against the recorded standing epoch; the one program "
                    "approval covers exactly these digests and nothing else",
        }
    else:
        resolved["resolution"] = {
            "children_resolved": produced,
            "standing_defaults_source": epoch_ref,
            "decision_record_sha256": epoch_sha,
            "note": "every produced assessment is bound here by its child plan's canonical "
                    "digest, resolved against the standing epoch recorded here — which this "
                    "program and its children re-measure at every later seam, so repointing "
                    "the selector can never invalidate this approval; the one program approval "
                    "covers exactly these digests and nothing else",
        }
    problems = prog_plan.validate_plan(resolved)
    if problems:
        _refuse("the resolved program plan does not validate: %s" % "; ".join(problems))
    return resolved


# =====================================================================================================
# THE PLAIN-LANGUAGE PROGRAM SUMMARY — concise first, complete underneath, one question
# =====================================================================================================
def _plain_weight(value):
    number = float(value)
    if number == int(number):
        return "%d percent" % int(number)
    return "%s percent" % number


_WEEKDAY_PLURAL = {"monday": "Mondays", "tuesday": "Tuesdays", "wednesday": "Wednesdays",
                   "thursday": "Thursdays", "friday": "Fridays", "saturday": "Saturdays",
                   "sunday": "Sundays"}


def _join_words(items):
    items = [str(i) for i in items]
    if not items:
        return "none"
    if len(items) == 1:
        return items[0]
    return "%s and %s" % (", ".join(items[:-1]), items[-1])


def _week_scope(cadence):
    """The weeks a weekday cadence is limited to, in words, or "" when it runs in every week of the
    calendar (`weeks` absent or "all"). Consecutive weeks are written as a range, so a skipped week
    shows as the gap between two ranges: " in weeks 1 to 4 and 6 to 15" (CURR-GUIDE-V02-ASSESSMENT-
    HARDEN-001: the summary used to say "every Friday" for a cadence that listed only some weeks,
    and the weeks it left out appeared nowhere)."""
    weeks = cadence.get("weeks")
    if weeks is None or weeks == "all" or not isinstance(weeks, list) or not weeks:
        return ""
    numbers = sorted({int(w) for w in weeks})
    spans, start = [], numbers[0]
    for prev, cur in zip(numbers, numbers[1:] + [None]):
        if cur is None or cur != prev + 1:
            if prev >= start + 2:
                spans.append("%d to %d" % (start, prev))
            else:
                spans.extend(str(n) for n in range(start, prev + 1))
            start = cur
    if len(numbers) == 1:
        return " in week %d" % numbers[0]
    return " in weeks %s" % _join_words(spans)


def _plain_cadence(cadence):
    """One short phrase saying WHEN a family's assessments happen, in ordinary language. A weekday
    cadence limited to some weeks names them (`_week_scope`); one that runs every week reads as it
    always has."""
    kind = cadence.get("kind")
    if kind == cadence_model.KIND_RECURRING_WEEKDAYS:
        days = [_WEEKDAY_PLURAL[str(d).lower()] for d in cadence.get("weekdays") or []]
        return "on %s%s" % (_join_words(days), _week_scope(cadence))
    if kind == cadence_model.KIND_WEEKLY:
        return "every %s%s" % (_WEEKDAY_PLURAL[str(cadence.get("weekday")).lower()][:-1],
                               _week_scope(cadence))
    if kind == cadence_model.KIND_APPROX_BIWEEKLY:
        every = int(cadence.get("interval_weeks") or 2)
        day = _WEEKDAY_PLURAL[str(cadence.get("weekday")).lower()][:-1]
        # the week the count starts from, when it is not the first (start_week defaults to 1)
        start = int(cadence.get("start_week", 1) or 1)
        begins = " from week %d" % start if start != 1 else ""
        return "every %d weeks on %s%s%s" % (every, day, begins, _week_scope(cadence))
    if kind == cadence_model.KIND_EXPLICIT_DATES:
        return "on %s" % _join_words([str(d) for d in cadence.get("dates") or []])
    if kind == cadence_model.KIND_CHECKPOINTS:
        dates = cadence.get("dates") or []
        return ("at %d check-point(s)" % len(dates)) if dates else "at check-points"
    return "not pinned down by the syllabus"


def _disposition_words(artifact):
    if artifact["disposition"] == "produce":
        return "drafted now"
    if artifact["disposition"] == "hold":
        return "held"
    return "deferred"


def _when_words(artifact):
    occurrence = artifact.get("occurrence") or {}
    if occurrence.get("unresolved"):
        return "date not set"
    date = occurrence.get("date")
    week = occurrence.get("week")
    if date and week:
        return "wk %s, %s" % (week, date)
    if date:
        return str(date)
    return ("wk %s" % week) if week else "date not set"


def _coverage_words(artifact):
    coverage = artifact.get("coverage") or {}
    units = coverage.get("units") or []
    return _join_words(units) if units else "set when it is drafted"


def _family_arrangement(children, artifacts, family_key):
    """The presentation and response arrangement shared by a family's drafts, taken from its
    first produced child. Stated ONCE per family; only pieces that differ are expanded."""
    for artifact in artifacts:
        if artifact["family_key"] != family_key or artifact["disposition"] != "produce":
            continue
        child = children.get(artifact["artifact_id"])
        if not child:
            continue
        response = child.get("response") or {}
        expectations = child.get("expectations") or {}
        return {
            "structure": (child.get("structure_description") or "").strip().rstrip("."),
            "spacing": (child.get("spacing_description") or "").strip().rstrip("."),
            "where": ("on the handout itself"
                      if (response.get("location") or "on_handout") == "on_handout"
                      else "on separate paper"),
            "minutes": expectations.get("student_time_minutes"),
            "items": expectations.get("item_count"),
            "resources": _join_words(child.get("allowed_resources") or []),
            "override": (child.get("document_structure") or {}).get("resolution")
            == "plan_override",
        }
    return None


# =====================================================================================================
# THE READABILITY MODEL — a CLOSED per-section budget over the one human summary
# =====================================================================================================
# The flat 80-plus-artifact-count budget this replaces (mission
# CURR-ASSESSMENT-PROGRAM-SUMMARY-READABILITY-V01-001) priced the whole shared explanation as one
# constant, so the first visual-epoch course-scale plan — a TRUTHFUL 58-slot shape whose every
# extra line was a required disclosure — refused at 155 lines against 138, and the only shape that
# fitted was a plan with no figures at all. The correction prices each genuinely variable section
# with an EXPLICIT BOUNDED ALLOWANCE derived from the resolved plan and its digest-bound children,
# never from the finished text: the budget is a structural prediction of the composed line count,
# so one line of unaccounted growth anywhere — per-assessment prose, an invented section, a
# duplicated disclosure — overruns it and refuses. It is NOT a weakening of the human approval
# surface: the fixed core drops from 80 free lines to 36, every additional line is tied to one
# specific disclosed fact the human must see, low-disclosure plans now bind TIGHTER than before,
# and the whole budget is clamped by an absolute ceiling no formula outcome may exceed.
SUMMARY_LINE_CEILING = 160

# the invariant skeleton: title block and counts paragraph (6), syllabus-table heading and header
# rows (4), inventory heading and header rows (5), the arrangements heading (2), the doctrine
# section's heading and six fixed statements (8), and the three closing sections plus the one
# question (11)
_SUMMARY_FIXED_LINES = 36

# every variable allowance, capped: most caps restate the plan contract's own bounds (12 declared
# families, 60 planned assessments, 20 assumptions, 20 ambiguities), and the rest close the two
# lists the contract leaves open so no section can grow without a visible cap
_SUMMARY_SECTION_CAPS = (
    ("families", 12), ("policy_families", 12), ("interpreted_families", 12),
    ("setting_families", 12),
    ("artifacts", 60), ("arranged_families", 12), ("arrangement_overrides", 12),
    ("deviating_pieces", 60), ("visual_families", 12), ("waived_artifacts", 60),
    ("waiver_reasons", 60),
    ("undrafted", 60), ("assumptions", 20), ("ambiguities", 20), ("doctrine_waivers", 12),
)


def _load_summary_children(resolved, input_root):
    """The digest-bound resolved child plans the summary states each family's arrangement from."""
    input_root = Path(input_root)
    children = {}
    for artifact in resolved["artifacts"]:
        if artifact["disposition"] != "produce":
            continue
        child_path = input_root / Path(*artifact["child_plan"]["resolved_ref"].split("/"))
        children[artifact["artifact_id"]] = ad._load_yaml(
            child_path, "the child plan for %s" % artifact["artifact_id"])
    return children


def _undrafted_groups(artifacts):
    """THE HELD AND DEFERRED REASONS, ONE LINE PER DISTINCT REASON (CURR-GUIDE-V02-ASSESSMENT-
    HARDEN-001). Each held or deferred item is already a row of the inventory table, so repeating
    one reason on a line of its own for every item spent summary lines on duplicates: a term with
    a dozen quizzes held for one reason took a dozen lines. Items that share a disposition and the
    same reason are listed together on one line, every item still named with its own date; a reason
    used once reads exactly as before. Returns [(word, reason, [artifacts])] with the held groups
    first, then the deferred, each in the order the inventory first lists the reason."""
    out = []
    for disposition, word, key in (("hold", "held", "hold_reason"),
                                   ("defer", "deferred", "defer_reason")):
        order, groups = [], {}
        for artifact in artifacts:
            if artifact.get("disposition") != disposition:
                continue
            reason = str(artifact.get(key) or "").rstrip(".")
            if reason not in groups:
                order.append(reason)
                groups[reason] = []
            groups[reason].append(artifact)
        out.extend((word, reason, groups[reason]) for reason in order)
    return out


def _waiver_groups(artifacts):
    """THE FIGURE WAIVERS, ONE LINE PER DISTINCT REASON (CURR-HARNESS-V1-AUDIT-FIX-001), as
    `_undrafted_groups` does for held and deferred items. One line per waived assessment let a
    course whose figure-free sittings share a reason overrun the absolute ceiling on repeats of
    that one reason (forty waivers cost forty-two lines). Every waived assessment stays named,
    with its own date, as its inventory row names it; waivers that share the same reason are
    listed together on one line, and a reason used once reads exactly as before. Returns
    [(reason, [artifacts])] in the order the inventory first lists each reason."""
    order, groups = [], {}
    for artifact in artifacts:
        if artifact.get("disposition") != "produce" or not artifact.get(vis.WAIVER_KEY):
            continue
        reason = str(artifact[vis.WAIVER_KEY].get("rationale")).rstrip(".")
        if reason not in groups:
            order.append(reason)
            groups[reason] = []
        groups[reason].append(artifact)
    return [(reason, groups[reason]) for reason in order]


def _summary_census(resolved, children, warnings=()):
    """The structural facts the summary must disclose, counted from the resolved plan and its
    bound children — NEVER from composed text. Each count prices exactly the lines the composer
    emits for that section, so the budget is a prediction the finished summary must meet."""
    declarations = resolved["syllabus_declarations"]
    families = declarations["families"]
    artifacts = resolved["artifacts"]
    produce = [a for a in artifacts if a["disposition"] == "produce"]
    arranged = overrides = deviating = 0
    for family in families:
        arrangement = _family_arrangement(children, artifacts, family["family_key"])
        if not arrangement:
            continue
        arranged += 1
        if arrangement["override"]:
            overrides += 1
        for artifact in produce:
            if artifact["family_key"] != family["family_key"]:
                continue
            child = children.get(artifact["artifact_id"]) or {}
            expectations = child.get("expectations") or {}
            response = child.get("response") or {}
            where = ("on the handout itself"
                     if (response.get("location") or "on_handout") == "on_handout"
                     else "on separate paper")
            if (expectations.get("student_time_minutes") != arrangement["minutes"]
                    or expectations.get("item_count") != arrangement["items"]
                    or where != arrangement["where"]
                    or _join_words(child.get("allowed_resources") or [])
                    != arrangement["resources"]):
                deviating += 1
    ecology = (resolved.get("doctrine") or {}).get("ecology") or {}
    return {
        "families": len(families),
        "policy_families": sum(1 for f in families
                               if f.get("drop_policy_note") or f.get("make_up_note")),
        "setting_families": sum(1 for f in families if f.get("setting")),
        "interpreted_families": sum(
            1 for f in families
            if (f.get("cadence") or {}).get("corroboration")
            == cadence_model.CORROBORATION_HUMAN),
        "artifacts": len(artifacts),
        "arranged_families": arranged,
        "arrangement_overrides": overrides,
        "deviating_pieces": deviating,
        "visual_arrangement": 1 if vis.active(resolved) else 0,
        "visual_families": len({a["family_key"] for a in produce if a.get(vis.STIMULI_KEY)}),
        "waived_artifacts": sum(1 for a in produce if a.get(vis.WAIVER_KEY)),
        # one line per distinct waiver reason (`_waiver_groups`), not one per waived assessment
        "waiver_reasons": len(_waiver_groups(artifacts)),
        # one line per distinct held or deferred reason (`_undrafted_groups`), not one per item
        "undrafted": len(_undrafted_groups(artifacts)),
        "assumptions": len(resolved.get("assumptions") or []),
        "ambiguities": len(resolved.get("ambiguities") or []),
        "doctrine_waivers": len(ecology.get("waivers") or []),
        "warnings": 1 if warnings else 0,
    }


def _budget_from_census(census):
    """The closed formula. Sections that appear only when the plan carries them pay their small
    heading cost only then; the total may never exceed the absolute ceiling, so a plan whose
    governed allowances alone would overrun it refuses BEFORE composition — trimming
    discretionary prose or making families uniform is a plan revision, never a silent cut."""
    for key, cap in _SUMMARY_SECTION_CAPS:
        if census[key] > cap:
            _refuse("the program summary's %s count is %d against its governed cap of %d; a "
                    "disclosure list beyond its cap is not readable at course scale and the "
                    "plan is revised rather than the summary widened" % (key, census[key], cap))
    budget = _SUMMARY_FIXED_LINES
    budget += census["families"] + census["artifacts"]
    if census["policy_families"]:
        budget += 1 + census["policy_families"]
    if census["interpreted_families"]:
        budget += 4 + census["interpreted_families"]
    if census["setting_families"]:
        budget += 4 + census["setting_families"]
    budget += 2 * census["arranged_families"] + census["arrangement_overrides"]
    if census["deviating_pieces"]:
        budget += 2 + census["deviating_pieces"]
    budget += 2 * census["visual_arrangement"]
    if census["visual_families"]:
        budget += 2 + census["visual_families"]
    if census["waiver_reasons"]:
        budget += 2 + census["waiver_reasons"]
    if census["undrafted"]:
        budget += 2 + census["undrafted"]
    if census["assumptions"] or census["ambiguities"]:
        budget += 2 + census["assumptions"] + census["ambiguities"]
    budget += census["doctrine_waivers"] + census["warnings"]
    if budget > SUMMARY_LINE_CEILING:
        _refuse("the program summary's governed allowances add to %d line(s), above the "
                "absolute %d-line readability ceiling; no formula outcome may pass that bar, "
                "so the plan trims its discretionary disclosures or unifies its families "
                "rather than widening the summary" % (budget, SUMMARY_LINE_CEILING))
    return budget


def _summary_budget(resolved, children, warnings=()):
    """The declared readable budget for one resolved program: the closed per-section model
    above, computed from plan structure alone and clamped by the absolute ceiling."""
    return _budget_from_census(_summary_census(resolved, children, warnings))


def _plain_setting(value):
    return {"in_class": "done in class, taking class time",
            "out_of_class": "done outside class, taking no class time"}.get(str(value), str(value))


def _target_folder_name(target_root):
    """The final folder NAME only. A human-facing summary never prints an absolute path."""
    cleaned = str(target_root).replace("\\", "/").rstrip("/")
    return os.path.basename(cleaned) or "the private folder"


_ABSOLUTE_PATH_RX = re.compile(r"[A-Za-z]:[\\/]")


def program_summary_text(resolved, input_root, warnings=()):
    """The one document the human reads, built to stay COMPLETE AND SHORT at course scale.

    One compact syllabus-family/cadence section; ONE inventory table carrying every planned
    assessment (when, part of the grade, title, what happens to it, and the course unit it draws
    on); the presentation and response arrangement stated ONCE per family; only pieces that
    DEVIATE expanded; then held/deferred reasons, assumptions, ambiguities, the boundaries, and
    exactly one question. Full per-assessment detail is NOT repeated here — it lives in the
    resolved inventory the approval binds by digest — but no assessment is missing from the
    table.

    The text refuses itself on machinery vocabulary, an absolute path, a second question, a
    missing row, or a budget overrun."""
    input_root = Path(input_root)
    declarations = resolved["syllabus_declarations"]
    families = declarations["families"]
    by_key = {f["family_key"]: f for f in families}
    artifacts = resolved["artifacts"]
    produce = [a for a in artifacts if a["disposition"] == "produce"]
    held = [a for a in artifacts if a["disposition"] == "hold"]
    deferred = [a for a in artifacts if a["disposition"] == "defer"]

    children = _load_summary_children(resolved, input_root)

    out = []
    course = resolved["course"]
    purpose = resolved["program"]["purpose"].rstrip(".")
    out.append("# The proposed assessment plan for %s (%s, %s)"
               % (course["title"], course["label"], course["term"]))
    out.append("")
    out.append("%s." % (purpose[:1].upper() + purpose[1:]))
    out.append("")
    # ATTRIBUTION, STATED TO MATCH THE VERIFIER. What is actually checked is narrow. Each
    # DECLARED fact carries one quoted passage, and every such passage is found word for
    # word in the bound syllabus; a share, a term boundary, an excluded day, and an
    # explicitly dated sitting must additionally be NAMED by the passage cited for it.
    # Nothing else in the syllabus is read for verification, and a passage being present
    # never establishes that the declaration reads it correctly. Every OTHER sitting date
    # on the page is computed by the cadence expansion from the declared calendar AND the
    # declared cadence, and a cadence that could not be corroborated mechanically is
    # carried as a human reading, listed under its own heading below. So the paragraph
    # separates the three the retired sentence ran together, scopes the word-for-word
    # claim to the declared facts rather than to dates, and states what preparing a plan
    # does NOT do. It stays ONE appended line, so the fixed skeleton the readability
    # budget prices is unchanged.
    out.append("This plan would create %d draft(s) now, hold %d for a later decision, and defer "
               "%d, covering %d planned assessment(s) in total. Each fact this plan takes from "
               "the syllabus carries the passage it was read from, and every one of those "
               "passages was found word for word in the syllabus: the shares, the first and "
               "last day of term, the days marked as no class, and the schedule quoted for each "
               "part of the grade. Nothing else in the syllabus was checked, and finding a "
               "passage does not confirm that we read it correctly. The other dates in the "
               "tables below are not quoted from the syllabus at all; they are worked out from "
               "those term dates and from the schedule declared for each part. Where the "
               "syllabus does not state a schedule outright, our reading of it is set out below "
               "for you to correct. Preparing this plan does not create or change any deadline "
               "a student is held to. The public course pages were used only to align content, "
               "never to decide what is assessed or when."
               % (len(produce), len(held), len(deferred), len(artifacts)))

    out.append("")
    out.append("## What the syllabus declares")
    out.append("")
    out.append("| Part of the grade | Share | When it happens | Allowed |")
    out.append("| --- | --- | --- | --- |")
    interpreted = []
    for family in families:
        cadence = family.get("cadence") or {}
        out.append("| %s | %s | %s | %s |"
                   % (family["syllabus_name"], _plain_weight(family["weight"]["percent"]),
                      _plain_cadence(cadence),
                      _join_words(family.get("allowed_resources") or [])))
        if cadence.get("corroboration") == cadence_model.CORROBORATION_HUMAN:
            interpreted.append((family["syllabus_name"], _plain_cadence(cadence),
                                str(cadence.get("interpretation_note") or "").strip()))
    policy_lines = []
    for family in families:
        notes = [n for n in (family.get("drop_policy_note"), family.get("make_up_note")) if n]
        if notes:
            policy_lines.append("- %s: %s."
                                % (family["syllabus_name"],
                                   "; ".join(str(n).rstrip(".") for n in notes)))
    if policy_lines:
        out.append("")
        out.extend(policy_lines)

    if interpreted:
        out.append("")
        out.append("## Readings you should check")
        out.append("")
        out.append("The syllabus does not say these in so many words. They are our reading of "
                   "it, each shown with the passage it rests on, so you can correct them before "
                   "approving.")
        for name, phrase, passage in interpreted:
            out.append("- %s, read as %s, from: %s" % (name, phrase, passage))

    settings = [(f["syllabus_name"], f["setting"]) for f in families if f.get("setting")]
    if settings:
        out.append("")
        out.append("## Where graded work happens")
        out.append("")
        out.append("This plan says where each of these happens, each shown with the syllabus "
                   "passage it rests on. That reading is ours, not the syllabus's exact words, "
                   "so correct it before approving; a kind not listed here is left undeclared, "
                   "and a weekly teaching guide will then set no class time aside for it.")
        for name, setting in settings:
            out.append("- %s: %s, from: %s"
                       % (name, _plain_setting(setting.get("value")),
                          str(setting.get("evidence") or "").strip()))

    out.append("")
    out.append("## Every planned assessment")
    out.append("")
    out.append("| When | Part of the grade | Title | What happens | Course unit |")
    out.append("| --- | --- | --- | --- | --- |")
    for artifact in artifacts:
        out.append("| %s | %s | %s | %s | %s |"
                   % (_when_words(artifact),
                      by_key[artifact["family_key"]]["syllabus_name"],
                      artifact["title"], _disposition_words(artifact),
                      _coverage_words(artifact)))

    out.append("")
    out.append("## How each kind of draft is set up")
    deviations = []
    for family in families:
        arrangement = _family_arrangement(children, artifacts, family["family_key"])
        if not arrangement:
            continue
        out.append("")
        out.append("**%s** - %s. %s. Students write %s. About %s minute(s), %s question(s). "
                   "Allowed: %s."
                   % (family["syllabus_name"], arrangement["structure"], arrangement["spacing"],
                      arrangement["where"], arrangement["minutes"], arrangement["items"],
                      arrangement["resources"]))
        if arrangement["override"]:
            out.append("This page arrangement was chosen for this part of the course "
                       "specifically, instead of the standing one for its kind.")
        for artifact in produce:
            if artifact["family_key"] != family["family_key"]:
                continue
            child = children.get(artifact["artifact_id"]) or {}
            expectations = child.get("expectations") or {}
            response = child.get("response") or {}
            where = ("on the handout itself"
                     if (response.get("location") or "on_handout") == "on_handout"
                     else "on separate paper")
            resources = _join_words(child.get("allowed_resources") or [])
            differs = []
            if expectations.get("student_time_minutes") != arrangement["minutes"]:
                differs.append("about %s minute(s)" % expectations.get("student_time_minutes"))
            if expectations.get("item_count") != arrangement["items"]:
                differs.append("%s question(s)" % expectations.get("item_count"))
            if where != arrangement["where"]:
                differs.append("students write %s" % where)
            if resources != arrangement["resources"]:
                differs.append("allowed: %s" % resources)
            if differs:
                deviations.append("- %s (%s): %s."
                                  % (artifact["title"], _when_words(artifact),
                                     "; ".join(differs)))
    if deviations:
        out.append("")
        out.append("## Where a piece differs from its kind")
        out.extend(deviations)

    if vis.active(resolved):
        out.append("")
        out.append("Figures in these drafts follow the standing arrangement for every new "
                   "assessment plan: a question that points at a chart, plot, or diagram "
                   "carries that display on its own page, planned ahead and checked exactly, "
                   "or the plan says plainly why no figure is needed.")
        family_stimuli = {}
        for artifact in produce:
            for entry in artifact.get(vis.STIMULI_KEY) or []:
                kind = str(entry.get("display_kind") or "").replace("_", " ")
                family_stimuli.setdefault(artifact["family_key"], []).append(kind)
        if family_stimuli:
            out.append("")
            out.append("## Figures planned inside the drafts")
            for family in families:
                kinds = family_stimuli.get(family["family_key"])
                if not kinds:
                    continue
                parts = ["%s (%d)" % (kind, kinds.count(kind))
                         for kind in sorted(set(kinds))]
                out.append("- %s: %d figure(s) — %s"
                           % (family["syllabus_name"], len(kinds), ", ".join(parts)))
        waiver_groups = _waiver_groups(artifacts)
        if waiver_groups:
            out.append("")
            out.append("## Where a figure is deliberately not planned")
            for reason, group in waiver_groups:
                out.append("- %s: %s." % (
                    _join_words(["%s (%s)" % (a["title"], _when_words(a)) for a in group]),
                    reason))

    if held or deferred:
        out.append("")
        out.append("## Not drafted by this decision")
        for word, reason, group in _undrafted_groups(artifacts):
            out.append("- %s, %s: %s." % (
                _join_words(["%s (%s)" % (a["title"], _when_words(a)) for a in group]),
                word, reason))

    assumptions = list(resolved.get("assumptions") or [])
    ambiguities = list(resolved.get("ambiguities") or [])
    if assumptions or ambiguities:
        out.append("")
        out.append("## Assumptions and open questions")
        for item in assumptions:
            out.append("- Assumed: %s." % str(item).rstrip("."))
        for item in ambiguities:
            out.append("- Open: %s." % str(item).rstrip("."))

    out.append("")
    out.append("## How this program was judged as a whole course")
    doctrine = resolved.get("doctrine") or {}
    ecology = doctrine.get("ecology") or {}
    roles = doctrine.get("depth_roles") or {}
    role_words = []
    for family in families:
        role = roles.get(family["family_key"]) or {}
        depth = str(role.get("depth_level") or "")
        role_words.append("%s: %s, %s%s"
                          % (family["syllabus_name"],
                             str(role.get("assessment_role") or "").replace("_", " "),
                             depth,
                             " (counts as deep practice)"
                             if depth in ("deep", "cumulative") else ""))
    out.append("Each part of the grade was given a role and a depth: %s."
               % "; ".join(role_words))
    out.append("Floors held to: at least %s piece(s) of deep practice, %s homework-equivalent "
               "piece(s), and no more than %s light week(s) in a row."
               % (ecology.get("deep_practice_floor"),
                  ecology.get("homework_equivalent_count"),
                  ecology.get("consecutive_light_weeks_max")))
    support_words = []
    for entry in ecology.get("exam_support") or []:
        exam = by_key.get(str(entry.get("exam_family") or ""))
        practice = by_key.get(str(entry.get("supported_by_family") or ""))
        if exam and practice:
            support_words.append("%s is supported by %s"
                                 % (exam["syllabus_name"], practice["syllabus_name"]))
    out.append("Exam support: %s." % ("; ".join(support_words) if support_words
                                      else "no exam sitting is drafted by this plan"))
    for waiver in ecology.get("waivers") or []:
        out.append("- Waived, with reason: %s — %s." % (waiver.get("finding"),
                                                        str(waiver.get("rationale")).rstrip(".")))
    coverage = doctrine.get("coverage") or {}
    covered_words = []
    for entry in coverage.get("outcomes") or []:
        family = by_key.get(str(entry.get("covered_by_family") or ""))
        covered_words.append("%s by %s (%s)"
                             % (entry.get("outcome_id"),
                                family["syllabus_name"] if family else
                                entry.get("covered_by_family"),
                                entry.get("evidence_role")))
    out.append("Which part of the grade covers which learning outcome: %s."
               % "; ".join(covered_words))
    orphans = (coverage.get("orphans") or {}).get("outcomes_without_assessment") or []
    out.append("Outcomes deliberately left unassessed: %s."
               % ("; ".join(str(o) for o in orphans) if orphans else "none"))
    validity = doctrine.get("validity") or {}
    out.append("One judgement was NOT made: the fuller check of whether each assessment really "
               "measures what it claims was deliberately not performed here, because it needs a "
               "person to read each finished assessment and no such reading exists on this path. "
               "%s. That is a gap left open on purpose, not a check that passed."
               % str(validity.get("rationale") or "").rstrip("."))
    if warnings:
        out.append("Worth your attention (not blocking): %s."
                   % "; ".join(w.split(": ", 1)[-1] for w in warnings))

    out.append("")
    out.append("## Where the drafts will be created")
    out.append("Everything lands in one private folder on this computer, named %s, with one "
               "subfolder per draft. Nothing is published, uploaded, shared, or placed anywhere "
               "a student can see." % _target_folder_name(resolved["target_root"]))
    out.append("")
    out.append("## What this one decision covers")
    out.append("Saying yes creates every assessment marked drafted now above as a private PDF "
               "for your review. It also covers the ordinary life of those drafts: fixing "
               "defects found while creating them, replacing a draft's content, re-creating its "
               "preview, and rebuilding one exactly if it is lost, all without changing what was "
               "decided here.")
    out.append("")
    out.append("## What this does not create or allow")
    out.append("No answer material of any kind, no scoring guides, no secure or final versions, "
               "no student-facing copies, no course-page changes, no uploads, and no release. "
               "Changing what is assessed, when, how much it counts, or where the drafts land is "
               "a different plan and would be asked about separately. Held and deferred items "
               "are not created by this decision.")
    out.append("")
    out.append(prog_appr.APPROVAL_QUESTION)
    text = "\n".join(out) + "\n"

    _refuse_unreadable_summary(text, resolved, children, warnings)
    return text


def _summary_sections(text):
    """The summary split at its own headings: {heading text (without '## '): body lines}."""
    sections = {"": []}
    current = ""
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return sections


def _mask_quoted_passages(text, resolved):
    """The summary text with every QUOTED SYLLABUS PASSAGE it prints replaced by a neutral
    placeholder, for the machinery-vocabulary screen only (CURR-HARNESS-V1-AUDIT-FIX-001). A
    human-interpreted cadence's passage and a declared setting's passage are printed verbatim
    after "from: ", and each was verified word for word against the bound syllabus before the
    summary was composed, so they are the course's own words, not this tool's machinery: a
    syllabus that says "the approval rating project" or "the production schedule" must not make
    its own summary refuse. Only those exact printed passages are masked, as the one-assessment
    summary masks its target folder; everything this tool composes is still screened."""
    passages = set()
    for family in (resolved.get("syllabus_declarations") or {}).get("families") or []:
        cadence = family.get("cadence") or {}
        if cadence.get("corroboration") == cadence_model.CORROBORATION_HUMAN:
            passages.add(str(cadence.get("interpretation_note") or "").strip())
        setting = family.get("setting") or {}
        if setting:
            passages.add(str(setting.get("evidence") or "").strip())
    masked = text
    for passage in sorted((p for p in passages if p), key=len, reverse=True):
        masked = masked.replace("from: " + passage, "from: (a quoted syllabus passage)")
    return masked


def _refuse_unreadable_summary(text, resolved, children, warnings=()):
    """The summary refuses ITSELF: machinery vocabulary, an absolute path, a second question, a
    missing assessment row, a budget overrun, OR a hidden or unaccounted disclosure each stop it
    before a human ever sees it. The budget is the closed per-section model computed from the
    resolved plan; the presence checks then hold the text to the same census, so a disclosure
    can neither be dropped to fit the ceiling nor smuggled in beyond its allowance."""
    artifacts = resolved["artifacts"]
    hit = adc.machine_term_match(_mask_quoted_passages(text, resolved), exempt=("approval",))
    if hit:
        _refuse("the composed program summary contains machinery vocabulary (%r) and refuses "
                "itself; the intake surface stays in ordinary language" % hit.group(0))
    hit = _ABSOLUTE_PATH_RX.search(text)
    if hit:
        _refuse("the composed program summary contains what reads as an absolute machine path "
                "(%r); a human-facing summary names a folder, never a location on disk"
                % hit.group(0))
    questions = [line for line in text.splitlines()
                 if line.strip().endswith("?") and not line.strip().startswith(("-", "*", "|"))
                 and not re.match(r"^\s*\d+[.)]", line)]
    if questions != [prog_appr.APPROVAL_QUESTION]:
        _refuse("the composed program summary must ask exactly the one approval question; it "
                "asks %d" % len(questions))
    census = _summary_census(resolved, children, warnings)
    budget = _budget_from_census(census)

    # --- EXACT table reconciliation: each table is its two header rows plus one row per entry,
    # every entry exactly once — a duplicated, substituted, invented, or missing row refuses
    # even when the total line count is unchanged ------------------------------------------------
    sections = _summary_sections(text)
    declarations = resolved["syllabus_declarations"]
    families = declarations["families"]
    produce = [a for a in artifacts if a["disposition"] == "produce"]

    declared_rows = [line for line in sections.get("What the syllabus declares") or []
                     if line.startswith("| ")]
    if declared_rows[:2] != ["| Part of the grade | Share | When it happens | Allowed |",
                             "| --- | --- | --- | --- |"]:
        _refuse("the composed program summary's syllabus-family table does not open with its "
                "two declared header rows; the table shape is part of what the human reads")
    if len(declared_rows) != 2 + len(families):
        _refuse("the composed program summary's syllabus-family table shows %d family row(s) "
                "against the %d declared families; every declared family appears exactly once, "
                "and nothing else appears at all" % (len(declared_rows) - 2, len(families)))
    # EXACT ROW PROJECTION: the expected rows are re-derived from the resolved declarations
    # through the same closed display projections the composer uses — never from the composed
    # text — and compared as multisets, so a row whose share, cadence, or resources cell has
    # drifted refuses even though every name token is still present somewhere
    family_expected = {}
    for family in families:
        row = ("| %s | %s | %s | %s |"
               % (family["syllabus_name"], _plain_weight(family["weight"]["percent"]),
                  _plain_cadence(family.get("cadence") or {}),
                  _join_words(family.get("allowed_resources") or [])))
        family_expected[row] = family_expected.get(row, 0) + 1
    family_actual = {}
    for row in declared_rows[2:]:
        family_actual[row] = family_actual.get(row, 0) + 1
    if family_actual != family_expected:
        missing = sorted(row for row, n in family_expected.items()
                         if family_actual.get(row, 0) < n)
        invented = sorted(row for row, n in family_actual.items()
                          if family_expected.get(row, 0) < n)
        _refuse("the composed program summary's syllabus-family table does not project the "
                "declared families exactly: every family's name, share, cadence, and allowed "
                "resources form one exact row, never dropped, drifted, substituted, or "
                "repeated (missing %s; unexpected %s)"
                % ([row[:90] for row in missing], [row[:90] for row in invented]))

    inventory_rows = [line for line in sections.get("Every planned assessment") or []
                      if line.startswith("| ")]
    if inventory_rows[:2] != ["| When | Part of the grade | Title | What happens | "
                              "Course unit |",
                              "| --- | --- | --- | --- | --- |"]:
        _refuse("the composed program summary's inventory table does not open with its two "
                "declared header rows; the table shape is part of what the human reads")
    if len(inventory_rows) != 2 + len(artifacts):
        _refuse("the composed program summary's inventory table shows %d assessment row(s) "
                "against the %d planned assessments; every planned assessment appears exactly "
                "once, and nothing else appears at all"
                % (len(inventory_rows) - 2, len(artifacts)))
    # EXACT ROW PROJECTION, field by field: a title token found in the family, date,
    # disposition, or coverage cell satisfies nothing — the whole expected row is re-derived
    # from the resolved plan through the composer's own display projections and matched by
    # multiset, so legitimate duplicate titles reconcile by count while any missing,
    # duplicated, invented, substituted, or field-drifted row refuses
    family_names = {f["family_key"]: f["syllabus_name"] for f in families}
    inventory_expected = {}
    for artifact in artifacts:
        row = ("| %s | %s | %s | %s | %s |"
               % (_when_words(artifact), family_names[artifact["family_key"]],
                  artifact["title"], _disposition_words(artifact),
                  _coverage_words(artifact)))
        inventory_expected[row] = inventory_expected.get(row, 0) + 1
    inventory_actual = {}
    for row in inventory_rows[2:]:
        inventory_actual[row] = inventory_actual.get(row, 0) + 1
    if inventory_actual != inventory_expected:
        missing = sorted(row for row, n in inventory_expected.items()
                         if inventory_actual.get(row, 0) < n)
        invented = sorted(row for row, n in inventory_actual.items()
                          if inventory_expected.get(row, 0) < n)
        _refuse("the composed program summary's inventory table does not project the approved "
                "inventory exactly: every planned assessment's date, kind, title, disposition, "
                "and course unit form one exact row, never dropped, drifted, substituted, or "
                "repeated (missing %s; unexpected %s)"
                % ([row[:110] for row in missing], [row[:110] for row in invented]))

    # --- every priced disclosure must actually be present, and none may appear unaccounted ----

    def bullets(heading, prefix="- "):
        return [line for line in sections.get(heading) or [] if line.startswith(prefix)]

    policy = [f for f in families if f.get("drop_policy_note") or f.get("make_up_note")]
    policy_lines = bullets("What the syllabus declares")
    if len(policy_lines) != len(policy):
        _refuse("the composed program summary shows %d policy note(s) against the %d the plan "
                "declares; drop and make-up notes are shown exactly, never trimmed or padded"
                % (len(policy_lines), len(policy)))
    for family in policy:
        if not any(line.startswith("- %s: " % family["syllabus_name"])
                   for line in policy_lines):
            _refuse("the composed program summary hides the declared policy note for %r"
                    % family["syllabus_name"])

    interpreted = [f for f in families
                   if (f.get("cadence") or {}).get("corroboration")
                   == cadence_model.CORROBORATION_HUMAN]
    reading_lines = bullets("Readings you should check")
    if len(reading_lines) != len(interpreted):
        _refuse("the composed program summary shows %d interpreted syllabus reading(s) against "
                "the %d the plan declares; every human-interpreted reading is shown to the "
                "human who must check it" % (len(reading_lines), len(interpreted)))
    for family in interpreted:
        if not any(line.startswith("- %s, read as " % family["syllabus_name"])
                   for line in reading_lines):
            _refuse("the composed program summary hides the interpreted reading for %r"
                    % family["syllabus_name"])

    declared_settings = [f for f in families if f.get("setting")]
    setting_lines = bullets("Where graded work happens")
    if len(setting_lines) != len(declared_settings):
        _refuse("the composed program summary shows %d declared setting(s) against the %d the "
                "plan declares; where graded work happens is shown to the human exactly, with "
                "its passage, never trimmed or padded" % (len(setting_lines), len(declared_settings)))
    for family in declared_settings:
        if not any(line.startswith("- %s: %s, from: %s"
                                   % (family["syllabus_name"],
                                      _plain_setting(family["setting"].get("value")),
                                      str(family["setting"].get("evidence") or "").strip()))
                   for line in setting_lines):
            _refuse("the composed program summary hides or rewords the declared setting for %r"
                    % family["syllabus_name"])

    arrangement_body = sections.get("How each kind of draft is set up") or []
    for family in families:
        if _family_arrangement(children, artifacts, family["family_key"]) and not any(
                line.startswith("**%s** - " % family["syllabus_name"])
                for line in arrangement_body):
            _refuse("the composed program summary hides the page arrangement for %r"
                    % family["syllabus_name"])
    override_lines = [line for line in arrangement_body
                      if line.startswith("This page arrangement was chosen")]
    if len(override_lines) != census["arrangement_overrides"]:
        _refuse("the composed program summary shows %d page-arrangement override "
                "explanation(s) against the %d the plan carries; a visible override is "
                "explained exactly once, never dropped or repeated"
                % (len(override_lines), census["arrangement_overrides"]))

    deviation_lines = bullets("Where a piece differs from its kind")
    if len(deviation_lines) != census["deviating_pieces"]:
        _refuse("the composed program summary shows %d family deviation(s) against the %d the "
                "plan carries; a piece that differs from its kind is disclosed exactly"
                % (len(deviation_lines), census["deviating_pieces"]))

    statements = sum(1 for line in text.splitlines()
                     if line.startswith("Figures in these drafts follow"))
    if statements != census["visual_arrangement"]:
        _refuse("the composed program summary carries %d standing figure-arrangement "
                "statement(s) against the %d its plan declares; the statement appears exactly "
                "once under the standing arrangement and never on a historical summary, and it "
                "is neither dropped nor repeated"
                % (statements, census["visual_arrangement"]))
    stimulus_families = [f["syllabus_name"] for f in families
                         if any(a["family_key"] == f["family_key"]
                                and a.get(vis.STIMULI_KEY) for a in produce)]
    figure_lines = bullets("Figures planned inside the drafts")
    if len(figure_lines) != len(stimulus_families):
        _refuse("the composed program summary shows %d figure-bearing kind(s) against the %d "
                "the plan carries; planned figure counts stay plainly visible, never trimmed "
                "or padded" % (len(figure_lines), len(stimulus_families)))
    for name in stimulus_families:
        if not any(line.startswith("- %s: " % name) for line in figure_lines):
            _refuse("the composed program summary hides the planned figure count for %r" % name)

    # one line per distinct waiver reason (CURR-HARNESS-V1-AUDIT-FIX-001): the expected lines
    # are re-derived from the plan, and every waived assessment must stand, with its own date,
    # on the one line that carries its own reason
    waiver_groups = _waiver_groups(artifacts)
    waiver_lines = bullets("Where a figure is deliberately not planned")
    if len(waiver_lines) != len(waiver_groups):
        _refuse("the composed program summary shows %d figure waiver line(s) against the %d "
                "distinct waiver reason(s) the plan carries; a substantive waiver stays plainly "
                "visible" % (len(waiver_lines), len(waiver_groups)))
    for reason, group in waiver_groups:
        tail = ": %s." % reason
        for artifact in group:
            item = "%s (%s)" % (artifact["title"], _when_words(artifact))
            if not any(line.startswith("- ") and line.endswith(tail)
                       and item in line[:len(line) - len(tail)] for line in waiver_lines):
                _refuse("the composed program summary hides the figure waiver for %r"
                        % artifact["title"])

    # one line per distinct held or deferred reason (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): the
    # expected lines are re-derived from the plan, and every held or deferred item must stand,
    # with its own date, on the one line that carries its own disposition and its own reason
    groups = _undrafted_groups(artifacts)
    undrafted_lines = bullets("Not drafted by this decision")
    if len(undrafted_lines) != len(groups):
        _refuse("the composed program summary shows %d held or deferred reason line(s) against "
                "the %d distinct reason(s) the plan carries; every held and deferred item keeps "
                "its visible reason" % (len(undrafted_lines), len(groups)))
    for word, reason, group in groups:
        tail = ", %s: %s." % (word, reason)
        for artifact in group:
            item = "%s (%s)" % (artifact["title"], _when_words(artifact))
            if not any(line.endswith(tail) and item in line[:len(line) - len(tail)]
                       for line in undrafted_lines):
                _refuse("the composed program summary hides the %s reason for %r"
                        % (word, artifact["title"]))

    assumed_lines = bullets("Assumptions and open questions", "- Assumed: ")
    open_lines = bullets("Assumptions and open questions", "- Open: ")
    if len(assumed_lines) != census["assumptions"]:
        _refuse("the composed program summary shows %d assumption(s) against the %d the plan "
                "records; assumptions are shown exactly, never trimmed or padded"
                % (len(assumed_lines), census["assumptions"]))
    if len(open_lines) != census["ambiguities"]:
        _refuse("the composed program summary shows %d open question(s) against the %d the "
                "plan records; open questions are shown exactly, never trimmed or padded"
                % (len(open_lines), census["ambiguities"]))

    doctrine_body = sections.get("How this program was judged as a whole course") or []
    doctrine_waiver_lines = [line for line in doctrine_body
                             if line.startswith("- Waived, with reason: ")]
    if len(doctrine_waiver_lines) != census["doctrine_waivers"]:
        _refuse("the composed program summary shows %d doctrine waiver(s) against the %d the "
                "plan declares; a waived doctrine finding stays plainly visible"
                % (len(doctrine_waiver_lines), census["doctrine_waivers"]))
    for opening in ("Each part of the grade was given a role and a depth",
                    "Floors held to:", "Exam support:",
                    "Which part of the grade covers which learning outcome",
                    "Outcomes deliberately left unassessed:", "One judgement was NOT made:"):
        if not any(line.startswith(opening) for line in doctrine_body):
            _refuse("the composed program summary hides the doctrine statement beginning %r"
                    % opening)
    warning_lines = [line for line in doctrine_body
                     if line.startswith("Worth your attention (not blocking): ")]
    if len(warning_lines) != census["warnings"]:
        _refuse("the composed program summary shows %d warnings line(s) against the %d this "
                "composition carries; the warnings line appears exactly once when warnings "
                "exist and never otherwise" % (len(warning_lines), census["warnings"]))

    for heading in ("Where the drafts will be created", "What this one decision covers",
                    "What this does not create or allow"):
        if not any(str(line).strip() for line in sections.get(heading) or []):
            _refuse("the composed program summary hides its %r section; the boundary "
                    "disclosures are part of what the human approves" % heading)

    # --- RUNTIME EQUALITY: the composed summary contains EXACTLY the structurally predicted
    # number of lines. Longer is an overrun; shorter is a missing or structurally unaccounted
    # disclosure. The validator's equality pins are evidence; this seam enforces the invariant --
    lines = len(text.splitlines())
    if lines > budget:
        _refuse("the composed program summary runs to %d lines against its declared readable "
                "budget of %d — the closed per-section model for exactly this plan's disclosed "
                "shape; a course-scale plan stays a table plus per-section disclosures, never "
                "per-assessment prose" % (lines, budget))
    if lines < budget:
        _refuse("the composed program summary runs to %d lines against its declared readable "
                "budget of %d; the summary is SHORTER than its own disclosed shape predicts, "
                "so a required line is missing or structurally unaccounted — a disclosure is "
                "never dropped to fit" % (lines, budget))

# =====================================================================================================
# THE PACKET — digest-scoped resolved plan, summary, and unfilled approval template
# =====================================================================================================
def _approval_id_for(resolved, digest):
    stem = re.sub(r"[^a-z0-9.-]+", "-", str(resolved.get("plan_id", "")).lower())
    stem = re.sub(r"^app-", "", stem).strip("-") or "program"
    candidate = "apa-%s-%s" % (stem[:60], digest[:8])
    if not prog_appr.APPROVAL_ID_RX.fullmatch(candidate):
        _refuse("the derived program approval id %r is outside the safe vocabulary" % candidate)
    return candidate


def _approval_template_record(resolved, digest, summary_sha):
    return {
        "schema_type": prog_appr.SCHEMA,
        "approval_id": _approval_id_for(resolved, digest),
        "course_title": resolved["course"]["title"],
        "program_title": resolved["program"]["title"],
        "plan_ref": "",
        "plan_digest": digest,
        "summary_ref": "program_summary.%s.md" % digest[:12],
        "summary_sha256": summary_sha,
        "target_root": resolved["target_root"],
        "approved_by": "",
        "recorded_by": "",
        "approved_on": "",
        "decision_source": "direct_human_approval",
        "approval_question": prog_appr.APPROVAL_QUESTION,
        "response": "",
        "scope": prog_appr.SCOPE,
        "covers": list(prog_appr.COVERS),
        "grants_no_authority": {key: False for key in prog_appr.NO_AUTHORITY_KEYS},
        "template_note": "an unfilled template is not a decision; the recording interface "
                         "refuses it until a named human's affirmative answer fills it",
    }


def prepare_program(plan_rel, input_root, *, synthetic_fixture_scope=False,
                    synthetic_visual_authority=None, synthetic_standing_epoch=None):
    """program-plan: resolve the program, emit the digest-scoped resolved plan, the plain-language
    summary, and the unfilled approval template. Writes only beside the plan (and the child packet
    under children/), all scoped-immutable."""
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = ad._resolve_under(input_root, plan_rel, "the program plan", must_exist=True)
    raw = ad._load_yaml(plan_path, "the program plan")
    resolved = resolve_program(raw, input_root,
                               synthetic_fixture_scope=synthetic_fixture_scope,
                               synthetic_visual_authority=synthetic_visual_authority,
                               synthetic_standing_epoch=synthetic_standing_epoch)
    if resolved.get("unresolved_blockers"):
        _refuse("the program plan carries unresolved blockers and is not summarized for "
                "approval: %s" % "; ".join(str(b) for b in resolved["unresolved_blockers"]))

    gate_warnings = _run_plan_time_doctrine(resolved)["warnings"]
    buffer = ad._dump_yaml(resolved)
    reloaded = yaml.safe_load(buffer)
    digest = ad.plan_digest(reloaded)
    if ad.plan_digest(resolved) != digest:
        _refuse("the resolved program plan does not survive its own serialization round-trip; "
                "refusing to emit artifacts whose names would lie about their content")
    d12 = digest[:12]
    summary = program_summary_text(reloaded, input_root,
                                   warnings=gate_warnings)
    summary_sha = hashlib.sha256(summary.encode("utf-8")).hexdigest()
    template = _approval_template_record(reloaded, digest, summary_sha)

    stem = plan_path.name[:-4] if plan_path.name.endswith(".yml") else plan_path.name
    resolved_name = "%s.resolved.%s.yml" % (stem, d12)
    summary_name = "program_summary.%s.md" % d12
    template_name = "program_approval_template.%s.yml" % d12
    ad._write_scoped(plan_path.parent / resolved_name, buffer)
    ad._write_scoped(plan_path.parent / summary_name, summary)
    ad._write_scoped(plan_path.parent / template_name, ad._dump_yaml(template))

    written = ad._load_yaml(plan_path.parent / resolved_name, "the emitted resolved program plan")
    if ad.plan_digest(written) != digest:
        _refuse("the emitted resolved program plan re-reads with a different digest; refusing to "
                "hand a human a summary whose scope is wrong")
    return {"resolved_plan": str(plan_path.parent / resolved_name),
            "approval_summary": str(plan_path.parent / summary_name),
            "approval_template": str(plan_path.parent / template_name),
            "plan_digest": digest, "summary_sha256": summary_sha,
            "approval_question": prog_appr.APPROVAL_QUESTION,
            "children_resolved": resolved["resolution"]["children_resolved"]}


# =====================================================================================================
# ONE MEANINGFUL APPROVAL — recorded, never decided
# =====================================================================================================
AFFIRMATIVE_RESPONSE = prog_appr.RESPONSE


def record_program_approval(plan_rel, input_root, approved_by, *, approved_on=None,
                            recorded_by=None, response="", verbatim=None):
    """program-approve: RECORD an affirmative decision a named human already made. This interface
    never decides, infers, defaults, or auto-confirms an approval: any response other than the
    exact affirmative refuses and writes nothing."""
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = ad._resolve_under(input_root, plan_rel, "the resolved program plan",
                                  must_exist=True)
    resolved = ad._load_yaml(plan_path, "the resolved program plan")
    problems = prog_plan.validate_plan(resolved)
    if problems:
        _refuse("the resolved program plan does not validate: %s" % "; ".join(problems))
    digest = ad.plan_digest(resolved)
    d12 = digest[:12]
    match = _RESOLVED_NAME_RX.search(plan_path.name)
    if not match or match.group(1) != d12:
        _refuse("the program plan file %s does not carry its own digest scope in its name; "
                "approvals are recorded against the artifact the plan step emitted, not a copy"
                % plan_path.name)
    summary_path = plan_path.parent / ("program_summary.%s.md" % d12)
    if not summary_path.is_file():
        _refuse("the digest-scoped program summary %s is missing beside the plan; the approval "
                "binds the summary the human read, so a missing summary is a missing binding"
                % summary_path.name)
    if str(response).strip() != AFFIRMATIVE_RESPONSE:
        _refuse("the response %r is not the exact affirmative %r; declining or requesting "
                "changes creates no approval and no production state — NOTHING was recorded"
                % (response, AFFIRMATIVE_RESPONSE))
    summary_bytes = summary_path.read_bytes()
    record = _approval_template_record(resolved, digest,
                                       hashlib.sha256(summary_bytes).hexdigest())
    record.pop("template_note")
    record["plan_ref"] = plan_path.name
    record["approved_by"] = str(approved_by or "").strip()
    record["recorded_by"] = str(recorded_by or "").strip() or \
        "assessment program recording interface (assessment_production_cli program-approve)"
    record["approved_on"] = str(approved_on or "").strip() or ad._today()
    record["response"] = AFFIRMATIVE_RESPONSE
    if verbatim:
        record["response_verbatim"] = str(verbatim)
    problems = prog_appr.validate_approval(record)
    if problems:
        _refuse("the program approval does not validate and was NOT recorded: %s"
                % "; ".join(problems))
    approval_path = plan_path.parent / ("program_approval.%s.yml" % d12)
    if art._is_link_like(approval_path):
        _refuse("refusing to write through the symlinked path %s" % approval_path)
    if approval_path.exists():
        _refuse("a program approval has already been recorded for this plan (%s). An approval is "
                "never rewritten: if the program changes it becomes a new plan, and you are "
                "asked about that one separately." % approval_path.name)
    ad._write_atomic(approval_path, ad._dump_yaml(record))
    return {"approval": str(approval_path), "approval_id": record["approval_id"],
            "approved_by": record["approved_by"], "approved_on": record["approved_on"],
            "plan_digest": digest}


def _program_approval_problems(approval, plan_path, resolved, digest):
    """Everything wrong with honoring THIS program approval against THIS resolved plan."""
    problems = prog_appr.validate_approval(approval)
    if problems:
        return problems
    if approval.get("revoked") is True:
        return ["the program approval is revoked; a revoked decision authorizes nothing further "
                "— already-recorded child approvals keep their own recorded standing and are "
                "revoked individually"]
    if approval.get("plan_ref") != plan_path.name:
        return ["the program approval binds plan file %r, not %r; one approval, one plan "
                "artifact" % (approval.get("plan_ref"), plan_path.name)]
    if approval.get("plan_digest") != digest:
        return ["MATERIAL DRIFT: the resolved program plan no longer matches the approved plan "
                "digest. A material change to the syllabus reading, the declared families, the "
                "calendar, the artifact inventory, any child plan, the sources, or the target "
                "requires a re-derived plan and a FRESH approval; nothing was produced"]
    for field, value in (("course_title", resolved["course"]["title"]),
                         ("program_title", resolved["program"]["title"]),
                         ("target_root", resolved["target_root"])):
        if approval.get(field) != value:
            return ["the program approval records %s %r but the plan carries %r"
                    % (field, approval.get(field), value)]
    summary_path = plan_path.parent / str(approval.get("summary_ref") or "")
    if not summary_path.is_file():
        return ["the bound program summary %r is missing beside the plan"
                % approval.get("summary_ref")]
    actual = hashlib.sha256(summary_path.read_bytes()).hexdigest()
    if actual != approval.get("summary_sha256"):
        return ["the bound program summary's bytes no longer match the approval; the summary the "
                "human read is the summary the approval covers"]
    return []


# =====================================================================================================
# THE PROGRAM ATTEMPT HISTORY — hash-chained, lock-serialized, append-only
# =====================================================================================================
def ledger_path(approval_id):
    if not prog_appr.APPROVAL_ID_RX.fullmatch(str(approval_id or "")):
        _refuse("approval id %r is outside the safe vocabulary and names no attempt history"
                % approval_id)
    return os.path.join(ROOT, LEDGER_DIRNAME, "%s.yml" % approval_id)


def load_ledger(approval_id):
    path = ledger_path(approval_id)
    if not os.path.isfile(path):
        return path, {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
                      "approval_id": approval_id, "events": []}
    record = ad._load_yaml(Path(path), "the program attempt history")
    return path, record


def verify_ledger(record, approval_id):
    findings = []
    if not isinstance(record, dict):
        return ["the attempt history is not a mapping"]
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("attempt history schema_type %r is not %s"
                        % (record.get("schema_type"), EXERCISE_SCHEMA))
    if record.get("ledger_version") != LEDGER_VERSION:
        findings.append("attempt history ledger_version %r is not %s"
                        % (record.get("ledger_version"), LEDGER_VERSION))
    if record.get("approval_id") != approval_id:
        findings.append("attempt history names approval %r, not %r"
                        % (record.get("approval_id"), approval_id))
    events = record.get("events")
    if not isinstance(events, list):
        return findings + ["attempt history events is not a list"]
    chain = _CHAIN_SEED
    produced_count = 0
    runs, run_order = {}, []
    for n, event in enumerate(events, 1):
        if not isinstance(event, dict):
            findings.append("event %d is not a mapping" % n)
            continue
        if event.get("seq") != n:
            findings.append("event %d carries seq %r; the history is contiguous"
                            % (n, event.get("seq")))
        kind = event.get("event")
        if kind not in EVENTS:
            findings.append("event %d kind %r is unknown" % (n, kind))
        payload = {k: v for k, v in event.items() if k != "chain_sha256"}
        expected = _chain_link(chain, payload)
        if event.get("chain_sha256") != expected:
            findings.append("event %d breaks the hash chain" % n)
        chain = event.get("chain_sha256") or expected
        run = str(event.get("run") or "")
        if run not in runs:
            runs[run] = []
            run_order.append(run)
        runs[run].append(event)
        if kind == E_ATTEMPT and event.get("mode") not in MODES:
            findings.append("event %d attempt mode %r is unknown" % (n, event.get("mode")))
        if kind == E_PRODUCED:
            produced_count += 1
            for field in ("receipt_sha256", "manifest_sha256"):
                if not re.fullmatch(r"[0-9a-f]{64}", str(event.get(field) or "")):
                    findings.append("event %d %s is not 64-hex" % (n, field))
    if produced_count > 1:
        findings.append("the history records %d produced terminals; a program is produced "
                        "exactly once" % produced_count)
    for position, run in enumerate(run_order):
        run_events = runs[run]
        starts = [e for e in run_events if e.get("event") == E_ATTEMPT]
        terminals = [e for e in run_events if e.get("event") in (E_PRODUCED, E_FAILED,
                                                                 E_RECOGNIZED)]
        if len(starts) > 1:
            findings.append("run %s starts more than once" % run)
        if len(terminals) > 1:
            findings.append("run %s carries %d terminals; every attempt has exactly one"
                            % (run, len(terminals)))
        if starts and not terminals and position != len(run_order) - 1:
            findings.append("run %s is unsettled but is not the most recent run" % run)
    return findings


def _append_event(approval_id, event):
    path, record = load_ledger(approval_id)
    findings = verify_ledger(record, approval_id)
    if findings:
        _refuse("the program attempt history at %s does not verify and is left byte-identical: "
                "%s" % (path, "; ".join(findings)))
    events = record["events"]
    chain = events[-1]["chain_sha256"] if events else _CHAIN_SEED
    event = dict(event)
    event["seq"] = len(events) + 1
    event["when"] = ad._now()
    event["chain_sha256"] = _chain_link(chain, event)
    events.append(event)
    ad._write_atomic(Path(path), ad._dump_yaml(record))
    return event


class _ProgramLock:
    """One exclusive lock per program approval. Contention fails closed naming the holder; a dead
    run's lock is NEVER auto-released — a human reads the holder information and deletes it."""

    def __init__(self, approval_id):
        self.path = ledger_path(approval_id) + LOCK_SUFFIX
        self.acquired = False

    def __enter__(self):
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        try:
            handle = _locks.create_exclusive(self.path)
        except FileExistsError:
            holder = ""
            try:
                holder = Path(self.path).read_text(encoding="utf-8").strip()
            except OSError:
                pass
            _refuse("another run holds the program approval lock (%s). If that run is dead, a "
                    "human reads the holder information and deletes the lock file; it is never "
                    "auto-released." % (holder or self.path))
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            fh.write("pid=%d\nstarted=%s\n" % (os.getpid(), ad._now()))
        self.acquired = True
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.acquired:
            _locks.release(self.path)
        return False


# =====================================================================================================
# PROGRAM PRODUCTION — every approved child through the established child path, reconciled exactly
# =====================================================================================================
def _verify_program_world(plan_rel, approval_rel, input_root, *,
                          synthetic_visual_authority=None,
                          synthetic_fixture_scope=False):
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = ad._resolve_under(input_root, plan_rel, "the resolved program plan",
                                  must_exist=True)
    on_disk = ad._load_yaml(plan_path, "the resolved program plan")
    problems = prog_plan.validate_plan(on_disk)
    if problems:
        _refuse("the resolved program plan does not validate: %s" % "; ".join(problems))
    digest = ad.plan_digest(on_disk)
    reresolved = resolve_program(on_disk, input_root,
                                 synthetic_fixture_scope=synthetic_fixture_scope,
                                 synthetic_visual_authority=synthetic_visual_authority)
    if ad.plan_digest(reresolved) != digest:
        _refuse("MATERIAL DRIFT: re-resolving the program against the current records no longer "
                "reproduces the approved plan; a re-derived plan and fresh approval are required")
    if on_disk.get("unresolved_blockers"):
        _refuse("the approved program plan carries unresolved blockers; nothing is produced past "
                "a blocker")
    # the same deterministic doctrine validation runs again on remeasurement, so an approved
    # plan cannot later resolve differently than it did when the human read it
    _run_plan_time_doctrine(on_disk)
    match = _RESOLVED_NAME_RX.search(plan_path.name)
    if not match or match.group(1) != digest[:12]:
        _refuse("the program plan file %s does not carry its own digest scope; production runs "
                "only from the artifact the plan step emitted" % plan_path.name)
    approval_path = ad._resolve_under(input_root, approval_rel, "the program approval",
                                      must_exist=True)
    if approval_path.parent != plan_path.parent:
        _refuse("the program approval must sit beside the plan it approves")
    approval = ad._load_yaml(approval_path, "the program approval")
    problems = _program_approval_problems(approval, plan_path, on_disk, digest)
    if problems:
        _refuse("the program approval cannot be honored: %s" % "; ".join(problems))
    problems = ad._target_problems(on_disk["target_root"], input_root)
    if problems:
        _refuse("the program target root cannot be used: %s" % "; ".join(problems))
    return {
        "plan_path": plan_path, "plan": on_disk, "plan_digest": digest,
        "approval_path": approval_path, "approval": approval,
        "input_root": input_root,
        "target": Path(os.path.abspath(str(on_disk["target_root"]))),
        "authority_source": {"input_root": str(input_root),
                             "approval_ref": approval_path.name,
                             "plan_ref": plan_path.name,
                             "summary_ref": approval.get("summary_ref")},
    }


def _reread_program_approval(world):
    """The freshness rule: the program approval and its bound summary are re-read from disk
    before EVERY child act, so a revocation or a drifted summary landing mid-run halts the very
    next child rather than riding a cached copy."""
    approval = ad._load_yaml(world["approval_path"], "the program approval")
    problems = _program_approval_problems(approval, world["plan_path"], world["plan"],
                                          world["plan_digest"])
    if problems:
        _refuse("the program approval cannot be honored: %s" % "; ".join(problems))
    return approval


def _child_paths(world, artifact):
    binding = artifact["child_plan"]
    resolved_rel = binding["resolved_ref"]
    d12 = str(binding["plan_digest"])[:12]
    return {
        "resolved_rel": resolved_rel,
        "approval_rel": "%s/approval.%s.yml" % (CHILD_DIR, d12),
        "source_rel": "%s/%s.source.yml" % (CHILD_DIR, artifact["artifact_id"]),
    }


def _verify_child_binding(world, artifact):
    """The bound child resolved plan must exist and still carry EXACTLY the digest the approved
    program plan fixed at the human-decision moment."""
    binding = artifact["child_plan"]
    child_path = ad._safe_input_path(world["input_root"], binding["resolved_ref"],
                                     "the bound child plan for %s" % artifact["artifact_id"])
    child = ad._load_yaml(child_path, "the bound child plan")
    actual = ad.plan_digest(child)
    if actual != binding["plan_digest"]:
        _refuse("CHILD PLAN DRIFT: the child plan for artifact %r no longer carries the digest "
                "the approved program plan bound; the projection authorizes exactly what the "
                "human decided and nothing that drifted afterward" % artifact["artifact_id"])
    return child


def _ensure_child_approval(world, artifact, approval):
    """Record — or verify — the ONE derived child approval for this artifact. Recording happens
    only under a validating, unrevoked program approval whose plan digest fixed this child; an
    existing record must be exactly this projection, not a foreign approval."""
    paths = _child_paths(world, artifact)
    child_approval_path = world["input_root"] / Path(*paths["approval_rel"].split("/"))
    authority = {
        "program_approval_ref": world["approval_path"].name,
        "program_approval_id": approval["approval_id"],
        "program_plan_digest": world["plan_digest"],
        "program_summary_ref": approval["summary_ref"],
        "program_summary_sha256": approval["summary_sha256"],
        "artifact_id": artifact["artifact_id"],
    }
    if child_approval_path.exists():
        existing = ad._load_yaml(child_approval_path, "the recorded child approval")
        recorded = existing.get("program_authority")
        if recorded != authority:
            _refuse("the recorded child approval for artifact %r does not carry this program "
                    "approval's projection; a foreign or edited approval authorizes nothing here"
                    % artifact["artifact_id"])
        if existing.get("approved_by") != approval.get("approved_by"):
            _refuse("the recorded child approval for artifact %r names a different approver "
                    "than the program approval it claims to project" % artifact["artifact_id"])
        return paths
    try:
        ad.record_approval(paths["resolved_rel"], world["input_root"],
                           approval["approved_by"],
                           approved_on=approval["approved_on"],
                           recorded_by=PROGRAM_RECORDER,
                           response=ad.AFFIRMATIVE_RESPONSE,
                           program_authority=authority)
    except adc.AssessmentDraftError as exc:
        _refuse("the child approval for artifact %r could not be recorded: %s"
                % (artifact["artifact_id"], exc))
    return paths


def _child_outcome(world, artifact, result):
    """The per-child production evidence the manifest binds: the child receipt and preview are
    re-read from disk and digest-bound, so the program's accounting rests on bytes, not on the
    return value of a call."""
    draft_root = Path(str(world["target"])) / ASSESSMENTS_DIRNAME / artifact["artifact_id"]
    receipt_path = draft_root / "_state" / "assessment_draft" / "production_receipt.yml"
    preview_path = draft_root / "assessment.pdf"
    if not receipt_path.is_file() or not preview_path.is_file():
        _refuse("the produced child %r is missing its receipt or preview; the program accounts "
                "only for evidence on disk" % artifact["artifact_id"])
    receipt = ad._load_yaml(receipt_path, "the child production receipt")
    return {
        "artifact_id": artifact["artifact_id"],
        "family_key": artifact["family_key"],
        "draft_ref": "assessments/%s" % artifact["artifact_id"],
        "child_plan_digest": artifact["child_plan"]["plan_digest"],
        "child_approval_ref": _child_paths(world, artifact)["approval_rel"],
        "receipt_sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
        "pdf_sha256": hashlib.sha256(preview_path.read_bytes()).hexdigest(),
        "n_pages": receipt.get("n_pages"),
        "recognized_prior_success": bool(result.get("idempotent")),
    }


def _doctrine_evidence(world, outcomes):
    """The closed doctrine-evidence block, built from the FROZEN approved plan and the artifacts
    actually produced. A package checker recomputes it; drifted or fabricated evidence refuses."""
    plan = world["plan"]
    produced_ids = [o["artifact_id"] for o in outcomes]
    try:
        return doctrine_model.build_evidence(plan.get("artifacts") or [], plan.get("doctrine"),
                                             produced_ids, _course_length_weeks(plan))
    except doctrine_model.DoctrineProjectionError as exc:
        _refuse("the retained doctrine cannot be projected over the produced package: %s" % exc)


def _run_package_time_doctrine(world, outcomes):
    """THE PACKAGE-TIME GATE. Runs while the incompleteness marker still stands and before any
    program record is promoted, so a doctrine failure leaves an incomplete private program, safe
    to resume — never a package that validates or is recognized."""
    plan = world["plan"]
    produced_ids = [o["artifact_id"] for o in outcomes]
    try:
        findings, _report = doctrine_model.evaluate_package_time(
            plan.get("artifacts") or [], plan.get("doctrine"), produced_ids)
    except doctrine_model.DoctrineProjectionError as exc:
        _refuse("the retained doctrine cannot be projected over the produced package: %s" % exc)
    blocking = doctrine_model.blocking(findings)
    if blocking:
        _refuse("the retained course-level doctrine refuses this produced package: %s. No "
                "program record was promoted and the completion marker still stands, so this is "
                "an %s" % ("; ".join(blocking[:4]), INCOMPLETE_WORDS))
    return sorted(msg for sev, msg in findings if sev != "error")


def _manifest_record(world, approval, outcomes):
    plan = world["plan"]
    artifacts = plan["artifacts"]
    held = [{"artifact_id": a["artifact_id"], "reason": a["hold_reason"]}
            for a in artifacts if a["disposition"] == "hold"]
    deferred = [{"artifact_id": a["artifact_id"], "reason": a["defer_reason"]}
                for a in artifacts if a["disposition"] == "defer"]
    planned = [{"artifact_id": a["artifact_id"], "family_key": a["family_key"],
                "disposition": a["disposition"]} for a in artifacts]
    record = {
        "schema_type": MANIFEST_SCHEMA,
        "manifest_version": "0.1.0",
        "program_plan_digest": world["plan_digest"],
        "approval_id": approval["approval_id"],
        "planned": planned,
        "produced": outcomes,
        "held": held,
        "deferred": deferred,
        "reconciliation": {
            "planned_count": len(planned),
            "produced_count": len(outcomes),
            "held_count": len(held),
            "deferred_count": len(deferred),
            "complete": len(planned) == len(outcomes) + len(held) + len(deferred),
        },
        "doctrine_evidence": _doctrine_evidence(world, outcomes),
        "boundary_statement": "every entry is a private draft-only artifact; nothing here is an "
                              "answer key, a score, a secure variant, a student-final copy, a "
                              "delivery, an LMS write, a publication, or a release",
    }
    if not record["reconciliation"]["complete"]:
        _refuse("the program manifest does not reconcile: planned %d != produced %d + held %d + "
                "deferred %d; a silent gap is exactly what the inventory exists to prevent"
                % (len(planned), len(outcomes), len(held), len(deferred)))
    produced_ids = {o["artifact_id"] for o in outcomes}
    accounted = produced_ids | {h["artifact_id"] for h in held} \
        | {d["artifact_id"] for d in deferred}
    planned_ids = {p["artifact_id"] for p in planned}
    if accounted != planned_ids:
        _refuse("the program manifest does not reconcile by identity: %s"
                % sorted(planned_ids ^ accounted))
    return record


def _receipt_record(world, approval, manifest_sha, outcomes):
    return {
        "schema_type": RECEIPT_SCHEMA,
        "kernel_version": KERNEL_VERSION,
        "runbook": RUNBOOK_REF,
        "approval_id": approval["approval_id"],
        "plan_digest": world["plan_digest"],
        "course_title": world["plan"]["course"]["title"],
        "program_title": world["plan"]["program"]["title"],
        "produced_on": ad._today(),
        "target_root": str(world["plan"]["target_root"]),
        "children": [{"artifact_id": o["artifact_id"], "draft_ref": o["draft_ref"],
                      "receipt_sha256": o["receipt_sha256"], "pdf_sha256": o["pdf_sha256"],
                      "n_pages": o["n_pages"]} for o in outcomes],
        "manifest_sha256": manifest_sha,
        "checks": {"assessment_program_plan_structure": "pass",
                   "assessment_program_approval_structure": "pass",
                   "per_child_package_validation": "performed by the child kernel before each "
                                                   "atomic promotion"},
        "retained_doctrine": {
            "ap_assessment_ecology": "run at plan time and again on remeasurement",
            "ap_deep_practice_intensity": "run at plan time and again on remeasurement",
            "ap_coverage_binding": "run at package time over the produced members",
            "ap_package_structure": "run at package time over the produced members",
            "ap_assessment_validity": doctrine_model.VALIDITY_NOT_PERFORMED
            + " (intentionally_absent): no rendered-semantic-review evidence exists on this "
              "path, so the check did not run and nothing here claims it did",
        },
        "authority_source": world["authority_source"],
        "provenance_label": "child_drafts_model_drafted_under_program_approved_plan",
        "ceiling": {key: True for key in prog_plan.plan_check.CEILING_KEYS},
        "limitations": "evidence, never certification: a reconciled program proves the bounded "
                       "path did what its records say — not that any assessment is correct, "
                       "well-calibrated, fair, or ready for any student; reviewing every draft "
                       "and every decision beyond it stays with the human",
    }


def _run_report_text(world, approval, manifest, outcomes, doctrine_warnings=()):
    lines = ["# Assessment program run report", ""]
    lines.append("## Changed files")
    lines.append("- one private draft folder per produced assessment under assessments/ "
                 "(each with its own preview and private records)")
    lines.append("- the program records in _state/assessment_program/")
    lines.append("")
    lines.append("## Unresolved issues")
    lines.append("- none recorded by this run")
    lines.append("")
    lines.append("## Warnings")
    for outcome in outcomes:
        if outcome.get("recognized_prior_success"):
            lines.append("- %s already existed and matched; it was recognized, not rebuilt"
                         % outcome["artifact_id"])
    for warning in doctrine_warnings or []:
        lines.append("- retained doctrine: %s" % warning)
    if len(lines) and lines[-1] == "## Warnings":
        lines.append("- none")
    lines.append("")
    lines.append("## Gates")
    lines.append("- draft_only: held (no key, scoring, secure, student-final, delivery, LMS, "
                 "publication, or release artifact exists on this path)")
    lines.append("- reconciliation: planned %d = produced %d + held %d + deferred %d"
                 % (manifest["reconciliation"]["planned_count"],
                    manifest["reconciliation"]["produced_count"],
                    manifest["reconciliation"]["held_count"],
                    manifest["reconciliation"]["deferred_count"]))
    lines.append("")
    lines.append("## Retained course-level doctrine")
    lines.append("- run at plan time (and again on remeasurement): assessment ecology, deep "
                 "practice intensity")
    lines.append("- run at package time over the produced members: coverage binding, package "
                 "accounting")
    lines.append("")
    lines.append("## Deliberately not performed")
    lines.append("- assessment validity: no rendered-semantic-review evidence exists on this "
                 "path, so the check did not run. This is a labelled absence, not a pass, and "
                 "nothing in this package claims the review happened.")
    lines.append("")
    lines.append("## Human-reserved decisions")
    lines.append("- reviewing every produced draft (nothing here is student-ready)")
    lines.append("- producing any held or deferred item (a new plan and a fresh approval)")
    lines.append("- keys, scoring, verification, secure variants, student finals, delivery, LMS "
                 "writes, publication, and release (outside this path entirely)")
    if world["plan"].get("visual_contract") is not None:
        lines.append("- reviewing every planned figure on the rendered page: grayscale "
                     "legibility, color-only encoding, label size, answer-revealing "
                     "annotations, and whether each figure supports its question "
                     "(recorded pending; never reported passed)")
    return "\n".join(lines) + "\n"


# =====================================================================================================
# THE COMPLETION GATE — an owned incompleteness marker, staged records, and one atomic declaration
# =====================================================================================================
# WHAT THIS IS, STATED ACCURATELY. This is NOT whole-tree filesystem atomicity, and it does not
# promise "no partial final target": a failed run may leave real, individually governed child draft
# trees standing in their approved locations, because the child location contract is frozen and a
# produced child may never be relocated. What it does guarantee is an atomic COMPLETION
# DECLARATION: while the marker stands, no program can validate, be recognized, or be reported as
# a completed Assessment Program package, and the program's own records only come into existence
# by one atomic promotion after every child exists and the whole package validates. The marker is
# removed last, and that removal is the single act that makes completion visible.
MARKER_NAME = "program_incomplete.yml"
MARKER_SCHEMA = "assessment_program_incomplete_marker"
MARKER_VERSION = "0.1.0"
MARKER_KEYS = ("schema_type", "marker_version", "approval_id", "plan_digest", "target_root",
               "records_staging", "started", "pid")
RECORDS_DIRNAME = "records"
RECORDS_STAGING_DIRNAME = ".records.ap-staging"

INCOMPLETE_WORDS = "incomplete private program, safe to resume"


def _program_state_dir(target):
    return Path(target) / Path(*PROGRAM_STATE_DIRNAME.split(os.sep))


def _marker_path(target):
    return _program_state_dir(target) / MARKER_NAME


def _records_dir(target):
    return _program_state_dir(target) / RECORDS_DIRNAME


def _records_staging(target):
    return _program_state_dir(target) / RECORDS_STAGING_DIRNAME


def _link_free(path, what):
    if art._is_link_like(path):
        _refuse("%s at %s is a symlink or junction; the completion gate reads and writes its own "
                "ordinary files, never through links" % (what, path))


def _marker_record(world, approval_id):
    return {
        "schema_type": MARKER_SCHEMA,
        "marker_version": MARKER_VERSION,
        "approval_id": approval_id,
        "plan_digest": world["plan_digest"],
        "target_root": str(world["target"]),
        "records_staging": str(_records_staging(world["target"])),
        "started": ad._now(),
        "pid": os.getpid(),
    }


def _marker_problems(record, world, approval_id):
    """Everything that makes a marker not THIS program's. A marker that does not corroborate is
    never adopted and never overwritten — it is reported for a human."""
    problems = []
    if not isinstance(record, dict):
        return ["the marker is not a mapping"]
    if sorted(str(k) for k in record) != sorted(MARKER_KEYS):
        return ["the marker key set is not the closed set %s" % list(MARKER_KEYS)]
    if record.get("schema_type") != MARKER_SCHEMA:
        problems.append("the marker schema is %r, not %s" % (record.get("schema_type"),
                                                             MARKER_SCHEMA))
    if record.get("marker_version") != MARKER_VERSION:
        problems.append("the marker version is %r, not %s" % (record.get("marker_version"),
                                                              MARKER_VERSION))
    if record.get("approval_id") != approval_id:
        problems.append("the marker belongs to approval %r, not this one"
                        % record.get("approval_id"))
    if record.get("plan_digest") != world["plan_digest"]:
        problems.append("the marker binds a different program plan")
    if os.path.abspath(str(record.get("target_root") or "")) != os.path.abspath(
            str(world["target"])):
        problems.append("the marker names a different target")
    if os.path.abspath(str(record.get("records_staging") or "")) != os.path.abspath(
            str(_records_staging(world["target"]))):
        problems.append("the marker names a different records-staging location")
    return problems


def _read_marker(world, approval_id):
    """(present, corroborated_record). A malformed, foreign, or drifted marker REFUSES here,
    without touching the target."""
    path = _marker_path(world["target"])
    if not path.exists():
        return False, None
    _link_free(path, "the completion marker")
    if not path.is_file():
        _refuse("the completion marker path %s is not a regular file; %s" % (path,
                                                                             INCOMPLETE_WORDS))
    try:
        record = ad._load_yaml(path, "the completion marker")
    except adc.AssessmentDraftError as exc:
        _refuse("the completion marker at %s could not be read (%s). STOP AND FLAG: nothing was "
                "changed, and this program is an %s once a human explains the marker"
                % (path, exc, INCOMPLETE_WORDS))
    problems = _marker_problems(record, world, approval_id)
    if problems:
        _refuse("the completion marker standing at %s is not this program's: %s. STOP AND FLAG: "
                "nothing was created, removed, or overwritten"
                % (path, "; ".join(problems)))
    return True, record


def _target_material(target):
    """What is already standing at a target: produced child folders and program records."""
    target = Path(target)
    children = []
    assessments = target / ASSESSMENTS_DIRNAME
    if assessments.is_dir():
        children = sorted(p.name for p in assessments.iterdir())
    records = _records_dir(target)
    return {"children": children, "records_present": records.is_dir(),
            "state_present": _program_state_dir(target).is_dir()}


def _ensure_marker(world, approval_id, *, fail_point=None):
    """Create or corroborate the owned marker BEFORE the first child act.

    A target already holding child or program material with NO corroborated marker and NO
    corroborated completed package is never adopted: it refuses untouched. If the marker cannot be
    created, no child is produced."""
    present, record = _read_marker(world, approval_id)
    if present:
        return "resumed", record
    material = _target_material(world["target"])
    if material["children"] or material["records_present"]:
        _refuse("the target %s already holds program material (%d child folder(s)%s) but carries "
                "no completion marker of this program and no corroborated completed package. "
                "STOP AND FLAG: unexplained state is never adopted, and nothing was changed"
                % (world["target"], len(material["children"]),
                   " and program records" if material["records_present"] else ""))
    state = _program_state_dir(world["target"])
    _link_free(world["target"], "the program target")
    if fail_point == "marker_create":
        _refuse("injected failure while creating the completion marker; no child was produced")
    try:
        state.mkdir(parents=True, exist_ok=True)
        _link_free(state, "the program state directory")
        ad._write_atomic(_marker_path(world["target"]), ad._dump_yaml(
            _marker_record(world, approval_id)))
    except (OSError, adc.AssessmentDraftError) as exc:
        _refuse("the completion marker could not be created at %s (%s); NO child was produced, "
                "and the target is unchanged" % (_marker_path(world["target"]), exc))
    present, record = _read_marker(world, approval_id)
    if not present:
        _refuse("the completion marker did not survive its own creation; no child was produced")
    return "created", record


def _foreign_program_state(world):
    """The digest of a DIFFERENT program's completed state standing at this target, or None.

    A program package root is owned by the program that produced it. Producing a second program
    over the first would silently overwrite its manifest, receipt, and frozen records — destroying
    the evidence of a recorded human decision — so the seam refuses instead."""
    manifest_path = _records_dir(world["target"]) / "program_manifest.yml"
    if not manifest_path.is_file():
        return None
    manifest = ad._load_yaml(manifest_path, "the program manifest standing at the target")
    recorded = manifest.get("program_plan_digest")
    if recorded and recorded != world["plan_digest"]:
        return str(recorded)
    return None


def _program_state_complete(world):
    """The recorded completed production for THIS approval and plan, or None.

    COMPLETENESS IS STRUCTURAL, drift is evidence. Whether this program was produced is settled by
    the program's own records — the manifest and receipt binding this plan digest and each other,
    every produced child tree standing with its preview and receipt, and the run report present.
    The child previews' current BYTES are measured too, but a difference is reported as drift
    rather than unmaking the production: a child revised or rerendered under its own recorded
    approval (acts this program's one approval explicitly covers) legitimately changes them, and
    treating that as 'not produced' would drive a second production and a second produced terminal
    into a history that admits exactly one — wedging the ledger permanently. The independent
    package check still measures those bytes strictly, where a difference is a finding a human
    reads."""
    # THE GATE: while the owned marker stands, this program is an incomplete private program,
    # safe to resume — never a completed package, however much of it exists on disk.
    if _marker_path(world["target"]).exists():
        return None
    state = _records_dir(world["target"])
    manifest_path = state / "program_manifest.yml"
    receipt_path = state / "program_receipt.yml"
    report_path = state / "run_report.md"
    missing = [name for name, path in (("program_manifest.yml", manifest_path),
                                       ("program_receipt.yml", receipt_path),
                                       ("run_report.md", report_path))
               if not path.is_file()]
    if missing:
        return None
    manifest = ad._load_yaml(manifest_path, "the program manifest")
    receipt = ad._load_yaml(receipt_path, "the program receipt")
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    if manifest.get("program_plan_digest") != world["plan_digest"]:
        return None
    if receipt.get("plan_digest") != world["plan_digest"]:
        return None
    if receipt.get("manifest_sha256") != manifest_sha:
        return None
    drift = []
    for entry in manifest.get("produced") or []:
        artifact_id = str(entry.get("artifact_id") or "")
        draft_root = world["target"] / ASSESSMENTS_DIRNAME / artifact_id
        preview = draft_root / "assessment.pdf"
        child_receipt = draft_root / "_state" / "assessment_draft" / "production_receipt.yml"
        if not preview.is_file() or not child_receipt.is_file():
            return None
        if hashlib.sha256(preview.read_bytes()).hexdigest() != entry.get("pdf_sha256"):
            drift.append(artifact_id)
        elif hashlib.sha256(child_receipt.read_bytes()).hexdigest() \
                != entry.get("receipt_sha256"):
            drift.append(artifact_id)
    return {"manifest": manifest, "receipt": receipt, "manifest_sha256": manifest_sha,
            "receipt_sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
            "child_drift": sorted(drift)}


def _settle_dangling(world, approval_id):
    """Terminals follow the evidence: an interrupted run with no terminal is settled from the
    DISK state alone before any new attempt starts — produced when the complete reconciled
    program state exists, failed otherwise. Nothing is guessed and nothing is removed."""
    path, record = load_ledger(approval_id)
    findings = verify_ledger(record, approval_id)
    if findings:
        _refuse("the program attempt history at %s does not verify and is left byte-identical: "
                "%s" % (path, "; ".join(findings)))
    events = record.get("events") or []
    if not events:
        return
    runs = {}
    order = []
    for event in events:
        run = str(event.get("run") or "")
        if run not in runs:
            runs[run] = []
            order.append(run)
        runs[run].append(event)
    last = order[-1]
    terminals = [e for e in runs[last] if e.get("event") in (E_PRODUCED, E_FAILED, E_RECOGNIZED)]
    if terminals:
        return
    complete = _program_state_complete(world)
    if complete:
        # the history admits exactly ONE produced terminal: a dangling run over an
        # already-produced program settles as recognition, never as a second production
        produced_already = any(e.get("event") == E_PRODUCED for e in events)
        if produced_already:
            _append_event(approval_id, {"event": E_RECOGNIZED, "run": last,
                                        "receipt_sha256": complete["receipt_sha256"],
                                        "settled_from_disk": True})
        else:
            _append_event(approval_id, {"event": E_PRODUCED, "run": last,
                                        "receipt_sha256": complete["receipt_sha256"],
                                        "manifest_sha256": complete["manifest_sha256"],
                                        "settled_from_disk": True})
    else:
        _append_event(approval_id, {"event": E_FAILED, "run": last,
                                    "error": "settled from disk: the interrupted run left an "
                                             "%s" % INCOMPLETE_WORDS,
                                    "settled_from_disk": True})


def produce_program(plan_rel, approval_rel, input_root, *,
                    synthetic_visual_authority=None, child_fail_artifact=None,
                    child_fail_point=None, synthetic_fixture_scope=False,
                    fail_point=None, tex_toolchain_root=None):
    """program-produce: under the program approval lock, re-measure the complete approved world,
    derive or verify each child approval as a projection of the one program approval, produce
    every child through the established child path in plan order, and write the reconciled program
    manifest, receipt, and run report. A failed child ends the attempt honestly — the failure is
    named, completed children stand, no manifest is written — and the next run resumes: completed
    children are recognized idempotently and only the remainder is produced."""
    world = _verify_program_world(plan_rel, approval_rel, input_root,
                                  synthetic_visual_authority=synthetic_visual_authority,
                                  synthetic_fixture_scope=synthetic_fixture_scope)
    approval_id = world["approval"]["approval_id"]
    with _ProgramLock(approval_id):
        world = _verify_program_world(plan_rel, approval_rel, input_root,
                                      synthetic_visual_authority=synthetic_visual_authority,
                                      synthetic_fixture_scope=synthetic_fixture_scope)
        _settle_dangling(world, approval_id)
        _path, record = load_ledger(approval_id)
        prior_produced = any(e.get("event") == E_PRODUCED
                             for e in record.get("events") or [])
        prior_failure = any(e.get("event") == E_FAILED for e in record.get("events") or [])
        run = "run-%03d" % (1 + sum(1 for e in record.get("events") or []
                                    if e.get("event") == E_ATTEMPT))
        # the mode says what this run actually is: a first production, or a resumption of one
        # this approval already started (after a failed child, or over an existing program)
        mode = "resume" if (prior_produced or prior_failure) else "initial"
        complete = _program_state_complete(world)
        if complete:
            _append_event(approval_id, {"event": E_ATTEMPT, "run": run, "mode": mode})
            _append_event(approval_id, {"event": E_RECOGNIZED, "run": run,
                                        "receipt_sha256": complete["receipt_sha256"]})
            return {"idempotent": True, "target_root": str(world["target"]),
                    "produced": [entry["artifact_id"]
                                 for entry in complete["manifest"].get("produced") or []],
                    "child_drift": complete["child_drift"],
                    # the manifest a first production returns, at the same place: the records
                    # directory, never a path assembled here by hand
                    "manifest": str(_records_dir(world["target"]) / "program_manifest.yml")}
        # A HISTORY ADMITS EXACTLY ONE PRODUCTION. If this approval already produced but the
        # program state no longer reads as a completed production, producing again would append a
        # second produced terminal and wedge the history against every later run. The state is
        # reported for a human instead; nothing is rebuilt, removed, or decided.
        if prior_produced:
            _refuse("this program was already produced under this approval, but its recorded "
                    "program state at %s no longer reads as a complete production (a program "
                    "record is missing, a produced child tree is gone, or the records disagree). "
                    "STOP AND FLAG: a second production would write a second produced terminal "
                    "into a history that admits exactly one. Nothing was rebuilt or removed; a "
                    "human reads the target and the attempt history and decides"
                    % world["target"])
        foreign = _foreign_program_state(world)
        if foreign:
            _refuse("the target %s already holds a COMPLETED program produced from a different "
                    "plan; producing here would overwrite that program's records and destroy the "
                    "evidence of another recorded human decision. A materially changed program "
                    "takes a re-derived plan, a fresh approval, and a NEW target"
                    % world["target"])
        # THE MARKER COMES FIRST. Before any child act, this run owns a corroborated marker; a
        # marker that cannot be created produces no child, and a marker that is not this
        # program's refuses without touching the target.
        marker_state, _marker = _ensure_marker(world, approval_id, fail_point=fail_point)
        _append_event(approval_id, {"event": E_ATTEMPT, "run": run, "mode": mode,
                                    "marker": marker_state})
        if fail_point == "before_first_child":
            _refuse("injected failure after the completion marker was created and before the "
                    "first child; this is an %s" % INCOMPLETE_WORDS)

        # RESUMING A PROGRAM WHOSE RECORDS ARE ALREADY PROMOTED. A run interrupted between the
        # records promotion and the marker removal leaves complete bytes still declared
        # incomplete. The rerun does not rebuild anything: it revalidates the whole package and
        # performs the one remaining completion-visibility step.
        if _records_dir(world["target"]).is_dir():
            problems = pkg_check.validate_path(
                str(world["target"]), allow_incomplete=True,
                synthetic_visual_authority=synthetic_visual_authority)
            if problems:
                _append_event(approval_id, {"event": E_FAILED, "run": run,
                                            "error": "promoted records did not revalidate: %s"
                                                     % "; ".join(problems)[:200]})
                _refuse("this program's records are already in place but the package does not "
                        "validate: %s. STOP AND FLAG: the completion marker stays, so this "
                        "remains an %s" % ("; ".join(problems[:3]), INCOMPLETE_WORDS))
            records_dir = _records_dir(world["target"])
            manifest_bytes = (records_dir / "program_manifest.yml").read_bytes()
            receipt_bytes = (records_dir / "program_receipt.yml").read_bytes()
            _marker_path(world["target"]).unlink()
            _append_event(approval_id, {
                "event": E_PRODUCED, "run": run,
                "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
                "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                "completed_from_promoted_records": True})
            manifest = ad._load_yaml(records_dir / "program_manifest.yml",
                                     "the promoted program manifest")
            return {"target_root": str(world["target"]),
                    "produced": [str(e.get("artifact_id")) for e in
                                 manifest.get("produced") or []],
                    "manifest": str(records_dir / "program_manifest.yml"),
                    "receipt": str(records_dir / "program_receipt.yml"),
                    "run_report": str(records_dir / "run_report.md")}
        produce_artifacts = [a for a in world["plan"]["artifacts"]
                             if a["disposition"] == "produce"]
        outcomes = []
        try:
            for artifact in produce_artifacts:
                approval = _reread_program_approval(world)
                _verify_child_binding(world, artifact)
                paths = _ensure_child_approval(world, artifact, approval)
                source_path = world["input_root"] / Path(*paths["source_rel"].split("/"))
                if not source_path.is_file():
                    _refuse("no authored content exists for artifact %r (%s); the operating "
                            "session authors each child's key-free content after the program "
                            "approval, and production resumes when it is present"
                            % (artifact["artifact_id"], paths["source_rel"]))
                # NAMED DISTINCTLY on purpose: this is the CHILD's injected fail point, and
                # reusing the program-level name here silently cleared it for every later window
                child_point = (child_fail_point
                               if artifact["artifact_id"] == child_fail_artifact else None)
                try:
                    result = ad.produce(paths["resolved_rel"], paths["approval_rel"],
                                        paths["source_rel"], world["input_root"],
                                        synthetic_visual_authority=synthetic_visual_authority,
                                        fail_point=child_point,
                                        tex_toolchain_root=tex_toolchain_root)
                except adc.AssessmentDraftError as exc:
                    _refuse("child production for artifact %r refused: %s"
                            % (artifact["artifact_id"], exc))
                outcomes.append(_child_outcome(world, artifact, result))
        except AssessmentProgramError as exc:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": str(exc)[:400]})
            raise

        approval = _reread_program_approval(world)
        doctrine_warnings = _run_package_time_doctrine(world, outcomes)
        manifest = _manifest_record(world, approval, outcomes)

        # --- the final records are assembled in an OWNED staging subtree ----------------------
        # Nothing a later reader could mistake for a completed program is written in place: the
        # five records are built inside the staging subtree the marker names, and only one
        # atomic promotion puts them where a completed package carries them.
        staging = _records_staging(world["target"])
        records = _records_dir(world["target"])
        try:
            if fail_point == "records_staging":
                _refuse("injected failure while assembling the program records in staging; "
                        "nothing was promoted and this remains an %s" % INCOMPLETE_WORDS)
            _link_free(staging.parent, "the program state directory")
            if staging.exists():
                if not staging.is_dir() or art._is_link_like(staging):
                    _refuse("the records-staging path %s is not an ordinary directory this run "
                            "may own; STOP AND FLAG" % staging)
                shutil.rmtree(staging)
            staging.mkdir(parents=True)
            ad._write_atomic(staging / "approved_program_plan.yml", ad._dump_yaml(world["plan"]))
            ad._write_atomic(staging / "program_approval_record.yml", ad._dump_yaml(approval))
            manifest_text = ad._dump_yaml(manifest)
            ad._write_atomic(staging / "program_manifest.yml", manifest_text)
            manifest_sha = hashlib.sha256(manifest_text.encode("utf-8")).hexdigest()
            receipt = _receipt_record(world, approval, manifest_sha, outcomes)
            receipt_text = ad._dump_yaml(receipt)
            ad._write_atomic(staging / "program_receipt.yml", receipt_text)
            ad._write_atomic(staging / "run_report.md",
                             _run_report_text(world, approval, manifest, outcomes,
                                              doctrine_warnings))
        except AssessmentProgramError:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": "the program records could not be assembled in "
                                                 "staging; this is an %s" % INCOMPLETE_WORDS})
            raise
        except OSError as exc:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": "records staging failed: %s" % str(exc)[:200]})
            _refuse("the program records could not be assembled in staging (%s); this remains an "
                    "%s" % (exc, INCOMPLETE_WORDS))

        # --- the WHOLE package validates BEFORE the records are promoted ----------------------
        # The marker still stands here, so the package check is told explicitly that it is
        # inspecting a program mid-completion; every other rule applies unchanged.
        problems = pkg_check.validate_path(
            str(world["target"]), allow_incomplete=True,
            synthetic_visual_authority=synthetic_visual_authority,
                                           records_override=str(staging))
        if problems:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": "the assembled package did not validate: %s"
                                                 % "; ".join(problems)[:300]})
            _refuse("the assembled program did not validate and was NOT promoted: %s. Nothing "
                    "was declared complete; this remains an %s"
                    % ("; ".join(problems[:3]), INCOMPLETE_WORDS))

        # --- ONE atomic promotion of the records subtree --------------------------------------
        try:
            if fail_point == "records_promote":
                _refuse("injected failure at the records promotion boundary; nothing was "
                        "promoted and this remains an %s" % INCOMPLETE_WORDS)
            if records.exists():
                _refuse("program records already stand at %s while this run holds the completion "
                        "marker; STOP AND FLAG rather than overwriting them" % records)
            art._replace_directory_with_retry(str(staging), str(records))
        except AssessmentProgramError:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": "records promotion did not complete; this is an "
                                                 "%s" % INCOMPLETE_WORDS})
            raise
        except OSError as exc:
            _append_event(approval_id, {"event": E_FAILED, "run": run,
                                        "completed": [o["artifact_id"] for o in outcomes],
                                        "error": "records promotion failed: %s" % str(exc)[:200]})
            _refuse("the program records could not be promoted (%s); this remains an %s"
                    % (exc, INCOMPLETE_WORDS))

        # --- the marker is removed LAST: completion becomes visible in one act ----------------
        if fail_point == "before_marker_removal":
            _refuse("injected failure after the records were promoted and before the completion "
                    "marker was removed; the program is complete on disk but still an %s until "
                    "a rerun clears the marker" % INCOMPLETE_WORDS)
        try:
            _marker_path(world["target"]).unlink()
        except OSError as exc:
            _refuse("the completion marker could not be removed (%s); the program's own records "
                    "are in place, so a rerun completes the declaration" % exc)

        if fail_point == "before_terminal":
            _refuse("injected failure after the completion marker was removed and before the "
                    "attempt history recorded its terminal; the next run settles that terminal "
                    "from the completed evidence on disk")
        _append_event(approval_id, {
            "event": E_PRODUCED, "run": run,
            "receipt_sha256": hashlib.sha256(receipt_text.encode("utf-8")).hexdigest(),
            "manifest_sha256": manifest_sha})
        return {"target_root": str(world["target"]),
                "produced": [o["artifact_id"] for o in outcomes],
                "manifest": str(records / "program_manifest.yml"),
                "receipt": str(records / "program_receipt.yml"),
                "run_report": str(records / "run_report.md")}
