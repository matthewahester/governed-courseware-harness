#!/usr/bin/env python3
"""Command surface for Assessment Production, in the order an operator meets it.

Assessment Program — program-plan, program-approve, program-produce — is the whole-course
workflow: one official syllabus in, one plain-language approval question, and after a named
human answers it, every approved private draft produced. The course owner RATIFIED it on
2026-08-18 as the normal whole-course path. Being the normal path does not make it automatic:
an operator selects it deliberately, there is no natural-language intent router, and no
request reaches it on its own. Ratification settled what the path is and authorized no
real-course run; each real-course run since 2026-08-18 ran under its own recorded approval.

Assessment Draft — draft-plan, draft-approve, draft-produce, draft-revise, draft-render — is
the one-assessment workflow, for preparing a single assessment on its own. It is unchanged.

Two earlier, specialized Assessment Production paths (bounded key-free private drafts, and the
synthetic-only private review renderer) remain available and behaviorally unchanged, and are
offered last."""
from __future__ import annotations

import argparse
import json
import sys

import _assessment_draft as draft
import _assessment_program as program
import _assessment_program_guide_export as guide_export
import _assessment_runtime as runtime
import _assessment_review_render as review_render


# The run-local prior draft root for the DORMANT existing-source successor. Supplied per run, checked
# against the access grant the plan names, recorded only as an observation — and never inferred,
# searched for, taken from the environment, or copied into a plan. draft-render deliberately has no
# such option: a rerender recomposes the frozen source and reads no prior record.
PRIOR_DRAFT_ROOT_HELP = ("the folder holding the earlier approved draft this plan carries content over "
                         "from. Needed only for a plan that carries over an existing draft; every "
                         "ordinary plan ignores it. It is checked against the access permission the "
                         "plan names and recorded only as an observation, never as part of the plan.")


def parser():
    ap = argparse.ArgumentParser(
        prog="assessment_production_cli",
        description="Assessment Production. For a whole course, start with Assessment Program: "
                    "program-plan reads the official syllabus and ends in one approval "
                    "question, then program-produce creates every approved private draft "
                    "and its PDF preview. Assessment Program is the normal whole-course "
                    "path, ratified by the course owner on 2026-08-18. You still choose it "
                    "deliberately; nothing selects it for you. To prepare one assessment on "
                    "its own, use the Assessment Draft commands below. Two earlier "
                    "specialized paths remain available last.")
    sub = ap.add_subparsers(dest="command", required=True)
    # --- the whole-course workflow: one syllabus, one question, every approved draft.
    # Offered FIRST so the interface leads with Assessment Program. Ratified 2026-08-18 as
    # the normal whole-course path, and still chosen explicitly by an operator — being normal
    # is not being automatic, and nothing selects this path on its own.
    pplan = sub.add_parser("program-plan",
                           help="Assessment Program: read the official syllabus and course "
                                "material, then write the plain-language plan that ends in the "
                                "one approval question for the whole course.")
    pplan.add_argument("--plan", required=True, help="the plan, relative to --input-root")
    pplan.add_argument("--input-root", required=True)
    pplan.add_argument("--json", action="store_true")
    papprove = sub.add_parser("program-approve",
                              help="Assessment Program: write down an approval a named person "
                                   "has already given; any other answer records nothing.")
    papprove.add_argument("--plan", required=True,
                          help="the prepared plan this approval belongs to, relative to "
                               "--input-root")
    papprove.add_argument("--input-root", required=True)
    papprove.add_argument("--approved-by", required=True,
                          help="the human who decided (never a machine, model, or session)")
    papprove.add_argument("--response", required=True,
                          help="the decision to record; anything but 'approved' records nothing")
    papprove.add_argument("--approved-on", default=None)
    papprove.add_argument("--recorded-by", default=None,
                          help="the interface/session writing the record (never the approver)")
    papprove.add_argument("--verbatim", default=None,
                          help="the human's verbatim wording, if it differed")
    papprove.add_argument("--json", action="store_true")
    pproduce = sub.add_parser("program-produce",
                              help="Assessment Program: create every approved private draft and "
                                   "its PDF preview, and reconcile the whole plan.")
    pproduce.add_argument("--plan", required=True)
    pproduce.add_argument("--approval", required=True)
    pproduce.add_argument("--input-root", required=True)
    pproduce.add_argument("--tex-toolchain-root", default=None,
                       help="the folder holding the typesetting tools a semantically tagged PDF appearance requires. Needed only when the chosen appearance produces a tagged PDF; every earlier appearance ignores it and is created exactly as before. The tools are checked against the ones the appearance was built for, and nothing else on this computer is used instead.")
    pproduce.add_argument("--json", action="store_true")
    # --- the planning note a weekly teaching guide may read. Offered with the whole-course
    # workflow because its facts come from the approved program plan and nothing else; it
    # is still chosen deliberately, and it reads no assessment content.
    pexport = sub.add_parser("program-guide-planning-export",
                             help="Assessment Program: write the small planning note a weekly "
                                  "teaching guide may read for one week - which approved "
                                  "assessments are planned, at which class meeting, in which "
                                  "declared setting, and for how many planned minutes. Nothing "
                                  "inside any assessment is read or copied, and no finished draft "
                                  "is implied to exist. Switched on by the course owner on "
                                  "2026-09-23 for weekly guide planning. A note approves nothing "
                                  "and authorizes no course run: it reads only a program plan a "
                                  "named person has already approved, and each teaching guide "
                                  "still needs its own approval.")
    pexport.add_argument("--plan", required=True,
                         help="the approved prepared plan, relative to --input-root")
    pexport.add_argument("--input-root", required=True,
                         help="the folder holding the prepared plan and its recorded approval")
    pexport.add_argument("--schedule", required=True,
                         help="the course calendar the teaching guide uses; the week and "
                              "meeting placement are read from it and nowhere else")
    # --week, --out-dir and --produced-by describe a note being WRITTEN; --verify checks one
    # that already exists and reads its week from the note itself, so the three are required
    # only when not verifying (enforced in main, after parsing)
    pexport.add_argument("--week", default=None, type=int,
                         help="the teaching week to write the note for, as the calendar "
                              "numbers it (required unless --verify)")
    pexport.add_argument("--out-dir", default=None,
                         help="the folder the note is written into (beside the guide's other "
                              "inputs, never inside the program folder; required unless "
                              "--verify)")
    pexport.add_argument("--produced-by", default=None,
                         help="the person running the export (required unless --verify)")
    pexport.add_argument("--produced-on", default=None)
    pexport.add_argument("--verify", default=None, metavar="EXISTING_NOTE",
                         help="instead of writing, check that this existing note is exactly "
                              "what the named plan, approval, and calendar yield today")
    pexport.add_argument("--json", action="store_true")
    # --- the one-assessment workflow: a single assessment prepared on its own. Offered
    # after Assessment Program and before the earlier paths. Behaviorally unchanged.
    plan = sub.add_parser("draft-plan",
                          help="Assessment Draft (one assessment): read the request and course material, then write "
                               "the plain-language summary that ends in the one approval question.")
    plan.add_argument("--plan", required=True, help="the plan, relative to --input-root")
    plan.add_argument("--input-root", required=True)
    plan.add_argument("--prior-draft-root", default=None, help=PRIOR_DRAFT_ROOT_HELP)
    plan.add_argument("--json", action="store_true")
    approve = sub.add_parser("draft-approve",
                             help="Assessment Draft (one assessment): write down an approval a named person has "
                                  "already given; any other answer records nothing.")
    approve.add_argument("--plan", required=True,
                         help="the prepared plan this approval belongs to, relative to "
                              "--input-root")
    approve.add_argument("--input-root", required=True)
    approve.add_argument("--approved-by", required=True, help="the human who decided (never a machine, model, or session)")
    approve.add_argument("--response", required=True, help="the decision to record; anything but 'approved' records nothing")
    approve.add_argument("--approved-on", default=None)
    approve.add_argument("--recorded-by", default=None, help="the interface/session writing the record (never the approver)")
    approve.add_argument("--verbatim", default=None, help="the human's verbatim wording, if it differed")
    approve.add_argument("--json", action="store_true")
    produce = sub.add_parser("draft-produce",
                             help="Assessment Draft (one assessment): create the approved private draft and its PDF preview.")
    produce.add_argument("--plan", required=True)
    produce.add_argument("--approval", required=True)
    produce.add_argument("--source", required=True, help="the structured assessment content, relative to --input-root")
    produce.add_argument("--input-root", required=True)
    produce.add_argument("--tex-toolchain-root", default=None,
                       help="the folder holding the typesetting tools a semantically tagged PDF appearance requires. Needed only when the chosen appearance produces a tagged PDF; every earlier appearance ignores it and is created exactly as before. The tools are checked against the ones the appearance was built for, and nothing else on this computer is used instead.")
    produce.add_argument("--prior-draft-root", default=None, help=PRIOR_DRAFT_ROOT_HELP)
    produce.add_argument("--json", action="store_true")
    revise = sub.add_parser("draft-revise",
                            help="Assessment Draft (one assessment): replace the complete assessment content under the unchanged approved plan.")
    revise.add_argument("--plan", required=True)
    revise.add_argument("--approval", required=True)
    revise.add_argument("--source", required=True)
    revise.add_argument("--input-root", required=True)
    revise.add_argument("--tex-toolchain-root", default=None,
                       help="the folder holding the typesetting tools a semantically tagged PDF appearance requires. Needed only when the chosen appearance produces a tagged PDF; every earlier appearance ignores it and is created exactly as before. The tools are checked against the ones the appearance was built for, and nothing else on this computer is used instead.")
    revise.add_argument("--prior-draft-root", default=None, help=PRIOR_DRAFT_ROOT_HELP)
    revise.add_argument("--json", action="store_true")
    render = sub.add_parser("draft-render",
                            help="Assessment Draft (one assessment): re-create the PDF preview under the live unchanged approval.")
    render.add_argument("--draft-root", required=True)
    render.add_argument("--approval", required=True, help="the live approval, relative to --input-root")
    render.add_argument("--input-root", required=True)
    render.add_argument("--tex-toolchain-root", default=None,
                       help="the folder holding the typesetting tools a semantically tagged PDF appearance requires. Needed only when the chosen appearance produces a tagged PDF; every earlier appearance ignores it and is created exactly as before. The tools are checked against the ones the appearance was built for, and nothing else on this computer is used instead.")
    render.add_argument("--json", action="store_true")
    # --- source-check (2026-11-01, CURR-ASSESSMENT-FORMULAS-WORDING-V01-001): read ONE content file
    # against its prepared plan exactly as draft creation would, and report. It creates, changes
    # and saves nothing anywhere, and it asks nobody to approve anything.
    source_check = sub.add_parser(
        "source-check",
        help="Assessment Draft (one assessment): read one assessment content file against its "
             "prepared plan, exactly as creating the draft would before setting any page, and "
             "say whether the content meets the plan, with the wording measures where the "
             "document structure sets them. Nothing is created, changed, or saved.")
    source_check.add_argument("--plan", required=True,
                              help="the prepared plan the content is written against, relative "
                                   "to --input-root")
    source_check.add_argument("--source", required=True,
                              help="the structured assessment content, relative to --input-root")
    source_check.add_argument("--input-root", required=True)
    source_check.add_argument("--json", action="store_true")
    # --- the two earlier, specialized paths. Registered LAST, after both the whole-course
    # and one-assessment workflows. Their behavior is unchanged.
    core = sub.add_parser("produce-private-drafts",
                          help="Specialized earlier path: bounded key-free private draft packages "
                               "(no PDF). Neither the Assessment Program nor the Assessment Draft workflow.")
    core.add_argument("--request", required=True, help="request path relative to --input-root")
    core.add_argument("--input-root", required=True)
    core.add_argument("--public-root", required=True, help="explicit root containing the Authoring-owned public outline")
    core.add_argument("--private-root", default=None, help="explicit root required only for declared private reads")
    core.add_argument("--target-root", required=True, help="the only filesystem root this command may write")
    core.add_argument("--dry-run", action="store_true")
    core.add_argument("--json", action="store_true")
    review = sub.add_parser("render-synthetic-private-review",
                            help="Specialized earlier path: render only the fixed synthetic "
                                 "key-free regression fixture through one private PDF style.")
    review.add_argument("--request", required=True, help="synthetic-only request path relative to --input-root")
    review.add_argument("--input-root", required=True)
    review.add_argument("--target-root", required=True, help="the only filesystem root this command may write")
    review.add_argument("--dry-run", action="store_true")
    review.add_argument("--json", action="store_true")

    return ap


def _draft_main(args):
    try:
        if args.command == "draft-plan":
            result = draft.prepare_plan(args.plan, args.input_root,
                                        prior_root=args.prior_draft_root)
        elif args.command == "draft-approve":
            result = draft.record_approval(args.plan, args.input_root, args.approved_by,
                                           approved_on=args.approved_on,
                                           recorded_by=args.recorded_by,
                                           response=args.response, verbatim=args.verbatim)
        elif args.command == "draft-produce":
            result = draft.produce(args.plan, args.approval, args.source, args.input_root,
                                   tex_toolchain_root=args.tex_toolchain_root,
                                   prior_root=args.prior_draft_root)
        elif args.command == "draft-revise":
            result = draft.revise_draft(args.plan, args.approval, args.source, args.input_root,
                                        tex_toolchain_root=args.tex_toolchain_root,
                                        prior_root=args.prior_draft_root)
        else:
            result = draft.render_draft(args.draft_root, approval_path=args.approval,
                                        input_root=args.input_root,
                                        tex_toolchain_root=args.tex_toolchain_root)
    except draft.AssessmentDraftError as e:
        if args.json:
            print(json.dumps({"refused": True, "error": str(e)}, indent=2))
        else:
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return 0
    if args.command == "draft-plan":
        print("ASSESSMENT DRAFT PLAN READY.")
        print("Read the summary: %s" % result["approval_summary"])
        print("It ends in the one question: %s" % result["approval_question"])
        # the prepared plan is the file every later step names with --plan, so the person
        # running the command is told where it is rather than left to find it
        print("The prepared plan the next steps name: %s" % result["resolved_plan"])
        print("No approval or draft exists yet; nothing has been created.")
    elif args.command == "draft-approve":
        print("APPROVAL RECORDED: %s approved this Assessment draft plan on %s."
              % (result["approved_by"], result["approved_on"]))
        # the recorded approval is the file draft creation names with --approval
        print("The recorded approval: %s" % result["approval"])
        print("The decision was theirs; this step only wrote it down. Create the draft next.")
    elif args.command == "draft-produce":
        if result.get("idempotent"):
            print("ASSESSMENT DRAFT ALREADY CREATED: %s" % result["preview"])
            print("The draft already on disk matches this plan, so nothing was rebuilt and you "
                  "were not asked to approve anything a second time.")
        else:
            print("ASSESSMENT DRAFT CREATED: %s" % result["preview"])
            print("A private, key-free draft PDF preview (%s page(s)). No key, solution, rubric, "
                  "score, secure variant, student-final, delivery, LMS, publication, or release "
                  "artifact was produced." % result.get("n_pages", "?"))
    elif args.command == "draft-revise":
        print("ASSESSMENT DRAFT REVISED: %s" % result["preview"])
        print("The assessment content was replaced. The plan did not change, so your original "
              "approval still covers it.")
    else:
        print("ASSESSMENT DRAFT PREVIEW RE-CREATED: %s" % result["preview"])
        print("Made again from the same approved plan. The previous PDF was kept until the new "
              "one was complete.")
    return 0


def _source_check(plan_rel, source_rel, input_root):
    """The kernel's own source validation for ONE content file, the same calls draft creation makes
    before anything is typeset, and nothing else. It reads the prepared plan, re-resolves it against
    the current records, and validates the content against the plan and the document structure it
    pins, with the semantic grammar exactly when the plan's appearance renders tagged. It writes
    nothing anywhere: no draft, no state, no working folder and no approval history. Returns
    (item count, wording lines or None, the document and anatomy for the report)."""
    from pathlib import Path
    root = Path(input_root)
    if draft.art._is_link_like(root):
        draft._refuse("the input root is a symlink or junction; refusing to operate through links")
    if not root.is_dir():
        draft._refuse("the input root %s is not an existing directory" % root)
    plan_path = draft._resolve_under(root, plan_rel, "the prepared plan", must_exist=True)
    plan = draft._load_yaml(plan_path, "the prepared plan")
    problems = draft.plan_check.validate_plan(plan)
    if problems:
        draft._refuse("the prepared plan does not validate: %s" % "; ".join(problems))
    resolved, anatomy, style = draft.resolve_plan(plan)
    if draft.plan_digest(resolved) != draft.plan_digest(plan):
        draft._refuse("re-resolving the prepared plan against the current records no longer "
                      "reproduces it; a revised plan and a fresh approval are required before a "
                      "draft can be made")
    source_path = draft._resolve_under(root, source_rel, "the assessment source", must_exist=True)
    source = draft._load_yaml(source_path, "the assessment source")
    semantic = draft.adc.semantic_renderer(style.get("record") if isinstance(style, dict) else None)
    document = source.get("document")
    try:
        document, _figures, _payloads = draft._validate_source(
            source, plan, anatomy["params"], root, semantic=semantic is not None)
    except draft.AssessmentDraftError as exc:
        # the wording measures, when the structure sets them, are reported with the refusal
        exc.wording_lines = _wording_lines_or_none(document, anatomy["params"])
        raise
    item_count = plan["expectations"]["item_count"]
    return item_count, draft.adc.wording_report_lines(document, anatomy["params"])


def _wording_lines_or_none(document, anatomy_params):
    """The wording report lines for a source that refused, when they can still be measured."""
    try:
        return draft.adc.wording_report_lines(document, anatomy_params)
    except (draft.AssessmentDraftError, AttributeError, KeyError, TypeError, ValueError):
        return None


def _source_check_main(args):
    try:
        item_count, wording = _source_check(args.plan, args.source, args.input_root)
    except draft.AssessmentDraftError as e:
        wording = getattr(e, "wording_lines", None)
        if args.json:
            print(json.dumps({"refused": True, "error": str(e), "wording": wording,
                              "written": False}, indent=2))
        else:
            if wording:
                print("Wording, measured from this content:")
                for line in wording:
                    print(line)
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    if args.json:
        print(json.dumps({"valid": True, "questions": item_count, "wording": wording,
                          "written": False}, indent=2))
        return 0
    print("SOURCE VALID: the assessment content meets its prepared plan and the document "
          "structure that plan names.")
    print("%d question(s). Nothing was created, changed, or saved. The page itself is set and "
          "checked only when the draft is created." % item_count)
    if wording is None:
        print("The document structure sets no wording budgets, so no wording was measured.")
    else:
        print("Wording, measured from this content (a warning never blocks the draft or changes "
              "the page):")
        for line in wording:
            print(line)
    return 0


def _program_main(args):
    try:
        if args.command == "program-plan":
            result = program.prepare_program(args.plan, args.input_root)
        elif args.command == "program-approve":
            result = program.record_program_approval(args.plan, args.input_root,
                                                     args.approved_by,
                                                     approved_on=args.approved_on,
                                                     recorded_by=args.recorded_by,
                                                     response=args.response,
                                                     verbatim=args.verbatim)
        elif args.command == "program-guide-planning-export":
            if args.verify:
                result = guide_export.verify_export(args.verify, args.plan, args.input_root,
                                                    args.schedule)
            else:
                result = guide_export.export_guide_planning(
                    args.plan, args.input_root, args.schedule, args.week, args.out_dir,
                    produced_by=args.produced_by, produced_on=args.produced_on)
        else:
            result = program.produce_program(
                args.plan, args.approval, args.input_root,
                tex_toolchain_root=args.tex_toolchain_root)
    # the program orchestrator drives the child kernel, whose refusals are its own typed error;
    # both are ordinary controlled refusals and neither escapes as a raw traceback
    except (program.AssessmentProgramError, draft.AssessmentDraftError) as e:
        # a refused program run leaves an incomplete private program, safe to resume — the
        # wording never implies anything was created, completed, published, or released
        if args.json:
            print(json.dumps({"refused": True, "error": str(e)}, indent=2))
        else:
            sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return 0
    if args.command == "program-plan":
        print("ASSESSMENT PROGRAM PLAN READY.")
        print("Read the summary: %s" % result["approval_summary"])
        print("It ends in the one question: %s" % result["approval_question"])
        print("The prepared plan the next steps name: %s" % result["resolved_plan"])
        print("No approval or draft exists yet; nothing has been created.")
    elif args.command == "program-approve":
        print("APPROVAL RECORDED: %s approved this Assessment program plan on %s."
              % (result["approved_by"], result["approved_on"]))
        print("The recorded approval: %s" % result["approval"])
        print("The decision was theirs; this step only wrote it down. Create the drafts next.")
    elif args.command == "program-guide-planning-export":
        if result.get("verified"):
            print("PLANNING NOTE VERIFIED: %s" % result["export"])
            print("It is exactly what the named plan, its approval, and the calendar yield "
                  "today (%d planned assessment(s) for week %s)."
                  % (result["entries"], result["week"]))
        else:
            print("PLANNING NOTE %s: %s"
                  % ("WRITTEN" if result.get("written") else "ALREADY PRESENT", result["export"]))
            print("Week %s: %d planned assessment(s). %s"
                  % (result["week"], len(result["entries"]),
                     "Nothing inside any assessment was read; no finished draft is implied to "
                     "exist; every minute stated is a planned length, not a measured one."))
        for item in result.get("not_exported") or []:
            print("  not included: %s (%s)" % (item["artifact_id"], item["reason"]))
    else:
        if result.get("idempotent"):
            print("ASSESSMENT PROGRAM ALREADY CREATED: %s" % result["target_root"])
            print("Every draft already on disk matches this plan, so nothing was rebuilt and "
                  "you were not asked to approve anything a second time.")
        else:
            print("ASSESSMENT PROGRAM CREATED: %s" % result["target_root"])
            print("%d private, key-free draft PDF preview(s), one folder each. No key, "
                  "solution, rubric, score, secure variant, student-final, delivery, LMS, "
                  "publication, or release artifact was produced."
                  % len(result.get("produced") or []))
    return 0


# what a planning note being WRITTEN needs; checking an existing note with --verify needs none
_PEXPORT_WRITE_ARGS = (("week", "--week"), ("out_dir", "--out-dir"),
                       ("produced_by", "--produced-by"))


def main(argv=None):
    ap = parser()
    args = ap.parse_args(argv)
    if args.command == "program-guide-planning-export" and not args.verify:
        missing = [flag for dest, flag in _PEXPORT_WRITE_ARGS if getattr(args, dest) is None]
        if missing:
            # the same exit (2) and the same plain wording argparse uses for a missing argument
            ap.error("program-guide-planning-export: the following arguments are required "
                     "unless --verify names an existing note: %s" % ", ".join(missing))
    if args.command in ("draft-plan", "draft-approve", "draft-produce", "draft-revise",
                        "draft-render"):
        return _draft_main(args)
    if args.command == "source-check":
        return _source_check_main(args)
    if args.command in ("program-plan", "program-approve", "program-produce",
                        "program-guide-planning-export"):
        return _program_main(args)
    if args.command == "render-synthetic-private-review":
        try:
            result = review_render.execute(args.request, args.input_root, args.target_root, dry_run=args.dry_run)
        except review_render.AssessmentReviewRenderError as e:
            if args.json:
                print(json.dumps({"refused": True, "error": str(e)}, indent=2))
            else:
                sys.stderr.write("REFUSED: %s\n" % e)
            return 2
        if args.json:
            print(json.dumps(result, indent=2, sort_keys=True, default=str))
        elif result.get("dry_run"):
            print("SYNTHETIC PRIVATE-REVIEW RENDER DRY RUN: would create %s" % result["render_root"])
            print("No artifact was written; no real assessment content, delivery, LMS, student-final, or release artifact was produced.")
        else:
            print("SYNTHETIC PRIVATE-REVIEW PDF: %s" % result["render_root"])
            print("Only the fixed synthetic key-free fixture was rendered; no delivery, LMS, student-final, or release artifact was produced.")
        return 0
    if args.command == "produce-private-drafts":
        try:
            result = runtime.execute(args.request, args.input_root, args.public_root, args.target_root,
                                     private_root=args.private_root, dry_run=args.dry_run)
        except runtime.AssessmentRuntimeError as e:
            if args.json:
                print(json.dumps({"refused": True, "error": str(e)}, indent=2))
            else:
                sys.stderr.write("REFUSED: %s\n" % e)
            return 2
        if args.json:
            print(json.dumps(result, indent=2, sort_keys=True, default=str))
        else:
            if result.get("dry_run"):
                print("AP DRAFT DRY RUN: would create a private key-free student-draft package at %s" % result["package_root"])
                print("No artifact was written; no key, solution, rubric, secure/student-final, delivery, LMS, or release artifact was produced.")
            else:
                print("PRIVATE KEY-FREE DRAFT PACKAGE: %s" % result["package_root"])
                print("No key, solution, rubric, secure/student-final, delivery, LMS, or release artifact was produced.")
        return 0
    raise AssertionError("unreachable command %r" % args.command)


if __name__ == "__main__":
    raise SystemExit(main())
