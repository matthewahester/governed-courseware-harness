# Assessment visual-stimulus model — curriculum-agent-v3

> The VISUAL-STIMULUS SUCCESSOR CONTRACT (v0.2) of Assessment Production, implemented under
> mission CURR-ASSESSMENT-PROGRAM-VISUAL-STIMULUS-V01-001 (authorized by Matt Hester,
> 2026-08-19). It is ADDITIVE beside the recorded Assessment Draft / Assessment Program
> grammar: a historical plan that does not declare it validates, resolves, remeasures, and
> recomposes exactly as before. RATIFICATION STATUS: this successor is RATIFIED — Matt
> Hester's explicit in-session decision of 2026-08-19 (recorded in the separate activation
> record below) ratifies the committed proposal — and STANDING: by Matt Hester's explicit
> in-session decision of 2026-08-20 (recorded in the standing-default epoch of that date,
> mission CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001), the ratified contract is
> the SOLE STANDING visual arrangement for every newly resolved Assessment Draft and
> Assessment Program plan. A new plan that declares no arrangement inherits the standing pair
> — both records bound by exact path and SHA-256 — before final validation and identity
> calculation; omission, null, an empty mapping, or a replaced pair cannot opt out; an
> identical explicit declaration resolves to the same plan. Standing selection changes
> new-plan resolution ONLY: no ratified profile changed, no assessment plan or real-course
> run is approved, the produced Fall 2026 program is not revised or rerendered, publication/
> release/correctness/accessibility certification and the five stimulus-review judgments stay
> human-reserved, assessment validity remains deliberately not performed, and no visual
> generator is authorized. Activation record:
> [`../decisions/assessment_production/assessment_visual_stimulus_contract_v02_activation.2026-08-19.yml`](../decisions/assessment_production/assessment_visual_stimulus_contract_v02_activation.2026-08-19.yml).
> Proposal record (the technical proposal; the later owner decision lives only in the
> activation record):
> [`../decisions/assessment_production/assessment_visual_stimulus_contract_v02_proposal.yml`](../decisions/assessment_production/assessment_visual_stimulus_contract_v02_proposal.yml).
> Module: `scripts/_assessment_visual.py`.

## 0. The verified defect this corrects

The first real Assessment Program run (MATH 21003 Fall 2026, produced 2026-08-18) was measured
read-only on 2026-08-19:

- 36 of 49 produced children declare `balance.visual_reasoning: moderate`, and all 36 promise
  graph/table/output reading in their item types;
- **zero** figure blocks exist across all 49 recorded sources; **zero** figure layout marks
  (198 response marks, 12 table marks); every receipt's `figures` list is empty; no image file
  of any format exists anywhere in the produced tree;
- the rendered text carries 26 named-display mentions (residual plot, forest plot, histogram,
  boxplot, scatterplot, funnel plot, null and bootstrap distributions), of which at least two
  DIRECT the student at "the residual plot" as though it were on the page.

Nothing in the v0.1 grammar could refuse this: `balance.visual_reasoning` was a declared
commitment with no seam that ever required it to resolve to an actual stimulus. The defect is
structural, and the historical program is left standing untouched — revising the real Fall 2026
assessments is a separate, still-unauthorized mission.

## 1. The contract, invariant by invariant

1. **Construct-driven, never quota-driven.** An assessment may legitimately carry no figure. A
   figure may legitimately accompany a `none` commitment (as a data reference). Nothing demands
   imagery to fill space, and no count is a target.
2. **Named displays must be real.** A prompt may not direct students at a histogram, dot plot,
   boxplot, scatterplot, residual plot, bar/line/pie chart, forest plot, funnel plot,
   probability tree, or null/bootstrap distribution display unless a stimulus of that display
   kind is actually bound IN THAT QUESTION'S OWN SCOPE: a demand in one question is never
   satisfied by a same-kind display bound elsewhere, ambiguity between same-kind stimuli in
   one scope refuses unless part-level placement disambiguates it, and the bound stimulus
   must be an interpretation target. Detection is the closed lexical demand grammar of
   `_assessment_visual.py`: directed references ("read the histogram below", "say what the
   residual plot tells you", "the forest plot shown") refuse when unbound; narrated properties
   ("a histogram of waits has a long right tail") deliberately do not match. The grammar is
   evidence, not semantics — see the claim ceiling.
3. **Commitments resolve or are waived visibly.** A non-none `visual_reasoning` commitment must
   resolve to an explicit stimulus plan or to ONE substantive waiver
   (`visual_waiver.rationale`, held to the retained substantive-rationale gate and shown in the
   plain-language summary). A decorative image satisfies nothing: the `decorative` role is
   named in the closed vocabulary exactly so it refuses by name.
4. **Obligations reconcile exactly, field by field and question by question.** Every planned
   stimulus carries an exact placement (item, optionally part); every realized figure names
   its stimulus_id and must match the approved digest, format, description, width, and
   placement exactly — description or width drift, a same-kind swap between questions, and
   the right figure in the wrong question all refuse. Missing, invented, and duplicated
   realizations refuse at production, and the package check re-derives the same
   reconciliation from the frozen plan and frozen source. Stimulus ids live in the governed
   records only, never in student-facing prose.
5. **Each stimulus is a closed record**: opaque `stimulus_id`, `display_kind`, construct `role`
   (`interpretation_target` / `data_reference` / `structure_support`), `source_relationship`
   (`fresh_course_grammar` / `direct_teaching_reuse` + `reused_from_source_id`), a 12..300
   character `description`, `format`, byte `sha256`, and `print_constraints` (width fraction,
   designed-for-grayscale). Fresh and reuse are DIFFERENT declared relationships: a "fresh"
   stimulus byte-identical to an asset of a bound source refuses, and a declared reuse must
   byte-match an asset of the source it names. The corroboration is deliberately bounded to
   bytes the plan itself binds — reuse from undeclared material cannot be detected, and that
   limit is stated, not hidden.
6. **The safe renderer boundary is unchanged.** Locally bound PNG, JPEG, or admitted-subset SVG
   only; raw PDF remains unadmitted (`FIGURE_FORMATS` untouched; the module checks the set at
   import with an explicit raise — never an `assert`, which optimized Python strips — and a
   `python -O` mutation control proves the guard still fires). The source contract's stale wording
   that listed PDF among admissible caller formats is corrected to match the runtime it always
   had. Note the honest consequence for reuse: the admitted SVG subset is monochrome with a
   closed attribute set, and the live course's teaching figures (colored, `font-family`-styled)
   refuse it today — declared reuse is a relationship, not a bypass.
7. **Human review limits are recorded, never automated.** Grayscale legibility, color-only
   encoding, label size, answer-revealing annotations, and whether the visual actually supports
   the question all require a person reading the rendered page. Package evidence records the
   five as `pending_human_review`; nothing on this path may report one as passed, and
   assessment validity remains `intentionally_absent` exactly as before.
8. **History is preserved, and activation is an owner act.** The successor is keyed to the
   plan-level `visual_contract` block, which binds the proposal record and a separate owner
   activation record by path and SHA-256. The activation grammar is itself CLOSED: a
   constrained activation_id, a human decision_maker, decision_source
   `explicit_decision_in_session` (the repository's explicit owner-decision source — a
   mission directive ratifies nothing), a real YYYY-MM-DD date not preceding the proposal's
   proposed_on, status `ratified` as the one operable meaning, activates_contract naming
   exactly the pinned path and digest, a ratified_scope limited to activating exactly this
   contract, and eight explicit no-authority declarations (no epoch, selector repoint,
   real-course run, plan approval, publication, release, correctness or accessibility
   certification — each must be false, and one true refuses the record). The corroboration
   also refuses a proposal dressed as a decision, a false owner attribution, drifted or
   invented pins, an activation for another digest, and traversal/absolute/link-backed
   record paths — and no CLI surface can supply the synthetic in-process authority the
   regressions use. Historical Assessment Program
   v0.1 and Assessment Draft plans carry
   no such block, so no new rule fires on them: they validate, remeasure, and recompose
   byte-identically, and the real produced program's package check still passes unchanged. The
   four pre-visual epochs and every ratified profile are untouched; since 2026-08-20 the
   current-default selector names the standing-visual epoch, which binds this contract for
   every NEW plan (see the header and section 3) while every plan recorded under an earlier
   epoch — recognized only by its exact path-and-digest pair — keeps its recorded posture.

## 2. Where the contract is enforced

| Seam | Enforcement |
|---|---|
| `resolve_plan` / `resolve_program` (the standing epoch) | since 2026-08-20: a new plan or program declaring no arrangement inherits the epoch's standing pair before validation and identity; null, empty, and replaced pairs refuse; the recorded epoch — corroborated against the CLOSED pre-visual list — keys every historical plan out |
| `check:assessment_draft_plan_structure` | closed grammar of the three keys; commitment/waiver interplay; fresh/reuse declaration rules; a resolved plan from a visual-bearing epoch must carry the pair; epoch records outside the pre-visual list must select the standing pair |
| `check:assessment_program_plan_structure` | the same grammar per produce-artifact under a program-level `visual_contract`; hold/defer artifacts admit no visual fields; a resolved program recording a visual-bearing epoch must carry the pair |
| `derive_child_plan` (program → child) | `visual_contract` and per-artifact stimuli/waiver copy through PURELY, so the one program approval fixes every child's visual obligations by digest |
| plain-language summaries | the draft summary lists planned figures and any waiver under the skills item; the program summary lists per-family figure counts and every waiver with its reason — visible before the one question, refused if condensed away |
| `_validate_source` (produce / revise) | digest bijection stimuli↔figures; format equality; directed-demand scan over the document; fresh/reuse byte corroboration against bound sources |
| `check:assessment_draft_package` | the same reconciliation and demand scan re-derived from the frozen plan and frozen source, plus the pending human-review statement |
| `check:assessment_program_package` | per-artifact commitment integrity re-asserted from the frozen program plan; child depth arrives through the established child package check |

## 3. What deliberately does not exist

- **No visual generator, and no claim of one.** The live course repository holds a coherent
  finished library (60 hand-grammar SVGs) and, by its own contribution rules, no builder
  scripts; its production mechanism is informal and external to this repository's evidence. The
  successor therefore stops at binding and reconciliation. Generating admissible fresh stimuli
  deterministically is a follow-up decision for Matt, proposed separately — nothing here
  manufactures a hidden pipeline.
- **No intent routing.** The standing default is a recorded human act — Matt Hester's explicit
  in-session decision of 2026-08-20, recorded in the standing-default epoch of that date and
  the repointed current-default selector — never an inference: the epoch's own record and the
  selector's pinned digests are what make the contract standing, and a different arrangement
  is a new owner decision and a new epoch. Standing selection grants nothing beyond new-plan
  resolution: no plan approval, no real-course run, no publication, no certification.
- **No new render capability, no new formats, no key/scoring/delivery surface of any kind.**

## 4. The claim ceiling

The demand grammar is lexical: it catches the directed forms it enumerates and is blind to
paraphrase ("the picture at the top", "the graph from class"). Reconciliation proves byte
correspondence between plan and content, never that a figure is legible, fair, correctly
labelled, non-revealing, or pedagogically apt — those five judgements are recorded as pending
and stay with the human. A validating visual plan is a well-formed request, not a reviewed
assessment.
