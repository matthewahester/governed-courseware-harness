#!/usr/bin/env python3
"""Command surface for the bounded v3 Authoring runtime (not Polish)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import yaml

import _authoring_runtime as runtime
import _course_draft as draft
import _course_production as production
import _instructor_guide_program as program
import _weekly_instructor_guide as guide


def parser():
    ap = argparse.ArgumentParser(
        prog="authoring_cli",
        description="Bounded v3 Authoring runtime for structured diagnosis and local draft candidates.",
    )
    sub = ap.add_subparsers(dest="command", required=True)
    execute = sub.add_parser(
        "execute",
        help="Generate bounded Authoring records or a local draft course candidate below an explicit target root.",
    )
    execute.add_argument("--request", required=True, help="request path relative to --input-root")
    execute.add_argument("--input-root", required=True)
    execute.add_argument("--target-root", required=True)
    execute.add_argument("--dry-run", action="store_true")
    execute.add_argument("--json", action="store_true")
    produce = sub.add_parser(
        "produce",
        help="LEGACY grant-bound path, retained for synthetic regression fixtures and history only; "
             "the normal course path is draft-plan / draft-approve / draft-produce. Requires "
             "--legacy-synthetic-fixture.",
    )
    produce.add_argument("--request", required=True, help="request path relative to --input-root")
    produce.add_argument("--input-root", required=True)
    produce.add_argument("--grant", required=True, help="a course_production_grant YAML file")
    produce.add_argument("--legacy-synthetic-fixture", action="store_true",
                         help="an explicit OPERATOR ACKNOWLEDGMENT that this run deliberately "
                              "exercises the legacy grant machinery outside the normal Course Draft "
                              "route; it protects ordinary routing only and verifies NOTHING about "
                              "the supplied request or grant bytes")
    produce.add_argument("--dry-run", action="store_true")
    produce.add_argument("--json", action="store_true")
    offering_check = sub.add_parser(
        "offering-check",
        help="Check one saved syllabus reading (a course offering interpretation record) and say whether the "
             "ordinary Course Draft route admits it. Writes nothing.",
    )
    offering_check.add_argument("--record", required=True, help="the record path relative to --input-root")
    offering_check.add_argument("--input-root", required=True)
    offering_check.add_argument("--json", action="store_true")
    offering_request = sub.add_parser(
        "offering-plan-request",
        help="Derive the complete Course draft plan request from one saved syllabus reading, its chosen starting "
             "configuration, and this run's choices; write it beside the reading for draft-plan, or refuse with "
             "what is still open.",
    )
    offering_request.add_argument("--record", required=True, help="the record path relative to --input-root")
    offering_request.add_argument("--run-choices", required=True,
                                  help="the run choices (plan id, target, per-lab fields) relative to --input-root")
    offering_request.add_argument("--input-root", required=True)
    offering_request.add_argument("--json", action="store_true")
    draft_plan = sub.add_parser(
        "draft-plan",
        help="Resolve a syllabus-derived Course draft plan and emit its plain-language approval summary.",
    )
    draft_plan.add_argument("--plan", required=True, help="plan path relative to --input-root")
    draft_plan.add_argument("--input-root", required=True)
    draft_plan.add_argument("--json", action="store_true")
    draft_approve = sub.add_parser(
        "draft-approve",
        help="Record an approval a human has already given for one resolved Course draft plan; "
             "records a decision, never makes one.",
    )
    draft_approve.add_argument("--plan", required=True,
                               help="the digest-scoped resolved plan path relative to --input-root")
    draft_approve.add_argument("--input-root", required=True)
    draft_approve.add_argument("--approved-by", required=True,
                               help="the human who decided (never a machine, model, or session)")
    draft_approve.add_argument("--response", required=True,
                               help="the decision to record; anything but 'approved' records nothing")
    draft_approve.add_argument("--approved-on", default=None,
                               help="YYYY-MM-DD the human decided (default: today)")
    draft_approve.add_argument("--recorded-by", default=None,
                               help="the interface/session writing the record (never the approver)")
    draft_approve.add_argument("--verbatim", default=None,
                               help="the human's verbatim wording, kept alongside the recorded response")
    draft_approve.add_argument("--json", action="store_true")
    draft_produce = sub.add_parser(
        "draft-produce",
        help="Create the approved local Course draft and its local preview; local draft only. A target already holding another approval's draft REFUSES: same-target material-plan succession is not implemented, and nothing here deletes or overwrites a governed tree.",
    )
    draft_produce.add_argument("--plan", required=True, help="resolved plan path relative to --input-root")
    draft_produce.add_argument("--approval", required=True, help="approval path relative to --input-root")
    draft_produce.add_argument("--bundle", required=True, help="bundle manifest path relative to --input-root")
    draft_produce.add_argument("--input-root", required=True)
    draft_produce.add_argument("--json", action="store_true")
    draft_revise = sub.add_parser(
        "draft-revise",
        help="Swap a complete revised bundle into a produced Course draft under its UNCHANGED "
             "approved plan. A material plan change refuses and takes a fresh approval, which this "
             "kernel can currently create only at a NEW target: superseding an existing draft at the "
             "same target is not implemented.",
    )
    draft_revise.add_argument("--plan", required=True, help="resolved plan path relative to --input-root")
    draft_revise.add_argument("--approval", required=True, help="approval path relative to --input-root")
    draft_revise.add_argument("--bundle", required=True,
                              help="the REVISED bundle manifest path relative to --input-root")
    draft_revise.add_argument("--input-root", required=True)
    draft_revise.add_argument("--json", action="store_true")
    draft_render = sub.add_parser(
        "draft-render",
        help="Re-render a produced Course draft's local preview under its LIVE approval; never "
             "deploys or publishes.",
    )
    draft_render.add_argument("--course-root", required=True)
    draft_render.add_argument("--input-root", required=True,
                              help="the session input root holding the recorded approval")
    draft_render.add_argument("--approval", required=True,
                              help="the recorded approval path relative to --input-root; the LIVE "
                                   "record is re-verified (including revocation) before rendering")
    draft_render.add_argument("--json", action="store_true")
    # --- Weekly Instructor Guide (V01-019: the SELECTED normal private authoring path) ------------
    # Five EXPLICIT subcommands. An operator selects one deliberately: there is no intent routing
    # anywhere in v3, nothing here infers which path a request wants, no command records an
    # approval on its own, and no command produces as a side effect of planning. The ordering below
    # is presentation only.
    wg_plan = sub.add_parser(
        "weekly-guide-plan",
        help="Resolve one offering-bound Weekly Instructor Guide plan for one instructional week "
             "and emit its plain-language approval summary. Omit both profile pins to inherit the "
             "standing content and print profiles from the current default epoch, or name that "
             "exact pair; naming one and not the other refuses.",
    )
    wg_plan.add_argument("--plan", required=True, help="plan path relative to --input-root (an absolute path is used as given)")
    wg_plan.add_argument("--input-root", required=True)
    wg_plan.add_argument("--json", action="store_true")
    wg_approve = sub.add_parser(
        "weekly-guide-approve",
        help="Record an approval a named human has ALREADY given for one resolved Weekly "
             "Instructor Guide plan; records a decision, never makes one. Anything but the exact "
             "affirmative records nothing.",
    )
    wg_approve.add_argument("--plan", required=True,
                            help="the digest-scoped resolved plan path relative to --input-root (an absolute path is used as given)")
    wg_approve.add_argument("--input-root", required=True)
    wg_approve.add_argument("--approved-by", required=True,
                            help="the human who decided (never a machine, model, or session)")
    wg_approve.add_argument("--response", required=True,
                            help="the decision to record; anything but the exact affirmative "
                                 "records nothing")
    wg_approve.add_argument("--approved-on", default=None,
                            help="YYYY-MM-DD the human decided (default: today)")
    wg_approve.add_argument("--recorded-by", default=None,
                            help="the interface/session writing the record (never the approver)")
    wg_approve.add_argument("--verbatim", default=None,
                            help="the human's verbatim wording, kept beside the recorded response")
    wg_approve.add_argument("--json", action="store_true")
    wg_produce = sub.add_parser(
        "weekly-guide-produce",
        help="Create the approved private Weekly Instructor Guide and deliver its clean teacher "
             "PDF. Private only: no publication, deployment, LMS write, or release.",
    )
    wg_produce.add_argument("--plan", required=True,
                            help="resolved plan path relative to --input-root (an absolute path is used as given)")
    wg_produce.add_argument("--approval", required=True,
                            help="approval path relative to --input-root (an absolute path is used as given)")
    wg_produce.add_argument("--document", required=True,
                            help="the model-drafted guide document record, relative to --input-root (an absolute path is used as given)")
    wg_produce.add_argument("--input-root", required=True)
    wg_produce.add_argument("--json", action="store_true")
    wg_revise = sub.add_parser(
        "weekly-guide-revise",
        help="Swap a revised guide document into a produced Weekly Instructor Guide under its "
             "UNCHANGED approved plan and approval. A material plan change refuses as MATERIAL "
             "DRIFT and takes a revised plan and a fresh approval.",
    )
    wg_revise.add_argument("--plan", required=True, help="resolved plan path relative to --input-root (an absolute path is used as given)")
    wg_revise.add_argument("--approval", required=True, help="approval path relative to --input-root (an absolute path is used as given)")
    wg_revise.add_argument("--document", required=True,
                           help="the REVISED guide document record, relative to --input-root (an absolute path is used as given)")
    wg_revise.add_argument("--input-root", required=True)
    wg_revise.add_argument("--json", action="store_true")
    wg_render = sub.add_parser(
        "weekly-guide-render",
        help="Re-render a produced Weekly Instructor Guide's review PDF and replace the delivered "
             "clean PDF under its LIVE unchanged approval. Render evidence changes; the approved "
             "guide record and its composition do not.",
    )
    wg_render.add_argument("--plan", required=True, help="resolved plan path relative to --input-root (an absolute path is used as given)")
    wg_render.add_argument("--approval", required=True, help="approval path relative to --input-root (an absolute path is used as given)")
    wg_render.add_argument("--input-root", required=True)
    wg_render.add_argument("--json", action="store_true")
    # (CURR-HARNESS-V1-AUDIT-FIX-001) a dry run of the document check, beside the five lifecycle commands: it
    # records, produces, and writes nothing, so it adds no authority to the weekly path
    wg_check = sub.add_parser(
        "weekly-guide-document-check",
        help="Check one guide document record against its resolved plan exactly as weekly-guide-produce "
             "would, and print every problem. Writes nothing: no approval, ledger, staging, or package.",
    )
    wg_check.add_argument("--plan", required=True,
                          help="the resolved plan path (the one the approval names) relative to --input-root (an absolute path is used as given)")
    wg_check.add_argument("--document", required=True,
                          help="the guide document record to check, relative to --input-root (an absolute path is used as given)")
    wg_check.add_argument("--input-root", required=True)
    wg_check.add_argument("--json", action="store_true")
    # --- Instructor Guide Program (owner-selected whole-course private orchestration) --------------
    # Three explicit commands, exactly as the runbook specifies. Planning never approves or produces;
    # approval records a decision already made; production requires both exact records.
    program_plan = sub.add_parser(
        "weekly-guide-program-plan",
        help="Resolve one complete offering-bound Instructor Guide Program plan and emit its one "
             "plain-language approval question. Planning writes no course output.",
    )
    program_plan.add_argument("--plan", required=True, help="program plan path relative to --input-root (an absolute path is used as given)")
    program_plan.add_argument("--input-root", required=True)
    program_plan.add_argument("--json", action="store_true")
    program_approve = sub.add_parser(
        "weekly-guide-program-approve",
        help="Record an approval a named human has ALREADY given for one resolved Program plan; "
             "records a decision, never makes one.",
    )
    program_approve.add_argument("--plan", required=True,
                                 help="resolved Program plan path relative to --input-root (an absolute path is used as given)")
    program_approve.add_argument("--input-root", required=True)
    program_approve.add_argument("--approved-by", required=True)
    program_approve.add_argument("--response", required=True)
    program_approve.add_argument("--approved-on", default=None)
    program_approve.add_argument("--recorded-by", default=None)
    program_approve.add_argument("--verbatim", default=None)
    program_approve.add_argument("--json", action="store_true")
    program_produce = sub.add_parser(
        "weekly-guide-program-produce",
        help="Create the approved private weekly guides through the Weekly Instructor Guide kernel "
             "and the Program's parent accounting records. No publication, LMS action, or release.",
    )
    program_produce.add_argument("--plan", required=True,
                                 help="resolved Program plan path relative to --input-root (an absolute path is used as given)")
    program_produce.add_argument("--approval", required=True,
                                 help="Program approval path relative to --input-root (an absolute path is used as given)")
    program_produce.add_argument("--documents", required=True,
                                 help="Program documents manifest relative to --input-root (an absolute path is used as given)")
    program_produce.add_argument("--input-root", required=True)
    program_produce.add_argument("--json", action="store_true")
    render = sub.add_parser("render", help="Run a local Quarto draft render only; never deploy or publish.")
    render.add_argument("--source-root", required=True)
    render.add_argument("--output-root", required=True)
    render.add_argument("--code-execution", required=True, choices=("disabled", "enabled"),
                        help="must be explicit; enabled is currently refused until a sandboxed evidence workflow exists")
    render.add_argument("--execution-grant", default=None,
                        help="accepted for a future separately governed executor; does not enable code here")
    render.add_argument("--json", action="store_true")
    return ap


def _offering_input_root(input_root):
    raw = Path(input_root)
    if raw.exists() and runtime._is_link_like(raw):
        raise runtime.AuthoringRuntimeError("input_root may not be a symlink or junction")
    root = raw.resolve()
    if not root.is_dir():
        raise runtime.AuthoringRuntimeError("input_root must exist and be a directory")
    return root


def offering_check(record_rel, input_root):
    """The record check of ONE saved syllabus reading, and whether the ordinary route admits it now. Writes nothing."""
    import _course_offering_interpretation as coi
    root = _offering_input_root(input_root)
    try:
        record, sha = coi.load_bound_record(root, record_rel)
        ctx = coi.analyze(record, str(root))
    except coi.InterpretationError as exc:
        raise runtime.AuthoringRuntimeError(str(exc))
    route = {"admitted": False, "authority": None, "reason": None}
    if ctx["findings"]:
        route["reason"] = "the record has findings, and an invalid record feeds nothing"
    else:
        try:
            route.update(admitted=True, authority=coi.route_authority(record, None, ctx))
        except coi.InterpretationError as exc:
            route["reason"] = " ".join(str(exc).split())
    return {"record": record_rel, "sha256": sha, "record_id": record.get("record_id"),
            "revision": record.get("revision"), "scope": record.get("scope"),
            "grammar_version": record.get("grammar_version"), "findings": ctx["findings"],
            "valid": not ctx["findings"], "route": route}


class OfferingPlanBlocked(runtime.AuthoringRuntimeError):
    """A blocked derivation's refusal (CURR-STUDIO-SYLLABUS-START-V01-001). It is an ordinary refusal, worded as before,
    and it also carries the derivation's blockers as structured codes, {code, where}, which `--json` prints in the added
    key `blockers`, so a caller such as the Studio Authoring Bridge can name them without parsing the words."""

    def __init__(self, message, blockers):
        super().__init__(message)
        self.blockers = [{"code": str(b.get("code")), "where": str(b.get("where"))} for b in blockers]


def offering_plan_request(record_rel, choices_rel, input_root):
    """Derive ONE complete Course draft plan request from a saved reading and write it, with its private provenance,
    into the input root under the plan id (immutable: identical bytes are recognized, different bytes refuse). A
    blocked derivation refuses with what is still open and writes nothing."""
    import _course_offering_interpretation as coi
    root = _offering_input_root(input_root)
    choices_file = runtime._resolve_under(root, choices_rel, "run choices path", must_exist=True)
    try:
        with open(str(choices_file), encoding="utf-8") as fh:
            choices = yaml.safe_load(fh)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise runtime.AuthoringRuntimeError("the run choices at %s are not readable YAML (%s)"
                                            % (choices_rel, " ".join(str(exc).split())[:160]))
    try:
        result = coi.derive_course_draft_plan(record_rel, input_root=str(root), run_choices=choices)
    except coi.InterpretationError as exc:
        raise runtime.AuthoringRuntimeError(str(exc))
    if result["status"] != "derived":
        raise OfferingPlanBlocked(
            "the saved reading does not yet give a complete Course draft plan, and nothing was written; settle "
            "these first:\n  - " + "\n  - ".join("%s at %s: %s" % (b["code"], b["where"], b["detail"])
                                                  for b in result["blockers"]), result["blockers"])
    request = result["request"]
    stem = str(request["plan_id"])
    request_path = root / ("%s.yml" % stem)
    provenance_path = root / ("%s.provenance.yml" % stem)
    provenance = {k: v for k, v in result.items() if k != "request"}
    provenance["schema_type"] = coi.PLAN_REQUEST_SCHEMA + "_provenance"
    provenance["request"] = request_path.name
    draft._write_scoped(request, request_path, "the plan request", as_yaml=True)
    draft._write_scoped(provenance, provenance_path, "the plan request's private provenance", as_yaml=True)
    return {"plan_request": str(request_path), "provenance": str(provenance_path), "plan_id": stem,
            "configuration": result["configuration"], "authority_kind": result["authority"]["kind"],
            "open_questions_not_blocking": result["open_questions_not_blocking"],
            "accepted_capability_gaps": [g.get("gap") for g in result["accepted_capability_gaps"]]}


def _input_path(input_root, value, what, program_verb=False):
    """A weekly-guide or Program command's path argument, read where its help says
    (CURR-HARNESS-V1-AUDIT-FIX-001): an absolute path is used as given; a relative path is read under
    --input-root, through the kernel's own input-path rule (`_safe_input_path`: forward slashes, no '..', no
    link on the way, never outside the root). These commands used to hand a relative path to the kernel
    unchanged, so it was read from the current directory whatever --input-root said. A backslash a Windows
    shell typed is read as a separator. Resolution only: the kernels' own resolution is unchanged, and a
    caller that already passes absolute paths (the Studio Authoring Bridge) is unaffected."""
    raw = str(value)
    if os.path.isabs(raw):
        return raw
    try:
        return guide._safe_input_path(input_root, raw.replace("\\", "/"), what)
    except guide.WeeklyInstructorGuideError as e:
        if program_verb:
            raise program.InstructorGuideProgramError(str(e))
        raise


def weekly_guide_document_check(plan_path, document_path, input_root):
    """THE DRY RUN OF THE DOCUMENT CHECK (CURR-HARNESS-V1-AUDIT-FIX-001). Loads and resolves the plan exactly as
    weekly-guide-produce does, then runs the same document check against the resolved content and print
    profiles, the bound projection, and the bound public members, and adds the produce seam's plan binding
    (the document's plan_ref and plan_digest). Returns every problem, and every text over its word budget as a
    warning, which never refuses (the run report lists the same ones after production); writes nothing — no
    approval, ledger event, staging tree, or package — and records no decision. An approval beside the plan, when
    one stands, lends its approver's name to the person-name screen exactly as production would; none is required."""
    plan = guide.load_plan(plan_path)
    resolved = guide.resolve_plan(plan, input_root)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = guide.plan_digest(emit)
    approval = None
    beside = os.path.join(os.path.dirname(os.path.abspath(plan_path)), "approval.%s.yml" % digest[:12])
    if os.path.isfile(beside):
        try:
            approval = guide.load_approval(beside)
        except guide.WeeklyInstructorGuideError:
            approval = None
    doc = guide.load_document(document_path)
    world = resolved.get("_world") or {}
    problems = guide.document_problems(doc, emit, resolved.get("_profile_record"),
                                       print_profile=resolved.get("_print_profile_record"),
                                       projection=world.get("projection"), approval=approval,
                                       public_texts=world.get("public_members"))
    if str(doc.get("plan_ref")) != os.path.basename(plan_path) or doc.get("plan_digest") != digest:
        problems.append("the guide document binds plan %r / %s.. and the plan given is %r / %s.. — "
                        "weekly-guide-produce stages nothing from a document authored from another plan"
                        % (doc.get("plan_ref"), str(doc.get("plan_digest"))[:12],
                           os.path.basename(plan_path), digest[:12]))
    warnings = guide.tfmt.wording_budget_warnings(doc, resolved.get("_profile_record"))
    return {"plan": plan_path, "document": document_path, "plan_digest": digest,
            "valid": not problems, "problems": problems, "warnings": warnings, "written": False}


def _delivery_place(approval_path):
    """The clean-PDF destination the approval names, as the kernel delivers to it — read from the approval
    for the printer only (a revise or rerender returns no delivery path)."""
    try:
        target = guide.load_approval(approval_path).get("delivery_pdf_target")
    except guide.WeeklyInstructorGuideError:
        return "the delivery place the approval names"
    return os.path.abspath(str(target)).replace("\\", "/")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command.startswith("weekly-guide-"):
            # every path argument is read where its help says: absolute as given, relative under --input-root
            pv = args.command.startswith("weekly-guide-program-")
            for name in ("plan", "approval", "document", "documents"):
                if getattr(args, name, None) is not None:
                    setattr(args, name, _input_path(args.input_root, getattr(args, name), "--%s" % name,
                                                    program_verb=pv))
        if args.command == "offering-check":
            result = offering_check(args.record, args.input_root)
        elif args.command == "offering-plan-request":
            result = offering_plan_request(args.record, args.run_choices, args.input_root)
        elif args.command == "execute":
            result = runtime.execute(args.request, args.input_root, args.target_root, dry_run=args.dry_run)
        elif args.command == "produce":
            if not args.legacy_synthetic_fixture:
                raise runtime.AuthoringRuntimeError(
                    "the grant-bound produce path is LEGACY, retained for synthetic regression "
                    "fixtures and its historical records only; the normal course path is Course "
                    "Draft (draft-plan, then draft-approve, then draft-produce). To exercise the "
                    "legacy machinery for a synthetic fixture, pass --legacy-synthetic-fixture.")
            result = production.produce(args.request, args.input_root, args.grant, dry_run=args.dry_run)
        elif args.command == "draft-plan":
            result = draft.prepare_plan(args.plan, args.input_root)
        elif args.command == "draft-approve":
            result = draft.record_approval(args.plan, args.input_root, args.approved_by,
                                           approved_on=args.approved_on,
                                           recorded_by=args.recorded_by,
                                           response=args.response, verbatim=args.verbatim)
        elif args.command == "draft-produce":
            result = draft.produce(args.plan, args.approval, args.bundle, args.input_root)
        elif args.command == "draft-revise":
            result = draft.revise_draft(args.plan, args.approval, args.bundle, args.input_root)
        elif args.command == "draft-render":
            result = draft.render_draft(args.course_root, approval_path=args.approval,
                                        input_root=args.input_root)
        elif args.command == "weekly-guide-plan":
            result = guide.prepare_plan(args.plan, args.input_root)
        elif args.command == "weekly-guide-approve":
            result = {"approval": guide.record_approval(
                args.plan, args.input_root, args.approved_by, args.response,
                approved_on=args.approved_on,
                recorded_by=args.recorded_by or guide.DEFAULT_RECORDER,
                response_verbatim=args.verbatim)}
        elif args.command == "weekly-guide-produce":
            result = guide.produce(args.plan, args.approval, args.document, args.input_root)
        elif args.command == "weekly-guide-revise":
            result = guide.revise_guide(args.plan, args.approval, args.document, args.input_root)
        elif args.command == "weekly-guide-render":
            result = guide.render_again(args.plan, args.approval, args.input_root)
        elif args.command == "weekly-guide-document-check":
            result = weekly_guide_document_check(args.plan, args.document, args.input_root)
        elif args.command == "weekly-guide-program-plan":
            result = program.prepare_plan(args.plan, args.input_root)
        elif args.command == "weekly-guide-program-approve":
            result = {"approval": program.record_approval(
                args.plan, args.input_root, args.approved_by, args.response,
                approved_on=args.approved_on,
                recorded_by=args.recorded_by or program.DEFAULT_RECORDER,
                response_verbatim=args.verbatim)}
        elif args.command == "weekly-guide-program-produce":
            result = program.produce(args.plan, args.approval, args.documents, args.input_root)
        else:
            result = runtime.render_local(args.source_root, args.output_root, args.code_execution,
                                           execution_grant=args.execution_grant)
    # The kernel's OWN refusal idiom is preserved exactly: a WeeklyInstructorGuideError is a
    # controlled refusal, and it reaches the operator as the same REFUSED/exit-2 shape every other
    # Authoring refusal does. Nothing here catches it to retry, repair, downgrade, or continue.
    except guide.WeeklyInstructorGuideError as e:
        if getattr(args, "json", False):
            print(json.dumps({"refused": True, "error": str(e)}, indent=2))
        else:
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    except program.InstructorGuideProgramError as e:
        if getattr(args, "json", False):
            print(json.dumps({"refused": True, "error": str(e)}, indent=2))
        else:
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    except runtime.AuthoringRuntimeError as e:
        if getattr(args, "json", False):
            refusal = {"refused": True, "error": str(e)}
            if isinstance(e, OfferingPlanBlocked):
                refusal["blockers"] = e.blockers
            print(json.dumps(refusal, indent=2))
        else:
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    if getattr(args, "json", False):
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        if args.command == "offering-check" and not result["valid"]:
            return 1
        if args.command == "weekly-guide-document-check" and not result["valid"]:
            return 2
    else:
        if args.command == "offering-check":
            print("OFFERING RECORD %s: %s (%s, revision %s, scope %s)"
                  % ("OK" if result["valid"] else "HAS FINDINGS", result["record"], result["record_id"],
                     result["revision"], result["scope"]))
            for f in result["findings"]:
                print("  %s at %s: %s" % (f["code"], f["where"], f["detail"]))
            route = result["route"]
            print("Ordinary Course Draft route: %s" % (
                "admitted under the %s" % route["authority"]["kind"].replace("_", " ") if route["admitted"]
                else "not admitted: %s" % route["reason"]))
            print("Nothing was written. A clean record is evidence of a reading, not a certification that it is right.")
            return 0 if result["valid"] else 1
        if args.command == "offering-plan-request":
            print("COURSE DRAFT PLAN REQUEST READY: %s" % result["plan_request"])
            print("Private provenance beside it: %s" % result["provenance"])
            print("Next: draft-plan --plan %s.yml resolves it and writes the one plain-language summary. Nothing is "
                  "approved or produced yet." % result["plan_id"])
            return 0
        if args.command == "execute":
            if result.get("dry_run"):
                print("AUTHORING DRY RUN: would create bounded Authoring artifacts at %s" % result["course_root"])
                print("No artifacts were written; no publication, deployment, LMS write, correctness, accessibility, source-rights, or release claim was made.")
            elif (result.get("receipt") or {}).get("artifact_mode") == "structured_records_only":
                print("STRUCTURED AUTHORING RECORDS: %s" % result["course_root"])
                print("No render candidate, publication, deployment, LMS write, correctness, accessibility, source-rights, or release claim was made.")
            elif (result.get("receipt") or {}).get("artifact_mode") == "draft_course_candidate":
                print("DRAFT COURSE CANDIDATE: %s" % result["course_root"])
                print("No publication, deployment, LMS write, correctness, accessibility, source-rights, or release claim was made.")
            else:
                print("UNCLASSIFIED AUTHORING ARTIFACTS: %s" % result["course_root"])
                print("The runtime returned no recognized artifact mode; no render-candidate, publication, deployment, LMS, correctness, accessibility, source-rights, or release claim was made.")
        elif args.command == "produce":
            if result.get("dry_run"):
                print("COURSE PRODUCTION DRY RUN: would stage one bounded course draft at %s" % result["course_root"])
                print("No artifact was written and the grant was neither reserved nor spent; no publication, deployment, LMS write, correctness, accessibility, source-rights, or release claim was made.")
            else:
                print("COURSE PRODUCTION DRAFT CANDIDATE: %s" % result["course_root"])
                print("Model-drafted prose is labelled model_drafted_under_grant and the grant's single use is settled in its ledger. No publication, deployment, LMS write, correctness, accessibility, source-rights, or release claim was made; no candidate is release-ready.")
        elif args.command == "draft-plan":
            print("COURSE DRAFT PLAN READY: %s" % result["resolved_plan"])
            print("Read the plain-language summary at %s." % result["approval_summary"])
            print("One decision is waiting: %s" % result["approval_question"])
            print("No approval or production state exists yet. Declining creates none; the resolved "
                  "plan, summary, and unfilled template remain in your input folder as inert working "
                  "files.")
        elif args.command == "draft-approve":
            print("COURSE DRAFT APPROVAL RECORDED: %s" % result["approval"])
            print("Approved by %s on %s. This one approval covers the local draft, its checking and "
                  "repair, revisions and preview rebuilds under the same plan, and nothing more."
                  % (result["approved_by"], result["approved_on"]))
        elif args.command == "draft-produce":
            if result.get("settled"):
                print("COURSE DRAFT ALREADY COMPLETE: %s" % result["course_root"])
                print("An interrupted earlier run had already finished this draft; its record was "
                      "settled and nothing was re-created.")
            elif result.get("idempotent"):
                print("COURSE DRAFT ALREADY CREATED: %s" % result["course_root"])
                print("This approval's draft already exists and verifies; nothing was re-created and no new approval is needed.")
            else:
                print("COURSE DRAFT CREATED: %s" % result["course_root"])
                print("Local preview: %s" % result.get("preview"))
                print("This is a local draft and its local preview only. Nothing was published, deployed, uploaded, or released, and correctness, accessibility, and rights review stay with you.")
        elif args.command == "draft-revise":
            print("COURSE DRAFT REVISED: %s" % result["course_root"])
            print("Local preview: %s" % result.get("preview"))
            print("The revised draft replaced the previous one under the same approved plan and "
                  "approval; the superseded records are preserved inside the draft. Nothing was "
                  "published, deployed, uploaded, or released.")
        elif args.command == "draft-render":
            print("COURSE DRAFT PREVIEW REFRESHED (code execution disabled).")
            print("Local preview only; no publication, deployment, LMS, correctness, accessibility, source-rights, or release claim.")
        elif args.command == "weekly-guide-plan":
            print("WEEKLY INSTRUCTOR GUIDE PLAN READY: %s" % result["resolved"])
            print("Read the plain-language summary at %s." % result["summary"])
            print("One decision is waiting: %s" % guide.APPROVAL_QUESTION)
            print("No approval or production state exists yet. Declining creates none; the resolved "
                  "plan, summary, and unfilled template remain in your input folder as inert "
                  "working files.")
        elif args.command == "weekly-guide-approve":
            print("WEEKLY INSTRUCTOR GUIDE APPROVAL RECORDED: %s" % result["approval"])
            print("This one approval covers the private guide, its clean teacher PDF, revisions "
                  "and rerenders under the same plan, and nothing more. It is not a judgment that "
                  "anything in the guide is correct or ready to teach from.")
        elif args.command == "weekly-guide-produce":
            # (CURR-HARNESS-V1-AUDIT-FIX-001) each outcome says what happened: the delivered PDF's path (never the
            # whole delivery record, and never "None"), and an idempotent rerun says plainly that nothing changed
            settled = result.get("settled")
            if result.get("idempotent"):
                print("WEEKLY INSTRUCTOR GUIDE ALREADY PRODUCED: %s" % result.get("target"))
                print("This approval's guide already exists, verifies, and its clean teacher PDF stands "
                      "delivered; nothing changed and no second authorization was spent.")
            elif result.get("mode") == "delivery_recovery":
                print("WEEKLY INSTRUCTOR GUIDE ALREADY PRODUCED; CLEAN PDF RE-DELIVERED: %s"
                      % result.get("target"))
                print("Clean teacher PDF delivered to: %s" % (result.get("delivered") or {}).get("path"))
                print("The verified guide was unchanged; only its missing clean teacher PDF was "
                      "delivered again.")
            else:
                print("WEEKLY INSTRUCTOR GUIDE CREATED: %s" % result.get("target"))
                print("Clean teacher PDF delivered to: %s" % (result.get("delivered") or {}).get("path"))
            if settled:
                print("An interrupted earlier run of this approval was settled first (%s)." % settled)
            if not result.get("idempotent"):
                print("Private draft material for your review only. Nothing was published, deployed, "
                      "uploaded to an LMS, or released, and the subject matter, pacing, examples, extra "
                      "problems, accessibility, and timing all remain yours to check.")
        elif args.command == "weekly-guide-revise":
            print("WEEKLY INSTRUCTOR GUIDE REVISED: %s" % result.get("target"))
            print("Clean teacher PDF replaced at: %s" % _delivery_place(args.approval))
            print("The revision stands under the same approved plan and approval; the predecessor "
                  "is recorded as lineage. Nothing was published, deployed, uploaded, or released.")
        elif args.command == "weekly-guide-render":
            print("WEEKLY INSTRUCTOR GUIDE RERENDERED: %s" % result.get("target"))
            print("Clean teacher PDF replaced at: %s" % _delivery_place(args.approval))
            print("Render evidence changed; the approved guide record and its composition did not. "
                  "No publication, deployment, LMS write, or release claim.")
        elif args.command == "weekly-guide-document-check":
            if result["valid"]:
                print("GUIDE DOCUMENT CHECKS CLEAN: %s" % result["document"])
            else:
                print("GUIDE DOCUMENT DOES NOT CHECK: %s (%d problem%s)"
                      % (result["document"], len(result["problems"]),
                         "" if len(result["problems"]) == 1 else "s"))
                for i, problem in enumerate(result["problems"], 1):
                    print("  %d. %s" % (i, problem))
            print("Word-budget warnings: %d.%s" % (len(result["warnings"]),
                  " A budget is a target to write toward; only a cap refuses." if result["warnings"] else ""))
            for warning in result["warnings"]:
                print("  - %s" % warning)
            print("Checked against the resolved plan %s (%s..). Nothing was written, recorded, or produced; a "
                  "clean check is evidence the document meets the mechanical rules, not a judgment of the "
                  "teaching." % (result["plan"], result["plan_digest"][:12]))
            return 0 if result["valid"] else 2
        elif args.command == "weekly-guide-program-plan":
            print("INSTRUCTOR GUIDE PROGRAM PLAN READY: %s" % result["resolved"])
            print("Read the plain-language summary at %s." % result["summary"])
            print("One decision is waiting: %s" % program.APPROVAL_QUESTION)
            print("No approval or course output exists from planning alone.")
        elif args.command == "weekly-guide-program-approve":
            print("INSTRUCTOR GUIDE PROGRAM APPROVAL RECORDED: %s" % result["approval"])
            print("This records one private Program decision and nothing more; it certifies no guide "
                  "and grants no publication, LMS, or release authority.")
        elif args.command == "weekly-guide-program-produce":
            # (CURR-HARNESS-V1-AUDIT-FIX-001) an idempotent or settling rerun says so, never "Produced weeks: None"
            if result.get("idempotent"):
                print("INSTRUCTOR GUIDE PROGRAM ALREADY PRODUCED: %s" % result.get("target"))
                print("This approval's program already exists and verifies; nothing changed and no second "
                      "authorization was spent.")
            elif result.get("settled"):
                print("INSTRUCTOR GUIDE PROGRAM COMPLETED: %s" % result.get("target"))
                print("An interrupted earlier run had already produced this program; its record was settled "
                      "and no week was produced again.")
            else:
                print("INSTRUCTOR GUIDE PROGRAM CREATED: %s" % result.get("target"))
                print("Produced weeks: %s" % ", ".join(str(w) for w in (result.get("produced_weeks") or [])))
            print("Private draft material for human review only. Nothing was published, uploaded to "
                  "an LMS, or released; correctness, pedagogy, accessibility, and timing remain "
                  "human-reserved.")
        else:
            print("LOCAL QUARTO RENDER: %s -> %s (code execution: %s)" % (args.source_root, args.output_root, args.code_execution))
            print("Evidence only; no deployment, publication, LMS, correctness, accessibility, source-rights, or release claim.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
