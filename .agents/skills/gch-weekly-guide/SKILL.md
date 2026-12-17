---
name: gch-weekly-guide
description: Guides an assistant through planning, checking and producing a private Weekly Instructor Guide in the 0.2.0 teaching format (the calm layout) and its clean teacher PDF with the gch command. Use when an instructor wants a section-neutral weekly teaching guide with worked examples, extra problems and causal diagrams. Do not use for public course websites or graded assessments.
---

# Weekly Instructor Guide workflow (`gch authoring weekly-guide-*`)

This produces one private weekly instructor guide in the teaching format's second edition, 0.2.0 (`calm_v2`, the
standing default since the owner epoch of 2026-12-09), and its clean teacher PDF. The full worked example is section 7
of `docs/instructor-walkthrough.md`.

## Before you start
1. Run `gch doctor`. Its pdftotext line should be `ok` and say Poppler's: the calm layout reads each printed word's
   position with Poppler's `pdftotext -bbox`, which Xpdf's lacks. Point `CURRICULUM_AGENT_V3_PDFTOTEXT` and
   `CURRICULUM_AGENT_V3_PDFINFO` at Poppler's programs, and keep `pdffonts` in the same folder as that `pdftotext`
   (section 3.2 of the walkthrough).
2. Edge must be at its standard install location, or named as an absolute path to `msedge.exe` in
   `CURRICULUM_AGENT_V3_EDGE`. `gch doctor` reports that setting but does not look for Edge itself.
3. Keep the input folder, the guide's `target_root` and its `clean_pdf_path` outside the clone, with plain names.
   This workflow refuses path segments such as `_site`, `public`, `docs`, `lms`, `deploy`, `release`, `github`,
   `assessment`, `bank`, `keys`, `rubric`, `secure` or `companion`.

## Steps

1. **Gather the facts and the instructor's privacy statement.**
   - Check the calendar (`schedule.yml`) and syllabus for the week's scope, objectives and course facts. **Stop and
     ask** when a required fact is missing.
   - The instructor-input record (`instructor-input.yml`) states that it holds no student-identifying information,
     no accommodation detail and no student performance data. **The instructor gives that statement in their own
     name** (`attested_by`, `attested_on`); never fill it in for them. Then put the record's SHA-256 into the plan
     request.
2. **Make the plan:**
   ```powershell
   gch authoring weekly-guide-plan --plan weekly-guide/<request>.yml --input-root $in --json
   ```
3. **Stop for the instructor's approval.**
   - Show the whole summary (the `summary` path in the `--json` output) and its closing question.
   - **End your turn and wait** for the instructor's explicit reply.
4. **Record the instructor's answer in their words:**
   ```powershell
   gch authoring weekly-guide-approve --plan <resolved-plan>.yml --input-root $in --approved-by "<Instructor Name>" --response approved --verbatim "<the instructor's exact reply>"
   ```
5. **Write `guide_document.weekNN.yml`, carrying the plan's `plan_ref` and `plan_digest`, then run the full check**
   (it writes nothing):
   ```powershell
   gch authoring weekly-guide-document-check --plan <resolved-plan>.yml --document weekly-guide/guide_document.weekNN.yml --input-root $in
   ```
   A failing check prints `GUIDE DOCUMENT DOES NOT CHECK` with numbered problems and exits 2. Fix each one until it
   prints `GUIDE DOCUMENT CHECKS CLEAN`.
6. **Produce the guide package and the clean teacher PDF:**
   ```powershell
   gch authoring weekly-guide-produce --plan <resolved-plan>.yml --approval <approval>.yml --document weekly-guide/guide_document.weekNN.yml --input-root $in
   ```

## Quality beyond the checks
- **Aim for no word-budget warnings.** `weekly-guide-document-check` lists every text over its budget. A budget is a
  target to write toward, and only a cap refuses; both are in
  `template_profiles/instructor_guide.weekly_teaching_guide_v2.yml`.
- **Plan the causal diagram before producing.** A box's column comes from the longest chain of arrows leading to it.
  Sketch the columns, keep arrow labels to a few words, and keep labelled arrows apart: production refuses a label
  drawn over a box, but does not look for two labels that overlap.

## Pitfalls
- **One guide for every section (0.2.0).** No day of the week (Monday to Sunday), meeting-pattern code (MWF, TTh,
  TuTh) or clock time (9:05, 10 am) anywhere in the guide, extra problems included. In the teaching prose (the
  lecture, the warm-up, the claims) the words minute and hour may not appear at all; in a problem's own data, the
  shared example and figures, minutes and hours may appear as units. The refusal reads "SECTION-SPECIFIC WORDING".
- **Number reuse.** An extra problem may not share three or more distinctive numbers with one worked example, the
  shared example or the bound notes page ("NUMBER REUSE"). Whole numbers up to ten and figures with one significant
  digit do not count.
- **Names in the text.** The full name of the approver and of each person who made one of the plan's instructor
  decisions, and each word of those names three letters or longer, may not appear in the guide's text.
- **Look at the PDF.** After production, read the teacher PDF's pages for diagram routing, labels, arithmetic and
  readability, and ask the instructor to do the same before using it.
