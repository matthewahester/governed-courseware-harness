---
name: gch-guide-program
description: Guides an assistant through planning and producing a whole semester's private Weekly Instructor Guides (0.2.0, the calm layout) and their clean teacher PDFs with the gch command, with every week of the term accounted for. Use when an instructor wants guides for a full term or for several weeks at once. Do not use for one week's guide, public course websites or graded assessments.
---

# Instructor Guide Program workflow (`gch authoring weekly-guide-program-*`)

This accounts for every week of a term of about 15 weeks, asks for one approval, and makes one private guide and one
clean teacher PDF for each week the plan produces. Each guide follows the rules of `gch-weekly-guide` (0.2.0, the calm
layout): read that skill too, and use it alone for a single week. The full description is
`docs/instructor-guide-program-model.md`.

## Before you start
1. Run `gch doctor`, and set up Poppler's programs and Edge as `gch-weekly-guide` says. Every 0.2.0 guide needs
   Poppler's `pdftotext`.
2. Keep `$in`, the program's `target_root` and its `clean_pdf_root` outside the clone, with plain names. Every program
   gets new folders.
3. **Ask the instructor how to split the term.** `weekly-guide-program-produce` needs the text of every week in its
   plan before it makes any PDF, so there are two ways to work:
   - **One program for each batch** of 3 to 5 weeks, with the other weeks held and the reason given. The instructor
     approves each program, and can read its PDFs before the next batch is written.
   - **One program for the whole term,** with one approval. All its PDFs come at the end.

## Steps

1. **Gather the facts, and a privacy statement for each week.**
   - The syllabus must say how many weeks the term has, in a sentence or in a table of weeks numbered from 1, and
     `schedule.yml` must list exactly those weeks. A week without class has an empty `meetings` list and a `no_class`
     reason. **Stop and ask** when the two disagree or a fact is missing.
   - Each week the plan produces has its own instructor-input record with the instructor's own privacy statement
     (`attested_by`, `attested_on`). **The instructor gives each one in their own name**; never fill one in for them.
2. **Write the request** in `$in` itself (`<request>.yml`, its `program_id` starting with `igpp-`): the plans,
   summaries and approvals are all written there. `examples/instructor_guide_program_fixtures/program.request.yml` is
   a complete five-week example.
   - Hold or defer a week under `week_directives`, with the reason. Every week is then produced, held, deferred or
     without class, and the summary lists them all.
   - 0.2.0 guides leave graded work out, so each week's `assessment_projection` is `not_applicable`.
   - Name no folder in the notes, reasons or themes: step 3 refuses a path there. Folders belong in `target_root` and
     `clean_pdf_root`.
3. **Make the plan:**
   ```powershell
   gch authoring weekly-guide-program-plan --plan <request>.yml --input-root $in --json
   ```
   This also writes each produced week's own plan, `<request>.week-NN.resolved.<id>.yml`.
4. **Stop for the instructor's approval.**
   - Show the whole summary (the `summary` path in the `--json` output), week by week, and its closing question.
   - **End your turn and wait.** Never run `weekly-guide-program-approve` until the instructor replies with an
     explicit approval.
5. **Record the instructor's answer in their words:**
   ```powershell
   gch authoring weekly-guide-program-approve --plan <resolved-plan>.yml --input-root $in --approved-by "<Instructor Name>" --response approved --verbatim "<the instructor's exact reply>"
   ```
   The reply may name folders. An email address, a phone number or student data in it is refused and nothing is
   recorded: ask the instructor for a reply without it, and never edit their words.
6. **Write the guides, 3 to 5 weeks at a time.** Each `guide_document.weekNN.yml` carries its own week's `plan_ref`
   (that plan's file name) and `plan_digest`. Check each one:
   ```powershell
   gch authoring weekly-guide-document-check --plan <request>.week-NN.resolved.<id>.yml --document guide_document.weekNN.yml --input-root $in
   ```
   Go on when it prints `GUIDE DOCUMENT CHECKS CLEAN`. Aim for no word-budget warnings.
7. **List the guides** in `documents.yml`, one entry for each week the plan produces, no more and no fewer:
   ```yaml
   schema_type: instructor_guide_program_documents
   program_plan_digest: <the digest from step 3>
   entries:
   - week: 2
     path: guide_document.week02.yml
     sha256: <that file's SHA-256>
     child_plan_digest: <that week's plan_digest>
   ```
   `(Get-FileHash <file>).Hash.ToLower()` gives a file's SHA-256 in the form the harness reads.
8. **Produce the guides and their teacher PDFs:**
   ```powershell
   gch authoring weekly-guide-program-produce --plan <resolved-plan>.yml --approval <program-approval>.yml --documents documents.yml --input-root $in
   ```
   A week that does not pass stops the run and is named; the finished weeks stay. Fix that week's text, update its
   `sha256` in `documents.yml`, and run the same command again until it prints `INSTRUCTOR GUIDE PROGRAM CREATED`.
9. **Read every PDF** (one `week-NN` folder each, in `clean_pdf_root`). To correct a week under the same approval:
   ```powershell
   gch authoring weekly-guide-revise --plan <request>.week-NN.resolved.<id>.yml --approval approval.<id>.yml --document <revised-document>.yml --input-root $in
   ```

## Pitfalls
- **Stay in the same clone.** Resuming an unfinished program (step 8) and revising a finished guide (step 9) both run
  from the clone that started the program: its `_state` folder holds the attempt history, and another clone refuses.
  Never delete that clone or its `_state` while the instructor may still want a correction.
- **The weekly rules hold in every week.** Section-neutral wording, number reuse and names are checked as
  `gch-weekly-guide` describes.
- **Examples repeated across weeks.** The number check looks at one week at a time, so compare the weeks yourself.
- **Later weeks and changes.** Making a held or deferred week later, or changing the calendar, a source or a folder,
  is a new plan, a new approval and new folders.
- **One guide for each week.** There is no combined booklet, and no graded work in any guide.
- **No certification.** Ask the instructor to read each guide before teaching from it.
