"""Helpers of the governed-directory move seam: reading and repairing the root's read-only attribute, the
governed members and their digests, composition and its screened render, the reproducibility evidence, the
source-order and semantic-evidence records, the run report, and the composition staged for promotion. The move
itself and the transactions stay in the kernel.

Moved verbatim from scripts/_assessment_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name
defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import hashlib
import os
import stat

import _assessment_draft_content as adc
import _pdf_semantics as pdfsem

from _gch.assessment_draft.records import (
    AssessmentDraftError, _refuse, SEMANTIC_EVIDENCE_SCHEMA, file_digest, STATE_DIRNAME, PREVIEW_NAME, PLAN_COPY_REL,
    APPROVAL_COPY_REL, SOURCE_COPY_REL, TEX_REL, FIGURES_DIRNAME, ACCESS_GRANT_COPY_REL, _dump_yaml)


# =====================================================================================================
# THE GOVERNED-DIRECTORY MOVE SEAM — one bounded Windows/Drive ReadOnly repair, nothing broader
# =====================================================================================================
def _root_readonly(path):
    """Whether ONE directory root carries the Windows ReadOnly attribute. On a platform whose stat
    result has no st_file_attributes the honest answer is False — there is no such attribute to
    observe, so nothing downstream ever "repairs" one."""
    try:
        attributes = os.stat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & stat.FILE_ATTRIBUTE_READONLY)


def _set_root_readonly(path, value, what):
    """Set or clear the ReadOnly attribute on ONE directory root — never a child, never
    recursively — through os.chmod alone (on Windows it maps exactly onto this attribute; no
    shell, no attrib.exe), and verify the result actually took. A restoration that does not take
    is a named refusal, never a silent divergence."""
    try:
        # the mode is the root's CURRENT mode with only the owner-write bit changed: on Windows
        # os.chmod reads exactly that bit (clear it -> ReadOnly set), and on a POSIX system the
        # directory keeps its read and search bits instead of being reset to write-only
        mode = os.stat(path).st_mode
        os.chmod(path, (mode & ~stat.S_IWRITE) if value else (mode | stat.S_IWRITE))
    except OSError as exc:
        _refuse("%s: could not %s the ReadOnly attribute on %s: %s"
                % (what, "restore" if value else "clear", path, exc))
    if _root_readonly(path) != value:
        _refuse("%s: the ReadOnly attribute on %s did not %s; the filesystem did not honor the "
                "change, and nothing proceeds on an unverified attribute state"
                % (what, path, "restore" if value else "clear"))


# The governed members of one draft tree, in the order the governed digest reads them; the staged
# figures follow them, sorted by path.
_GOVERNED_MEMBER_RELS = (PLAN_COPY_REL, APPROVAL_COPY_REL, SOURCE_COPY_REL, TEX_REL,
                         ACCESS_GRANT_COPY_REL)


def _governed_digest(tree):
    """The byte identity of the governed inputs inside one draft tree: the frozen plan, approval,
    source, composed TeX, and staged figures. The receipt, report, evidence, and preview sit
    honestly OUTSIDE this digest (the receipt is hashed on its own; the evidence and preview are
    rewritten by every rerender)."""
    parts = []
    # the frozen grant copy is a governed input of an existing-source draft; a historical tree has
    # no such member and keeps its historical digest exactly (missing members are skipped below)
    members = list(_GOVERNED_MEMBER_RELS)
    figures_dir = tree / FIGURES_DIRNAME
    figure_files = sorted(p.relative_to(tree).as_posix() for p in figures_dir.glob("*")) \
        if figures_dir.is_dir() else []
    for rel in [m.replace("\\", "/") for m in members] + figure_files:
        path = tree / rel
        if path.is_file():
            parts.append("%s:%s" % (rel, file_digest(path)))
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _composed_governed_digest(world, composed):
    """The governed digest a tree staged from `composed` (a _compose result) would carry, read
    from the bytes _stage_draft writes instead of from a tree: the frozen plan, approval and
    source copies, the frozen grant copy when there is one, the TeX, and the staged figures, each
    hashed and ordered as _governed_digest reads them. It only CHOOSES which composition a recovery
    stages (CURR-HARNESS-V1-AUDIT-FIX-001); the recovery's own comparison of the staged tree's
    digest with the recorded one still decides."""
    _normalized, _expected, tex, _inventory, payloads = composed
    files = {PLAN_COPY_REL: _dump_yaml(world["plan"]).encode("utf-8"),
             APPROVAL_COPY_REL: _dump_yaml(world["approval"]).encode("utf-8"),
             SOURCE_COPY_REL: _dump_yaml(world["source"]).encode("utf-8"),
             TEX_REL: tex.encode("utf-8")}
    if world.get("content_origin") is not None:
        files[ACCESS_GRANT_COPY_REL] = world["content_origin"]["grant_bytes"]
    figures = []
    for name, payload in payloads.items():
        rel = "%s/%s" % (STATE_DIRNAME, name)
        files[rel] = payload
        if rel.rsplit("/", 1)[0] == FIGURES_DIRNAME:
            figures.append(rel)
    parts = ["%s:%s" % (rel, hashlib.sha256(files[rel]).hexdigest())
             for rel in [m.replace("\\", "/") for m in _GOVERNED_MEMBER_RELS] + sorted(figures)
             if rel in files]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _semantic_of(world):
    """The validated semantic_renderer block of the RESOLVED appearance, or None.

    Read from the resolved profile RECORD — never from the profile's id, name, or path — so a
    profile renders tagged exactly when its own data says so."""
    return adc.semantic_renderer((world.get("style") or {}).get("record"))


def _anatomy_params_of(world):
    """The resolved anatomy's parameters, or None. Read where formula alternatives are derived
    after composition, so they are read in the anatomy's mathematics edition (v0.5); an anatomy
    that names no edition, and a world that carries none, read the closed core as always."""
    return (world.get("anatomy") or {}).get("params")


def _compose(world):
    """Compose the document: normalized source -> TeX + expected marks + generated figure names."""
    # the RESOLVED plan's response decisions govern here, never the untouched profile mapping
    anatomy_params = adc.effective_anatomy(world["anatomy"]["params"],
                                           world["plan"].get("response"))
    style_params = world["style"]["params"]
    semantic = _semantic_of(world)
    normalized = adc.normalize_for_render(world["document"], anatomy_params)
    expected = adc.expected_marks(normalized, anatomy_params)
    title_lines = adc.compose_title_lines(world["plan"]["course"],
                                          world["plan"]["assessment"]["title"], style_params)
    if semantic is None:
        # the historical call, unchanged, producing the historical bytes
        tex, figure_inventory = adc.build_document_tex(title_lines, normalized, anatomy_params,
                                                       style_params)
    else:
        tex, figure_inventory = adc.build_document_tex(
            title_lines, normalized, anatomy_params, style_params, semantic=semantic,
            document_title=" ".join(str(line) for line in title_lines).strip(),
            plan_digest=world["plan_digest"])
    payloads = {}
    for entry in figure_inventory:
        data = world["figure_payloads"][entry["sha256"]]
        if entry["format"] == "svg":
            # Legacy stages the kernel-generated PDF (base-14 Times, unembedded). The successor
            # stages a kernel-generated TikZ fragment instead, drawn by the SAME engine that
            # sets the document, so its text is embedded and subsetted like any other text.
            if semantic is None:
                data = adc.svg_to_pdf_bytes(data, "figure %s" % entry["source"])
            else:
                data = adc.svg_to_tikz_bytes(data, "figure %s" % entry["source"])
        payloads[entry["name"]] = data
        entry["staged_sha256"] = hashlib.sha256(data).hexdigest()
    return normalized, expected, tex, figure_inventory, payloads


def _render_and_screen(world, tex, expected, payloads, semantic_engine=None, normalized=None):
    result = adc.render_document(tex, payloads, semantic_engine=semantic_engine)
    adc.scan_rendered_text(result["pages"], forbidden_names=world["forbidden_names"])
    # Alternative text and link text live in the STRUCTURE TREE and in annotations, which the
    # text extractor never emits, so the rendered-text screen above cannot see them. They are
    # accessibility-visible strings a reader hears aloud, so they are screened here against
    # the same approver and recorder names that may never reach a student-visible surface.
    # The formula transcriptions are read in the anatomy's mathematics edition (v0.5).
    with adc.math_edition_scope(_anatomy_params_of(world)):
        adc.scan_accessible_strings(world["document"], world["forbidden_names"],
                                    math_alt=adc.semantic_math_alt(_semantic_of(world)))
    problems = adc.validate_layout_marks(result["marks"], expected, result["n_pages"],
                                         float(world["style"]["params"]["margin_in"]),
                                         result["log_warnings"])
    # the break policy is checked against the RESOLVED anatomy (the plan's response decisions
    # govern) and, for the unit policy, the normalized document the marks were expected from
    problems += adc.keep_together_problems(
        result["marks"], adc.effective_anatomy(world["anatomy"]["params"],
                                               world["plan"].get("response")),
        document=normalized)
    # wrap_columns needs both table-box marks and warnings about text protruding from the box
    problems += adc.right_margin_problems(result["marks"], world["style"]["params"],
                                          float(world["style"]["params"]["margin_in"]),
                                          result["log_warnings"])
    problems += adc.unanchored_page_problems(result["pages"], world["style"]["params"])
    # v0.7 formula tables: each pair of adjacent formulas keeps the measured clearance. A TeX with
    # no padded formula table expects no measurement, so every earlier record is untouched.
    problems += adc.formula_clearance_problems(tex, result.get("formula_clearances") or [])
    if _semantic_of(world) is not None and any(
            p.startswith("horizontal overflow under the selected") for p in problems):
        # a figure drawn at its natural size is the commonest cause of that overflow under the
        # tagged renderer; when one is certainly too wide for its box it is named, with both
        # widths, after the evidence (CURR-HARNESS-V1-AUDIT-FIX-001, W2-6)
        problems += adc.overwide_figure_notes(world["document"], world.get("figure_payloads"),
                                              world["style"]["params"])
    if problems:
        _refuse("the rendered layout does not reconcile: %s. The approved plan is unchanged; "
                "revise the assessment source (or its figures) and retry under the same approval"
                % "; ".join(problems))
    return result


def _observed_reproducibility(result):
    """The measured `pdf_reproducible` observation, EXACTLY as the render recorded it.

    The measurement contract says the observation is a real boolean recorded exactly — never
    coerced, defaulted, or reinterpreted. A `bool(...)` at a record boundary would silently turn
    a malformed internal value (the string "false", an integer, a container) into a confident
    True/False that the receipt and evidence would then AGREE on, putting the defect beyond the
    package checker's reach. So both record builders draw the value through this one seam: an
    exact `True` or `False` passes unchanged, and anything else — missing key included — is a
    controlled refusal BEFORE any record is written, staged, or promoted."""
    if "pdf_reproducible" not in result:
        _refuse("the render result carries no pdf_reproducible observation; a record cannot be "
                "built from a measurement that never happened")
    value = result["pdf_reproducible"]
    if not isinstance(value, bool):
        _refuse("the render result's pdf_reproducible observation is %r (%s), not a real "
                "boolean; the measurement is recorded exactly or not at all — nothing is "
                "coerced, and no receipt or evidence record is written from a malformed "
                "observation" % (value, type(value).__name__))
    return value


# What this evidence deliberately does NOT establish. Carried verbatim into every semantic
# evidence record so the record cannot be read as more than it is.
SEMANTIC_EVIDENCE_LIMITATIONS = (
    "This record reports MECHANICAL PDF STRUCTURE observed in the rendered bytes. It is not a "
    "PDF/UA validation, an accessibility conformance check, or an accessibility certification.",
    "It is not a Blackboard Ally result and predicts no Ally outcome; Ally reports only after a "
    "file is uploaded, and nothing here is uploaded anywhere.",
    "It establishes no screen-reader, keyboard, or other assistive-technology usability, because "
    "no assistive technology was run.",
    "It establishes no human judgement about reading-order quality, alternative-text adequacy, or "
    "whether the mathematics is intelligible in any particular assistive-technology stack.",
    "It establishes nothing about correctness, pedagogy, fairness, difficulty, student-final "
    "readiness, release readiness, or LMS readiness.",
)


def _source_order_record(observed, math_alt, expected_alternatives):
    """The `source_order` portion of one semantic evidence record.

    SHAPED BY THE CONTRACT. A renderer that owes no formula alternatives records exactly the
    mapping it always did — byte for byte, so every historical immutable digest still verifies —
    and a renderer that owes them records the transcriptions the source produced beside the
    formula count read back out of the PDF. The extra key is never added unconditionally: the
    package checker compares recorded observations field by field, and a record that grew a key
    its contract never promised would fail against its own bytes."""
    record = {
        "note": "the structure tree is emitted in authored source order; the first roles are "
                "recorded so a reviewer can see what a structure-following reader meets "
                "first",
        "first_roles": observed["reading_order_roles"],
    }
    if math_alt:
        record["math_alternatives"] = {
            "note": "one MECHANICALLY GENERATED transcription per formula, in emission order, "
                    "derived from the assessment's own validated notation and corroborated "
                    "against the Formula elements read back out of the rendered bytes. Whether "
                    "a transcription is mathematically apt for a reader is a human judgement "
                    "this record does not make.",
            "count": len(expected_alternatives),
            "transcriptions": list(expected_alternatives),
        }
    return record


def _semantic_evidence_record(world, result, semantic, toolchain):
    """The mechanical PDF-structure observation for one semantic render, bound to the PDF digest.

    Read from the RENDERED BYTES by the repository's own bounded reader. Every field is an
    observation; none is a conformance verdict, and the limitations above travel with it."""
    math_alt = adc.semantic_math_alt(semantic)
    observed = pdfsem.read_semantics(result["pdf_bytes"], math_alt=math_alt)
    expected_alternatives = []
    if math_alt:
        # FAIL CLOSED AT PRODUCTION, not only at the later package check. The alternative text is
        # placed through latex-lab's own math template, and that package documents no per-formula
        # interface yet, so a toolchain change could move the seam under us. If it ever does, the
        # descriptions silently stop reaching the PDF — so the render is compared to the source
        # here, before a receipt, evidence record, or staged tree exists to be trusted later.
        with adc.math_edition_scope(_anatomy_params_of(world)):
            expected_alternatives = [described for _notation, described
                                     in adc.document_math_alternatives(world["document"])]
        actual = observed.get("formula_alt_texts") or []
        if actual != expected_alternatives:
            _refuse("the rendered preview's formula alternatives do not match the transcriptions "
                    "derived from the source: the source describes %d formula(s) and the PDF "
                    "carries %d Formula element(s) whose alternatives read %r. The selected "
                    "appearance promises a text alternative on every Formula, so a draft that "
                    "does not carry them is not produced"
                    % (len(expected_alternatives), len(actual), actual))
    if observed["conformance_claims"]:
        # the composer asserts no standard; a claim in the output means something upstream
        # started asserting one, and that must stop the run rather than be recorded quietly
        _refuse("the rendered PDF asserts PDF/UA or PDF/A conformance (%s); this kernel claims no "
                "standard and refuses to produce a draft that does"
                % ", ".join(observed["conformance_claims"]))
    return {
        "schema_type": SEMANTIC_EVIDENCE_SCHEMA,
        # --- the IMMUTABLE portion: what the render IS ------------------------------------------
        # Every field here is a property of the governed inputs and the toolchain IDENTITY. It is
        # what the receipt binds by digest, and it is stable when a byte-identical toolchain is
        # moved to a different absolute path, because no absolute path appears in it.
        "pdf_ref": PREVIEW_NAME,
        "pdf_sha256": result["pdf_sha256"],
        "renderer": toolchain["renderer"],
        "engine": semantic["engine"],
        "toolchain_identity": toolchain["toolchain_identity"],
        "declared_document_language": semantic["document_language"],
        "observation": observed,
        "source_order": _source_order_record(observed, math_alt, expected_alternatives),
        "limitations": list(SEMANTIC_EVIDENCE_LIMITATIONS),
        "human_reserved": "reading order, alternative-text adequacy, mathematical "
                          "interpretation, assistive-technology behaviour, PDF/UA disposition, "
                          "and every accessibility judgement",
        # --- the RUN-LOCAL portion: where this particular run happened to find the toolchain ----
        # Recorded as observation and deliberately OUTSIDE the bound digest. Where a byte-identical
        # tree sits on a disk is not a property of the approved assessment, so relocating it must
        # not invalidate a governed rerender — while the identity above still must match.
        "run_local": {
            "note": "observation about THIS run only; never plan identity and never toolchain "
                    "identity. A byte-identical toolchain at a different absolute path changes "
                    "only these values.",
            "observed_toolchain_root": toolchain["observed_root"],
            "engine_path": toolchain["engine_path"],
            "resolver_path": toolchain["resolver_path"],
            "inventory_path": toolchain["inventory_path"],
            "engine_version": toolchain["engine_version"],
            "extractor_path": toolchain["extractor_path"],
            "effective_resolution": [dict(r) for r in toolchain["effective_resolution"]],
        },
    }


def _run_report(world, receipt, result):
    lines = []
    lines.append("# Assessment Draft run report")
    lines.append("")
    lines.append("## Changed files")
    lines.append("- %s (the private PDF preview, %d page(s))" % (PREVIEW_NAME, result["n_pages"]))
    lines.append("- %s and the private records beside it" % TEX_REL.replace("\\", "/"))
    lines.append("")
    lines.append("## Unresolved issues")
    lines.append("- none recorded" if not world["plan"].get("unresolved_assumptions")
                 else "\n".join("- %s" % q for q in world["plan"]["unresolved_assumptions"]))
    lines.append("")
    lines.append("## Warnings")
    hbox = [w for w in result["log_warnings"] if w["kind"] == "overfull_hbox"]
    residue = list(receipt.get("scratch_residue") or [])
    if hbox or residue:
        for warning in hbox:
            lines.append("- horizontal overflow for human review: %s" % warning["detail"])
        for note in residue:
            lines.append("- working-directory cleanup: %s" % note)
    else:
        lines.append("- none")
    lines.append("")
    # v0.5: a structure that carries wording budgets reports its measures and warnings here. A
    # warning never refuses and never changes the PDF; a cap refused before any draft existed.
    # Every older structure measures nothing, and its report is exactly what it always was.
    wording = adc.wording_report_lines(world.get("document"), _anatomy_params_of(world))
    if wording is not None:
        lines.append("## Wording")
        lines.extend(wording)
        lines.append("")
    lines.append("## Gates")
    lines.append("- rendered-text screening: clean (evidence, not certification)")
    lines.append("- layout reconciliation: clean (evidence, not certification)")
    lines.append("- PDF byte reproducibility, measured by compiling twice in two independently "
                 "allocated working directories on this machine: %s"
                 % ("observed" if receipt["pdf_reproducible"] else "NOT observed; recorded honestly"))
    lines.append("- public course sources re-read and matched against the approved plan: %d of %d "
                 "source(s) byte-bound"
                 % (sum(1 for o in receipt.get("source_observations") or []
                        if o.get("files_verified")), len(receipt.get("source_observations") or [])))
    origin = world.get("content_origin")
    if origin is not None:
        lines.append("- prior draft lineage re-verified against the supplied prior root under the "
                     "bound access grant: %d record(s) byte-bound, source differences within the "
                     "permitted set only (evidence, not certification)"
                     % len(origin.get("records_verified") or []))
    lines.append("- correctness, difficulty, fairness, accessibility, release: not measured here; "
                 "human-reserved")
    lines.append("")
    lines.append("## Human-reserved decisions")
    lines.append("- reviewing the draft's content and visual quality")
    lines.append("- any key, scoring, secure-variant, student-final, delivery, or release step "
                 "(outside this path entirely)")
    lines.append("")
    return "\n".join(lines) + "\n"


def _composition_to_stage(world, recover_governed):
    """The composition a production stages, and which composition it is: False for the current one,
    or the adc.EARLIER_COMPOSITIONS name of an earlier one.

    A new production and a revision always compose with the current behaviour. A RECOVERY rebuilds
    a draft that a recorded production made, perhaps before CURR-HARNESS-V1-AUDIT-FIX-001 or before
    the straight quotes were paired (CURR-HARNESS-V1-FINAL-POLISH-001; see
    adc.pre_audit_fix_composition and adc.pre_quote_pairing_composition). When the current
    composition does not reproduce the recorded governed digest, or refuses an SVG feature the
    audit fix newly refused, each earlier composition is tried, newest first
    (adc.EARLIER_COMPOSITIONS), and the first that reproduces that digest exactly is chosen. Otherwise the current
    composition is staged and the recovery's own comparison refuses as RECOVERY MISMATCH, or the
    current refusal stands word for word. That comparison of the staged tree with the recorded
    digest still decides in every case."""
    refusal = None
    try:
        current = _compose(world)
    except adc.NewlyRefusedSvgFeature as exc:
        if not recover_governed:
            raise
        current, refusal = None, exc
    if not recover_governed or (current is not None and _composed_governed_digest(world, current)
                                == recover_governed):
        return current, False
    for level in adc.EARLIER_COMPOSITIONS:
        try:
            with adc.earlier_composition(level):
                earlier = _compose(world)
        except AssessmentDraftError:
            earlier = None
        if earlier is not None and _composed_governed_digest(world, earlier) == recover_governed:
            return earlier, level
    if refusal is not None:
        raise refusal
    return current, False
