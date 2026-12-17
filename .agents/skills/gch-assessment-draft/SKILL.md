---
name: gch-assessment-draft
description: Guides an assistant through planning, checking and producing a private, key-free Assessment Draft PDF (a problem set or exam handout) with the gch command, in the standing tagged appearance or the untagged one. Use when an instructor wants a governed assessment PDF. Do not use for public course websites, answer keys or weekly teaching guides.
---

# Assessment Draft workflow (`gch assessment`)

This builds one private, key-free assessment PDF. A new problem-set plan takes structure v0.7 (the owner epoch of
2026-12-09). The full worked example, with the untagged appearance, is section 6 of
`docs/instructor-walkthrough.md`.

## Before you start
1. Run `gch doctor`. Then settle the appearance with the instructor:
   - The standing default is the **tagged** appearance (template profile
     `assessment_pdf_style_course_handout_standard_tagged_v3`, 0.3.0). Producing it needs the pinned TeX Live 2026
     tree named in `docs/requirements.md`, passed to `draft-produce` as `--tex-toolchain-root <folder>` every time.
     The command never reads `V3_TAGGED_TOOLCHAIN_ROOT` (only some validators do), though you may pass
     `--tex-toolchain-root $env:V3_TAGGED_TOOLCHAIN_ROOT`.
   - Without that tree, **stop and ask** whether to plan the **untagged** XeLaTeX appearance
     (`assessment_pdf_style_course_handout_standard_v2`, 0.2.0) instead. It is a visible choice in the plan, a
     different plan with its own approval; there is no silent fallback.
2. Keep the input and draft folders outside the clone, with plain names. This workflow refuses a draft path segment
   such as `_site`, `_book`, `public`, `docs`, `deploy`, `release`, `github`, `gh-pages`, `lms`, `canvas`,
   `blackboard` or `moodle`.

## Steps

1. **Write the plan request** (`assessment-draft\<request>.yml` in `$in`): the target folder, the course context and,
   only if the instructor chose it, the untagged appearance.
2. **Make the plan:**
   ```powershell
   gch assessment draft-plan --plan assessment-draft/<request>.yml --input-root $in --json
   ```
3. **Stop for the instructor's approval.**
   - Show the whole summary (the `approval_summary` path in the `--json` output), including "Appearance on paper",
     and its closing question.
   - **End your turn and wait** for the instructor's reply.
4. **Record the instructor's answer in their words:**
   ```powershell
   gch assessment draft-approve --plan assessment-draft/<resolved-plan>.yml --input-root $in --approved-by "<Instructor Name>" --response approved --verbatim "<the instructor's exact reply>"
   ```
5. **Write the key-free source** (`assessment-draft\<name>.source.yml`, carrying the plan's `plan_ref` and
   `plan_digest`), then check it before building:
   ```powershell
   gch assessment source-check --plan assessment-draft/<resolved-plan>.yml --source assessment-draft/<source>.yml --input-root $in
   ```
   Go on only when it exits 0 with `SOURCE VALID`.
6. **Produce the private PDF** (add `--tex-toolchain-root <folder>` for the tagged appearance):
   ```powershell
   gch assessment draft-produce --plan assessment-draft/<resolved-plan>.yml --approval assessment-draft/<approval>.yml --source assessment-draft/<source>.yml --input-root $in
   ```

## Quality beyond the checks
- **Use a real visual where the course does.** When the subject works with graphs or diagrams, include one that a
  question needs.
- **Keep tested values out of a figure's `description`.** It prints as the caption students see, and changing it
  later takes a new plan.
- **Look at every page yourself:** a well-filled first page, a last page that is not nearly empty, and a space between
  a number and its unit (`1 atm`, not `1atm`).

## Pitfalls
- **Key-free.** Never put answers, solutions or rubrics in an Assessment Draft source.
- **Word budgets (v0.7).** A part warns over 35 words, not counting the words inside quotations, and is refused over
  70 words, counting every word. A quotation is text between TeX double quotes, ` ``like this'' `, and has its own
  25-word budget; nothing inside it counts as a task. Text in straight double quotes is not a quotation: its words
  and task verbs count (the PDF still pairs the quote marks).
- **Dollar signs.** A `$` directly before a number (`$40`, `$.50`) is currency. Any other `$`, such as `$x$`, is
  refused: write mathematics in the source's math form.
- **Tagged-only fields.** Only a tagged appearance may carry `document_language` and figure `alt_text`. A tagged
  appearance draws an SVG figure at one point per SVG unit, so draw figures within the box's width; a figure that is
  too wide is refused for horizontal overflow.
- **Look at the PDF.** Ask the instructor to open `assessment.pdf` and check the mathematics, quotes, figures and
  wording themselves.
