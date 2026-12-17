#!/usr/bin/env python3
"""curriculum-agent-v3 - the Studio Authoring Bridge's ASSESSMENT workflows (candidate, 0.16.0, inactive).

Two workflows, each driving its UNCHANGED kernel through scripts/assessment_production_cli.py under the
discipline scripts/_studio_workflow_core.py gives every workflow:

- `assessment_draft` (operations `assessment_*`): one key-free private assessment draft and its local
  preview, through scripts/_assessment_draft.py (`draft-plan`, `draft-approve`, `source-check`,
  `draft-produce`, `draft-revise`, `draft-render`).
- `assessment_program` (operations `assessment_program_*`): a whole course's planned assessments, each
  produced as such a draft, with the program's own accounting, through scripts/_assessment_program.py
  (`program-plan`, `program-approve`, `program-produce`).

THE CEILING IS KEY-FREE. A plan must hold its own ceiling (draft_only, no_publication, no_lms, no_release,
no_answer_material, each true), names no private material (a bank, a key, a rubric, a prior or secure
assessment, a private read or a private-content grant), and binds no source on a private path. The
kernel's approval must state the scope `private_assessment_draft_and_preview` (one draft) or
`private_assessment_program_drafts` (a program) with every `grants_no_authority` entry false, or no
decision is bound. Drafted content is checked by the kernel's own `source-check` before it is kept.

THE APPEARANCE IS THE PLAN'S, AND THERE IS NO FALLBACK. A plan whose resolved `pdf_appearance` is a tagged
profile is produced only with the caller's `toolchain.texToolchainRoot`, passed to the kernel as its own
`--tex-toolchain-root`; without it the step is refused before the reservation is consumed and before the
kernel runs, and the bridge never turns a tagged plan into an untagged one. An untagged plan takes no
tagged toolchain. XeLaTeX, pdftotext, pdfinfo and pdffonts are found by the kernel as it always finds them,
or from the folders and files the caller names in `toolchain`.
"""
from __future__ import annotations

import os

import _studio_authoring_bridge as bridge
import _studio_workflow_core as core

BridgeRefusal = bridge.BridgeRefusal

ASSESSMENT_CLI = "assessment_production_cli.py"
ASSESSMENT_CEILING_KEYS = ("draft_only", "no_publication", "no_lms", "no_release", "no_answer_material")
PRIVATE_MATERIAL_KEYS = core.PRIVATE_MATERIAL_KEYS
PRIVATE_PATH_TOKENS = core.PRIVATE_PATH_TOKENS
DRAFT_SCOPE = "private_assessment_draft_and_preview"
PROGRAM_SCOPE = "private_assessment_program_drafts"
ASSESSMENT_GRANTS = ("publication", "deployment", "lms_write", "release", "answer_key_creation",
                     "scoring_authority", "secure_variant_creation", "correctness_certification",
                     "accessibility_certification", "private_content_access")
ASSESSMENT_TOOLCHAIN_KEYS = ("texToolchainRoot", "xelatexFolder", "pdftotextPath", "pdfinfoPath", "pdffontsPath")
PREVIEW_NAME = "assessment.pdf"
PROGRAM_RECORDS_REL = ("_state", "assessment_program", "records")


def appearance_of(plan):
    """'tagged' when a resolved plan's pdf_appearance names a tagged profile, else 'untagged'."""
    appearance = plan.get("pdf_appearance") if isinstance(plan.get("pdf_appearance"), dict) else {}
    return "tagged" if "tagged" in str(appearance.get("profile") or "").lower() else "untagged"


def appearance_gate(appearances, toolchain):
    """NO SILENT FALLBACK. A tagged plan needs the tagged toolchain root; an untagged plan takes none."""
    labels = set(appearances)
    if "tagged" in labels and not toolchain.get("texToolchainRoot"):
        raise BridgeRefusal(
            "malformed_request",
            "this plan's appearance is a tagged profile, and a tagged draft is produced only with "
            "params.toolchain.texToolchainRoot; the bridge never falls back to an untagged profile. Nothing was "
            "consumed and the kernel was not run.", {"rule": "tagged_toolchain_root_required"})
    if "tagged" not in labels and toolchain.get("texToolchainRoot"):
        raise BridgeRefusal(
            "malformed_request",
            "this plan's appearance is untagged, so it takes no tagged toolchain root; a plan's appearance is "
            "changed only by a new plan and its own approval", {"rule": "untagged_plan_takes_no_tagged_toolchain"})
    if labels == {"tagged"}:
        return "tagged"
    return "mixed" if "tagged" in labels else "untagged"


def _tex_args(toolchain, appearance):
    return ["--tex-toolchain-root", toolchain["texToolchainRoot"]] if appearance in ("tagged", "mixed") else []


def _screen_plan(plan, where):
    core.screen_private_keys(plan, PRIVATE_MATERIAL_KEYS, where)
    core.require_ceiling(plan, ASSESSMENT_CEILING_KEYS, where)


def _check_source(spec, record, input_root, plan_rel, source_rel, root, auth, where):
    """The kernel's own `source-check`: the content against its prepared plan, nothing written. A refusal is the
    content's, so it is refused `source_rejected` with the kernel's own reason."""
    scrub = core.scrubber_for(record, input_root, auth, root)
    completed = core.run_cli(spec, ["source-check", "--plan", plan_rel, "--source", source_rel,
                                    "--input-root", input_root, "--json"], root)
    try:
        return core.kernel_json(completed, "source_check", scrub)
    except BridgeRefusal as refusal:
        if refusal.code != "kernel_refused":
            raise
        raise BridgeRefusal("source_rejected", refusal.message,
                            {"where": where, "rule": "kernel_source_check", "step": "source_check"})


def _stage_one(spec, record, input_root, plan_rel, plan_ref, plan_digest, source, final_rel, root, auth, where):
    """Write one drafted assessment content file: kernel-checked first, then published once."""
    if not isinstance(source, dict):
        raise BridgeRefusal("malformed_request", "%s must be an object" % where)
    bridge._closed_keys(source, ("sourceId", "document"), where)
    source_id = bridge._require_str(source, "sourceId", where, bridge.SAFE_NAME_RX, 128)
    document = core.screen_document(source.get("document"), "%s.document" % where)
    core.screen_private_keys(document, PRIVATE_MATERIAL_KEYS, "%s.document" % where)
    body = {"schema_type": "assessment_draft_source", "source_id": source_id, "plan_ref": plan_ref,
            "plan_digest": plan_digest, "document": document}
    data = core.yaml_bytes(body)
    final_path = bridge._join_checked(input_root, final_rel, where)
    pending_rel = final_rel[:-len(".yml")] + ".%s.check.yml" % bridge.sha256_bytes(data)[:12]
    pending_path = bridge._join_checked(input_root, pending_rel, where)
    os.makedirs(os.path.dirname(final_path), exist_ok=True)
    with open(pending_path, "wb") as handle:
        handle.write(data)
    try:
        checked = _check_source(spec, record, input_root, plan_rel, pending_rel, root, auth, where)
        core.publish_once(data, final_path, where)
    finally:
        if os.path.exists(pending_path):
            os.remove(pending_path)
    return ({"name": final_rel, "sha256": bridge.sha256_bytes(data), "bytes": len(data)},
            checked.get("questions") if isinstance(checked.get("questions"), int) else None,
            len(checked.get("wording") or []) if isinstance(checked.get("wording"), list) else 0)


class AssessmentDraft(core.Workflow):
    name = "assessment_draft"
    prefix = "assessment"
    cli = ASSESSMENT_CLI
    steps = ("produce", "revise")
    approval_scope = DRAFT_SCOPE
    approval_grants = ASSESSMENT_GRANTS
    toolchain_keys = ASSESSMENT_TOOLCHAIN_KEYS
    stage_runs_kernel = True
    ceiling_keys = ASSESSMENT_CEILING_KEYS
    path_tokens = PRIVATE_PATH_TOKENS

    def plan_args(self, plan_file, input_root):
        return ["draft-plan", "--plan", plan_file, "--input-root", input_root, "--json"]

    def plan_result(self, result, input_root):
        return {"resolved": str(result.get("resolved_plan") or ""), "summary": str(result.get("approval_summary") or ""),
                "planDigest": str(result.get("plan_digest") or ""),
                "summaryDigest": str(result.get("summary_sha256") or ""),
                "question": result.get("approval_question")}

    def approve_args(self, resolved_plan_file, input_root, decision):
        args = ["draft-approve", "--plan", resolved_plan_file, "--input-root", input_root,
                "--approved-by", decision["approvedBy"], "--response", decision["response"],
                "--approved-on", decision["approvedOn"], "--recorded-by", decision["recordedBy"]]
        if decision.get("verbatim"):
            args += ["--verbatim", decision["verbatim"]]
        return args + ["--json"]

    def approval_result(self, result, input_root):
        return str(result.get("approval") or ""), str(result.get("approval_id") or "")

    def screen_request(self, plan, input_root, auth, root):
        _screen_plan(plan, "the plan")
        # A RENDER FINDS ITS DRAFT BY THE APPROVAL'S OWN TARGET TEXT, compared exactly; a target written in any
        # other form than this platform's own absolute form could be produced and then never rendered again.
        target = str(plan.get("target_root") or "")
        if target and (not os.path.isabs(target) or os.path.normpath(target) != target):
            raise BridgeRefusal(
                "path_rejected",
                "the plan's target_root must be written as this platform's own absolute path, so the draft it names "
                "can be rendered again under its approval", {"where": "the plan's target_root",
                                                             "rule": "target_not_native_form"})

    def display(self, resolved):
        course = resolved.get("course") if isinstance(resolved.get("course"), dict) else {}
        assessment = resolved.get("assessment") if isinstance(resolved.get("assessment"), dict) else {}
        expectations = resolved.get("expectations") if isinstance(resolved.get("expectations"), dict) else {}
        count = expectations.get("item_count")
        return {"courseTitle": bridge._safe_label(course.get("title"), 200),
                "assessmentTitle": bridge._safe_label(assessment.get("title"), 200),
                "family": bridge._safe_label(assessment.get("family"), 64),
                "itemCount": count if isinstance(count, int) and not isinstance(count, bool) else None,
                "appearance": appearance_of(resolved),
                "ceiling": {"draftOnly": True, "noPublication": True, "noLms": True, "noRelease": True,
                            "noAnswerMaterial": True}}

    def stage_keys(self):
        return ("source",)

    def stage(self, record, params, input_root, version, auth, root):
        final_rel = core.job_file_name("assessment_source", record["jobId"], version)
        item, questions, wording = _stage_one(self, record, input_root, record["resolvedPlanFile"],
                                              record["resolvedPlanFile"], record["planDigest"],
                                              params.get("source"), final_rel, root, auth, "params.source")
        return {"files": [item], "primaryFile": final_rel, "questionCount": questions, "wordingNotes": wording}

    def production_file_key(self):
        return "sourceFile"

    def toolchain_gate(self, record, toolchain, input_root):
        resolved = core.read_yaml(os.path.join(input_root, record["resolvedPlanFile"]))
        return appearance_gate([appearance_of(resolved)], toolchain)

    def production_args(self, step, record, entry, input_root, toolchain):
        appearance = appearance_of(core.read_yaml(os.path.join(input_root, record["resolvedPlanFile"])))
        return (["draft-produce" if step == "produce" else "draft-revise", "--plan", record["resolvedPlanFile"],
                 "--approval", record["approvalRef"], "--source", entry["primaryFile"], "--input-root", input_root]
                + _tex_args(toolchain, appearance) + ["--json"])

    def _preview(self, record, result):
        facts = core.pdf_facts(os.path.join(record["targetRoot"], PREVIEW_NAME))
        reported = str(result.get("draft_root") or "")
        return {"idempotent": bool(result.get("idempotent")),
                "nPages": result.get("n_pages") if isinstance(result.get("n_pages"), int) else None,
                "revisionSeq": result.get("revision_seq") if isinstance(result.get("revision_seq"), int) else None,
                "pdfReproducible": bool(result.get("pdf_reproducible")),
                "draftRootIsTarget": bool(reported) and bridge._normalized(reported) == bridge._normalized(
                    record["targetRoot"]),
                "outputs": [] if facts is None else [dict(facts, name=PREVIEW_NAME)]}

    def production_projection(self, step, record, result):
        return self._preview(record, result)

    def render_args(self, record, input_root, toolchain):
        appearance = appearance_of(core.read_yaml(os.path.join(input_root, record["resolvedPlanFile"])))
        return (["draft-render", "--draft-root", record["declaredTarget"], "--approval", record["approvalRef"],
                 "--input-root", input_root] + _tex_args(toolchain, appearance) + ["--json"])

    def render_projection(self, record, result):
        return self._preview(record, result)


class AssessmentProgram(core.Workflow):
    name = "assessment_program"
    prefix = "assessment_program"
    cli = ASSESSMENT_CLI
    program = True
    steps = ("produce",)
    approval_scope = PROGRAM_SCOPE
    approval_grants = ASSESSMENT_GRANTS
    toolchain_keys = ASSESSMENT_TOOLCHAIN_KEYS
    stage_runs_kernel = True
    ceiling_keys = ASSESSMENT_CEILING_KEYS
    path_tokens = PRIVATE_PATH_TOKENS

    def plan_args(self, plan_file, input_root):
        return ["program-plan", "--plan", plan_file, "--input-root", input_root, "--json"]

    def plan_result(self, result, input_root):
        return AssessmentDraft.plan_result(self, result, input_root)

    def approve_args(self, resolved_plan_file, input_root, decision):
        args = AssessmentDraft.approve_args(self, resolved_plan_file, input_root, decision)
        args[0] = "program-approve"
        return args

    def approval_result(self, result, input_root):
        return str(result.get("approval") or ""), str(result.get("approval_id") or "")

    def screen_request(self, plan, input_root, auth, root):
        _screen_plan(plan, "the program plan")

    def display(self, resolved):
        course = resolved.get("course") if isinstance(resolved.get("course"), dict) else {}
        program = resolved.get("program") if isinstance(resolved.get("program"), dict) else {}
        artifacts = [a for a in (resolved.get("artifacts") or []) if isinstance(a, dict)]
        counts = {}
        for artifact in artifacts:
            key = bridge._safe_label(artifact.get("disposition"), 32)
            counts[key] = counts.get(key, 0) + 1
        return {"courseTitle": bridge._safe_label(course.get("title"), 200),
                "programTitle": bridge._safe_label(program.get("title"), 200),
                "artifactCount": len(artifacts), "dispositions": counts,
                "ceiling": {"draftOnly": True, "noPublication": True, "noLms": True, "noRelease": True,
                            "noAnswerMaterial": True}}

    def _produce_artifacts(self, record, input_root):
        resolved = core.read_yaml(os.path.join(input_root, record["resolvedPlanFile"]))
        out = []
        for artifact in resolved.get("artifacts") or []:
            if not isinstance(artifact, dict) or artifact.get("disposition") != "produce":
                continue
            child = artifact.get("child_plan") if isinstance(artifact.get("child_plan"), dict) else {}
            artifact_id = str(artifact.get("artifact_id") or "")
            resolved_ref = str(child.get("resolved_ref") or "")
            if not bridge.SAFE_NAME_RX.match(artifact_id) or not bridge.SAFE_REL_RX.match(resolved_ref) \
                    or not bridge.HEX64_RX.match(str(child.get("plan_digest") or "")):
                raise BridgeRefusal("kernel_refused", "the resolved program plan names a child it does not identify")
            out.append((artifact_id, resolved_ref, str(child["plan_digest"])))
        return out

    def stage_keys(self):
        return ("children",)

    def stage(self, record, params, input_root, version, auth, root):
        children = bridge._require_list(params, "children", "params", core.MAX_PROGRAM_ENTRIES)
        wanted = {artifact_id: (ref, digest) for artifact_id, ref, digest in self._produce_artifacts(record, input_root)}
        given = {}
        for index, child in enumerate(children):
            where = "params.children[%d]" % index
            if not isinstance(child, dict):
                raise BridgeRefusal("malformed_request", "%s must be an object" % where)
            bridge._closed_keys(child, ("artifactId", "sourceId", "document"), where)
            artifact_id = bridge._require_str(child, "artifactId", where, bridge.SAFE_NAME_RX, 128)
            if artifact_id in given:
                raise BridgeRefusal("malformed_request", "each produce artifact is staged once")
            given[artifact_id] = child
        if sorted(given) != sorted(wanted):
            raise BridgeRefusal("malformed_request", "the staged children must be exactly the program's produce "
                                "artifacts, each once", {"missing": sorted(set(wanted) - set(given)),
                                                         "unexpected": sorted(set(given) - set(wanted))})
        files, entries = [], []
        for artifact_id in sorted(wanted):
            resolved_ref, digest = wanted[artifact_id]
            child = given[artifact_id]
            source = {"sourceId": child.get("sourceId"), "document": child.get("document")}
            item, questions, wording = _stage_one(
                self, record, input_root, resolved_ref, os.path.basename(resolved_ref), digest, source,
                "children/%s.source.yml" % artifact_id, root, auth, "params.children[%s]" % artifact_id)
            files.append(item)
            entries.append({"artifactId": artifact_id, "questionCount": questions, "wordingNotes": wording})
        return {"files": files, "primaryFile": None, "entries": entries}

    def toolchain_gate(self, record, toolchain, input_root):
        appearances = []
        for _artifact_id, resolved_ref, _digest in self._produce_artifacts(record, input_root):
            child = core.read_yaml(bridge._join_checked(input_root, resolved_ref, "a child plan"))
            appearances.append(appearance_of(child))
        if not appearances:
            raise BridgeRefusal("malformed_request", "this program produces nothing")
        return appearance_gate(appearances, toolchain)

    def production_args(self, step, record, entry, input_root, toolchain):
        appearance = self.toolchain_gate(record, toolchain, input_root)
        return (["program-produce", "--plan", record["resolvedPlanFile"], "--approval", record["approvalRef"],
                 "--input-root", input_root] + _tex_args(toolchain, appearance) + ["--json"])

    def production_projection(self, step, record, result):
        resolved = core.read_yaml(os.path.join(record["inputRoot"], record["resolvedPlanFile"]))
        counts = {}
        for artifact in resolved.get("artifacts") or []:
            if isinstance(artifact, dict):
                key = bridge._safe_label(artifact.get("disposition"), 32)
                counts[key] = counts.get(key, 0) + 1
        produced = [str(x) for x in (result.get("produced") or []) if bridge.SAFE_NAME_RX.match(str(x))]
        outputs = []
        for artifact_id in produced:
            rel = "assessments/%s/%s" % (artifact_id, PREVIEW_NAME)
            facts = core.pdf_facts(os.path.join(record["targetRoot"], "assessments", artifact_id, PREVIEW_NAME))
            outputs.append(dict(facts or {"sha256": None, "bytes": None}, name=rel))
        records_dir = os.path.join(record["targetRoot"], *PROGRAM_RECORDS_REL)
        return {"produced": produced, "producedCount": len(produced),
                "accounting": {"dispositions": counts,
                               "producedEqualsPlanned": sorted(produced) == sorted(
                                   a for a, _r, _d in self._produce_artifacts(record, record["inputRoot"])),
                               "programRecords": sorted(name for name in (os.listdir(records_dir)
                                                                          if os.path.isdir(records_dir) else [])
                                                        if name.endswith((".yml", ".md")))},
                "outputs": outputs}


WORKFLOWS = (AssessmentDraft(), AssessmentProgram())
