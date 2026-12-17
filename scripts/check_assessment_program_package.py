#!/usr/bin/env python3
"""check:assessment_program_package — read-only check of one produced Assessment Program package.

A produced program package is ONE private tree: assessments/<artifact_id>/ child draft trees
beside _state/assessment_program/ program records. This check re-reads everything from bytes: the
frozen program plan revalidates and yields one canonical digest; the frozen program approval
revalidates and agrees with it; the manifest reconciles planned == produced + held + deferred
EXACTLY (by count AND by identity — a silent gap refuses); every produced entry's child tree
exists, its receipt and preview hash to exactly the digests the manifest recorded, and the child
tree revalidates through the established single-document package check; the receipt binds the
manifest by digest; no member name resembles answer material; and nothing unaccounted sits in the
tree.

TWO READINGS OF ONE TREE. The DEFAULT reading is a SNAPSHOT check against the immutable program
manifest: a produced child's receipt and preview must hash to exactly the digests recorded when the
program was produced. That reading is what production and every existing caller use, and it is
unchanged. `--current-state` adds a second, explicitly requested reading for a package whose
children have since moved through their own recorded lifecycle: every other rule still applies, and
only the two comparisons against the ORIGINAL child receipt and preview are reconciled through the
child's own byte-preserved archived receipts. A current receipt is accepted only when walking
`revision_of` reaches the exact receipt the manifest recorded, through this child's own archive,
under the same frozen plan, approval, identity and target. Anything else is unexplained drift and
still refuses.

READ SAFETY IS SHARED BY BOTH READINGS, and this is the one respect in which the default reading is
NOT what it was: containment is now established BEFORE any enumeration, open or hash, in both
modes. Every path this check builds is proved outward-in — the package root first, then each
component in turn — so a link, junction or other reparse point in ANY ancestor is refused before it
is followed, and a manifest artifact id is judged against the established program grammar before a
path is built from it. The guard only ever REFUSES a path that was previously followed; it loosens
no comparison, adds no authority or production mechanism, and leaves the strict snapshot rule, the
pre-promotion `allow_incomplete` / `records_override` semantics and every existing caller
behaviourally as they were.

Evidence, not certification. Exit 0 = clean. Writes nothing. Path mode requires pdftotext for the
per-child rendered-text screening and reports its absence as a finding rather than passing
silently; --self-test needs no toolchain.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _pdf_programs as pdf_programs  # noqa: E402

import _authoring_runtime as art  # noqa: E402
import check_assessment_draft_package as child_check  # noqa: E402
import check_assessment_program_approval_structure as appr_check  # noqa: E402
import _assessment_program_doctrine as doctrine_model  # noqa: E402
import _assessment_visual as vis  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import check_assessment_program_plan_structure as plan_check  # noqa: E402

MANIFEST_SCHEMA = "assessment_program_manifest"
RECEIPT_SCHEMA = "assessment_program_receipt"
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
# the ESTABLISHED program artifact-id grammar, reused here rather than restated
ARTIFACT_ID_RX = appr_check.ARTIFACT_ID_RX
BACKSLASH = chr(92)
FORBIDDEN_NAME_TOKENS = ("key", "solution", "rubric", "answer", "score")

STATE_MEMBERS = ("approved_program_plan.yml", "program_approval_record.yml",
                 "program_manifest.yml", "program_receipt.yml", "run_report.md")
RECORDS_DIRNAME = "records"
MARKER_NAME = "program_incomplete.yml"
RECORDS_STAGING_DIRNAME = ".records.ap-staging"

MANIFEST_KEYS = ("schema_type", "manifest_version", "program_plan_digest", "approval_id",
                 "planned", "produced", "held", "deferred", "reconciliation",
                 "doctrine_evidence", "boundary_statement")
PRODUCED_KEYS = ("artifact_id", "family_key", "draft_ref", "child_plan_digest",
                 "child_approval_ref", "receipt_sha256", "pdf_sha256", "n_pages",
                 "recognized_prior_success")
RECONCILIATION_KEYS = ("planned_count", "produced_count", "held_count", "deferred_count",
                       "complete")

# --- child receipt lineage (current-state reading only) -----------------------------------------
# The Assessment Draft runtime archives a displaced receipt beside the standing one as
# receipts/receipt-<seq>-<digest12>.yml. THE SEQUENCE AND THE TWELVE HEX CHARACTERS ARE LOCATORS
# ONLY: every comparison below keys on the file's full SHA-256, so a renamed, relabelled or
# hand-placed archive can never stand in for a receipt it does not hash to.
CHILD_STATE_REL = ("_state", "assessment_draft")
CHILD_RECEIPT_NAME = "production_receipt.yml"
RECEIPTS_DIRNAME = "receipts"
ARCHIVED_RECEIPT_RX = re.compile(r"^receipt-([0-9]{3,})-([0-9a-f]{12})\.yml$")
CHILD_RECEIPT_SCHEMA = "assessment_draft_production_receipt"
CHILD_RUNBOOK = "runbook:assessment_production:assessment_draft"
CHILD_KERNEL_VERSION = "0.1.0"
# a rerender deliberately writes NO receipt, so a receipt in a lineage is one of the produced modes
CHILD_PRODUCED_MODES = ("initial", "revision", "recovery")
# the walk is bounded: a chain longer than this stops and reports rather than following forever
LINEAGE_MAX_STEPS = 64

DISPOSITION_UNCHANGED = "unchanged"
DISPOSITION_SUCCESSOR = "successor"
DISPOSITION_UNRESOLVED = "unresolved"


# --- read safety: containment BEFORE any filesystem read ----------------------------------------
# Every byte this MODULE reads, every digest it computes and every directory it enumerates passes
# through one of the two seams below, so a test can substitute them and prove that a read outside
# the package was never even ATTEMPTED — not merely that its digest failed to appear in a result.
# The delegated checks (the child package check, the plan and approval structure checks, the
# doctrine and visual models) do their own I/O and are NOT observed by this seam; what holds for
# them is that the root path each one is handed was proved contained and unredirected first.

def _read_bytes(path):
    """THE content-read seam of this module. Nothing here reads a file's bytes any other way."""
    return Path(path).read_bytes()


def _list_dir(path):
    """THE directory-enumeration seam of this module, in a stable order."""
    return sorted(Path(path).iterdir())


def _containment_problem(base, parts, what):
    """Why base/*parts is not a safely contained path, or None.

    The components are judged OUTWARD-IN: `base` itself first, then each component in turn, each
    one tested BEFORE the next is appended. Nothing here resolves a path and then declares the
    resolved result safe, because that order follows the very redirect it is meant to refuse.
    Link, junction and other reparse-point detection is the established platform-aware
    `_authoring_runtime._is_link_like`, reused without modifying its module."""
    for part in parts:
        text = str(part)
        if not text or text in (".", ".."):
            return "%s names path component %r, which is not a contained name" % (what, text)
        if "/" in text or BACKSLASH in text or ":" in text or os.path.isabs(text):
            return ("%s names %r, which is an absolute, drive-relative or multi-segment "
                    "reference; this check reads only inside the package it was given"
                    % (what, text))
    path = Path(base)
    if art._is_link_like(path):
        return ("%s: its containing directory is a symlink or junction, so a read through it "
                "could leave the package; it is refused before it is followed" % what)
    for part in parts:
        path = path / str(part)
        if art._is_link_like(path):
            return "%s is a symlink or junction; this check refuses to read through it" % what
    return None


def _contained(base, parts, what):
    """(path, problem) for one path proved contained under `base`. The path is built only after
    every component has been judged safe."""
    problem = _containment_problem(base, parts, what)
    if problem is not None:
        return None, problem
    return Path(base).joinpath(*[str(p) for p in parts]), None


def _relative_parts(root, path):
    """The purely LEXICAL components of `path` relative to `root`. `os.path.abspath` normalises
    without consulting the filesystem, so nothing is followed to compute this, and a `..` that
    would leave the root survives into the parts where `_containment_problem` refuses it."""
    relative = os.path.relpath(os.path.abspath(str(path)), os.path.abspath(str(root)))
    return tuple(p for p in relative.replace(BACKSLASH, "/").split("/") if p not in ("", "."))


def _artifact_id_problems(artifact_id):
    """Why a manifest's artifact id may not be used to build a path, or an empty list.

    The id names a child folder, so it is judged against the ESTABLISHED program artifact-id
    grammar BEFORE any path is constructed from it — never after one has been followed."""
    if not ARTIFACT_ID_RX.fullmatch(str(artifact_id)):
        return ["the manifest names produced artifact id %r, which is outside the established "
                "safe vocabulary; no filesystem path is built from it" % artifact_id]
    return []


def _is_repeated_reference(digest, visited):
    """True when a lineage step returns to a receipt the walk has already used. Factored out so a
    regression can disable exactly this guard and show that the repeated-reference refusal is what
    stops a cycle, rather than the traversal bound eventually doing it."""
    return digest in visited


class _StrictMappingLoader(yaml.SafeLoader):
    """A SafeLoader that refuses a duplicate key at ANY depth, an unhashable key at any depth, a
    MIXED-TYPE key at any depth, and a mapping tag placed on a node that is not a mapping.

    Used only for the archived receipts this check newly reads. It mirrors the Assessment Draft
    runtime's strict posture rather than importing the production runtime into a read-only check,
    the same way that runtime mirrors the courseware gateway's posture without importing it. The
    historical `_load` above is untouched, so every record this check already read loads exactly
    as it always has."""

    def construct_mapping(self, node, deep=False):
        if not isinstance(node, yaml.MappingNode):
            # `!!map x` hands this constructor a scalar or sequence node with no pairs to iterate;
            # the node kind is judged BEFORE anything is iterated, so a malformed archived record
            # becomes a controlled finding rather than a Python traceback
            raise yaml.constructor.ConstructorError(
                None, None, "expected a mapping node, but found %s" % node.id, node.start_mark)
        seen = set()
        key_types = set()
        for key_node, _value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            # MIXED KEY TYPES REFUSE. A receipt's fields are named by strings; a numeric or
            # boolean key placed beside them survives ordinary loading and every known-field
            # shape check, because nothing later looks at a key the grammar never named. The
            # refusal the model and this docstring promise is enforced HERE, at every depth,
            # because construct_mapping runs for every mapping node in the document.
            key_types.add(type(key))
            if len(key_types) > 1:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark,
                    "found mixed key types %s; one mapping's keys are all of one type"
                    % sorted(t.__name__ for t in key_types), key_node.start_mark)
            try:
                duplicate = key in seen
            except TypeError:
                # a list or mapping used as a KEY is unhashable; the membership test reaches it
                # first, so it earns the same controlled refusal a duplicate key does
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark,
                    "found unhashable key %r" % (key,), key_node.start_mark)
            if duplicate:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark,
                    "found duplicate key %r" % (key,), key_node.start_mark)
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _read_contained_record(path, what):
    """(record, sha256, problem) for one already-contained regular file, read strictly.

    The caller establishes containment for the whole path — every ancestor included — through
    `_contained`; this refuses the final entry itself as well, so a link, junction or non-regular
    entry is refused BEFORE the file is opened or hashed and nothing outside the child's own tree
    is read through a redirected name. Every malformed shape — a scalar or sequence document, a
    duplicate, unhashable or mixed-type key, invalid UTF-8 — becomes a controlled finding rather
    than a traceback."""
    if art._is_link_like(path):
        return None, None, ("%s is a symlink or junction; the lineage refuses to read through it"
                            % what)
    try:
        if not path.is_file():
            return None, None, "%s is missing or is not a regular file" % what
        data = _read_bytes(path)
    except OSError as exc:
        return None, None, "%s could not be read: %s" % (what, exc)
    digest = hashlib.sha256(data).hexdigest()
    try:
        record = yaml.load(data.decode("utf-8"), Loader=_StrictMappingLoader)
    except UnicodeDecodeError as exc:
        return None, digest, "%s is not UTF-8 text: %s" % (what, exc)
    except (yaml.YAMLError, TypeError, ValueError) as exc:
        return None, digest, ("%s is not readable YAML (malformed, a duplicate key, or an "
                              "unhashable key): %s" % (what, exc))
    if not isinstance(record, dict):
        return None, digest, "%s is not a mapping" % what
    return record, digest, None


def _child_receipt_shape_problems(record, what):
    """Everything wrong with the shape of one receipt used in a lineage. Empty list = usable.

    Only the fields the lineage actually reasons over are judged here; the STANDING receipt is
    additionally judged in full by the established child package check."""
    problems = []
    if record.get("schema_type") != CHILD_RECEIPT_SCHEMA:
        problems.append("%s schema_type %r is not %s"
                        % (what, record.get("schema_type"), CHILD_RECEIPT_SCHEMA))
    if record.get("kernel_version") != CHILD_KERNEL_VERSION:
        problems.append("%s kernel_version %r is not %s"
                        % (what, record.get("kernel_version"), CHILD_KERNEL_VERSION))
    if record.get("runbook") != CHILD_RUNBOOK:
        problems.append("%s runbook %r is not %s" % (what, record.get("runbook"), CHILD_RUNBOOK))
    if record.get("mode") not in CHILD_PRODUCED_MODES:
        problems.append("%s mode %r is not one of %s; a rerender writes no receipt, so every "
                        "receipt in a lineage records a production"
                        % (what, record.get("mode"), list(CHILD_PRODUCED_MODES)))
    seq = record.get("revision_seq")
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
        problems.append("%s revision_seq %r is not a positive whole number (a boolean is not a "
                        "sequence)" % (what, seq))
    lineage_ref = record.get("revision_of")
    if lineage_ref is not None and not SHA256_RX.fullmatch(str(lineage_ref)):
        problems.append("%s revision_of is neither null nor a lowercase 64-hex digest" % what)
    for field in ("plan_digest", "pdf_sha256"):
        if not SHA256_RX.fullmatch(str(record.get(field) or "")):
            problems.append("%s %s is not a lowercase 64-hex digest" % (what, field))
    pages = record.get("n_pages")
    if not isinstance(pages, int) or isinstance(pages, bool) or pages < 1:
        problems.append("%s n_pages %r is not a positive whole number" % (what, pages))
    if not str(record.get("approval_id") or "").strip():
        problems.append("%s names no child approval" % what)
    if not str(record.get("assessment_family") or "").strip():
        problems.append("%s names no assessment family" % what)
    return problems


def _archived_receipts(child_root):
    """({full sha256: path}, {full sha256: located sequence}, problems) for ONE child's archive.

    Only this child's own receipts directory is enumerated; nothing here walks a sibling child or
    any private root. A link, a non-regular entry, a name outside the runtime's archive vocabulary,
    a filename locator disagreeing with the bytes, or two archives holding the same bytes are all
    reported rather than resolved by guessing."""
    index, located, problems = {}, {}, []
    # the directory is proved contained THROUGH ITS ANCESTORS before it is enumerated: a junction
    # standing in for _state, assessment_draft or receipts is refused before it is walked
    directory, problem = _contained(child_root, CHILD_STATE_REL + (RECEIPTS_DIRNAME,),
                                    "the archived-receipt directory")
    if problem is not None:
        problems.append(problem)
        return index, located, problems
    if not directory.is_dir():
        return index, located, problems
    for entry in _list_dir(directory):
        match = ARCHIVED_RECEIPT_RX.fullmatch(entry.name)
        if match is None:
            problems.append("the archived-receipt directory carries %r, which is not an archived "
                            "receipt name; the archive inventory is closed" % entry.name)
            continue
        if art._is_link_like(entry) or not entry.is_file():
            problems.append("archived receipt %r is a link, a junction, or not a regular file"
                            % entry.name)
            continue
        try:
            digest = hashlib.sha256(_read_bytes(entry)).hexdigest()
        except OSError as exc:
            problems.append("archived receipt %r could not be read: %s" % (entry.name, exc))
            continue
        if match.group(2) != digest[:12]:
            problems.append("archived receipt %r is named for digest %s but its bytes hash to "
                            "%s; the archive locator disagrees with the record it names"
                            % (entry.name, match.group(2), digest[:12]))
            continue
        if digest in index:
            problems.append("archived receipts %r and %r hold identical bytes; the runtime "
                            "archives each displaced receipt once, so the lineage candidate is "
                            "ambiguous" % (index[digest].name, entry.name))
            continue
        index[digest] = entry
        located[digest] = int(match.group(1))
    return index, located, problems


def child_receipt_lineage(child_root, anchor_digest, *, child_plan_digest, child_approval_id,
                          manifest_pdf_sha256, manifest_n_pages):
    """Reconcile one produced child's CURRENT receipt with the ORIGINAL one the manifest recorded.

    Returns (row, problems). `row["disposition"]` is one of:
      unchanged   the standing receipt IS the manifest's original, byte for byte;
      successor   walking revision_of through this child's own byte-preserved archived receipts
                  reaches exactly that original;
      unresolved  no verified chain exists, and the caller reports unexplained drift.

    This is an INTERNAL EVIDENCE CHECK over local records. It does not authenticate the external
    approval history, prove that any operation ran, or exclude a consistently fabricated set of
    files; hashes alone cannot do that."""
    problems = []
    row = {"artifact_id": child_root.name, "disposition": DISPOSITION_UNRESOLVED,
           "original_receipt": anchor_digest, "current_receipt": None,
           "original_pdf": manifest_pdf_sha256, "current_pdf": None,
           "original_pages": manifest_n_pages, "current_pages": None, "chain": []}
    receipt_path, problem = _contained(child_root, CHILD_STATE_REL + (CHILD_RECEIPT_NAME,),
                                       "the standing child receipt")
    if problem is not None:
        problems.append(problem)
        return row, problems
    current, current_digest, problem = _read_contained_record(
        receipt_path, "the standing child receipt")
    row["current_receipt"] = current_digest
    if problem is not None:
        problems.append(problem)
        return row, problems
    preview, preview_problem = _contained(child_root, ("assessment.pdf",),
                                          "the standing child preview")
    if preview_problem is not None:
        problems.append(preview_problem)
    elif preview.is_file():
        row["current_pdf"] = hashlib.sha256(_read_bytes(preview)).hexdigest()
    problems += _child_receipt_shape_problems(current, "the standing child receipt")
    row["current_pages"] = current.get("n_pages")
    if problems:
        return row, problems

    chain = [{"ref": CHILD_RECEIPT_NAME, "digest": current_digest,
              "revision_seq": current.get("revision_seq"), "mode": current.get("mode")}]
    used = [current]
    if current_digest == anchor_digest:
        row["disposition"] = DISPOSITION_UNCHANGED
    else:
        index, located, found = _archived_receipts(child_root)
        problems += found
        if problems:
            row["chain"] = chain
            return row, problems
        visited = {current_digest}
        node, node_digest, steps = current, current_digest, 0
        while node_digest != anchor_digest:
            steps += 1
            if steps > LINEAGE_MAX_STEPS:
                problems.append("the receipt lineage did not reach the manifest's original "
                                "receipt within %d steps; the traversal is bounded and stops "
                                "rather than following an unbounded chain" % LINEAGE_MAX_STEPS)
                break
            parent_digest = node.get("revision_of")
            if parent_digest is None:
                problems.append("the receipt lineage reaches an originally produced receipt (%s) "
                                "without meeting the manifest's original receipt (%s); the "
                                "anchor is unreachable from the standing records"
                                % (node_digest[:12], anchor_digest[:12]))
                break
            parent_digest = str(parent_digest)
            if _is_repeated_reference(parent_digest, visited):
                problems.append("the receipt lineage returns to %s, a receipt it has already "
                                "used; a repeated reference is refused rather than followed"
                                % parent_digest[:12])
                break
            parent_path = index.get(parent_digest)
            if parent_path is None:
                problems.append("the receipt lineage names predecessor %s but no archived "
                                "receipt of this child hashes to it; the evidence needed to "
                                "reach the manifest's original receipt is not retained here, and "
                                "this check neither fabricates nor repairs a missing archive"
                                % parent_digest[:12])
                break
            parent, parent_actual, problem = _read_contained_record(
                parent_path, "archived receipt %r" % parent_path.name)
            if problem is not None:
                problems.append(problem)
                break
            shape = _child_receipt_shape_problems(parent, "archived receipt %r" % parent_path.name)
            if shape:
                problems += shape
                break
            child_seq, parent_seq = node.get("revision_seq"), parent.get("revision_seq")
            if parent_seq != child_seq - 1:
                problems.append("archived receipt %r records sequence %s but the receipt naming "
                                "it as predecessor records %s; one lineage step is exactly one "
                                "sequence apart" % (parent_path.name, parent_seq, child_seq))
                break
            if located.get(parent_digest) != parent_seq:
                problems.append("archived receipt %r is filed at sequence %s but records "
                                "sequence %s" % (parent_path.name, located.get(parent_digest),
                                                 parent_seq))
                break
            visited.add(parent_digest)
            chain.append({"ref": "%s/%s" % (RECEIPTS_DIRNAME, parent_path.name),
                          "digest": parent_actual, "revision_seq": parent_seq,
                          "mode": parent.get("mode")})
            used.append(parent)
            node, node_digest = parent, parent_actual
        else:
            row["disposition"] = DISPOSITION_SUCCESSOR
    row["chain"] = chain
    if row["disposition"] == DISPOSITION_UNRESOLVED:
        return row, problems

    # EVERY USED RECEIPT DESCRIBES THIS CHILD. A chain is only evidence when each link agrees on
    # the frozen plan, the recorded child approval, the assessment identity, and the governed home.
    home = os.path.abspath(str(child_root))
    for record, step in zip(used, chain):
        where = step["ref"]
        if record.get("plan_digest") != child_plan_digest:
            problems.append("receipt %s binds child plan %s, not the plan digest the manifest "
                            "recorded (%s)" % (where, str(record.get("plan_digest"))[:12],
                                               str(child_plan_digest)[:12]))
        if child_approval_id is not None and record.get("approval_id") != child_approval_id:
            problems.append("receipt %s names child approval %r, not the approval frozen in this "
                            "child tree (%r)" % (where, record.get("approval_id"),
                                                 child_approval_id))
        if record.get("assessment_family") != current.get("assessment_family"):
            problems.append("receipt %s records assessment family %r but the standing receipt "
                            "records %r; a lineage describes one assessment"
                            % (where, record.get("assessment_family"),
                               current.get("assessment_family")))
        if record.get("assessment_title") != current.get("assessment_title"):
            problems.append("receipt %s records a different assessment title than the standing "
                            "receipt; a lineage describes one assessment" % where)
        if os.path.abspath(str(record.get("target_root") or "")) != home:
            problems.append("receipt %s records target %r but this child tree's governed home is "
                            "%r" % (where, record.get("target_root"), str(child_root)))

    # THE ANCHOR CORROBORATES WHAT THE MANIFEST RECORDED. The original PDF's bytes are not
    # archived by the lifecycle and are NOT inspected here: what is proved is that the receipt the
    # manifest bound describes the same original production the manifest recorded.
    anchor = used[-1]
    anchor_where = chain[-1]["ref"]
    if anchor.get("pdf_sha256") != manifest_pdf_sha256:
        problems.append("the anchored original receipt %s records preview %s but the manifest "
                        "recorded %s; the original production the chain reaches is not the one "
                        "the manifest accounted for"
                        % (anchor_where, str(anchor.get("pdf_sha256"))[:12],
                           str(manifest_pdf_sha256)[:12]))
    if anchor.get("n_pages") != manifest_n_pages:
        problems.append("the anchored original receipt %s records %r page(s) but the manifest "
                        "recorded %r" % (anchor_where, anchor.get("n_pages"), manifest_n_pages))
    if anchor.get("plan_digest") != child_plan_digest:
        problems.append("the anchored original receipt %s binds a child plan the manifest did "
                        "not record" % anchor_where)
    return row, problems


def _load(path, what, problems):
    try:
        record = yaml.safe_load(_read_bytes(path).decode("utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        problems.append("%s could not be read: %s" % (what, exc))
        return None
    if not isinstance(record, dict):
        problems.append("%s is not a mapping" % what)
        return None
    return record


def validate_manifest(record):
    """Everything wrong with one program manifest. Empty list = reconciled."""
    problems = []
    if not isinstance(record, dict):
        return ["the program manifest is not a mapping"]
    have, want = set(str(k) for k in record), set(MANIFEST_KEYS)
    if have != want:
        problems.append("manifest key set mismatch (missing %s, unknown %s); the manifest "
                        "grammar is closed" % (sorted(want - have), sorted(have - want)))
        return problems
    if record.get("schema_type") != MANIFEST_SCHEMA:
        problems.append("manifest schema_type %r is not %s" % (record.get("schema_type"),
                                                               MANIFEST_SCHEMA))
    if not SHA256_RX.fullmatch(str(record.get("program_plan_digest") or "")):
        problems.append("manifest program_plan_digest is not 64-hex")
    if not appr_check.APPROVAL_ID_RX.fullmatch(str(record.get("approval_id") or "")):
        problems.append("manifest approval_id is outside the safe vocabulary")
    planned = record.get("planned")
    produced = record.get("produced")
    held = record.get("held")
    deferred = record.get("deferred")
    for name, value in (("planned", planned), ("produced", produced), ("held", held),
                        ("deferred", deferred)):
        if not isinstance(value, list):
            problems.append("manifest %s is not a list" % name)
    if problems:
        return problems
    planned_ids = []
    planned_by_disposition = {"produce": set(), "hold": set(), "defer": set()}
    for n, entry in enumerate(planned, 1):
        if not isinstance(entry, dict) or \
                sorted(str(k) for k in entry) != sorted(("artifact_id", "family_key",
                                                         "disposition")):
            problems.append("planned entry %d must carry exactly artifact_id, family_key, and "
                            "disposition" % n)
            continue
        artifact_id = str(entry.get("artifact_id") or "")
        planned_ids.append(artifact_id)
        disposition = entry.get("disposition")
        if disposition not in planned_by_disposition:
            problems.append("planned entry %s carries the unknown disposition %r"
                            % (artifact_id, disposition))
        else:
            planned_by_disposition[disposition].add(artifact_id)
    if len(set(planned_ids)) != len(planned_ids):
        problems.append("planned artifact ids repeat; each planned assessment is one entry")
    produced_ids = []
    for n, entry in enumerate(produced, 1):
        if not isinstance(entry, dict) or \
                sorted(str(k) for k in entry) != sorted(PRODUCED_KEYS):
            problems.append("produced entry %d must carry exactly %s" % (n, list(PRODUCED_KEYS)))
            continue
        artifact_id = str(entry.get("artifact_id") or "")
        produced_ids.append(artifact_id)
        for field in ("child_plan_digest", "receipt_sha256", "pdf_sha256"):
            if not SHA256_RX.fullmatch(str(entry.get(field) or "")):
                problems.append("produced entry %s %s is not 64-hex" % (artifact_id, field))
        if str(entry.get("draft_ref") or "") != "assessments/%s" % artifact_id:
            problems.append("produced entry %s draft_ref does not name its own folder"
                            % artifact_id)
        pages = entry.get("n_pages")
        if not isinstance(pages, int) or isinstance(pages, bool) or pages < 1:
            problems.append("produced entry %s n_pages %r is not a positive whole number"
                            % (artifact_id, pages))
        if entry.get("recognized_prior_success") not in (True, False):
            problems.append("produced entry %s recognized_prior_success %r is not boolean"
                            % (artifact_id, entry.get("recognized_prior_success")))
        if not str(entry.get("family_key") or "").strip():
            problems.append("produced entry %s names no family" % artifact_id)
        ref = str(entry.get("child_approval_ref") or "").replace("\\", "/")
        if not re.fullmatch(r"children/approval\.[0-9a-f]{12}\.yml", ref):
            problems.append("produced entry %s child_approval_ref %r is not a digest-scoped "
                            "child approval name beneath the session's child packet"
                            % (artifact_id, entry.get("child_approval_ref")))
        elif str(entry.get("child_plan_digest") or "")[:12] not in ref:
            problems.append("produced entry %s binds a child approval outside its own child "
                            "plan's digest scope" % artifact_id)
    reason_ids = {"held": [], "deferred": []}
    for name, value in (("held", held), ("deferred", deferred)):
        for n, entry in enumerate(value, 1):
            if not isinstance(entry, dict) or \
                    sorted(str(k) for k in entry) != sorted(("artifact_id", "reason")):
                problems.append("%s entry %d must carry exactly artifact_id and reason"
                                % (name, n))
                continue
            if not str(entry.get("reason") or "").strip():
                problems.append("%s entry %s carries no reason; a hold or deferral is a "
                                "complete account, never a silent gap"
                                % (name, entry.get("artifact_id")))
            reason_ids[name].append(str(entry.get("artifact_id") or ""))
    # each disposition list must hold exactly the ids planned for THAT disposition: unioning the
    # three is not enough, because a produced artifact recorded as held still unions correctly
    for name, ids in (("produce", set(produced_ids)), ("hold", set(reason_ids["held"])),
                      ("defer", set(reason_ids["deferred"]))):
        mismatch = ids ^ planned_by_disposition[name]
        if mismatch:
            problems.append("the %s list does not match the artifacts planned for that "
                            "disposition: %s" % (name, sorted(mismatch)))
    reconciliation = record.get("reconciliation")
    if not isinstance(reconciliation, dict) or \
            sorted(str(k) for k in reconciliation) != sorted(RECONCILIATION_KEYS):
        problems.append("manifest reconciliation must carry exactly %s"
                        % list(RECONCILIATION_KEYS))
        return problems
    for key in ("planned_count", "produced_count", "held_count", "deferred_count"):
        value = reconciliation.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            problems.append("reconciliation.%s %r is not a whole count" % (key, value))
            return problems
    counts = (len(planned_ids), len(produced_ids), len(reason_ids["held"]),
              len(reason_ids["deferred"]))
    recorded = (reconciliation.get("planned_count"), reconciliation.get("produced_count"),
                reconciliation.get("held_count"), reconciliation.get("deferred_count"))
    if counts != recorded:
        problems.append("reconciliation counts %s do not match the entry lists %s"
                        % (list(recorded), list(counts)))
    if reconciliation.get("complete") is not True:
        problems.append("reconciliation.complete must be exactly true; an incomplete program "
                        "manifest is never written")
    if counts[0] != counts[1] + counts[2] + counts[3]:
        problems.append("planned %d != produced %d + held %d + deferred %d; a silent gap is "
                        "exactly what the inventory exists to prevent" % counts)
    accounted = set(produced_ids) | set(reason_ids["held"]) | set(reason_ids["deferred"])
    if accounted != set(planned_ids):
        problems.append("the manifest does not reconcile by identity: %s"
                        % sorted(set(planned_ids) ^ accounted))
    overlap = (set(produced_ids) & set(reason_ids["held"])) \
        | (set(produced_ids) & set(reason_ids["deferred"])) \
        | (set(reason_ids["held"]) & set(reason_ids["deferred"]))
    if overlap:
        problems.append("artifact(s) %s appear in more than one disposition; the three states "
                        "partition the plan" % sorted(overlap))
    # the evidence block's SHAPE and its honesty are checked here; whether it reproduces from
    # the frozen plan is recomputed in validate_path, where the plan is available
    evidence = record.get("doctrine_evidence")
    if not isinstance(evidence, dict) or             sorted(str(k) for k in evidence) != sorted(doctrine_model.EVIDENCE_KEYS):
        problems.append("doctrine_evidence must carry exactly %s"
                        % list(doctrine_model.EVIDENCE_KEYS))
    else:
        validity = evidence.get("validity")
        if not isinstance(validity, dict):
            problems.append("doctrine_evidence.validity is missing")
        else:
            if validity.get("is_pass") is not False:
                problems.append("doctrine_evidence.validity claims a pass; on this path the "
                                "retained validity doctrine is %s, which is a labelled absence"
                                % doctrine_model.VALIDITY_NOT_PERFORMED)
            if validity.get("status") != doctrine_model.VALIDITY_NOT_PERFORMED:
                problems.append("doctrine_evidence.validity status %r is not %r"
                                % (validity.get("status"),
                                   doctrine_model.VALIDITY_NOT_PERFORMED))
            for forbidden in ("pass", "success", "clean", "complete", "reconciled"):
                if forbidden in str(validity.get("status") or "").lower():
                    problems.append("doctrine_evidence.validity describes work that did not run "
                                    "with the word %r" % forbidden)
        for phase in ("plan_time", "package_time"):
            block = evidence.get(phase)
            if not isinstance(block, dict) or not block:
                problems.append("doctrine_evidence.%s is missing" % phase)
                continue
            for name, result in block.items():
                if not isinstance(result, dict) or result.get("status") != "run":
                    problems.append("doctrine_evidence.%s.%s did not record a run" % (phase, name))
                elif result.get("errors"):
                    problems.append("doctrine_evidence.%s.%s records %r blocking error(s); a "
                                    "produced package never settles a failing retained check"
                                    % (phase, name, result.get("errors")))
    if not str(record.get("boundary_statement") or "").strip():
        problems.append("the manifest carries no boundary statement")
    return problems


def validate_path(root, *, allow_incomplete=False, records_override=None,
                  synthetic_visual_authority=None, current_state=False, child_rows=None):
    """Everything wrong with one produced program package tree. Empty list = clean.

    THE COMPLETION GATE. A package carrying its owned incompleteness marker is an INCOMPLETE
    PRIVATE PROGRAM, SAFE TO RESUME — never a completed package — and ordinary validation says so
    and stops. `allow_incomplete` is the program's own pre-promotion call, which inspects a
    program mid-completion (its records still in the staging subtree named by `records_override`)
    with every other rule applied unchanged. No ordinary caller passes it, so no completed-package
    claim can be made while the marker stands.

    `current_state` selects the SECOND reading described in the module docstring, and changes
    exactly two comparisons: a produced child whose standing receipt differs from the manifest's
    is accepted only when its own archived receipts carry a verified same-plan chain back to that
    exact original, and the standing preview is then left to the child package check's own
    reproducibility rules rather than to the original snapshot. Every other rule — the closed
    inventory, the frozen plan and approval, the projection, the manifest and receipt binding, the
    doctrine evidence, completeness, and the full current child package validation — is applied
    unchanged. Nothing here is a new manifest, and the original manifest is never rewritten.
    `child_rows`, when a list is supplied, receives one reporting row per produced child."""
    problems = []
    root = Path(root)
    # THE ROOT IS JUDGED BEFORE IT IS STATTED THROUGH. is_dir() follows a redirect; the link test
    # comes first so a redirected root is refused rather than resolved and then declared safe.
    if art._is_link_like(root):
        return ["the program package root is a symlink or junction"]
    if not root.is_dir():
        return ["the program package root %s is not a directory" % root]
    state, problem = _contained(root, ("_state", "assessment_program"),
                                "the program records directory _state/assessment_program")
    if problem is not None:
        return [problem]
    marker = state / MARKER_NAME
    if marker.exists() and not allow_incomplete:
        return ["this program carries its own incompleteness marker: it is an incomplete "
                "private program, safe to resume, and is NOT a completed package. Nothing here "
                "is created, complete, published, or released until the program itself removes "
                "that marker as its final step"]
    if records_override:
        # the program's own pre-promotion staging subtree; it is proved contained under the same
        # package root, outward-in, before anything inside it is enumerated or read
        records, problem = _contained(root, _relative_parts(root, records_override),
                                      "the overridden program records directory")
        if problem is not None:
            return [problem]
    else:
        records, problem = _contained(state, (RECORDS_DIRNAME,),
                                      "the program records directory")
        if problem is not None:
            return [problem]
    entries = sorted(p.name for p in _list_dir(root))
    unexpected = [name for name in entries if name not in ("assessments", "_state")]
    if unexpected:
        problems.append("the package root carries unaccounted entries %s; the inventory is "
                        "closed" % unexpected)
    # the private state directory is closed at BOTH levels: only assessment_program beneath
    # _state, and only the recorded members beneath that — nothing rides along unaccounted
    state_root, problem = _contained(root, ("_state",), "the package's private state directory")
    if problem is not None:
        return problems + [problem]
    if state_root.is_dir():
        siblings = sorted(p.name for p in _list_dir(state_root))
        if siblings != ["assessment_program"]:
            problems.append("the package's private state carries unaccounted entries %s; the "
                            "inventory is closed"
                            % sorted(set(siblings) - {"assessment_program"}))
    if not state.is_dir():
        problems.append("the program records directory _state/assessment_program is missing")
        return problems
    state_entries = sorted(p.name for p in _list_dir(state))
    allowed_state = {RECORDS_DIRNAME}
    if allow_incomplete:
        allowed_state |= {MARKER_NAME, RECORDS_STAGING_DIRNAME}
    unexpected_state = sorted(set(state_entries) - allowed_state)
    if unexpected_state:
        problems.append("the program state directory carries unaccounted entries %s; the "
                        "inventory is closed" % unexpected_state)
    if not records.is_dir():
        problems.append("the program records directory is missing")
        return problems
    state_entries = sorted(p.name for p in _list_dir(records))
    if state_entries != sorted(STATE_MEMBERS):
        problems.append("program records mismatch (missing %s, unknown %s)"
                        % (sorted(set(STATE_MEMBERS) - set(state_entries)),
                           sorted(set(state_entries) - set(STATE_MEMBERS))))
    for member in STATE_MEMBERS:
        path = records / member
        if path.exists() and not path.is_file():
            problems.append("the program record %r is not a regular file" % member)
    for name in state_entries:
        lowered = name.lower()
        for token in FORBIDDEN_NAME_TOKENS:
            if token in lowered:
                problems.append("program record name %r resembles answer material (%r)"
                                % (name, token))

    record_paths, record_problems = {}, []
    for member, what in (("approved_program_plan.yml", "the frozen program plan"),
                         ("program_approval_record.yml", "the frozen program approval"),
                         ("program_manifest.yml", "the program manifest"),
                         ("program_receipt.yml", "the program receipt"),
                         ("run_report.md", "the run report")):
        path, problem = _contained(records, (member,), what)
        if problem is not None:
            record_problems.append(problem)
        record_paths[member] = path
    if record_problems:
        return problems + record_problems
    plan = _load(record_paths["approved_program_plan.yml"], "the frozen program plan", problems)
    approval = _load(record_paths["program_approval_record.yml"],
                     "the frozen program approval", problems)
    manifest = _load(record_paths["program_manifest.yml"], "the program manifest", problems)
    receipt = _load(record_paths["program_receipt.yml"], "the program receipt", problems)
    if None in (plan, approval, manifest, receipt):
        return problems

    found = plan_check.validate_plan(plan)
    problems += ["frozen program plan: %s" % p for p in found]
    import polish_workbench as wb
    digest = wb.canonical_digest({k: v for k, v in plan.items()
                                  if not str(k).startswith("_")})
    hidden = sorted(str(k) for k in plan if str(k).startswith("_"))
    if hidden:
        problems.append("the frozen program plan carries underscore-prefixed key(s) %s outside "
                        "its own identity; a human reading this record must see only what the "
                        "digest covers" % hidden)
    found = appr_check.validate_approval(approval)
    problems += ["frozen program approval: %s" % p for p in found]
    if approval.get("plan_digest") != digest:
        problems.append("the frozen approval binds plan digest %r but the frozen plan hashes to "
                        "%r" % (approval.get("plan_digest"), digest))
    # the approval's plan-facing fields must be THIS plan's, and a revoked decision is surfaced
    for field, value in (("course_title", (plan.get("course") or {}).get("title")),
                         ("program_title", (plan.get("program") or {}).get("title")),
                         ("target_root", plan.get("target_root"))):
        if approval.get(field) != value:
            problems.append("the frozen approval records %s %r but the frozen plan carries %r"
                            % (field, approval.get(field), value))
    if approval.get("revoked") is True:
        problems.append("the frozen program approval is REVOKED; this package stands on a "
                        "withdrawn decision and is reported for a human rather than treated as "
                        "ordinary evidence")

    found = validate_manifest(manifest)
    problems += ["program manifest: %s" % p for p in found]
    if manifest.get("program_plan_digest") != digest:
        problems.append("the manifest binds plan digest %r but the frozen plan hashes to %r"
                        % (manifest.get("program_plan_digest"), digest))
    if manifest.get("approval_id") != approval.get("approval_id"):
        problems.append("the manifest names approval %r but the frozen approval is %r"
                        % (manifest.get("approval_id"), approval.get("approval_id")))

    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        problems.append("receipt schema_type %r is not %s" % (receipt.get("schema_type"),
                                                              RECEIPT_SCHEMA))
    if receipt.get("plan_digest") != digest:
        problems.append("the receipt binds plan digest %r but the frozen plan hashes to %r"
                        % (receipt.get("plan_digest"), digest))
    manifest_sha = hashlib.sha256(_read_bytes(record_paths["program_manifest.yml"])).hexdigest()
    if receipt.get("manifest_sha256") != manifest_sha:
        problems.append("the receipt does not bind the manifest on disk; the accounting and its "
                        "receipt describe one production")
    if not isinstance(receipt.get("authority_source"), dict):
        problems.append("the receipt carries no authority_source binding")

    # THE MANIFEST ACCOUNTS FOR THE APPROVED PLAN, NOT MERELY FOR ITSELF. Internal reconciliation
    # proves the three dispositions partition the manifest's own planned list; this proves that
    # list IS the approved inventory — same ids, same families, same dispositions. Without it a
    # manifest could omit approved artifacts entirely and still reconcile perfectly.
    plan_artifacts = plan.get("artifacts")
    if not isinstance(plan_artifacts, list):
        problems.append("the frozen program plan carries no artifact inventory to reconcile "
                        "against")
    else:
        approved = {}
        for entry in plan_artifacts:
            if isinstance(entry, dict):
                approved[str(entry.get("artifact_id") or "")] = (
                    str(entry.get("family_key") or ""), str(entry.get("disposition") or ""))
        planned_rows = {}
        for entry in manifest.get("planned") or []:
            if isinstance(entry, dict):
                planned_rows[str(entry.get("artifact_id") or "")] = (
                    str(entry.get("family_key") or ""), str(entry.get("disposition") or ""))
        missing = sorted(set(approved) - set(planned_rows))
        extra = sorted(set(planned_rows) - set(approved))
        if missing:
            problems.append("the manifest omits approved artifact(s) %s; the accounting covers "
                            "the whole approved plan or it is not an accounting" % missing)
        if extra:
            problems.append("the manifest carries artifact(s) %s that the approved plan does not "
                            "name" % extra)
        for artifact_id in sorted(set(approved) & set(planned_rows)):
            if approved[artifact_id] != planned_rows[artifact_id]:
                problems.append("artifact %r is recorded as %s in the manifest but %s in the "
                                "approved plan" % (artifact_id, planned_rows[artifact_id],
                                                   approved[artifact_id]))
        # and each produced entry must be one the plan actually approved FOR PRODUCTION
        for entry in manifest.get("produced") or []:
            if not isinstance(entry, dict):
                continue
            artifact_id = str(entry.get("artifact_id") or "")
            if approved.get(artifact_id, ("", ""))[1] != "produce":
                problems.append("produced entry %r is not an artifact the approved plan marked "
                                "for production" % artifact_id)

    produced = manifest.get("produced") or []
    produced_ids = [str(e.get("artifact_id") or "") for e in produced
                    if isinstance(e, dict)]
    plan_bindings = {}
    for entry in (plan.get("artifacts") or []):
        if isinstance(entry, dict) and isinstance(entry.get("child_plan"), dict):
            plan_bindings[str(entry.get("artifact_id") or "")] = str(
                entry["child_plan"].get("plan_digest") or "")
    assessments, assessments_problem = _contained(root, ("assessments",),
                                                  "the assessments directory")
    if assessments_problem is not None:
        # a redirected assessments/ is refused here; NO child path is built or read through it,
        # and the produced loop below is not entered at all
        problems.append(assessments_problem)
        on_disk, produced_entries = [], []
    else:
        on_disk = sorted(p.name for p in _list_dir(assessments)) if assessments.is_dir() else []
        produced_entries = produced
    if sorted(produced_ids) != on_disk:
        problems.append("assessments/ folders %s do not match the manifest's produced entries "
                        "%s; every child tree is accounted and nothing unaccounted stands"
                        % (on_disk, sorted(produced_ids)))
    for entry in produced_entries:
        if not isinstance(entry, dict):
            continue
        artifact_id = str(entry.get("artifact_id") or "")
        # CONTAINMENT IS ESTABLISHED BEFORE THIS CHILD IS TOUCHED. The id is a manifest field, so
        # it is judged against the established grammar first and the folder path is proved
        # component by component second; only then is anything opened, hashed or enumerated, and
        # only then is the path handed to the delegated child package check. An accumulated
        # finding above does not by itself stop path construction, so each refusal stops THIS
        # child here.
        id_problems = _artifact_id_problems(artifact_id)
        if id_problems:
            problems += id_problems
            continue
        child_root, problem = _contained(assessments, (artifact_id,),
                                         "produced child %r" % artifact_id)
        if problem is not None:
            problems.append(problem)
            continue
        if not child_root.is_dir():
            problems.append("produced child %r has no draft tree" % artifact_id)
            continue
        child_receipt, receipt_problem = _contained(
            child_root, CHILD_STATE_REL + (CHILD_RECEIPT_NAME,),
            "produced child %r receipt" % artifact_id)
        child_preview, preview_problem = _contained(
            child_root, ("assessment.pdf",), "produced child %r preview" % artifact_id)
        if receipt_problem is not None or preview_problem is not None:
            problems += [p for p in (receipt_problem, preview_problem) if p is not None]
            continue
        if not child_receipt.is_file() or not child_preview.is_file():
            problems.append("produced child %r is missing its receipt or preview" % artifact_id)
            continue
        receipt_now = hashlib.sha256(_read_bytes(child_receipt)).hexdigest()
        preview_now = hashlib.sha256(_read_bytes(child_preview)).hexdigest()
        row = {"artifact_id": artifact_id, "disposition": DISPOSITION_UNCHANGED,
               "original_receipt": str(entry.get("receipt_sha256") or ""),
               "current_receipt": receipt_now,
               "original_pdf": str(entry.get("pdf_sha256") or ""),
               "current_pdf": preview_now, "original_pages": entry.get("n_pages"),
               "current_pages": None, "chain": []}
        if child_rows is not None:
            child_rows.append(row)
        if not current_state:
            # THE DEFAULT SNAPSHOT READING, UNCHANGED. A produced child is still the child the
            # immutable manifest accounted for, byte for byte, or it is a finding a human reads.
            if receipt_now != entry.get("receipt_sha256"):
                problems.append("produced child %r receipt does not hash to the manifest's record"
                                % artifact_id)
            if preview_now != entry.get("pdf_sha256"):
                problems.append("produced child %r preview does not hash to the manifest's record"
                                % artifact_id)
        # THE CHILD DIGEST CHAIN IS CLOSED. The manifest's recorded child plan digest must be the
        # one the approved program plan bound AND the one the child tree's own frozen plan hashes
        # to, so no produced tree can be a different assessment than the human approved.
        recorded_digest = str(entry.get("child_plan_digest") or "")
        approved_digest = plan_bindings.get(artifact_id)
        if approved_digest and recorded_digest != approved_digest:
            problems.append("produced child %r records a plan digest the approved program plan "
                            "did not bind" % artifact_id)
        child_plan_path, problem = _contained(child_root,
                                              CHILD_STATE_REL + ("approved_plan.yml",),
                                              "the frozen child plan of %s" % artifact_id)
        if problem is not None:
            problems.append(problem)
            continue
        if child_plan_path.is_file():
            child_plan = _load(child_plan_path, "the frozen child plan of %s" % artifact_id,
                               problems)
            if child_plan is not None:
                import polish_workbench as wb_child
                actual_child = wb_child.canonical_digest(
                    {k: v for k, v in child_plan.items() if not str(k).startswith("_")})
                if actual_child != recorded_digest:
                    problems.append("produced child %r holds a frozen plan hashing to %s, not "
                                    "the manifest's recorded %s"
                                    % (artifact_id, actual_child[:12], recorded_digest[:12]))
        # THE PROJECTION IS CORROBORATED AGAINST THIS PROGRAM. A child approval inside a produced
        # tree must be this program approval's projection for this artifact — an ordinary
        # hand-authored approval, or one projecting some other program, authorizes nothing here.
        child_approval_path, problem = _contained(
            child_root, CHILD_STATE_REL + ("approval_record.yml",),
            "the frozen child approval of %s" % artifact_id)
        if problem is not None:
            problems.append(problem)
            continue
        child_approval_id = None
        if not child_approval_path.is_file():
            problems.append("produced child %r carries no frozen approval record" % artifact_id)
        else:
            child_approval = _load(child_approval_path,
                                   "the frozen child approval of %s" % artifact_id, problems)
            if child_approval is not None:
                authority = child_approval.get("program_authority")
                if not isinstance(authority, dict):
                    problems.append("produced child %r was approved outside this program: its "
                                    "approval carries no program projection" % artifact_id)
                else:
                    if authority.get("program_approval_id") != approval.get("approval_id"):
                        problems.append("produced child %r projects program approval %r, not "
                                        "this package's %r"
                                        % (artifact_id, authority.get("program_approval_id"),
                                           approval.get("approval_id")))
                    if authority.get("program_plan_digest") != digest:
                        problems.append("produced child %r projects a different program plan "
                                        "digest than this package's frozen plan" % artifact_id)
                    if authority.get("artifact_id") != artifact_id:
                        problems.append("produced child %r carries a projection recorded for "
                                        "artifact %r" % (artifact_id,
                                                         authority.get("artifact_id")))
                if child_approval.get("approved_by") != approval.get("approved_by"):
                    problems.append("produced child %r names a different approver than the "
                                    "program approval it projects" % artifact_id)
                child_approval_id = child_approval.get("approval_id")
        if current_state:
            # THE CURRENT-STATE READING. The child approval and plan bindings above have already
            # tied this tree to THIS program; the lineage now decides whether a changed standing
            # receipt is a verified successor of the manifest's original or unexplained drift.
            lineage_row, found = child_receipt_lineage(
                child_root, str(entry.get("receipt_sha256") or ""),
                child_plan_digest=recorded_digest, child_approval_id=child_approval_id,
                manifest_pdf_sha256=str(entry.get("pdf_sha256") or ""),
                manifest_n_pages=entry.get("n_pages"))
            row.update({k: lineage_row[k] for k in ("disposition", "current_pages", "chain")})
            if found:
                row["disposition"] = DISPOSITION_UNRESOLVED
                problems += ["produced child %r: %s" % (artifact_id, p) for p in found]
            elif lineage_row["disposition"] == DISPOSITION_UNRESOLVED:
                problems.append("produced child %r differs from the manifest's record and no "
                                "verified receipt lineage reaches it" % artifact_id)
        found = child_check.validate_path(
            str(child_root), synthetic_visual_authority=synthetic_visual_authority)
        problems += ["child %s: %s" % (artifact_id, p) for p in found]

    # THE DOCTRINE EVIDENCE IS RECOMPUTED, NEVER TRUSTED. The projections are re-derived from
    # the frozen approved plan and the members actually produced, and compared with what the
    # manifest recorded; missing, malformed, fabricated, or drifted evidence refuses.
    calendar = (plan.get("syllabus_declarations") or {}).get("calendar") or {}
    weeks = len(calendar.get("weeks") or [])
    produced_artifact_ids = [str(e.get("artifact_id") or "")
                             for e in (manifest.get("produced") or [])
                             if isinstance(e, dict)]
    try:
        found = doctrine_model.evidence_problems(
            manifest.get("doctrine_evidence"), plan.get("artifacts") or [],
            plan.get("doctrine"), produced_artifact_ids, weeks)
    except doctrine_model.DoctrineProjectionError as exc:
        found = ["the frozen plan no longer projects through the retained doctrine: %s" % exc]
    problems += ["doctrine evidence: %s" % p for p in found]

    if plan.get("visual_contract") is not None:
        authority_root = synthetic_visual_authority or ROOT
        problems += ["visual obligations: %s" % p for p in vis.authority_problems(
            plan["visual_contract"], authority_root, is_link=art._is_link_like)]
        for artifact in plan.get("artifacts") or []:
            if artifact.get("disposition") != "produce":
                continue
            found = vis.visual_plan_problems(
                {"visual_contract": plan.get("visual_contract"),
                 "visual_stimuli": artifact.get("visual_stimuli"),
                 "visual_waiver": artifact.get("visual_waiver")},
                balance=artifact.get("balance") or {},
                declared_source_ids=[s.get("source_id")
                                     for s in plan.get("public_sources") or []],
                what="artifact %s" % artifact.get("artifact_id"))
            problems += ["visual obligations: %s" % p for p in found]

    report = record_paths["run_report.md"]
    if not report.is_file():
        problems.append("the run report is missing; every produced program reports honestly")
    else:
        text = _read_bytes(report).decode("utf-8")
        for heading in ("## Gates", "## Human-reserved decisions"):
            if heading not in text:
                problems.append("the run report omits its %r section; a report separates its "
                                "claims honestly" % heading)
    return problems


def validate_current_state(root, *, synthetic_visual_authority=None):
    """The ordinary read-only current-state API: (problems, rows).

    Reads one produced program package and reconciles each produced child's standing receipt with
    the immutable manifest's original through that child's own byte-preserved archived receipts.
    Writes nothing, and takes no incompleteness bypass: a package carrying its owned marker is
    still an incomplete private program here, exactly as in the default reading."""
    rows = []
    problems = validate_path(root, synthetic_visual_authority=synthetic_visual_authority,
                             current_state=True, child_rows=rows)
    return problems, rows


def _valid_manifest():
    return {
        "schema_type": MANIFEST_SCHEMA, "manifest_version": "0.1.0",
        "program_plan_digest": "ab" * 32, "approval_id": "apa-synthetic-check-abababab",
        "planned": [
            {"artifact_id": "wk01-exit-ticket-a", "family_key": "exit_tickets",
             "disposition": "produce"},
            {"artifact_id": "wk02-quiz", "family_key": "weekly_quizzes",
             "disposition": "produce"},
            {"artifact_id": "hw-set-1", "family_key": "homework", "disposition": "hold"},
            {"artifact_id": "project-brief", "family_key": "project", "disposition": "defer"},
        ],
        "produced": [
            {"artifact_id": "wk01-exit-ticket-a", "family_key": "exit_tickets",
             "draft_ref": "assessments/wk01-exit-ticket-a", "child_plan_digest": "cd" * 32,
             "child_approval_ref": "children/approval.%s.yml" % ("cd" * 6),
             "receipt_sha256": "ef" * 32, "pdf_sha256": "01" * 32, "n_pages": 1,
             "recognized_prior_success": False},
            {"artifact_id": "wk02-quiz", "family_key": "weekly_quizzes",
             "draft_ref": "assessments/wk02-quiz", "child_plan_digest": "23" * 32,
             "child_approval_ref": "children/approval.%s.yml" % ("23" * 6),
             "receipt_sha256": "45" * 32, "pdf_sha256": "67" * 32, "n_pages": 2,
             "recognized_prior_success": False},
        ],
        "held": [{"artifact_id": "hw-set-1", "reason": "second-half coverage still open"}],
        "deferred": [{"artifact_id": "project-brief",
                      "reason": "checkpoints are declared but unspecified"}],
        "reconciliation": {"planned_count": 4, "produced_count": 2, "held_count": 1,
                           "deferred_count": 1, "complete": True},
        "doctrine_evidence": {
            "plan_time": {"ap_assessment_ecology": {"status": "run", "errors": 0,
                                                    "warnings": []},
                          "ap_deep_practice_intensity": {"status": "run", "errors": 0,
                                                         "warnings": []}},
            "package_time": {"ap_coverage_binding": {"status": "run", "errors": 0,
                                                     "warnings": []},
                             "ap_package_structure": {"status": "run", "errors": 0,
                                                      "warnings": []}},
            "validity": {"check": "ap_assessment_validity",
                         "status": doctrine_model.VALIDITY_NOT_PERFORMED,
                         "mode": "intentionally_absent", "is_pass": False,
                         "rationale": "no rendered semantic review exists on this path",
                         "note": "labelled absence"},
            "projection_digest": "ab" * 32},
        "boundary_statement": "every entry is a private draft-only artifact",
    }


def self_test():
    import copy
    errs = []
    clean = _valid_manifest()
    found = validate_manifest(clean)
    if found:
        errs.append("clean manifest rejected: %s" % found)
    mutations = (
        ("silent gap: produced entry dropped", lambda m: m["produced"].pop(1)),
        ("silent gap: held entry dropped", lambda m: m["held"].pop(0)),
        ("phantom production", lambda m: m["planned"].pop(0)),
        ("double disposition", lambda m: m["held"].append(
            {"artifact_id": "wk02-quiz", "reason": "also held"})),
        ("hold without reason", lambda m: m["held"][0].update({"reason": "  "})),
        ("count fudge", lambda m: m["reconciliation"].update({"produced_count": 3})),
        ("incomplete flagged complete", lambda m: (m["produced"].pop(1),
                                                   m["reconciliation"].update(
                                                       {"produced_count": 1}))),
        ("complete flagged false", lambda m: m["reconciliation"].update({"complete": False})),
        ("foreign draft_ref", lambda m: m["produced"][0].update(
            {"draft_ref": "assessments/somewhere-else"})),
        ("malformed digest", lambda m: m["produced"][0].update({"pdf_sha256": "zz"})),
        ("missing boundary statement", lambda m: m.update({"boundary_statement": ""})),
        ("unknown key", lambda m: m.update({"lms_export": True})),
        ("doctrine evidence missing", lambda m: m.pop("doctrine_evidence")),
        ("doctrine evidence claiming validity passed", lambda m:
            m["doctrine_evidence"]["validity"].update({"is_pass": True,
                                                       "status": "clean"})),
        ("duplicate planned id", lambda m: m["planned"].append(
            {"artifact_id": "wk02-quiz", "family_key": "weekly_quizzes",
             "disposition": "produce"})),
    )
    for label, mutate in mutations:
        candidate = copy.deepcopy(clean)
        mutate(candidate)
        if not validate_manifest(candidate):
            errs.append("mutation not caught: %s" % label)
    errs += _lineage_self_test()
    return errs


def _valid_child_receipt():
    return {"schema_type": CHILD_RECEIPT_SCHEMA, "kernel_version": CHILD_KERNEL_VERSION,
            "runbook": CHILD_RUNBOOK, "mode": "revision", "revision_seq": 2,
            "revision_of": "ab" * 32, "plan_digest": "cd" * 32, "pdf_sha256": "ef" * 32,
            "n_pages": 4, "approval_id": "ada-synthetic-child-abababab",
            "assessment_family": "problem_set"}


def _lineage_self_test():
    """Pure receipt-SHAPE cases for the lineage vocabulary. These establish specific malformed-
    shape behavior only: they are not whole-package evidence and prove no historical execution."""
    import copy
    errs = []
    clean = _valid_child_receipt()
    found = _child_receipt_shape_problems(clean, "a synthetic receipt")
    if found:
        errs.append("clean child receipt shape rejected: %s" % found)
    mutations = (
        ("wrong schema", lambda r: r.update({"schema_type": "something_else"})),
        ("wrong kernel version", lambda r: r.update({"kernel_version": "0.2.0"})),
        ("wrong runbook", lambda r: r.update({"runbook": "runbook:elsewhere"})),
        ("rerender mode in a lineage", lambda r: r.update({"mode": "rerender"})),
        ("boolean sequence", lambda r: r.update({"revision_seq": True})),
        ("zero sequence", lambda r: r.update({"revision_seq": 0})),
        ("string sequence", lambda r: r.update({"revision_seq": "2"})),
        ("malformed lineage digest", lambda r: r.update({"revision_of": "zz" * 32})),
        ("uppercase lineage digest", lambda r: r.update({"revision_of": "AB" * 32})),
        ("malformed plan digest", lambda r: r.update({"plan_digest": "short"})),
        ("malformed pdf digest", lambda r: r.update({"pdf_sha256": None})),
        ("boolean page count", lambda r: r.update({"n_pages": True})),
        ("zero pages", lambda r: r.update({"n_pages": 0})),
        ("no approval named", lambda r: r.update({"approval_id": "   "})),
        ("no family named", lambda r: r.update({"assessment_family": ""})),
    )
    for label, mutate in mutations:
        candidate = copy.deepcopy(clean)
        mutate(candidate)
        if not _child_receipt_shape_problems(candidate, "a synthetic receipt"):
            errs.append("child receipt mutation not caught: %s" % label)
    # an originally produced receipt legitimately carries a null lineage reference
    original = copy.deepcopy(clean)
    original.update({"mode": "initial", "revision_seq": 1, "revision_of": None})
    if _child_receipt_shape_problems(original, "a synthetic receipt"):
        errs.append("an originally produced receipt shape was rejected")
    # recovery is a produced mode and must remain usable in a lineage
    recovered = copy.deepcopy(clean)
    recovered.update({"mode": "recovery"})
    if _child_receipt_shape_problems(recovered, "a synthetic receipt"):
        errs.append("a recovery receipt shape was rejected")
    return errs + _reader_note_self_test()


def _reader_note_self_test():
    """--path names a pdftotext that is not Poppler's, and the note changes neither findings nor exit code
    (CURR-HARNESS-V1-FINAL-TIDY-001)."""
    import contextlib
    import io
    real, said = pdf_programs.identity, {}
    missing = os.path.join(os.path.dirname(os.path.abspath(__file__)), "no-such-program-package")
    try:
        for kind, line in (("Xpdf", "pdftotext version 4.00"), ("Poppler", "pdftotext version 24.04.0")):
            pdf_programs.identity = lambda program, kind=kind, line=line: {
                "program": program, "path": "synthetic", "source": "PATH", "version_line": line, "kind": kind}
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["--path", missing])
            said[kind] = (code, out.getvalue().splitlines())
    finally:
        pdf_programs.identity = real
    (xpdf_code, xpdf), (poppler_code, poppler) = said["Xpdf"], said["Poppler"]
    errs = []
    if not xpdf[0].startswith("NOTE: ") or "pdftotext version 4.00" not in xpdf[0] \
            or pdf_programs.ENV_NAMES["pdftotext"] not in xpdf[0]:
        errs.append("a pdftotext that is not Poppler's is not named: %r" % xpdf[:1])
    if xpdf[1:] != poppler or xpdf_code != poppler_code or poppler_code != 1:
        errs.append("the pdftotext note changed the check's result: %r, %r" % (said["Xpdf"], said["Poppler"]))
    return errs


def _report_rows(rows):
    """Print each produced child's disposition. Digests, counts and record names only: no
    question text, no assessment content, and never a claim that this output is a new manifest."""
    print("current-state reading (the immutable program manifest is unchanged and unrewritten):")
    for row in rows:
        print("  %s: %s" % (row["artifact_id"], row["disposition"]))
        print("      receipt  original %s  current %s%s"
              % (str(row["original_receipt"])[:12], str(row["current_receipt"])[:12],
                 "" if row["original_receipt"] == row["current_receipt"] else "   [DIFFERS]"))
        print("      preview  original %s  current %s%s"
              % (str(row["original_pdf"])[:12], str(row["current_pdf"])[:12],
                 "" if row["original_pdf"] == row["current_pdf"] else "   [DIFFERS]"))
        print("      pages    original %s  current %s"
              % (row["original_pages"], row["current_pages"]))
        if row["disposition"] == DISPOSITION_SUCCESSOR:
            print("      receipt chain used to reach the manifest's original:")
            for step in row["chain"]:
                print("        seq %s  %s  %s  %s" % (step["revision_seq"], step["mode"],
                                                      str(step["digest"])[:12], step["ref"]))
    changed = [r["artifact_id"] for r in rows
               if r["original_receipt"] != r["current_receipt"]
               or r["original_pdf"] != r["current_pdf"]]
    if changed:
        print("snapshot difference(s) against the original manifest remain visible for: %s"
              % ", ".join(changed))
    else:
        print("no child differs from the original manifest's record")
    print("original production evidence and current internal consistency are different claims; "
          "neither is a human review, an acceptance, or an accessibility result.")


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="a produced program package root to validate")
    parser.add_argument("--current-state", action="store_true",
                        help="read the package as it stands now: a produced child whose receipt "
                             "differs from the original manifest is accepted only when its own "
                             "archived receipts carry a verified same-plan chain back to that "
                             "exact original. Every other rule is unchanged, the original "
                             "manifest is neither rewritten nor reinterpreted, and the snapshot "
                             "differences are still reported.")
    args = parser.parse_args(argv)
    if args.self_test and args.current_state:
        print("REFUSED: --current-state reads a package on disk and --self-test reads none; "
              "choose one.")
        return 2
    if args.current_state and not args.path:
        print("REFUSED: --current-state needs --path naming the produced program package to read.")
        return 2
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_program_package self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        note = pdf_programs.reader_note()
        if note:
            print("NOTE: %s" % note)
        if args.current_state:
            problems, rows = validate_current_state(args.path)
            _report_rows(rows)
        else:
            problems = validate_path(args.path)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("program package%s: %s" % (" (current state)" if args.current_state else "",
                                         "FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
