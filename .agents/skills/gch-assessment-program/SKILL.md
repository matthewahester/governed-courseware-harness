---
name: gch-assessment-program
description: Guides an assistant through planning and producing a whole semester's private, key-free assessment PDFs (quizzes, homework, exams, exit tickets, project briefs) under one approval with the gch command. Use when an instructor wants every assessment in a syllabus planned and accounted for. Do not use for a single assessment, answer keys, public course websites or weekly teaching guides.
---

# Assessment Program workflow (`gch assessment program-*`)

This plans every assessment a syllabus calls for over a term of about 15 weeks, asks for one approval, and builds one
private, key-free PDF for each assessment the plan marks `produce`. Each PDF follows the rules of
`gch-assessment-draft`: read that skill too, and use it alone for a single assessment. The full description is
`docs/assessment-program-model.md`.

## Before you start
1. Run `gch doctor`. Then settle the appearance with the instructor, as `gch-assessment-draft` says. A new plan takes
   the **tagged** appearance for every assessment, so every `program-produce` needs `--tex-toolchain-root <folder>`.
   Without that TeX Live tree, **stop and ask**: the untagged appearance is a visible choice (`pdf_appearance`) on
   each assessment in the plan.
   Point `CURRICULUM_AGENT_V3_PDFTOTEXT` at **Poppler's** `pdftotext` too (the doctor's pdftotext line should say
   Poppler's; `docs/instructor-walkthrough.md`, section 3.2). Git for Windows brings Xpdf's, which can misread a
   formula table and make a sound page refuse for an answer label it does not print.
2. Work from the **official syllabus**, not the public course page. Only the syllabus says what is assessed, when, and
   for how much. If it is a PDF, quote sentences without joined letters such as "ffi", which may extract as one
   character.
3. Keep `$in` and the program's draft folder (`target_root`) outside the clone, with plain names. Every program gets a
   new draft folder.

## Steps

1. **Write the request** (`<request>.yml` in `$in`, its `plan_id` starting with `app-`). Its fields are listed at the
   top of `scripts/check_assessment_program_plan_structure.py`, and `Session.plan` in
   `scripts/validate_v3_assessment_program.py` builds a small complete one.
   - **The syllabus facts:** each part of the grade with its weight, schedule and allowed resources, and the term's
     dates, each with a short verbatim quote. The weights total 100. **Stop and ask** about what the syllabus leaves
     open. Mark a schedule you had to interpret as `human_interpreted`, so the summary lists it for checking.
   - **Every assessment:** one entry for each sitting the syllabus and calendar imply, 60 at most, marked `produce`,
     `hold` or `defer`, the last two with a reason. Its `occurrence_id` is the part's key, week and day
     (`weekly_quizzes-w02-fri`), or ends in `-checkpoint-1`, or in `-unresolved` when no date is known. The plan step
     names any that are missing or extra.
   - **The instructor's decisions (`doctrine`):** how deep each part of the grade goes, how much sustained practice
     the term needs, and which outcomes each part covers. Ask for them; do not make them yourself.
2. **Make the plan:**
   ```powershell
   gch assessment program-plan --plan <request>.yml --input-root $in --json
   ```
   This also writes a plan for each `produce` assessment under `$in\children`.
3. **Stop for the instructor's approval.**
   - Show the whole summary (the `approval_summary` path in the `--json` output) and its closing question. Point out
     "Readings you should check", and that every assessment is either drafted now, held or deferred.
   - **End your turn and wait.** Never run `program-approve` until the instructor replies with an explicit approval.
4. **Record the instructor's answer in their words:**
   ```powershell
   gch assessment program-approve --plan <resolved-plan>.yml --input-root $in --approved-by "<Instructor Name>" --response approved --verbatim "<the instructor's exact reply>"
   ```
5. **Write one small batch, in the plan's order.** Each assessment goes to `children\<artifact_id>.source.yml`. From
   its `child_plan` in the resolved plan it takes `plan_digest`, and the file name in `resolved_ref` as `plan_ref`.
   Check each one until it says `SOURCE VALID`:
   ```powershell
   gch assessment source-check --plan children/<artifact_id>.plan.resolved.<id>.yml --source children/<artifact_id>.source.yml --input-root $in
   ```
6. **Produce after each batch,** always with the same command:
   ```powershell
   gch assessment program-produce --plan <resolved-plan>.yml --approval <program-approval>.yml --input-root $in --tex-toolchain-root <folder>
   ```
   It makes the PDFs in the plan's order and stops at the first assessment that has no content yet or does not pass,
   naming it (`REFUSED`, exit 2). Finished PDFs stay, and the next run carries on from there. The program is complete
   only when it prints `ASSESSMENT PROGRAM CREATED`.
7. **Look at the batch's PDFs** (`assessments\<artifact_id>\assessment.pdf`) before writing the next batch. To correct
   a finished one under the same approval:
   ```powershell
   gch assessment draft-revise --plan children/<artifact_id>.plan.resolved.<id>.yml --approval children/approval.<id>.yml --source children/<revised-source>.yml --input-root $in --tex-toolchain-root <folder>
   ```
8. **Check the finished program** from the clone's root, with the Python `gch` uses:
   ```powershell
   .venv\Scripts\python scripts\check_assessment_program_package.py --path <target_root> --current-state
   ```
   After a correction made with `draft-revise` once the program was complete, `--current-state` is the expected check:
   it follows the revised PDF's receipts back to the original and should end `program package (current state): OK`.
   Without that flag the check compares with the original program and reports every revised PDF as a finding.

## Pitfalls
- **Key-free, every time.** The key-free rule, quality notes, word budgets, dollar signs and tagged-only fields in
  `gch-assessment-draft` apply to every assessment here.
- **Names become folders.** An `artifact_id` containing `key`, `solution`, `rubric`, `answer` or `score` is refused.
- **Coverage.** A part of the grade with an assessment to produce needs at least one outcome in the coverage map. An
  assessment whose balance asks for visual reasoning needs a planned figure, or a `visual_waiver` saying why not.
- **Later changes.** Producing a held or deferred assessment later, or changing a date, weight or source, is a new
  plan, a new approval and a new draft folder.
- **What no check covers.** Nothing here judges whether an assessment measures what it should, and the summary says
  so. Ask the instructor to read every PDF.
