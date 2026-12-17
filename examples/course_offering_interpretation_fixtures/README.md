# Course offering interpretation fixtures (SYNTHETIC)

Mission CURR-OFFERING-INTERPRETATION-RECORD-V01-001, revision 1 (2026-09-24), corrected by
CURR-OFFERING-INTERPRETATION-RECORD-V01-002, revision 1 (2026-09-24), and CURR-OFFERING-INTERPRETATION-RECORD-V01-003,
revision 1 (2026-09-25). Every file here is synthetic. No real
course, institution, person, plan, assessment, key, rubric, or student material is represented, and no decision in
any record was made by a real person: "Casey Human Owner" is the harness's synthetic decider.

The governing contract is `contracts/shared/course_offering_interpretation.yml` (lifecycle: proposed). The checker
is `scripts/check_course_offering_interpretation.py` (`--self-test` runs this folder) and the focused proof is
`scripts/validate_v3_course_offering_interpretation.py`.

## inputs/

| File | What it is |
|---|---|
| `hist-3190-seminar-syllabus.md` | the predecessor design's synthetic HIST 3190 seminar syllabus, copied byte-identical (SHA-256 `b2659268...`) |
| `data-2990-outline.md` | the predecessor design's synthetic DATA 2990 outline, copied byte-identical (SHA-256 `37e7e006...`) |
| `hist-3190-schedule.yml` | a synthetic canonical `course_schedule` record for HIST 3190, section 01, written for this mission |
| `math-101-syllabus.md` | V01-002: a synthetic MATH 101 syllabus, section 101 (the section equals the catalog number), with two weights stated in one prose passage and again in a two-row table |
| `math-101-schedule.yml` | V01-002: a synthetic canonical `course_schedule` record for MATH 101, section 101, Summer 2099 |

All five are bound by raw SHA-256 in the records and pinned `text eol=lf` by exact path in `.gitattributes`.

## records/ (positive; input root: the repository root)

| Record | Syllabus | Shows |
|---|---|---|
| `stat-20100-cd.r1.yml` | committed Course Draft fixture syllabus (referenced, not copied) | reproduces `examples/course_draft_fixtures/plan.clean.yml`; a spelling decision departs from the syllabus label by name |
| `stat-20100-igp.r1.yml` | committed Instructor Guide Program syllabus and schedule (referenced) | reproduces `examples/instructor_guide_program_fixtures/program.request.yml`, except its quiz-weight sentence, read here as private |
| `syn-201-ap.r1.yml` | committed Assessment Program full-term syllabus (referenced) | reproduces the full-term session's declared calendar |
| `hist-3190.r1.yml`, `hist-3190.r2.yml` | new synthetic seminar syllabus | revision 1: open gaps carried, the guide blocked by its schedule and version; revision 2 (superseding by digest): all three derivations, one section-free label |
| `data-2990.r1.yml`, `data-2990.r2.yml` | new synthetic outline | revision 1: every derivation blocked by its own needs; revision 2: the Course Draft completes with proposed outcomes while the other workflows stay blocked |
| `hist-3190.r3.yml` | new synthetic seminar syllabus | V01-002 successor of revision 2 (by digest): withdraws the program-calendar-end decision whose only quote is a day range, so all three derivations complete again |
| `math-101.r1.yml` | the V01-002 MATH 101 inputs | the positive base of the corrected rules: catalog label MATH 101 with a separately sourced section 101 (admitted), and each weight bound to its own component in both the prose and the table passage |

**A changed outcome (V01-002, R2).** `hist-3190.r2.yml` is preserved unchanged, and its header still says all three
derivations complete. Under the corrected rule its Assessment Program derivation blocks: its program calendar end is
the decision M-ap-calendar-end (2027-05-07), whose only attached quote gives final examinations as a day range, which
states no complete date. (V01-002 admitted no attached quote as evidence; V01-003 admits one only after the typed date
checks, which a day range fails, so r2 stays blocked.) Its Course Draft and guide derivations are unchanged.
`hist-3190.r3.yml` supersedes it, and V01-003 leaves both records as they are.

**Since 2026-12-12 (decision D6).** The amended date rule (`typed_rules.dates` in
`contracts/shared/course_offering_interpretation.yml`) reads a day range within one month as naming its two endpoints.
So the quote now names 2027-05-07 as a date, and r2 stays blocked for a different reason: the nearest cue before that
date is "run", a start cue, so the date cannot be the term end. The header comment of `hist-3190.r3.yml` still
describes the day range the old way; that record is unchanged.

## cases/

`negative_cases.yml` holds one case per rule code (ON01-ON86) and `variant_cases.yml` holds positive variants
(OV01-OV08). `corrective_cases.yml` (V01-002) holds the corrective's counterexamples: ON87-ON92 and OV09-OV25, for
weight association and grading accounting (R1), source support through confirmation (R2), and catalog versus offering
identity (R3). `corrective_v01_003_cases.yml` (V01-003) holds the second corrective's: ON93-ON100 and OV26-OV49, for
source-support privacy through intermediate entries (C1), governors and support on guide calendar rows (C2),
combinations and affirmative section-free identity (C3), and typed-checked decision-attached syllabus quotes, with
their positive and negative pairs (C4). Several V01-003 cases patch a bound syllabus in memory (a sentence added); no
bound input changes. Each case names a positive record as its base, applies in-memory mutations and, where stated,
in-memory source patches (the patched source is rebound to its patched digest in memory), and declares the EXACT set of
finding codes the checker must return. Nothing is written.

**A changed outcome (V01-003, C4).** OV21's scenario is unchanged: no term fact, and the governing decision attaches the
syllabus quote "Term: Fall 2099". That quote now passes the same typed term rule a fact's quote passes, so it supplies
the guide identity's syllabus words and the guide derives; V01-002 blocked it, when attached quotes were never evidence.

`third_edition_cases.yml` (CURR-STUDIO-SYLLABUS-START-V01-001) holds grammar 0.3.0's cases, OT01-OT34, on the
third-edition records below: the conversion block and its bytes, a Word or PDF file bound directly, U+FFFD, proposals,
their dispositions, the reading block, the edition rule in both directions, and two positive variants.

## third_edition/ (grammar 0.3.0; input root: the repository root)

Mission CURR-STUDIO-SYLLABUS-START-V01-001 (2026-10-25), under Matt Hester's rulings CF3 and CF5. Wholly synthetic, kept
apart from `records/` and `route/` so the earlier proofs' counts are unchanged; written by that mission's
`worker/tools/make_third_edition_fixtures.py`, and every record checked before it was written.

| File | What it is |
|---|---|
| `inputs/syllabus.syn-4301.docx` | a synthetic Word original (SYN 4301), built with the standard library |
| `inputs/syllabus.syn-4301.converted.txt` | its text by `scripts/_docx_text.py` ("v3 docx reader" 0.1.0) |
| `inputs/syllabus.syn-4302.pdf` | a synthetic PDF original (SYN 4302), built byte by byte |
| `inputs/syllabus.syn-4302.converted.txt` | its text by the Assessment Program's reading, with the pdftotext the writing machine found first ("pdftotext (Xpdf)" 4.00), as its record states |
| `inputs/reading-consent.syn-4301.yml` | a labelled synthetic consent record, in the Studio Authoring Bridge's form; nobody's consent |
| `records/syn-4301.r1.yml` | revision 1 from a reading: a conversion block, two undisposed proposals (the credit hours, which the syllabus does not state, and P1), a non-blocking question, and the reading block |
| `records/syn-4301.r2.yml` | revision 2, superseding revision 1 by digest: the credit hours changed by the decider (other words, the same value) and P1 kept as proposed, so the complete derivation completes |
| `records/syn-4302.r1.yml` | revision 1 from the PDF original, with no reading block |
| `run_choices/syn-4301.yml` | run choices for the route proof, which gives them its own target |

Every input is bound by raw SHA-256 and pinned by exact path in `.gitattributes`: the LF text files `text eol=lf`; the
Word and PDF originals, and the PDF's converted text (which keeps pdftotext's CRLF line endings exactly as converted),
`-text !eol` (bytes).

## pdf_stand_ins/ (contract 0.4.0; grammar 0.3.0; input root: the repository root)

Mission CURR-STUDIO-THREE-STEPS-V01-001 (2026-10-28), under Matt Hester's T1: the third edition's conversion block
admits one optional entry, `pdf_stand_ins`, the PDF stand-ins the Studio Authoring Bridge applied to a PDF's converted
text. Wholly synthetic, kept apart like `third_edition/` so the earlier proofs' counts are unchanged; written by that
mission's WORK generator `make_stand_in_fixtures.py`, and the record checked before it was written.

| File | What it is |
|---|---|
| `inputs/syllabus.syn-4303.pdf` | a synthetic PDF original (SYN 4303), built byte by byte with a ToUnicode map: five U+0088 bullets and two U+200B |
| `inputs/syllabus.syn-4303.converted.txt` | its text by the bridge's own conversion, with the pdftotext the writing machine found first ("pdftotext (Xpdf)" 4.00) and the stand-ins applied (five U+2022, no U+0088, no U+200B), CRLF as converted |
| `records/syn-4303.r1.yml` | revision 1 from that PDF, built from `third_edition/records/syn-4302.r1.yml` with SYN 4303's identity; its conversion block carries `pdf_stand_ins: {u0088_read_as_u2022: 5, u200b_removed: 2}` |

`cases/pdf_stand_ins_cases.yml` holds the cases OS01-OS09: the entry absent and with zeros (both validate), a negative,
a non-integer, an extra and a missing count, the entry beside a Word original (each CONVERSION_FORM), the block still
closed beside it, and a second-edition record, which still admits no conversion block at all (UNKNOWN_KEY). The two
inputs are pinned `-text !eol` (bytes) by exact path in `.gitattributes`.
