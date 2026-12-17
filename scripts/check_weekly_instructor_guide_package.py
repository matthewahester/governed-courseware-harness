#!/usr/bin/env python3
"""check:weekly_instructor_guide_package — produced-tree closure.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (operating-session proposal, mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001). Validates one produced (or staged) Weekly Instructor
Guide tree as a whole: exact layout with nothing unaccounted, the frozen records validating under
their own checks and binding one another by digest, the markdown equal to the deterministic
recomposition of the guide record, the PDF bound by the render evidence, the recomputed governed
digest equal to the receipt's, link-freedom, and the neutrality and boundary screens over every
instructor-facing byte. Evidence, not certification. Exit 0 = clean. Writes nothing (its self-test
builds its synthetic package in the system temporary directory, never in the repository).
"""
import argparse
import os
import pathlib
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _authoring_runtime as art  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402
import check_weekly_instructor_guide_approval_structure as appr_check  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402
import check_weekly_instructor_guide_document as doc_check  # noqa: E402
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402
import check_weekly_instructor_guide_runtime_records as rr_check  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_package"

# The runtime record shapes belong to check_weekly_instructor_guide_runtime_records; this
# checker delegates and never keeps private copies (corrective mission V01-002).
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
# The slot kind each pin must declare and each record must carry.
PIN_KINDS = {"profile": "weekly_instructor_guide_profile",
             "print_profile": "weekly_instructor_guide_print_profile"}
LINEAGE_RX = re.compile(r"^receipt-\d{3}-([0-9a-f]{12})\.yml$")


def _kernel():
    import _weekly_instructor_guide as wig  # lazy: the kernel imports this checker at module load
    return wig


def _load(path, what, problems):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError) as e:
        problems.append("%s is unreadable or malformed (%s)" % (what, str(e).splitlines()[0]))
        return None
    if not isinstance(d, dict):
        problems.append("%s is not a mapping" % what)
        return None
    return d


def _link_sweep(root):
    """Classify EVERY entry before anything inside the package is opened, parsed, hashed, or
    walked into — and RETURN on the first finding rather than recording it and carrying on
    (V01-009).

    The previous sweep appended a problem and then fell through into record loading, digesting,
    and recomposition, so a package reported as link-backed was read anyway. Link-backed
    directories are PRUNED from the traversal, so the walk never descends through one."""
    for dirpath, dirnames, filenames in os.walk(root):
        for name in list(dirnames):
            p = os.path.join(dirpath, name)
            if art._is_link_like(pathlib.Path(p)):
                dirnames.remove(name)
                return ("the package carries a link-backed directory at %s — it is never followed, "
                        "descended into, opened, hashed, removed, or overwritten, and nothing "
                        "inside it was read" % p)
        for name in filenames:
            p = os.path.join(dirpath, name)
            if art._is_link_like(pathlib.Path(p)):
                return ("the package carries a link-backed entry at %s — it is never followed, "
                        "opened, hashed, removed, or overwritten, and nothing through it was "
                        "read" % p)
    return None


def validate_path(root, expected_target=None, staging=False, admit=None, ledger=None):
    """`admit` is the SETTLEMENT ADMISSION SET (V01-008; grammar CLOSED at V01-010): an explicit
    mapping from package-relative path (forward slashes) to the exact 64-lowercase-hex SHA-256
    that member must carry. Nothing else. A null, a boolean, a non-string, a short, long, or
    uppercase value is a grammar refusal BEFORE any key can steer a read or a hash — the V01-009
    code documented exact digest admission and then carried `if want is None: continue`, which is
    admission by name.

    It replaces the former `settling=True` boolean, which admitted the delivery bracket
    unconditionally and checked nothing whatever about it. The rules: every key belongs to the
    canonical admission set (files ONLY — the render scratch is a DIRECTORY governed by
    rendering-phase recovery and is never an admitted member of a closed package); every value is
    an exact digest; the member must stand as a direct regular non-link file; and its bytes must
    match. An admitted member that does not stand, or that stands with other bytes, refuses.

    Every ordinary verifying pass leaves `admit` None, so a settled tree carrying a bracket
    is still unsettled state."""
    wig = _kernel()
    problems = []
    admit = dict(admit or {})
    # THE ADMISSION KEYS ARE CLOSED RAW (V01-011). The V01-009 gate ran
    # `str(k).replace(chr(92), "/")` BEFORE the membership test, which is sanitisation: it coerced
    # non-string keys into strings and rewrote some invalid spellings into valid ones, so a
    # backslash-spelled or integer key could pass a gate whose whole point is that nothing is
    # rewritten into acceptability. The rules now: every key must ALREADY be a string; only the
    # canonical forward-slash spelling of a member of the admission set is accepted; ANY backslash
    # refuses, including an otherwise-canonical Windows spelling; nothing is stringified,
    # normalized, case-folded, or separator-replaced. Refusal happens before any open, hash, YAML
    # parse, or join-to-root.
    canonical = {rel.replace("\\", "/") for rel in wig.CANONICAL_ADMISSION_RELS}
    for k in list(admit.keys()):
        if not isinstance(k, str) or "\\" in k or k not in canonical:
            return ["the settlement admission names %r, which is not one of this kernel's "
                    "canonical package-internal temporary paths in its exact forward-slash "
                    "spelling — nothing was stringified, rewritten, opened, hashed, or joined to "
                    "the package root" % (k,)]
    # THE VALUE GRAMMAR IS CLOSED TOO (V01-010), and it refuses before the first filesystem read
    # of this function: an admission without an exact byte binding admits nothing.
    for k in sorted(admit):
        v = admit[k]
        if not isinstance(v, str) or not SHA256_RX.match(v):
            return ["the settlement admission for %s carries %r instead of an exact "
                    "64-lowercase-hex digest — a null is not a digest, a name is not a binding, "
                    "and nothing was opened or hashed" % (k, v)]
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        return ["no package stands at %s" % root]
    if art._is_link_like(pathlib.Path(root)):
        return ["the package root is link-backed — never followed"]
    # LINK BEFORE READ, LITERALLY: this returns, it does not annotate and continue.
    linked = _link_sweep(root)
    if linked:
        return [linked]

    allowed = {wig.MD_NAME.replace("\\", "/"), wig.HTML_NAME.replace("\\", "/"),
               wig.PDF_NAME.replace("\\", "/")}
    for rel in (wig.FROZEN_PLAN_REL, wig.FROZEN_APPROVAL_REL, wig.GUIDE_RECORD_REL,
                wig.PROJECTION_REL, wig.EVIDENCE_REL, wig.RECEIPT_REL, wig.REPORT_REL):
        allowed.add(rel.replace("\\", "/"))
    transient = {wig.RENDER_TX_REL.replace("\\", "/"),
                 wig.DELIVERY_TX_REL.replace("\\", "/"),
                 wig.CLEANUP_TX_REL.replace("\\", "/"),
                 wig.PREVIOUS_PREVIEW_REL.replace("\\", "/"),
                 wig.STAGED_PREVIEW_REL.replace("\\", "/"),
                 wig.STAGED_EVIDENCE_REL.replace("\\", "/")}
    marker = wig.STAGING_MARKER_REL.replace("\\", "/")
    lineage_dir = wig.RECEIPTS_DIRNAME.replace("\\", "/")
    scratch_dir = wig.RENDER_SCRATCH_REL.replace("\\", "/")

    # THE DIRECTORY TREE IS CLOSED TOO (V01-009). The membership sweep classified FILES and said
    # nothing about directories, so an unexpected directory — including an empty one, which no
    # file-level rule can ever see — passed as a closed package, and any directory nested below
    # `receipts/` could carry a receipt-shaped basename that the top-level lineage rules never
    # reached. The required structure is exactly what the canonical member paths imply.
    # REQUIRED directories are the parents every always-present member implies; the lineage
    # directory and the attempt-owned render scratch are OPTIONAL and are judged on their own terms.
    required_dirs = set()
    for rel in sorted(allowed | transient | {marker}):
        parts = rel.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            required_dirs.add("/".join(parts[:i]))
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames:
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace("\\", "/")
            if rel in required_dirs or rel == lineage_dir:
                continue
            if rel.startswith(lineage_dir + "/"):
                problems.append("the package carries a directory %s below the lineage directory — "
                                "receipts/ holds archive files directly and nothing else, and a "
                                "nested directory is exactly where a receipt-shaped name hides "
                                "from every top-level lineage rule" % rel)
                continue
            if rel.startswith(scratch_dir + "/"):
                continue                       # judged as one unit at its root, immediately below
            if rel == scratch_dir:
                problems.append("attempt-owned private render scratch stands at %s — render "
                                "scratch is a DIRECTORY governed by rendering-phase recovery and "
                                "is never an admitted member of a closed package; a verifying "
                                "pass refuses to call the tree closed around private render bytes "
                                "that no settled act explains, and an EMPTY scratch directory is "
                                "invisible to every file-level rule" % rel)
                continue
            problems.append("the package carries the unaccounted directory %s — an unexplained "
                            "directory is a refusal, not a tolerated extra, and an EMPTY one is "
                            "invisible to every file-level rule" % rel)
    for rel in sorted(required_dirs):
        if not os.path.isdir(os.path.join(root, *rel.split("/"))):
            problems.append("the package is missing the required directory %s" % rel)

    for dirpath, dirnames, filenames in os.walk(root):
        for name in filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace("\\", "/")
            if rel in allowed:
                continue
            if rel == marker:
                if staging or rel in admit:
                    continue
                problems.append("a staging marker stands inside a promoted package — promotion "
                                "removes it, and its presence is unsettled state")
                continue
            if rel in transient:
                if rel in admit:
                    continue
                problems.append("the transient file %s stands in the package — an interrupted act "
                                "is settled by the kernel, and a verifying pass refuses to call the "
                                "tree closed around it" % rel)
                continue
            if rel.startswith(lineage_dir + "/"):
                # DIRECT CHILDREN ONLY. `receipts/nested/receipt-000-abc.yml` used to satisfy this
                # basename test and then escape every later lineage rule, which only ever listed
                # the top level. The archives themselves are judged by the ONE lineage authority
                # in the runtime-records checker, below.
                if os.path.dirname(rel) != lineage_dir:
                    problems.append("the lineage file %s is not a direct child of %s — an archive "
                                    "nested below the receipts directory is refused, never "
                                    "validated in place" % (rel, lineage_dir))
                continue
            if rel == scratch_dir or rel.startswith(scratch_dir + "/"):
                problems.append("attempt-owned render scratch stands at %s — render scratch is "
                                "never an admitted member of a closed package; a verifying pass "
                                "refuses to call the tree closed around private render bytes that "
                                "no settled act explains" % rel)
                continue
            problems.append("the package carries the unaccounted file %s — an unexplained file is "
                            "a refusal, not a tolerated extra" % rel)

    # EXACT MEMBERSHIP RUNS BOTH WAYS (V01-008). The sweep above proves nothing UNACCOUNTED
    # stands; it never proved nothing was ABSENT, so a package missing its run report — a
    # member no digest in GOVERNED_RELS, no receipt binding, and no bracket binding covers —
    # was called closed. `allowed` is exactly the set every staged package writes, so its
    # members are required, not merely permitted.
    for rel in sorted(allowed):
        if not os.path.isfile(os.path.join(root, *rel.split("/"))):
            problems.append("the package is missing the required member %s — exact membership is "
                            "both directions: nothing unaccounted stands, and nothing declared is "
                            "absent" % rel)

    # THE ADMITTED MEMBERS, RE-BOUND. A settlement admission names an exact object and, where
    # the record that explains it binds a digest, that exact digest. A named member that does
    # not stand, or that stands with other bytes, refuses here rather than being tolerated by
    # the walk above.
    for rel, want in sorted(admit.items(), key=lambda kv: kv[0]):
        p = os.path.join(root, *rel.split("/"))
        # DIRECT, REGULAR, NON-LINK — classified per member even though the fail-fast sweep above
        # already refused a link-backed tree, so this loop's own obligations hold on their own.
        if art._is_link_like(pathlib.Path(p)):
            problems.append("the admitted member %s is link-backed — it is never followed, "
                            "opened, or hashed" % rel)
            continue
        if not os.path.isfile(p):
            problems.append("the settlement admission names %s, which does not stand in the "
                            "package — an admission is a claim about the world, never a licence "
                            "to skip a check" % rel)
            continue
        actual = wig._sha256_file(p)
        if actual != want:
            problems.append("the temporarily admitted member %s hashes to %s.. and the record that "
                            "explains it binds %s.. — an admitted member is digest-bound, never "
                            "tolerated by name" % (rel, actual[:12], str(want)[:12]))

    plan = _load(os.path.join(root, wig.FROZEN_PLAN_REL), "the frozen plan", problems)
    approval = _load(os.path.join(root, wig.FROZEN_APPROVAL_REL), "the frozen approval", problems)
    doc = _load(os.path.join(root, wig.GUIDE_RECORD_REL), "the guide record", problems)
    receipt = _load(os.path.join(root, wig.RECEIPT_REL), "the receipt", problems)
    evidence = _load(os.path.join(root, wig.EVIDENCE_REL), "the render evidence", problems)
    if None in (plan, approval, doc, receipt, evidence):
        return problems

    for e in appr_check.validate_approval(approval):
        problems.append("frozen approval: %s" % e)

    # the PINNED PROFILE is the document-shape authority: resolve it from the frozen plan's pin
    # (repo-relative path under template_profiles/, digest-verified) and validate everything under it
    # THE PIN GATE IS THE SHARED INVARIANT (V01-006). This site was the weakest of the three:
    # `rel.startswith("template_profiles/")` admitted `template_profiles/../../../../Windows/win.ini`,
    # which was then joined, stat'ed, READ AND HASHED, and — even on a digest mismatch — parsed and
    # RETURNED as the live authority. It now runs exactly the same resolver the kernel runs, which
    # refuses lexically before any filesystem call and refuses containment before any read.
    def _resolve_pin(key, checker, what):
        pin = plan.get(key) or {}
        record, pin_problems = profile_check.load_pinned_record(
            pin, ROOT, PIN_KINDS[key], "the frozen plan's %s pin" % what)
        for e in pin_problems:
            problems.append("the frozen plan's %s pin does not resolve safely: %s" % (what, e))
        if record is None:
            return None
        for e in checker.validate_record(record):
            problems.append("pinned %s: %s" % (what, e))
        return record

    profile = _resolve_pin("profile", profile_check, "content profile")
    print_profile = _resolve_pin("print_profile", print_check, "print profile")
    if profile is None or print_profile is None:
        return problems

    # THE FROZEN PLAN IS VALIDATED UNDER ITS OWN PINNED CONTROL AUTHORITY (V01-005). Validating it
    # BEFORE the pinned profile was resolved meant nothing inside a produced package measured
    # control-ref membership, the selection-scope chain, or the typed values `carried_decisions`
    # copied verbatim out of the instructor-input record — and this function is precisely what
    # _recognize_prior, _package_is_complete, and every settlement conclusion rest on. Stated
    # honestly: a tampered frozen plan was already caught by the plan-digest comparison below, so
    # this was a declared-surface and defence-in-depth defect rather than an exploitable one.
    controls, control_problems = input_check.normalize_controls(profile)
    kinds, kind_problems = input_check.normalize_decision_kinds(profile)
    for e in kind_problems:
        problems.append("the pinned content profile's decision-kind declarations: %s" % e)
    for e in control_problems:
        problems.append("the pinned content profile's control declarations: %s" % e)
    for e in plan_check.validate_record(plan, resolved=True, controls=controls, kinds=kinds):
        problems.append("frozen plan: %s" % e)
    digest = wig.plan_digest(plan)
    if approval.get("plan_digest") != digest:
        problems.append("the frozen approval binds plan digest %s.. and the frozen plan digests to "
                        "%s.. — the package's own records disagree"
                        % (str(approval.get("plan_digest"))[:12], digest[:12]))
    if expected_target is not None and str(approval.get("target_root")) != str(expected_target):
        problems.append("the frozen approval binds target %r, not %r — one approval, one target"
                        % (approval.get("target_root"), expected_target))

    # LINEAGE NUMBERING (V01-005), with its limit stated rather than overclaimed. The archives were
    # bound for CONTENT — each must hash to a receipt an earlier produced event recorded — but
    # nothing bound their NUMBERING, so an archive numbered at or beyond the package's own revision
    # asserted a predecessor that cannot exist, and a duplicate number asserted two.
    #
    # WHAT IS NOT CLAIMED, deliberately: lineage COMPLETENESS. A package at revision_seq N is not
    # required to carry archives 000..N-1, because EXACT RECOVERY legitimately reconstructs a lost
    # tree from its bound governed bytes and those historical archives are not among them — they
    # are not in GOVERNED_RELS, and widening it would change every existing governed digest and
    # break the very recovery it would be trying to protect. So a deleted archive remains invisible
    # to this check; the contract and the model say so in those words rather than calling this
    # "preserved revision lineage" and leaving a reader to assume more.
    # (lineage numbering moved to the ONE authority in check_weekly_instructor_guide_runtime_records)

    projection_record = None
    proj_decl = ((plan.get("sources") or {}).get("assessment_projection") or {})
    proj_path = os.path.join(root, wig.PROJECTION_REL)
    if proj_decl.get("status") == "available":
        with open(proj_path, "rb") as fh:
            actual = wig._sha256_bytes(fh.read())
        if actual != proj_decl.get("sha256"):
            problems.append("the frozen projection copy does not hash to the plan's bound digest — "
                            "a foreign projection stands where the bound one should")
        projection_record = _load(proj_path, "the frozen projection", problems)
        if projection_record is not None:
            for e in proj_check.validate_record(projection_record):
                problems.append("frozen projection: %s" % e)
    else:
        status = _load(proj_path, "the projection status record", problems)
        if status is not None:
            if status.get("schema_type") != wig.PROJECTION_SCHEMA + "_status" or \
                    status.get("status") != proj_decl.get("status") or \
                    str(status.get("reason")) != str(proj_decl.get("reason")):
                problems.append("the projection status record does not restate the plan's honest "
                                "declaration — absence is recorded exactly, never adjusted")

    plan_view = dict(plan)
    plan_view["_expected_digest"] = digest
    tokens = set()
    for dec in plan.get("instructor_decisions") or []:
        name = str(dec.get("decided_by") or "")
        if name.strip():
            tokens.add(name.strip())
            tokens.update(w for w in name.split() if len(w) >= 3)
    name = str(approval.get("approved_by") or "")
    if name.strip():
        tokens.add(name.strip())
        tokens.update(w for w in name.split() if len(w) >= 3)
    for e in doc_check.validate_record(doc, profile, print_profile=print_profile, plan=plan_view,
                                       projection=projection_record,
                                       person_tokens=tuple(sorted(tokens))):
        problems.append("guide record: %s" % e)
    if doc.get("plan_digest") != digest:
        problems.append("the guide record binds plan digest %s.. and the frozen plan digests to "
                        "%s.." % (str(doc.get("plan_digest"))[:12], digest[:12]))

    md_path = os.path.join(root, wig.MD_NAME)
    try:
        with open(md_path, encoding="utf-8") as fh:
            md = fh.read()
    except OSError as e:
        problems.append("the guide markdown is unreadable: %s" % e)
        md = None
    if md is not None:
        expected_md = wig.compose_markdown(doc, profile, plan=plan)
        if md != expected_md:
            problems.append("the guide markdown does not equal the deterministic recomposition of "
                            "the guide record — the page a colleague reads must be exactly the "
                            "checked record's projection")
        for e in doc_check.validate_rendered(doc, profile, md, plan=plan):
            problems.append("rendered guide: %s" % e)
        allowed_persons = doc_check.allowed_person_tokens_for(plan)
        for p in screens.printed_document_problems(
                [("the guide markdown", md)], person_tokens=tuple(sorted(tokens)),
                allowed_person_tokens=allowed_persons):
            problems.append("CLEAN OUTPUT: %s" % p)

    html_path = os.path.join(root, wig.HTML_NAME)
    try:
        with open(html_path, encoding="utf-8") as fh:
            html = fh.read()
    except OSError as e:
        problems.append("the composed HTML is unreadable: %s" % e)
        html = None
    if html is not None:
        # RECOMPOSED WITH THE COMPOSER THE RECEIPT NAMES (CURR-HARNESS-V1-AUDIT-FIX-001): a receipt written before
        # composer revision 2 carries no `composer_revision` and is revision 1, so a package produced then still
        # verifies byte for byte. A value outside the known revisions is refused by the receipt check below and
        # is never composed with.
        revision = receipt.get(rr_check.COMPOSER_REVISION_KEY, 1)
        if isinstance(revision, bool) or revision not in rr_check.COMPOSER_REVISIONS:
            expected_html = None
        else:
            expected_html = wig.compose_html(doc, profile, print_profile, plan=plan,
                                             composer_revision=revision)
        if expected_html is not None and html != expected_html:
            problems.append("the composed HTML does not equal the deterministic recomposition of "
                            "the guide record — Markdown, HTML, and PDF are composed from ONE "
                            "canonical record and are never separately maintained")
        for needle in ("http://", "https://", "<script", "@import", "src=", "url("):
            if needle in html.lower():
                problems.append("the composed HTML carries an external or active dependency (%r) — "
                                "no external font, image, script, stylesheet, or network reference "
                                "is admitted" % needle)
        if receipt.get("html_sha256") != wig._sha256_bytes(html.encode("utf-8")):
            problems.append("the receipt's HTML binding does not match the standing HTML")

    # THE RUN REPORT IS RECOMPOSED, not merely counted (V01-009). Section 10 of OPERATING_RULES
    # obliges it to separate changed files, unresolved issues, warnings, gates, and human-reserved
    # decisions; before this, presence was the only thing anything checked.
    report_path = os.path.join(root, wig.REPORT_REL)
    try:
        with open(report_path, encoding="utf-8") as fh:
            report = fh.read()
    except OSError as e:
        problems.append("the run report is unreadable: %s" % e)
        report = None
    if report is not None:
        # TWO EXACT COMPOSITIONS AND NOTHING BETWEEN THEM
        # (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002). CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001
        # revised the NOT-checked line, so a timing package produced before it failed here on that
        # one line alone. The whole report, read exactly as before, must equal the current
        # composition of these frozen records or, failing that, the one earlier composition of the
        # SAME records — never a mixture, a prefix, or a normalized form. It recognizes a wording,
        # not a producer: every other check in this function still runs on the record itself.
        if report != wig.compose_run_report(doc, plan, receipt, profile) and \
                report != wig.compose_legacy_run_report(doc, plan, receipt, profile):
            problems.append("the run report does not equal the deterministic recomposition of the "
                            "frozen plan, guide record, and receipt — a run report is a governed "
                            "projection of the records, never free text, so an edited heading, an "
                            "omitted section, a changed warning, a falsified `None`, or an altered "
                            "human-reserved statement is a refusal")

    for e in rr_check.validate_receipt(receipt, expected_target=expected_target):
        problems.append(e)
    if receipt.get("approval_id") != approval.get("approval_id"):
        problems.append("the receipt names approval %r, not the frozen approval's %r"
                        % (receipt.get("approval_id"), approval.get("approval_id")))
    if receipt.get("plan_digest") != digest:
        problems.append("the receipt binds plan digest %s.., not the frozen plan's %s.."
                        % (str(receipt.get("plan_digest"))[:12], digest[:12]))
    governed = wig._governed_digest(root)
    if receipt.get("governed_digest") != governed:
        problems.append("the recomputed governed digest %s.. does not equal the receipt's %s.. — an "
                        "edited governed input or an edited receipt, and neither is repaired"
                        % (governed[:12], str(receipt.get("governed_digest"))[:12]))
    if md is not None and receipt.get("markdown_sha256") != wig._sha256_bytes(md.encode("utf-8")):
        problems.append("the receipt's markdown binding does not match the standing markdown")

    for e in rr_check.validate_evidence(evidence):
        problems.append(e)
    pdf_path = os.path.join(root, wig.PDF_NAME)
    if not os.path.isfile(pdf_path):
        problems.append("the review PDF is missing")
    else:
        # PDF integrity is MANDATORY whether or not the recorded production was reproducible:
        # reproducibility controls expectations for a rebuilt preview, never verification of the
        # stored one.
        actual_pdf = wig._sha256_file(pdf_path)
        if evidence.get("pdf_sha256") != actual_pdf:
            problems.append("the render evidence does not bind the standing preview — a preview "
                            "mutated outside the lifecycle is refused for human inspection")
        if staging and receipt.get("pdf_sha256") != actual_pdf:
            problems.append("at staging the receipt and the preview must describe one render result")

    # ONE LINEAGE AUTHORITY (V01-009; sole since V01-010). Name, content digest, receipt shape,
    # approval identity, plan digest, course-target identity, filename-to-revision_seq agreement,
    # numbering, digest uniqueness, and — wherever attempt history is available — attribution to a
    # produced event STRICTLY EARLIER than the standing receipt's own. The standing digest is
    # supplied only when it resolves in the supplied history: settlement validates freshly
    # promoted trees whose terminal does not exist yet BY CONSTRUCTION, and for those every
    # recorded event is necessarily earlier, so recorded-only attribution is exact rather than
    # weakened. Completeness stays deliberately unclaimed.
    standing_sha = wig._sha256_file(os.path.join(root, wig.RECEIPT_REL))
    standing_recorded = isinstance(ledger, dict) and any(
        e.get("event") == "produced" and e.get("receipt_sha256") == standing_sha
        for e in (ledger.get("events") or []))
    for e in rr_check.validate_lineage_archives(
            os.path.join(root, wig.RECEIPTS_DIRNAME),
            approval_id=approval.get("approval_id"), plan_digest=digest,
            expected_target=receipt.get("target_root"), ledger=ledger,
            revision_seq=receipt.get("revision_seq"),
            standing_receipt_sha256=(standing_sha if standing_recorded else None)):
        problems.append(e)
    return problems


def self_test():
    import copy
    import shutil
    import stat
    import tempfile
    wig = _kernel()
    errs = []
    base = tempfile.mkdtemp(prefix="wig-package-selftest-")

    def _force(func, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except OSError:
            pass

    try:
        clean_root = os.path.join(base, "package")
        world = wig.synthetic_package_for_self_test(clean_root)
        found = validate_path(clean_root,
                              expected_target=world["approval"].get("target_root"))
        if found:
            errs.append("clean synthetic package rejected: %s" % found)

        def _fresh(name):
            root = os.path.join(base, name)
            shutil.copytree(clean_root, root)
            for dirpath, dirnames, filenames in os.walk(root):
                for n in dirnames + filenames:
                    try:
                        os.chmod(os.path.join(dirpath, n), stat.S_IWRITE)
                    except OSError:
                        pass
            return root

        cases = []

        root = _fresh("md-drift")
        with open(os.path.join(root, wig.MD_NAME), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nAn extra line nobody's record carries.\n")
        cases.append(("markdown drift", root, "deterministic recomposition"))

        root = _fresh("receipt-edit")
        p = os.path.join(root, wig.RECEIPT_REL)
        with open(p, encoding="utf-8") as fh:
            r = yaml.safe_load(fh)
        r["governed_digest"] = "0" * 64
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(yaml.safe_dump(r, sort_keys=False))
        cases.append(("edited receipt", root, "governed digest"))

        root = _fresh("unaccounted")
        with open(os.path.join(root, "stray-notes.txt"), "w", encoding="utf-8") as fh:
            fh.write("stray\n")
        cases.append(("unaccounted file", root, "unaccounted"))

        root = _fresh("pdf-swap")
        with open(os.path.join(root, wig.PDF_NAME), "wb") as fh:
            fh.write(b"%PDF-1.4 different bytes")
        cases.append(("mutated preview", root, "render evidence does not bind"))

        root = _fresh("transient")
        with open(os.path.join(root, wig.RENDER_TX_REL), "w", encoding="utf-8") as fh:
            fh.write("schema_type: %s\n" % wig.RENDER_TX_SCHEMA)
        cases.append(("transient marker", root, "transient"))

        root = _fresh("offering-leak")
        gp = os.path.join(root, wig.GUIDE_RECORD_REL)
        with open(gp, encoding="utf-8") as fh:
            doc = yaml.safe_load(fh)
        doc["roles"][0]["claims"][0]["text"] = "Meet in room B - 214 and start at 9:30."
        with open(gp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(yaml.safe_dump(doc, sort_keys=False))
        md = wig.compose_markdown(doc, world["profile"], plan=world["plan"])
        with open(os.path.join(root, wig.MD_NAME), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(md)
        html = wig.compose_html(doc, world["profile"], world["print_profile"], plan=world["plan"])
        with open(os.path.join(root, wig.HTML_NAME), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html)
        cases.append(("offering logistic in the package", root, "OFFERING BOUNDARY"))

        root = _fresh("html-drift")
        with open(os.path.join(root, wig.HTML_NAME), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n<!-- an edit nobody's record carries -->\n")
        cases.append(("composed HTML drift", root, "deterministic recomposition of the guide "
                                                   "record"))

        root = _fresh("external-asset")
        p = os.path.join(root, wig.HTML_NAME)
        with open(p, encoding="utf-8") as fh:
            html = fh.read()
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(html.replace("</head>", '<script src="https://cdn.example/x.js"></script></head>'))
        cases.append(("external dependency in the composed HTML", root, "external or active "
                                                                        "dependency"))

        # EXACT MEMBERSHIP IN THE ABSENT DIRECTION (V01-008). The run report is bound by no
        # governed digest, no receipt field, and no bracket field, so before this check its
        # deletion was invisible to every pass in the kernel.
        root = _fresh("missing-report")
        os.chmod(os.path.join(root, wig.REPORT_REL), stat.S_IWRITE)
        os.unlink(os.path.join(root, wig.REPORT_REL))
        cases.append(("a missing required member", root, "missing the required member"))

        # THE WHOLE REPORT IS COMPARED (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002): admitting a
        # second exact composition must not loosen the comparison of every other byte — a warning,
        # a gate, a reserved decision, one line fewer or more, or one trailing space refuses.
        with open(os.path.join(clean_root, wig.REPORT_REL), encoding="utf-8") as fh:
            clean_report = fh.read()
        for tag, name, edited in (
                ("report-warning", "a changed warning in the run report",
                 clean_report.replace("record_only claim(s) are kept",
                                      "record_only claim(s) were kept")),
                ("report-gate", "a changed gate in the run report",
                 clean_report.replace("Evidence, not certification", "Evidence and certification")),
                ("report-reserved", "a changed human-reserved decision in the run report",
                 clean_report.replace("was not pedagogical acceptance",
                                      "was pedagogical acceptance")),
                ("report-line-missing", "a run report missing its gates statement",
                 "".join(ln for ln in clean_report.splitlines(True)
                         if not ln.startswith("- The declared checks were discharged"))),
                ("report-line-extra", "a run report carrying one extra line",
                 clean_report + "- An extra line nobody's record carries.\n"),
                ("report-trailing-space", "a run report with one trailing space",
                 clean_report.replace("## Gates\n", "## Gates \n"))):
            if edited == clean_report:
                errs.append("the report mutation %r changed nothing" % name)
                continue
            root = _fresh(tag)
            with open(os.path.join(root, wig.REPORT_REL), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(edited)
            cases.append((name, root, "run report does not equal the deterministic recomposition"))

        for name, root, needle in cases:
            found = validate_path(root)
            if not found:
                errs.append("mutation not caught: %s" % name)
            elif not any(needle in e for e in found):
                errs.append("mutation %s refused for the wrong reason: expected %r in %r"
                            % (name, needle, found[:3]))

        # ---- the two report compositions (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002) ----------
        # The earlier sentence, pinned: this is the line compose_run_report wrote from
        # CURR-ASSESSMENT-GUIDE-METADATA-V01-003 (7eb8cc0) through canonical main eaede8f.
        if wig.LEGACY_NOT_CHECKED_PACING_LINE != (
                "- Displayed pacing, %s: NOT checked — no class time is set aside for graded work "
                "at this meeting, so there is no authoritative allocation to check its timed prose "
                "against."):
            errs.append("the pinned earlier NOT-checked sentence changed")
        profile, s_plan, s_receipt = world["profile"], world["plan"], world["receipt"]
        # a record without a timing block has ONE composition: the earlier wording is inert on it
        if wig.compose_legacy_run_report(world["doc"], s_plan, s_receipt, profile) != \
                wig.compose_run_report(world["doc"], s_plan, s_receipt, profile):
            errs.append("the earlier composition differs on a record without a timing block")
        # a TIMED record (the document checker's own week-5 allocations over the committed export):
        # the two compositions differ at every meeting without a time plan and at no other line
        with open(os.path.join(wig.FIXTURES, "projections", "projection.week05.export.clean.yml"),
                  encoding="utf-8") as fh:
            export = yaml.safe_load(fh)
        allocations = [{"assessment_ref": "exit-tickets-w05-mon", "meeting_scope": "monday",
                        "sitting_minutes": 10, "transition_minutes": 2},
                       {"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
                        "sitting_minutes": 15, "transition_minutes": 3}]
        timed = wig.synthetic_clean_document()
        timed[plan_check.TIMING_DERIVED_KEY] = plan_check.derive_meeting_time_plans(
            allocations, export, wig.synthetic_clean_plan_for_document().get("meeting_instances"))
        two = copy.deepcopy(timed)
        two[plan_check.TIMING_DERIVED_KEY] = [tp for tp in timed[plan_check.TIMING_DERIVED_KEY]
                                             if tp.get("scope_id") != "monday"]
        for label, record, want_labels in (("one meeting without a time plan", timed, ["Wednesday"]),
                                           ("two meetings without a time plan", two,
                                            ["Monday", "Wednesday"])):
            unplanned = [v.get("label") for v in doc_check.flow_timing_verdicts(record, profile)
                         if v.get("status") == "not_checked"]
            if unplanned != want_labels:
                errs.append("%s: the fixture reads %s NOT checked, not %s" % (label, unplanned,
                                                                             want_labels))
                continue
            current = wig.compose_run_report(record, s_plan, s_receipt, profile)
            earlier = wig.compose_legacy_run_report(record, s_plan, s_receipt, profile)
            cur, old = current.split("\n"), earlier.split("\n")
            changed = [i for i in range(min(len(cur), len(old))) if cur[i] != old[i]]
            if len(cur) != len(old) or [old[i] for i in changed] != \
                    [wig.LEGACY_NOT_CHECKED_PACING_LINE % u for u in unplanned]:
                errs.append("%s: the earlier composition is not the current one with exactly its "
                            "NOT-checked lines in the earlier wording" % label)
                continue
            if len(changed) > 1:
                # NEVER A MIXTURE: one meeting in each wording is neither supported composition
                for keep_current in changed:
                    mixed = list(old)
                    mixed[keep_current] = cur[keep_current]
                    if "\n".join(mixed) in (current, earlier):
                        errs.append("%s: a report mixing the two wordings equals a supported "
                                    "composition" % label)

        # ---- the settlement admission set itself ---------------------------------------------
        # An admission is a claim, and each of its three failure modes is exercised: a named
        # member that does not stand, a named member carrying other bytes, and the positive
        # case where the digest the caller proved is the digest the file carries.
        bracket_root = _fresh("admitted-bracket")
        bracket_rel = wig.DELIVERY_TX_REL.replace("\\", "/")
        bracket_path = os.path.join(bracket_root, wig.DELIVERY_TX_REL)
        os.makedirs(os.path.dirname(bracket_path), exist_ok=True)
        with open(bracket_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("schema_type: %s\n" % wig.DELIVERY_TX_SCHEMA)
        bracket_sha = wig._sha256_file(bracket_path)

        found = validate_path(bracket_root)
        if not any("transient file" in e for e in found):
            errs.append("an UNADMITTED bracket was not refused by an ordinary pass: %s" % found[:3])

        found = validate_path(bracket_root, admit={bracket_rel: bracket_sha})
        if found:
            errs.append("a correctly digest-bound admitted bracket was refused: %s" % found[:3])

        found = validate_path(bracket_root, admit={bracket_rel: "0" * 64})
        if not any("digest-bound, never tolerated by name" in e for e in found):
            errs.append("an admitted bracket carrying other bytes was not refused: %s" % found[:3])

        found = validate_path(clean_root, admit={bracket_rel: None})
        if not any("a null is not a digest" in e for e in found):
            errs.append("a NULL admission was not refused by the value grammar: %s" % found[:3])
        found = validate_path(bracket_root, admit={bracket_rel: None})
        if not any("a null is not a digest" in e for e in found):
            errs.append("a null admission for a STANDING transient was not refused: %s" % found[:3])
        found = validate_path(bracket_root, admit={bracket_rel: bracket_sha.upper()})
        if not any("a null is not a digest" in e for e in found):
            errs.append("an UPPERCASE admission digest was not refused: %s" % found[:3])
        found = validate_path(clean_root, admit={bracket_rel: "a" * 64})
        if not any("does not stand in the package" in e for e in found):
            errs.append("an admission naming an absent member was not refused: %s" % found[:3])
    finally:
        shutil.rmtree(base, onerror=_force)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a produced Weekly Instructor Guide package root")
    parser.add_argument("--target", help="the approved target root the package must bind")
    parser.add_argument("--staging", action="store_true",
                        help="validate a staging tree (its ownership marker is expected)")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_package self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path, expected_target=args.target, staging=args.staging)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
