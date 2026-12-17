---
name: gch-course-draft
description: Guides an assistant through making a governed Course Draft (a local draft course website) from an instructor's syllabus with the gch command. Use when an instructor wants a syllabus read, a starting configuration P1 to P5 chosen, the plan made and approved, and a local Quarto preview staged. Do not use for assessment PDFs or weekly teaching guides.
---

# Course Draft workflow (`gch authoring`)

This takes a syllabus to a local draft course website and its preview, with every human decision left to the
instructor and nothing private on the public site. The full worked example is section 5 of
`docs/instructor-walkthrough.md`; the rules are in `OPERATING_RULES.md`.

## Before you start
1. Run `gch doctor`. Its Quarto line should be `ok`: the render needs Quarto on `PATH` (`quarto --version` also
   tells you).
2. Keep the input folder (`$in`) outside the clone, and the draft folder outside both the clone and `$in`. Use plain
   folder names: a path segment named like a publication, render or LMS surface (such as `output`, `site`, `public`,
   `docs`, `render`, `export`, `dist`, `lms`, `canvas`, `blackboard` or `moodle`) is refused.

## Steps

1. **Read the syllabus and surface every gap.**
   - Write the saved reading, `offering-reading.r1.yml`: each stated course fact with a short verbatim quote.
   - Keep public fields from quoting text that a private or grading fact already claims.
   - The reading also records decisions only a person can make, such as the starting configuration and keeping
     graded work out of the draft. **Ask the instructor**, and record each with their name and date, never yours.
   - **Stop and ask** when a required fact is missing or unclear (term dates, holidays, grading weights) or when the
     starting configuration is open. The 0.3.0 configurations are P1 "Lecture course without labs, full semester",
     P2 "Lecture course, three-credit hybrid", P3 "Two-credit hybrid studio course", P4 "Lab-led course" and P5
     "Lecture course with companion labs on chosen units" (public, ungraded labs).
2. **Check the reading** (writes nothing; it should say `OFFERING RECORD OK`):
   ```powershell
   gch authoring offering-check --record offering-reading.r1.yml --input-root $in
   ```
3. **Derive the plan request, then make the plan:**
   ```powershell
   gch authoring offering-plan-request --record offering-reading.r1.yml --run-choices run-choices.yml --input-root $in
   gch authoring draft-plan --plan <plan-request>.yml --input-root $in --json
   ```
4. **Stop for the instructor's approval.**
   - Show the whole summary (the `approval_summary` path in the `--json` output) and its closing question.
   - **End your turn and wait.** Never run `draft-approve` until the instructor replies with an explicit approval.
5. **Record the instructor's answer in their words:**
   ```powershell
   gch authoring draft-approve --plan <resolved-plan>.yml --input-root $in --approved-by "<Instructor Name>" --response approved --verbatim "<the instructor's exact reply>"
   ```
   `--response approved` is the decision; anything else records nothing.
6. **Write the pages outside the clone**, bind `bundle.yml` to the plan (`plan_ref` and `plan_digest`), then produce.
   For a full semester, write 3 to 4 units at a time and look at each batch's figures before starting the next.
   `draft-produce` needs every page at once, so it runs after the last batch:
   ```powershell
   gch authoring draft-produce --plan <resolved-plan>.yml --approval <approval>.yml --bundle course-draft-bundle/bundle.yml --input-root $in
   ```

## Quality beyond the checks
- **Aim for the middle of the plan's word range.** The standard range is 2,400 to 4,800 words a unit, so write about
  3,200 to 4,000, not just past the minimum. The two-credit hybrid's range is lower, 1,200 to 2,800.
- **Figures (SVG).** Give each one a bold title, axis labels with units, and callouts beside what they name. Body
  text is at least 11 px, and subscripts at least 9 to 10 px. Before `draft-produce`, open every figure as a picture
  and look for overlaps.

## Pitfalls
- **Nothing graded or LMS-bound on the public site.** Even when the syllabus names Canvas, Blackboard or Moodle,
  point values, due dates or rubrics, none of it may appear on the draft site.
- **Private words in public fields.** The public pages print `constraints` word for word. Say that graded work stays
  off the site without naming due dates, rubrics or answer keys: `draft-plan` refuses those words.
- **"Solutions" as a chemistry topic.** A unit or lab may be titled "Solutions: Concentration", and any page may name
  that title in full. Elsewhere "Solutions:" still refuses, as do "Solution:", "Worked solutions" and "Answer key", and
  so does a title with a number, an equals sign or a word such as "problems", "quiz" or "unit" in it. Write "Solutions
  and Unit Conversions" there.
- **Standing defaults.** Since the owner epoch of 2026-12-12, a new plan takes the neutral site presentation and the
  P1 to P5 configurations at 0.3.0; reference variants (0.2.0) exist only for P1, P4 and P5.
- **Plans and approvals cannot be overwritten.** When the inputs change after planning, make a new plan request
  (see section 11 of the walkthrough) rather than editing a resolved plan or an approval.
- **No certification.** After `COURSE DRAFT CREATED`, ask the instructor to open `_site\index.html` and read every
  page, figure and calculation themselves.
