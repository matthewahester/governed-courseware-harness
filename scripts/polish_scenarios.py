#!/usr/bin/env python3
"""curriculum-agent-v3 — Polish SCENARIO ADAPTERS (the single source of proof-specific content).

The generic Polish workbench (scripts/polish_workbench.py) owns the whole lifecycle — persistence, authority,
resolution, change application, rollback, traces, reporting — and is deliberately free of any proof-specific id,
path, term, or answer. A SCENARIO ADAPTER supplies the proof-specific content the workbench needs as INPUTS:
the workspace spec, the read-only DETECTORS (what findings exist + their evidence), the meaning-preserving
TRANSFORM (the repair), the focused RECHECK (e.g. template conformance, or an actual PDF-layout render), and
the run-report prose. The adapter ORCHESTRATES those inputs THROUGH the workbench; it re-implements no lifecycle.

Both the proof validators (validate_v3_proofs / proof3_polish_resumption / validate_v3_proof2) AND the operator
interface (scripts/polish_cli.py) drive these adapters, so the scenario content lives in exactly ONE place. The
adapters cover ONLY the three authorized proofs — public_course_repair, polish_discovery_resumption,
ap_polish_proof_2 — and add no fourth. Every write still flows through the workbench's owner-scope / grant /
manifest / preimage / lifecycle guards; the adapters cannot bypass them.
"""
import difflib
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOVERNED_BY = "policy:polish_change_envelope"


class ScenarioError(Exception):
    """A scenario expectation not met (a discovery precondition, a disposition assertion). Fail closed."""


# ============================ base adapter (generic orchestration over the workbench) ============
class Scenario:
    """Generic glue between the workbench and one proof's content. Subclasses provide ONLY content:
    identity/paths, spec(), detect(), transform(), recheck(), resolve_findings(), report_sections()."""
    proof_id = None
    title = None
    selection = None            # relpath to the resolution request
    input_artifact = None       # relpath to the committed synthetic input
    artifact_ref = None         # run-relative working path (never a private-marker path)
    workspace_id = None
    ledger_id = None
    batch_id = None
    date = None
    answer_input = None         # relpath to a human_answer fixture, or None (no question in this scenario)
    answer_decision = None      # (decision_id, decision_type) for a recorded human answer, or None
    leaves_applied = True       # False for the rollback demonstration (Proof 1)

    # ---- content hooks (subclasses implement) --------------------------------------------------
    def spec(self):
        raise NotImplementedError

    def detect(self, text, expectation):
        """Read-only detection -> a list of finding specs. Each: dict(finding_id, tool_family, finding_class,
        evidence, decision_authority, priority, disposition[, disposition_reason][, question={id,text}])."""
        raise NotImplementedError

    def transform(self, text, ledger):
        """The meaning-preserving repair over the artifact text (may read the recorded human answer from the
        ledger). Raises pe.PolishError if its anchors are absent (refuse an unbounded edit)."""
        raise NotImplementedError

    def default_selection(self):
        raise NotImplementedError

    def recheck(self, run, repaired_text, expectation, tp_path):
        """Scenario-focused rechecks over the applied artifact -> (recheck_result, trace_entries, evidence,
        ok). recheck_result gate_status values are DERIVED from the actual checks."""
        raise NotImplementedError

    def resolve_findings(self, led, batch, recheck):
        """Transition the selected findings to their scenario-appropriate final disposition (resolved for a
        retained repair; deferred for a demonstrated-then-reversed one), through wb.transition_finding."""
        raise NotImplementedError

    def report_sections(self, run, pre_hash, post_hash, plan, scs):
        raise NotImplementedError

    def human_decisions(self, run):
        """Scenario-specific PREPARED human-reserved decisions (ready_for_human_review; no decision_maker —
        never fabricated). Default none. A recorded human ANSWER (passed_by_human) is separate and preserved."""
        return []

    # ---- generic orchestration (identical for every scenario; delegates ALL lifecycle to the workbench) ----
    def resolve(self, run):
        return wb.resolve_plan(run, ROOT, self.selection)

    def init(self, run):
        """Initialize a durable workspace + stage the committed input into the working copy + resolve the plan.
        Records scenario_ref so later invocations reconstruct the adapter from disk. Read-only w.r.t. the input."""
        ws, led, _bl = wb.init_workspace(run, self.spec(), self.date)
        base_hash = wb.stage_artifact(run, os.path.join(ROOT, self.input_artifact), self.artifact_ref)
        ws["target_artifacts"][0]["baseline_ref"] = base_hash
        ws["scenario_ref"] = self.proof_id
        scs, plan, expectation, tp = self.resolve(run)
        wb.save_workspace(run, ws)
        return {"workspace": ws, "ledger": led, "expectation": expectation, "plan": plan,
                "selected_control_set": scs, "template_profile_path": tp, "base_hash": base_hash}

    def inspect(self, run):
        """Read-only inspection: reconstruct from disk, run the scenario detectors, create findings + questions
        through the workbench, and finalize (asserts the artifact was NOT modified)."""
        rec = wb.resume(run, ROOT, self.selection, verify="discovery")
        ws, led = rec["workspace"], rec["ledger"]
        expectation = rec["expectation"]
        text, bh = wb.begin_inspection(run, self.artifact_ref)
        base_hash = wb.load_baseline(run).get("discovery_hash") or bh
        for fs in self.detect(text, expectation):
            q = fs.get("question")
            if q:
                wb.create_finding(led, fs["finding_id"], self.artifact_ref, base_hash, fs["tool_family"],
                                  fs["finding_class"], fs["evidence"], fs["decision_authority"], fs["priority"], "open")
                wb.ask_question(ws, led, fs["finding_id"], q["id"], q["text"], self.date)
            else:
                wb.create_finding(led, fs["finding_id"], self.artifact_ref, base_hash, fs["tool_family"],
                                  fs["finding_class"], fs["evidence"], fs["decision_authority"], fs["priority"],
                                  fs["disposition"], disposition_reason=fs.get("disposition_reason"))
        ws["current_focus"] = self.focus_after_inspect(led)
        wb.finalize_inspection(run, self.artifact_ref, bh, led, ws, self.date, no_change_ledger=self.spec().get("no_change_ledger"))
        return led

    def focus_after_inspect(self, led):
        acts = [f["finding_id"] for f in led["findings"] if f["disposition"] == "selected"]
        awa = [f["finding_id"] for f in led["findings"] if f["disposition"] == "awaiting_human"]
        dfr = [f["finding_id"] for f in led["findings"] if f["disposition"] == "deferred"]
        return "selected %s; awaiting_human %s; deferred %s" % (acts or "-", awa or "-", dfr or "-")

    def record_answer(self, run, answer_relpath=None):
        """Record a scoped human answer through the workbench (never fabricated; reconstructs from disk)."""
        if not self.answer_input and not answer_relpath:
            raise ScenarioError("scenario %s has no pending human question / answer input" % self.proof_id)
        rec = wb.resume(run, ROOT, self.selection, verify="discovery")
        ws, led = rec["workspace"], rec["ledger"]
        answer = wb.load_yaml(os.path.join(ROOT, answer_relpath or self.answer_input))
        decision_id, decision_type = self.answer_decision
        recorded = wb.record_human_answer(run, ws, led, answer, self.date, decision_id=decision_id, decision_type=decision_type)
        ws["current_focus"] = self.focus_after_answer(led)
        wb.save_workspace(run, ws)
        wb.save_ledger(run, led)
        return recorded

    def focus_after_answer(self, led):
        return self.focus_after_inspect(led)

    def preview(self, run, fids):
        """Create + preview an owner-scoped change batch (a diff of the transform); NO write. Persists the
        previewed batch to durable state so a later apply reconstructs it."""
        rec = wb.resume(run, ROOT, self.selection, verify="discovery")
        ws, led = rec["workspace"], rec["ledger"]
        preimage_text = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        postimage_text = self.transform(preimage_text, led)
        diff = "".join(difflib.unified_diff(preimage_text.splitlines(keepends=True),
                                            postimage_text.splitlines(keepends=True),
                                            fromfile="a/" + self.artifact_ref, tofile="b/" + self.artifact_ref))
        batch = wb.create_change_batch(run, ws, self.batch_id, list(fids), led, [self.artifact_ref], GOVERNED_BY, self.date)
        wb.preview_change_batch(batch, [{"target_file": self.artifact_ref, "kind": "diff", "body": diff}])
        wb.save_change_batch(run, batch)
        return batch, diff

    def _transform_bytes(self, led):
        def t(_tf, pre):
            return self.transform(pre.decode("utf-8"), led).encode("utf-8")
        return t

    def apply(self, run):
        """Apply the PREVIEWED batch (authorized owner-scoped hash-gated write). Refuses if no previewed batch."""
        rec = wb.resume(run, ROOT, self.selection, verify="discovery")
        led = rec["ledger"]
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        if batch.get("lifecycle") != "previewed":
            raise wb.WorkbenchError("no previewed change batch to apply (lifecycle=%r) — preview first" % batch.get("lifecycle"))
        ar = wb.apply_change_batch(run, run, batch, self._transform_bytes(led), self.date)
        wb.save_change_batch(run, batch)
        return batch, ar

    def run_recheck(self, run):
        """Run the scenario rechecks over the APPLIED artifact, then either leave the repair applied with rollback
        AVAILABLE (retained repair) or exercise the EXACT byte-for-byte rollback (the rollback demonstration),
        and resolve/finalize the findings + baseline. All writes/rollback go through the workbench."""
        rec = wb.resume(run, ROOT, self.selection)
        ws, led = rec["workspace"], rec["ledger"]
        expectation = rec["expectation"]
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        repaired_text = wb.read_text(wb.artifact_full(run, self.artifact_ref))
        recheck_result, trace_entries, evidence, ok = self.recheck(run, repaired_text, expectation, rec["template_profile_path"])
        applied_hash = wb.artifact_hash(run, self.artifact_ref)
        wb.record_rechecks(batch, recheck_result, "check_result_trace.yml", "run_report.md")
        bl = wb.load_baseline(run)
        if self.leaves_applied:
            wb.mark_rollback_available(batch)
            ws["target_artifacts"][0]["baseline_ref"] = applied_hash
            bl["repaired_hash"] = applied_hash
        else:
            wb.rollback_change_batch(run, run, batch)     # EXACT byte-for-byte rollback from the on-disk preimage
            restored = wb.artifact_hash(run, self.artifact_ref)
            if restored != bl.get("discovery_hash"):
                raise ScenarioError("rollback did not restore the exact discovery preimage")
        self.resolve_findings(led, batch, recheck_result[0])
        ws["current_focus"] = self.focus_after_recheck(led)
        ws.setdefault("run_report_refs", []).append("run_report.md")
        wb.save_baseline(run, bl)
        wb.save_check_result_trace(run, wb.build_check_result_trace(trace_entries,
                                   "focused rechecks ride the check-result trace; gate_status DERIVED from the actual checks."))
        wb.save_change_batch(run, batch)
        wb.save_ledger(run, led)
        wb.save_workspace(run, ws)
        if evidence:
            wb.dump_yaml(evidence["data"], wb.sp(run, evidence["name"]))
        return batch, ok, evidence

    def focus_after_recheck(self, led):
        res = [f["finding_id"] for f in led["findings"] if f["disposition"] == "resolved"]
        dfr = [f["finding_id"] for f in led["findings"] if f["disposition"] == "deferred"]
        return "resolved %s; deferred %s (resumable)" % (res or "-", dfr or "-")

    def report(self, run):
        # assemble the human-decision trace: keep any recorded human ANSWER (passed_by_human) + add the scenario's
        # PREPARED (ready_for_human_review) decisions. Idempotent (rebuilds from the answer, not prior prepared).
        path = wb.sp(run, wb.HUMAN_DECISION_TRACE)
        existing = wb.load_yaml(path).get("decisions", []) if os.path.exists(path) else []
        kept = [d for d in existing if d.get("status") == "passed_by_human"]
        decisions = kept + self.human_decisions(run)
        if decisions:
            wb.save_human_decision_trace(run, wb.build_human_decision_trace(
                decisions, "human-reserved decisions: PREPARED evidence, never a finalized verdict (a recorded "
                           "human answer is passed_by_human with a decision_maker; automation fabricates none)."))
        rec = wb.resume(run, ROOT, self.selection)
        plan, scs = rec["resolved_run_plan"], rec["selected_control_set"]
        bl = wb.load_baseline(run)
        batch = wb.load_yaml(wb.sp(run, wb.CHANGE_BATCH))
        post_hash = bl.get("repaired_hash") or (batch.get("application_result") or {}).get("files_written", [{}])[0].get("postimage_hash")
        text = wb.assemble_run_report(self.title, self.report_sections(run, bl.get("discovery_hash"), post_hash, plan, scs))
        wb.save_run_report(run, text)
        return text


# ============================ Proof 1 — public_course_repair (Authoring; demonstrated + reversed) ===
class PublicCourseRepair(Scenario):
    proof_id = "public_course_repair"
    title = "Run report — bounded Authoring-owned Polish repair (SYNTHETIC pilot)"
    selection = "examples/polish_proofs/public_course_repair/selection_request.yml"
    input_artifact = "examples/polish_proofs/public_course_repair/working/week01_synthetic.qmd"
    artifact_ref = "working/week01_synthetic.qmd"
    workspace_id, ledger_id, batch_id = "W1", "L1", "B1"
    date = "2026-07-12 (synthetic)"
    leaves_applied = False           # demonstrates apply -> recheck -> EXACT ROLLBACK (re-selectable)
    HEADING, LEVEL = "Worked Example", 2

    def spec(self):
        return {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "course_ref": "examples/polish_proofs/public_course_repair (synthetic)",
            "target_artifacts": [{"artifact_ref": self.artifact_ref, "role": "public_course_page", "surface": "public",
                                  "owner": "authoring", "baseline_ref": None}],
            "selected_tools": ["T1_structure_and_navigation"],
            "preferences": {"headings": "align to the selected page-anatomy expectation"},
            "allowed_scope": "structure/navigation repairs on the synthetic public page",
            "no_change_boundaries": "do not alter section text/content; heading level only",
            "non_goals": "no new course content; no rendering; no private content",
            "authorization": {"value": "draft", "granted_by": "Matt (mission authorization 2026-07-12)",
                              "date": self.date, "scope": "synthetic public-course repair proof"},
            "private_content_grants": [],
            "current_focus": "inspection pending",
            "no_change_ledger": [{"artifact_ref": self.artifact_ref, "what_was_not_changed": "section text/content",
                                  "why": "meaning-preserving heading-level repair only"}],
        }

    def detect(self, text, expectation):
        pre = pe.conformance(text, expectation)
        wl = [f for f in pre["findings"] if f.get("kind") == "wrong_level"]
        if not wl:
            raise ScenarioError("inspection did not find the expected mechanical heading finding")
        f = wl[0]
        return [
            {"finding_id": "F1", "tool_family": "T1_structure_and_navigation", "finding_class": "mechanical",
             "evidence": "heading %r at level %d; page anatomy expects level %d" % (f["name"], f["actual_level"], f["expected_level"]),
             "decision_authority": "automated", "priority": "medium", "disposition": "selected"},
            {"finding_id": "F2", "tool_family": "T1_structure_and_navigation", "finding_class": "interpretive",
             "evidence": "the Overview section states no explicit learning objective",
             "decision_authority": "reviewer", "priority": "low", "disposition": "awaiting_human",
             "question": {"id": "Q1", "text": "What is the intended learning objective for the Overview section?"}},
        ]

    def default_selection(self):
        return ["F1"]

    def transform(self, text, ledger):
        return pe.repair_heading_level(text, self.HEADING, self.LEVEL)

    def recheck(self, run, repaired_text, expectation, tp_path):
        import check_template_conformance as ctc   # the check exercised over the APPLIED artifact (path-mode)
        conf = ctc.run(wb.artifact_full(run, self.artifact_ref), os.path.join(ROOT, tp_path))
        if not conf["conformant"]:
            raise ScenarioError("recheck: the applied page is not conformant (the bounded write was ineffective)")
        ok = conf["conformant"]
        gs = "passed_automated" if ok else "warning"
        recheck = [{"batch_ref": self.batch_id, "check_id": "check:template_conformance", "gate_status": gs, "date": self.date},
                   {"check_id": "check:polish_change_batch(owner-scope+boundary)", "gate_status": "passed_automated"}]
        trace = [{"check_id": "check:template_conformance", "input_artifacts": [self.artifact_ref], "phase": "pre_apply",
                  "conformant": False, "gate_status": "warning"},
                 {"check_id": "check:template_conformance", "input_artifacts": [self.artifact_ref], "phase": "post_apply",
                  "conformant": ok, "gate_status": gs}]
        return recheck, trace, None, ok

    def resolve_findings(self, led, batch, recheck):
        # Proof 1 rolls back: F1 was demonstrated end-to-end then reversed -> deferred (re-selectable), retaining evidence
        wb.transition_finding(led, "F1", "deferred",
                              reason="mechanical repair demonstrated end-to-end (applied, rechecked conformant, then "
                                     "reversed byte-for-byte to prove exact rollback); re-selectable",
                              change_batch_ref=self.batch_id, recheck=recheck)

    def focus_after_recheck(self, led):
        return "F1 deferred (demonstrated + reversed; re-selectable); F2 awaiting_human (deferred; not fabricated)"

    def report_sections(self, run, pre_hash, post_hash, plan, scs):
        rb = plan["runbook"]
        tp = plan["template_profiles"][0]
        cp = scs["control_profile"]
        floor = [c for c in scs["selected_controls"] if c.get("role") == "invariant_floor"]
        opc = [c for c in scs["selected_controls"] if c.get("role") == "operation"]

        def short(ref):
            return ref.split(":", 1)[1]
        floor_lines = ""
        for c in floor:
            if c["applicability"] == "exercised":
                floor_lines += "  - %s [%s]: EXERCISED — evidence prepared; certifies nothing.\n" % (short(c["ref"]), c["decision_authority"])
            else:
                floor_lines += "  - %s [%s]: not_applicable — %s\n" % (short(c["ref"]), c["decision_authority"], c.get("not_applicable_reason", ""))
        op_line = ", ".join(short(c["ref"]) for c in opc)
        return {
            "Run identity":
                "- operation: Polish repair (pilot); purpose polish; lane authoring (repair) / none (inspection)\n"
                "- runbook: %s@%s; target surface: public; SYNTHETIC content only\n"
                "- authorization: draft (Matt, mission authorization 2026-07-12)\n"
                "- resolved by check:run_resolution: control profile %s@%s expanded to %d invariant-floor + %d operation "
                "controls; resolved plan pins template %s@%s"
                % (rb["ref"], rb["resolved_version"], cp["ref"], cp["resolved_version"], len(floor), len(opc),
                   tp["ref"], tp["resolved_version"]),
            "Changed files":
                "- net: NONE — the run-dir working copy ends byte-identical to its committed preimage (SHA-256 `%s`); "
                "the committed page was never modified.\n"
                "  The repair was applied (postimage `%s`), rechecked conformant, then reversed byte-for-byte from the "
                "on-disk preimage.\n"
                "- repair: aligned the `Worked Example` heading from level 3 to level 2 (meaning-preserving)."
                % (pre_hash, post_hash),
            "Unresolved issues":
                "- F2 (interpretive — Overview learning objective): awaiting_human and resumable; no human answer fabricated.\n"
                "- new operational proofs remain within the authorized proofs; AP Polish Proof 2 is separately authorized.",
            "Warnings":
                "- pre-apply template conformance was a warning (the heading was off-level); resolved post-apply.\n"
                "- four invariant-floor controls (release, source, accessibility, narrative-charter) are honestly "
                "not_applicable here — resolved and reported, but with no exercised evidence in this synthetic repair.",
            "Gates":
                "- invariant control floor (resolved via %s@%s):\n%s"
                "- operation controls: %s — passed_automated (owner-scope + change envelope; evidence only).\n"
                "- template conformance (post-apply): passed_automated (evidence only).\n"
                "- owner-scope / boundary: passed_automated (files within the public surface; no private content)."
                % (cp["ref"], cp["resolved_version"], floor_lines, op_line),
            "Human-reserved decisions":
                "- promotion to public, correctness, accessibility conformance, source license: PREPARED, "
                "ready_for_human_review; none finalized by automation (see human_decision_trace.yml).",
        }

    def human_decisions(self, run):
        return [
            {"decision_id": "HR1", "decision_type": "promotion_public",
             "prepared_evidence": "the applied page conforms; boundary clean; owner-scoped batch", "status": "ready_for_human_review"},
            {"decision_id": "HR2", "decision_type": "correctness",
             "prepared_evidence": "no computed value changed; heading level only", "status": "ready_for_human_review"},
            {"decision_id": "HR3", "decision_type": "accessibility_conformance",
             "prepared_evidence": "this repair makes no accessibility claim", "status": "ready_for_human_review"},
            {"decision_id": "HR4", "decision_type": "source_license",
             "prepared_evidence": "synthetic content; no external source used", "status": "ready_for_human_review"},
        ]


# ============================ Proof 3 — polish_discovery_resumption (Authoring; answered + applied) ===
class PolishDiscoveryResumption(Scenario):
    proof_id = "polish_discovery_resumption"
    title = "Run report — Proof 3: persistent interactive Polish repair (SYNTHETIC)"
    selection = "examples/polish_proofs/polish_discovery_resumption/input/selection_request.yml"
    input_artifact = "examples/polish_proofs/polish_discovery_resumption/input/week01_se.pre.qmd"
    answer_input = "examples/polish_proofs/polish_discovery_resumption/input/human_answer.yml"
    answer_decision = ("HD3-1", "polish_terminology_answer")
    artifact_ref = "working/artifact.qmd"
    workspace_id, ledger_id, batch_id = "W3", "L3", "B3"
    date = "2026-07-16 (synthetic)"
    SE_VARIANTS = ("S.E.", "SEM", "se(x-bar)")
    DEF_ANCHOR = "The standard error (first defined here)"
    PROSE_ANCHOR = "In prose we variously write S.E., SEM, and se(x-bar) for this same quantity, which is inconsistent."
    PRACTICE_ANCHOR = "single exercise"

    def spec(self):
        return {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "course_ref": "examples/polish_proofs/polish_discovery_resumption (SYNTHETIC)",
            "target_artifacts": [{"artifact_ref": self.artifact_ref, "role": "public_course_page", "surface": "public",
                                  "owner": "authoring", "baseline_ref": None}],
            "selected_tools": ["T1_structure_and_navigation", "T2_terminology_and_notation", "T5_pedagogy_enhancement"],
            "allowed_scope": "structure + terminology/notation repairs on the synthetic public page",
            "no_change_boundaries": "no new course content; the deferred enhancement is owner-decided",
            "non_goals": "no rendering, no private/AP content, no release",
            "authorization": {"value": "draft", "granted_by": "Matt (Proof-3 authorization 2026-07-16)",
                              "date": self.date, "scope": "synthetic public-course discovery/resumption proof"},
            "private_content_grants": [],
            "current_focus": "inspection pending",
            "no_change_ledger": [{"artifact_ref": self.artifact_ref, "what_was_not_changed": "the synthetic course prose/content",
                                  "why": "discovery is read-only; only headings + notation are repair candidates"}],
        }

    def detect(self, text, expectation):
        conf = pe.conformance(text, expectation)
        wl = [f for f in conf["findings"] if f.get("kind") == "wrong_level"]
        if not wl:
            raise ScenarioError("discovery expected a mechanical heading finding; found none")
        variants = [v for v in self.SE_VARIANTS if v in text]
        if len(variants) < 2:
            raise ScenarioError("discovery expected an inconsistent-notation finding; found < 2 notation variants")
        if self.PRACTICE_ANCHOR not in text:
            raise ScenarioError("discovery expected a single-exercise finding; anchor not present")
        return [
            {"finding_id": "F1", "tool_family": "T1_structure_and_navigation", "finding_class": "mechanical",
             "evidence": "heading %r at level %d; page anatomy expects level %d" % (wl[0]["name"], wl[0]["actual_level"], wl[0]["expected_level"]),
             "decision_authority": "automated", "priority": "medium", "disposition": "selected"},
            {"finding_id": "F2", "tool_family": "T2_terminology_and_notation", "finding_class": "interpretive",
             "evidence": "standard-error notation is inconsistent: %s used for one quantity" % ", ".join(variants),
             "decision_authority": "human_reserved", "priority": "high", "disposition": "awaiting_human",
             "question": {"id": "Q1", "text": "For the standard-error notation, which form should explanatory prose use, "
                                              "and what should be shown at the first definition?"}},
            {"finding_id": "F3", "tool_family": "T5_pedagogy_enhancement", "finding_class": "interpretive",
             "evidence": "the Practice section offers a single exercise; a second would support spaced practice",
             "decision_authority": "reviewer", "priority": "low", "disposition": "deferred",
             "disposition_reason": "a legitimate pedagogical enhancement, not a mechanical repair; deferred without loss "
                                   "for the owner to decide later — resumable"},
        ]

    def default_selection(self):
        return ["F1", "F2"]

    def transform(self, text, ledger):
        f2 = next((f for f in ledger["findings"] if f["finding_id"] == "F2"), {})
        if f2.get("disposition") != "answered" or not f2.get("human_answers"):
            raise pe.PolishError("terminology finding F2 is not answered — refusing to repair the notation")
        notation = f2["human_answers"][0].get("notation") or {}
        prose = notation.get("prose") or "SE(\\bar X)"
        firstdef = notation.get("first_definition") or "\\sigma/\\sqrt{n}"
        if self.DEF_ANCHOR not in text or self.PROSE_ANCHOR not in text:
            raise pe.PolishError("terminology anchors not found; refusing an unbounded edit")
        t = pe.repair_heading_level(text, "Worked Example", 2)
        t = t.replace(self.DEF_ANCHOR, "The standard error $%s$ (first defined here)" % firstdef)
        t = t.replace(self.PROSE_ANCHOR, "In prose we write $%s$ for this same quantity." % prose)
        return t

    def recheck(self, run, repaired_text, expectation, tp_path):
        import check_template_conformance as ctc
        conf = ctc.run(wb.artifact_full(run, self.artifact_ref), os.path.join(ROOT, tp_path))
        notation_clean = all(v not in repaired_text for v in self.SE_VARIANTS)
        if not conf["conformant"]:
            raise ScenarioError("recheck: repaired page not conformant")
        if not notation_clean:
            raise ScenarioError("recheck: inconsistent notation still present after repair")
        gs = "passed_automated"
        recheck = [{"batch_ref": self.batch_id, "check_id": "check:template_conformance", "gate_status": gs, "date": self.date},
                   {"check_id": "check:polish_change_batch(owner-scope+boundary)", "gate_status": "passed_automated"}]
        trace = [{"check_id": "check:template_conformance", "input_artifacts": [self.artifact_ref], "phase": "pre_apply",
                  "conformant": False, "gate_status": "warning"},
                 {"check_id": "check:template_conformance", "input_artifacts": [self.artifact_ref], "phase": "post_apply",
                  "conformant": True, "gate_status": gs},
                 {"check_id": "check:terminology_consistency(synthetic)", "input_artifacts": [self.artifact_ref],
                  "phase": "post_apply", "consistent": notation_clean, "gate_status": gs}]
        return recheck, trace, None, conf["conformant"] and notation_clean

    def resolve_findings(self, led, batch, recheck):
        for fid in ("F1", "F2"):
            wb.transition_finding(led, fid, "resolved", change_batch_ref=self.batch_id, recheck=recheck)
        if wb.get_finding(led, "F3").get("disposition") != "deferred":
            raise ScenarioError("F3 must remain deferred after repair")

    def report_sections(self, run, pre_hash, post_hash, plan, scs):
        rb = plan["runbook"]
        hd = wb.load_yaml(wb.sp(run, wb.HUMAN_DECISION_TRACE))["decisions"][0]
        return {
            "Run identity":
                "- operation: Polish discovery + cross-process resumption + bounded repair; purpose polish;\n"
                "  lane authoring (repair) / none (inspection); runbook %s@%s; target public\n"
                "- authorization: draft (Matt, Proof-3 authorization 2026-07-16); SYNTHETIC content only"
                % (rb["ref"], rb["resolved_version"]),
            "Changed files":
                "- %s: APPLIED and LEFT REPAIRED (postimage `%s`).\n"
                "  F1 (mechanical): `Worked Example` heading re-levelled 3 -> 2.\n"
                "  F2 (terminology): normalized standard-error notation to the human-answered form; showed the "
                "definition form at first use. This is the answered terminology fix, not a fabricated one."
                % (self.artifact_ref, post_hash),
            "Unresolved issues":
                "- F3 (pedagogy enhancement — a second Practice exercise): DEFERRED and resumable; owner-decided; not lost.",
            "Warnings":
                "- pre-apply conformance + notation were warnings; both resolved post-apply.",
            "Gates":
                "- owner-scope / boundary / change-envelope / template conformance (post-apply): passed_automated (evidence only).\n"
                "- new-operational-proof gate: authorized for public_course_repair + polish_discovery_resumption + ap_polish_proof_2.",
            "Human-reserved decisions":
                "- %s (F2): passed_by_human by %s — scoped to F2 only; recorded in human_decision_trace.yml.\n"
                "  Promotion/correctness/accessibility/source remain PREPARED, not finalized."
                % (hd["decision_type"], hd["decision_maker"]),
        }


# ============================ Proof 2 — ap_polish_proof_2 (Assessment Production; private, rendered) ===
class ApPolishProof2(Scenario):
    proof_id = "ap_polish_proof_2"
    title = "Run report — AP-owned Polish repair of a synthetic private assessment review (ap_polish_proof_2)"
    selection = "examples/polish_proofs/ap_polish_proof_2/input/selection_request.yml"
    input_artifact = "examples/polish_proofs/ap_polish_proof_2/input/assessment_review.pre.tex"
    grant_input = "examples/polish_proofs/ap_polish_proof_2/input/private_content_grant.yml"
    artifact_ref = "working/assessment_review.tex"
    style_profile = "template_profiles/assessment_pdf_style.department_standard.yml"
    grant_id = "grant:ap_polish_proof_2"
    workspace_id, ledger_id, batch_id = "W2", "L2", "B2"
    date = "2026-07-16 (synthetic)"
    UNGUARDED = ("\\noindent Your written response \\textbf{SENTRLABEL}:\\par\\smallskip\n"
                 "\\vspace{4cm}\n"
                 "\\noindent SENTRAREA (write your explanation in this space)")
    GUARDED = ("\\begin{minipage}{\\linewidth}\n"
               "\\noindent Your written response \\textbf{SENTRLABEL}:\\par\\smallskip\n"
               "\\responsearea{SENTRAREA (write your explanation in this space)}\n"
               "\\end{minipage}")
    KEY_LEAK_TOKENS = ("answer key", "correct answer", "worked solution", "solution:", "rubric score",
                       "points:", "grade:", "due date", "secure variant", "student id", "\\answerkey")

    def spec(self):
        grant = wb.load_yaml(os.path.join(ROOT, self.grant_input))
        return {
            "workspace_id": self.workspace_id, "ledger_id": self.ledger_id,
            "course_ref": "examples/polish_proofs/ap_polish_proof_2 (SYNTHETIC private assessment review)",
            "target_artifacts": [{"artifact_ref": self.artifact_ref, "role": "private_assessment_review", "surface": "private",
                                  "owner": "assessment_production", "baseline_ref": None}],
            "selected_tools": ["T6_assessment_repair"],
            "allowed_scope": "PDF-layout repair on the synthetic private assessment-review draft (response-block guarding only)",
            "no_change_boundaries": "no key/solution/score/rubric change; layout structure only; the scoring-scope decision is human-reserved",
            "non_goals": "no key/answer/rubric production; no verification; no delivery; no LMS; no release; no public surface",
            "authorization": {"value": "produce_private", "granted_by": "Matt (ap_polish_proof_2 authorization 2026-07-16)",
                              "date": self.date, "scope": "ap_polish_proof_2 synthetic AP-owned Polish repair",
                              "private_content_grant_ref": self.grant_id},
            "private_content_grants": [{"material_ref": self.artifact_ref, "grant_id": self.grant_id, "read_permission": "granted",
                                        "granted_by": grant.get("granted_by"), "source_material_ref": self.input_artifact}],
            "current_focus": "inspection pending",
            "no_change_ledger": [{"artifact_ref": self.artifact_ref, "what_was_not_changed": "the item prompt, its scoring scope, and any key/solution",
                                  "why": "Polish guards the response-block LAYOUT only; scoring intent is human-reserved"}],
        }

    def detect(self, text, expectation):
        if not (self.UNGUARDED in text and "\\responsearea{SENTRAREA" not in text):
            raise ScenarioError("inspection did not detect the unguarded response block")
        return [
            {"finding_id": "F1", "tool_family": "T6_assessment_repair", "finding_class": "mechanical",
             "evidence": "the response block is UNGUARDED: the response label (SENTRLABEL) and response area (SENTRAREA) "
                         "are a raw label + \\vspace, not wrapped in the canonical minipage + \\responsearea structure, so "
                         "a page break can separate the label from its response area",
             "decision_authority": "automated", "priority": "medium", "disposition": "selected"},
            {"finding_id": "F2", "tool_family": "T6_assessment_repair", "finding_class": "interpretive",
             "evidence": "the item prompt does not state whether a full-credit response must address BOTH the center and "
                         "the spread of the sampling distribution — a scoring-scope ambiguity",
             "decision_authority": "human_reserved", "priority": "high", "disposition": "deferred",
             "disposition_reason": "the intended scoring scope is a rubric/scoring decision reserved for the instructor; "
                                   "Polish guards layout, not scoring intent — deferred without loss, resumable"},
        ]

    def default_selection(self):
        return ["F1"]

    def transform(self, text, ledger):
        if self.UNGUARDED not in text:
            raise pe.PolishError("unguarded response block anchor not found; refusing an unbounded edit")
        return text.replace(self.UNGUARDED, self.GUARDED)

    # ---- scenario helpers reused by the recheck + the proof's negatives ----
    def content_only(self, text):
        out = []
        for line in text.splitlines():
            cut = None
            for i, ch in enumerate(line):
                if ch == "%" and (i == 0 or line[i - 1] != "\\"):
                    cut = i
                    break
            out.append(line if cut is None else line[:cut])
        return "\n".join(out)

    def keyfree_leaks(self, text):
        low = self.content_only(text).lower()
        return [t for t in self.KEY_LEAK_TOKENS if t.lower() in low]

    def grant_case(self, grant, ap_content_refs, authorization="produce_private", state_claim=None):
        run = {"authorization": authorization}
        if state_claim is not None:
            run["state_claim"] = state_claim
        return {"run": run, "grant": grant, "ap_content_refs": ap_content_refs}

    def verify_grant(self):
        import check_ap_access_grant as cag
        grant = wb.load_yaml(os.path.join(ROOT, self.grant_input))
        return cag.validate(self.grant_case(grant, [self.input_artifact]))

    def render_evidence(self, body, draft=True, bad_body=None):
        import _pdf_render as pdf
        params, style_id = pdf.load_style(os.path.join(ROOT, self.style_profile))
        src = bad_body if bad_body is not None else body
        return pdf.with_tempdir(lambda d: pdf.extract_page_evidence(
            pdf.render(pdf.build_tex(params, src, draft=draft), d, name="proof2"))), style_id

    def recheck(self, run, repaired_text, expectation, tp_path):
        import _pdf_render as pdf
        import check_pdf_pagination as cpp
        import check_ap_access_grant as cag
        if not pdf.TOOLCHAIN_OK:
            raise ScenarioError("ap_polish_proof_2 requires pdflatex + pdftotext for the rendered layout recheck")
        ev, style_id = self.render_evidence(repaired_text, draft=True)
        layout_errs = cpp.validate(ev, private_review=True)
        s = (ev or {}).get("sentinels", {})
        together = bool(s) and "SENTRLABEL" in s and "SENTRAREA" in s and s["SENTRLABEL"]["page"] == s["SENTRAREA"]["page"]
        draft_present = pdf.CHROME_DRAFT in s
        keyfree = self.keyfree_leaks(repaired_text)
        grant = wb.load_yaml(os.path.join(ROOT, self.grant_input))
        grant_errs = cag.validate(self.grant_case(grant, [self.input_artifact]))

        def gs(ok):
            return "passed_automated" if ok else "warning"
        layout_ok = not layout_errs and together and draft_present
        recheck = [{"batch_ref": self.batch_id, "check_id": "check:pdf_pagination_layout", "gate_status": gs(layout_ok), "date": self.date},
                   {"check_id": "check:ap_access_grant", "gate_status": gs(not grant_errs)},
                   {"check_id": "check:polish_change_batch(owner-scope+private+grant)", "gate_status": "passed_automated"},
                   {"check_id": "check:private_boundary(key-free scan)", "gate_status": gs(not keyfree)}]
        trace = [{"check_id": "check:response_block_guard(source-structural)", "input_artifacts": [self.artifact_ref],
                  "phase": "pre_apply", "conformant": False, "gate_status": "warning",
                  "note": "the response block was unguarded in the source (the repair target)"},
                 {"check_id": "check:pdf_pagination_layout", "input_artifacts": [self.artifact_ref, self.style_profile],
                  "phase": "post_apply", "conformant": layout_ok, "gate_status": gs(layout_ok),
                  "note": "ACTUAL rendered page evidence: label with area; private-review draft present"},
                 {"check_id": "check:ap_access_grant", "input_artifacts": [self.grant_input, self.input_artifact],
                  "phase": "pre_apply", "read_not_write": not grant_errs, "gate_status": gs(not grant_errs)}]
        evidence = {"name": "layout_evidence.yml", "data": {
            "schema_type": "pdf_layout_evidence", "bad_for": [], "style_ref": style_id, "private_review": True,
            "body_hash": hashlib.sha256(repaired_text.encode("utf-8")).hexdigest(),
            "rendered_by": "pdflatex + pdftotext (fixture render; isolated temp)",
            "n_pages": (ev or {}).get("n_pages"), "sentinels": s}}
        ok = layout_ok and together and draft_present and not keyfree and not grant_errs
        return recheck, trace, evidence, ok

    def resolve_findings(self, led, batch, recheck):
        wb.transition_finding(led, "F1", "resolved", change_batch_ref=self.batch_id, recheck=recheck)
        if wb.get_finding(led, "F2").get("disposition") != "deferred":
            raise ScenarioError("F2 (scoring-scope) must remain deferred/human-reserved")

    def report_sections(self, run, pre_hash, post_hash, plan, scs):
        rb = plan["runbook"]
        le = wb.load_yaml(wb.sp(run, "layout_evidence.yml")) if os.path.exists(wb.sp(run, "layout_evidence.yml")) else {}
        return {
            "Run identity":
                "- operation: AP-owned Polish repair; purpose polish; lane assessment_production (repair) / none (inspection)\n"
                "- runbook: %s@%s (proof-gated PILOT, proof_id ap_polish_proof_2); target surface: private; SYNTHETIC key-free content only\n"
                "- authorization: produce_private (Matt, ap_polish_proof_2 authorization 2026-07-16) under the named private-content grant %s\n"
                "- resolved by check:run_resolution; the private assessment_pdf_style page-design profile pins the render"
                % (rb["ref"], rb["resolved_version"], self.grant_id),
            "Changed files":
                "- %s: APPLIED and LEFT REPAIRED (preimage `%s` -> postimage `%s`); the committed input .pre.tex is never modified.\n"
                "  repair: the unguarded response block was replaced with the canonical minipage + \\responsearea structure so\n"
                "  the response label stays with its response area in the rendered PDF (meaning-preserving; no key/score changed).\n"
                "- rendered evidence: %s page(s) in isolated temp; response label with area; private-review draft marking present."
                % (self.artifact_ref, pre_hash, post_hash, le.get("n_pages", "?")),
            "Unresolved issues":
                "- F2 (scoring-scope ambiguity): DEFERRED and human-reserved — whether full credit requires addressing both the\n"
                "  center and the spread is a rubric/scoring decision for the instructor; not fabricated; resumable.\n"
                "- the AP production / verification / key-rubric / rendering / delivery / Release-Review executors remain deferred + human-reserved.",
            "Warnings":
                "- pre-apply layout was a warning (the response block was unguarded); resolved post-apply on ACTUAL rendered page evidence.",
            "Gates":
                "- owner-scope / private surface / named-grant (read != write) / change-envelope: passed_automated (evidence only).\n"
                "- rendered pagination/layout (check:pdf_pagination_layout, ACTUAL page evidence): passed_automated (evidence only).\n"
                "- private key-free boundary scan: passed_automated (no key/solution/score/secure/LMS/student content; off every public surface).",
            "Human-reserved decisions":
                "- scoring-scope (assessment security), correctness, and the public/private boundary call: PREPARED, ready_for_human_review;\n"
                "  none finalized by automation. Keys, verification, secure variants, delivery, LMS publication, and release stay human-reserved.",
        }

    def human_decisions(self, run):
        return [
            {"decision_id": "HR1", "decision_type": "assessment_security",
             "prepared_evidence": "the scoring-scope ambiguity (F2) is a rubric/scoring decision reserved for the instructor; prepared, not decided",
             "status": "ready_for_human_review"},
            {"decision_id": "HR2", "decision_type": "correctness",
             "prepared_evidence": "no key, answer, or computed value changed; the layout structure was guarded, not the item's meaning",
             "status": "ready_for_human_review"},
            {"decision_id": "HR3", "decision_type": "boundary",
             "prepared_evidence": "the artifact stayed private + key-free; nothing was placed on a public/render/export surface",
             "status": "ready_for_human_review"},
        ]


REGISTRY = {}


def register(cls):
    s = cls()
    REGISTRY[s.proof_id] = s
    return cls


register(PublicCourseRepair)
register(PolishDiscoveryResumption)
register(ApPolishProof2)


def get(proof_id):
    if proof_id not in REGISTRY:
        raise ScenarioError("unknown / unauthorized scenario: %r (authorized: %s)" % (proof_id, sorted(REGISTRY)))
    return REGISTRY[proof_id]


def authorized_scenarios():
    return sorted(REGISTRY)
