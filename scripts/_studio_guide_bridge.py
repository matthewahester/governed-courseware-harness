#!/usr/bin/env python3
"""curriculum-agent-v3 - the Studio Authoring Bridge's INSTRUCTOR GUIDE workflows (candidate, 0.16.0, inactive).

Two workflows, each driving its UNCHANGED kernel through scripts/authoring_cli.py under the discipline
scripts/_studio_workflow_core.py gives every workflow:

- `weekly_instructor_guide` (operations `guide_*`): one week's private instructor guide package and its
  clean teacher PDF, through scripts/_weekly_instructor_guide.py (`weekly-guide-plan`,
  `weekly-guide-approve`, `weekly-guide-produce`, `weekly-guide-revise`, `weekly-guide-render`).
- `instructor_guide_program` (operations `guide_program_*`): a whole course's weekly guides with the
  program's own accounting, through scripts/_instructor_guide_program.py (`weekly-guide-program-plan`,
  `weekly-guide-program-approve`, `weekly-guide-program-produce`).

STRICT SURFACE SEPARATION. A guide is never an assessment. A guide plan's target and delivery may not name
an assessment, bank, key, rubric, secure or companion folder, and may not overlap any destination an
assessment job of this bridge recorded (`path_rejected`, `assessment_path_collision`); a bound source may
not sit on such a path; a plan or a drafted guide that names private material is refused; and the kernel's
approval must withhold `private_assessment_access` with every other authority, or no decision is bound.
This module opens no private assessment material: the only files it writes are the drafted guide
documents (and, for a program, their documents manifest) in the caller's input root.

A PROGRAM MAKES NO BINDER. A program plan must hold `ceiling.no_binder: true` beside the five weekly
ceiling keys, or it is refused before the kernel runs; the program's produced accounting says whether any
binder file appeared, and none may.

THE KERNEL FINDS ITS OWN PROGRAMS. Microsoft Edge (the print), pdftotext, pdfinfo and pdffonts are found by
the kernel as it always finds them. A caller may name `toolchain.edgePath`, `pdftotextPath`, `pdfinfoPath`
and `pdffontsPath`; each reaches the kernel process as PATH or as scripts/_pdf_programs.py's own names, and a
named Edge also as the kernel's own CURRICULUM_AGENT_V3_EDGE, which the kernel checks before its two fixed
Edge locations and PATH, so a named Edge is the one that prints (CURR-HARNESS-V1-AUDIT-FIX-001). With no Edge
named, the kernel tries its fixed locations and then PATH, and no inherited CURRICULUM_AGENT_V3_EDGE reaches it.
"""
from __future__ import annotations

import os

import _studio_authoring_bridge as bridge
import _studio_workflow_core as core

BridgeRefusal = bridge.BridgeRefusal

GUIDE_CLI = "authoring_cli.py"
WEEKLY_CEILING_KEYS = ("private_only", "draft_only", "no_publication", "no_lms", "no_release")
PROGRAM_CEILING_KEYS = WEEKLY_CEILING_KEYS + ("no_binder",)
GUIDE_PRIVATE_KEYS = core.PRIVATE_MATERIAL_KEYS | frozenset({"companion_access", "private_assessment_paths",
                                                                   "assessment_keys", "assessment_drafts"})
# Path segments no guide destination and no guide source may hold: the assessment surface and every private
# material folder.
GUIDE_PATH_TOKENS = core.PRIVATE_PATH_TOKENS | frozenset({
    "assessment", "assessments", "assessment-drafts", "assessment_drafts", "companion", "companions",
})
WEEKLY_SCOPE = "private_weekly_instructor_guide_package_and_clean_pdf"
PROGRAM_SCOPE = "private_weekly_instructor_guide_program"
WEEKLY_GRANTS = ("publication", "deployment", "lms_write", "release", "promotion", "distribution",
                 "private_assessment_access", "companion_access", "correctness_acceptance", "accessibility_signoff",
                 "pedagogical_acceptance")
PROGRAM_GRANTS = WEEKLY_GRANTS + ("real_course_execution",)
GUIDE_TOOLCHAIN_KEYS = ("edgePath", "pdftotextPath", "pdfinfoPath", "pdffontsPath")
REVIEW_PDF = "weekly_instructor_guide.pdf"
PROGRAM_DOCUMENTS_SCHEMA = "instructor_guide_program_documents"


def _question_from_summary(path):
    """The one question the kernel's own summary asks: its line that ends in a question mark."""
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
    except OSError:
        return ""
    found = [ln.strip() for ln in lines if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
    return found[0] if len(found) == 1 else ""


def _guide_plan_facts(result, input_root):
    resolved = str(result.get("resolved") or "")
    summary = str(result.get("summary") or "")
    digest = bridge.file_digest(summary) if summary and os.path.isfile(summary) else ""
    return {"resolved": resolved, "summary": summary, "planDigest": str(result.get("digest") or ""),
            "summaryDigest": digest, "question": _question_from_summary(summary)}


def _approve_args(command, resolved_plan_file, input_root, decision):
    args = [command, "--plan", os.path.join(input_root, resolved_plan_file), "--input-root", input_root,
            "--approved-by", decision["approvedBy"], "--response", decision["response"],
            "--approved-on", decision["approvedOn"], "--recorded-by", decision["recordedBy"]]
    if decision.get("verbatim"):
        args += ["--verbatim", decision["verbatim"]]
    return args + ["--json"]


def _approval_facts(result):
    path = str(result.get("approval") or "")
    approval = core.read_yaml(path) if path else {}
    return path, str(approval.get("approval_id") or "")


def _screen_guide_paths(destinations):
    for where, text in destinations:
        hit = sorted(set(core._segments(text)) & GUIDE_PATH_TOKENS)
        if hit:
            raise BridgeRefusal(
                "path_rejected",
                "%s names an assessment or private-material folder; an instructor guide is never written on the "
                "assessment surface" % where, {"where": where, "rule": "assessment_path"})


def _bind_document(document, plan_ref, plan_digest, where):
    """The drafted guide bound to its plan: plan_ref and plan_digest are the job's, never another plan's."""
    document = dict(core.screen_document(document, where))
    core.screen_private_keys(document, GUIDE_PRIVATE_KEYS, where)
    for key, want in (("plan_ref", plan_ref), ("plan_digest", plan_digest)):
        if key in document and document[key] != want:
            raise BridgeRefusal("scope_drift", "%s is bound to another plan; a drafted guide is bound to the plan its "
                                "approval covers" % where, {"where": where, "rule": "document_plan_mismatch"})
        document[key] = want
    return document


def _publish(input_root, name, data, where):
    path = bridge._join_checked(input_root, name, where)
    core.publish_once(data, path, where)
    return {"name": name, "sha256": bridge.sha256_bytes(data), "bytes": len(data)}


class WeeklyGuide(core.Workflow):
    name = "weekly_instructor_guide"
    prefix = "guide"
    cli = GUIDE_CLI
    steps = ("produce", "revise")
    approval_scope = WEEKLY_SCOPE
    approval_grants = WEEKLY_GRANTS
    toolchain_keys = GUIDE_TOOLCHAIN_KEYS
    stage_runs_kernel = False
    ceiling_keys = WEEKLY_CEILING_KEYS
    path_tokens = GUIDE_PATH_TOKENS

    def plan_args(self, plan_file, input_root):
        return ["weekly-guide-plan", "--plan", os.path.join(input_root, plan_file), "--input-root", input_root,
                "--json"]

    def plan_result(self, result, input_root):
        return _guide_plan_facts(result, input_root)

    def approve_args(self, resolved_plan_file, input_root, decision):
        return _approve_args("weekly-guide-approve", resolved_plan_file, input_root, decision)

    def approval_result(self, result, input_root):
        return _approval_facts(result)

    def destinations(self, plan):
        delivery = plan.get("delivery") if isinstance(plan.get("delivery"), dict) else {}
        return [("the plan's target_root", str(plan.get("target_root") or "")),
                ("the plan's delivery.clean_pdf_path", str(delivery.get("clean_pdf_path") or ""))]

    def screen_request(self, plan, input_root, auth, root):
        core.screen_private_keys(plan, GUIDE_PRIVATE_KEYS, "the plan")
        core.require_ceiling(plan, self.ceiling_keys, "the plan")
        _screen_guide_paths(self.destinations(plan))

    def display(self, resolved):
        course = resolved.get("course") if isinstance(resolved.get("course"), dict) else {}
        week = resolved.get("week") if isinstance(resolved.get("week"), dict) else {}
        profile = resolved.get("profile") if isinstance(resolved.get("profile"), dict) else {}
        number = week.get("number")
        return {"courseTitle": bridge._safe_label(course.get("title"), 200),
                "week": number if isinstance(number, int) and not isinstance(number, bool) else None,
                "theme": bridge._safe_label(week.get("theme"), 200),
                "profile": bridge._safe_label(profile.get("ref"), 120),
                "ceiling": {"privateOnly": True, "draftOnly": True, "noPublication": True, "noLms": True,
                            "noRelease": True}}

    def stage_keys(self):
        return ("document",)

    def stage(self, record, params, input_root, version, auth, root):
        document = _bind_document(params.get("document"), record["resolvedPlanFile"], record["planDigest"],
                                  "params.document")
        name = core.job_file_name("guide_document", record["jobId"], version)
        item = _publish(input_root, name, core.yaml_bytes(document), "params.document")
        return {"files": [item], "primaryFile": name}

    def production_file_key(self):
        return "documentFile"

    def toolchain_gate(self, record, toolchain, input_root):
        return "not_applicable"

    def production_args(self, step, record, entry, input_root, toolchain):
        return ["weekly-guide-produce" if step == "produce" else "weekly-guide-revise",
                "--plan", os.path.join(input_root, record["resolvedPlanFile"]),
                "--approval", os.path.join(input_root, record["approvalRef"]),
                "--document", os.path.join(input_root, entry["primaryFile"]), "--input-root", input_root, "--json"]

    def _outputs(self, record, result):
        outputs = []
        review = core.pdf_facts(os.path.join(record["targetRoot"], REVIEW_PDF))
        if review is not None:
            outputs.append(dict(review, name=REVIEW_PDF))
        delivered = (record.get("deliveryRoots") or [None])[0]
        facts = core.pdf_facts(delivered) if delivered else None
        if facts is not None:
            outputs.append(dict(facts, name="delivery:" + os.path.basename(delivered)))
        reported = result.get("delivered") if isinstance(result.get("delivered"), dict) else {}
        return outputs, (facts is not None and reported.get("pdf_sha256") == facts["sha256"])

    def production_projection(self, step, record, result):
        outputs, delivered_matches = self._outputs(record, result)
        return {"idempotent": bool(result.get("idempotent")), "mode": bridge._safe_label(result.get("mode"), 32),
                "revisionSeq": result.get("revision_seq") if isinstance(result.get("revision_seq"), int) else None,
                "deliveredPdfMatchesKernel": delivered_matches, "outputs": outputs}

    def render_args(self, record, input_root, toolchain):
        return ["weekly-guide-render", "--plan", os.path.join(input_root, record["resolvedPlanFile"]),
                "--approval", os.path.join(input_root, record["approvalRef"]), "--input-root", input_root, "--json"]

    def render_projection(self, record, result):
        outputs, _matches = self._outputs(record, result)
        return {"pdfReproducible": bool(result.get("pdf_reproducible")),
                "reviewPdfMatchesKernel": any(o["name"] == REVIEW_PDF and o["sha256"] == result.get("pdf_sha256")
                                              for o in outputs),
                "outputs": outputs}


class GuideProgram(core.Workflow):
    name = "instructor_guide_program"
    prefix = "guide_program"
    cli = GUIDE_CLI
    program = True
    steps = ("produce",)
    approval_scope = PROGRAM_SCOPE
    approval_grants = PROGRAM_GRANTS
    toolchain_keys = GUIDE_TOOLCHAIN_KEYS
    stage_runs_kernel = False
    ceiling_keys = PROGRAM_CEILING_KEYS
    path_tokens = GUIDE_PATH_TOKENS

    def plan_args(self, plan_file, input_root):
        return ["weekly-guide-program-plan", "--plan", os.path.join(input_root, plan_file), "--input-root",
                input_root, "--json"]

    def plan_result(self, result, input_root):
        return _guide_plan_facts(result, input_root)

    def approve_args(self, resolved_plan_file, input_root, decision):
        return _approve_args("weekly-guide-program-approve", resolved_plan_file, input_root, decision)

    def approval_result(self, result, input_root):
        return _approval_facts(result)

    def destinations(self, plan):
        delivery = plan.get("delivery") if isinstance(plan.get("delivery"), dict) else {}
        return [("the plan's target_root", str(plan.get("target_root") or "")),
                ("the plan's delivery.clean_pdf_root", str(delivery.get("clean_pdf_root") or ""))]

    def screen_request(self, plan, input_root, auth, root):
        core.screen_private_keys(plan, GUIDE_PRIVATE_KEYS, "the program plan")
        # NO BINDER: refused before the kernel runs, by the program plan's own ceiling.
        core.require_ceiling(plan, self.ceiling_keys, "the program plan")
        _screen_guide_paths(self.destinations(plan))

    def _inventory(self, resolved):
        return [e for e in (resolved.get("week_inventory") or []) if isinstance(e, dict)]

    def display(self, resolved):
        course = resolved.get("course") if isinstance(resolved.get("course"), dict) else {}
        counts = {}
        for entry in self._inventory(resolved):
            key = bridge._safe_label(entry.get("disposition"), 32)
            counts[key] = counts.get(key, 0) + 1
        return {"courseTitle": bridge._safe_label(course.get("title"), 200),
                "weekCount": len(self._inventory(resolved)), "dispositions": counts,
                "ceiling": {"privateOnly": True, "draftOnly": True, "noPublication": True, "noLms": True,
                            "noRelease": True, "noBinder": True}}

    def _produce_weeks(self, record, input_root):
        resolved = core.read_yaml(os.path.join(input_root, record["resolvedPlanFile"]))
        out = {}
        for entry in self._inventory(resolved):
            if entry.get("disposition") != "produce":
                continue
            child = entry.get("child") if isinstance(entry.get("child"), dict) else {}
            week = entry.get("week")
            if not isinstance(week, int) or isinstance(week, bool) or not bridge.HEX64_RX.match(
                    str(child.get("plan_digest") or "")) or not bridge.SAFE_REL_RX.match(str(child.get("plan_ref") or "")):
                raise BridgeRefusal("kernel_refused", "the resolved program plan names a week it does not identify")
            out[week] = child
        return out

    def stage_keys(self):
        return ("weeks",)

    def stage(self, record, params, input_root, version, auth, root):
        weeks = bridge._require_list(params, "weeks", "params", core.MAX_PROGRAM_ENTRIES)
        wanted = self._produce_weeks(record, input_root)
        given = {}
        for index, item in enumerate(weeks):
            where = "params.weeks[%d]" % index
            if not isinstance(item, dict):
                raise BridgeRefusal("malformed_request", "%s must be an object" % where)
            bridge._closed_keys(item, ("week", "document"), where)
            week = item.get("week")
            if not isinstance(week, int) or isinstance(week, bool) or week in given:
                raise BridgeRefusal("malformed_request", "%s.week must be a week number, each once" % where)
            given[week] = item.get("document")
        if sorted(given) != sorted(wanted):
            raise BridgeRefusal("malformed_request", "the staged weeks must be exactly the program's produce weeks, "
                                "each once", {"missing": sorted(set(wanted) - set(given)),
                                              "unexpected": sorted(set(given) - set(wanted))})
        files, entries = [], []
        for week in sorted(wanted):
            child = wanted[week]
            document = _bind_document(given[week], child["plan_ref"], child["plan_digest"],
                                      "params.weeks[week %d].document" % week)
            name = core.job_file_name("guide_document", record["jobId"], version, ".week%02d.yml" % week)
            item = _publish(input_root, name, core.yaml_bytes(document), "params.weeks[week %d]" % week)
            files.append(item)
            entries.append({"week": week, "path": name, "sha256": item["sha256"],
                            "child_plan_digest": child["plan_digest"]})
        manifest = {"schema_type": PROGRAM_DOCUMENTS_SCHEMA, "program_plan_digest": record["planDigest"],
                    "entries": entries}
        manifest_name = core.job_file_name("guide_documents", record["jobId"], version)
        files.append(_publish(input_root, manifest_name, core.yaml_bytes(manifest), "the documents manifest"))
        return {"files": files, "primaryFile": manifest_name,
                "entries": [{"week": e["week"], "file": e["path"], "sha256": e["sha256"]} for e in entries]}

    def production_file_key(self):
        return "documentsFile"

    def toolchain_gate(self, record, toolchain, input_root):
        return "not_applicable"

    def production_args(self, step, record, entry, input_root, toolchain):
        return ["weekly-guide-program-produce", "--plan", os.path.join(input_root, record["resolvedPlanFile"]),
                "--approval", os.path.join(input_root, record["approvalRef"]),
                "--documents", os.path.join(input_root, entry["primaryFile"]), "--input-root", input_root, "--json"]

    def production_projection(self, step, record, result):
        resolved = core.read_yaml(os.path.join(record["inputRoot"], record["resolvedPlanFile"]))
        counts, outputs = {}, []
        delivery_root = (record.get("deliveryRoots") or [None])[0]
        for entry in self._inventory(resolved):
            key = bridge._safe_label(entry.get("disposition"), 32)
            counts[key] = counts.get(key, 0) + 1
            child = entry.get("child") if isinstance(entry.get("child"), dict) else {}
            if entry.get("disposition") != "produce":
                continue
            for base, rel in ((record["targetRoot"], "%s/%s" % (child.get("target_rel"), REVIEW_PDF)),
                              (delivery_root, child.get("delivery_pdf_rel"))):
                if not base or not rel or not bridge.SAFE_REL_RX.match(str(rel)):
                    continue
                facts = core.pdf_facts(os.path.join(base, *str(rel).split("/")))
                outputs.append(dict(facts or {"sha256": None, "bytes": None},
                                    name=("delivery:" if base == delivery_root else "") + str(rel)))
        binders = []
        for base in (record["targetRoot"], delivery_root):
            if base and os.path.isdir(base):
                for dirpath, _dirnames, filenames in os.walk(base):
                    binders += [n for n in filenames if "binder" in n.lower()]
        produced = [w for w in (result.get("produced_weeks") or []) if isinstance(w, int) and not isinstance(w, bool)]
        return {"idempotent": bool(result.get("idempotent")), "settled": bool(result.get("settled")),
                "producedWeeks": produced,
                "manifestSha256": (result.get("manifest_sha256")
                                   if bridge.HEX64_RX.match(str(result.get("manifest_sha256") or "")) else None),
                "accounting": {"dispositions": counts,
                               "producedEqualsPlanned": sorted(produced) == sorted(
                                   self._produce_weeks(record, record["inputRoot"])),
                               "binderFiles": len(binders)},
                "outputs": outputs}


WORKFLOWS = (WeeklyGuide(), GuideProgram())
