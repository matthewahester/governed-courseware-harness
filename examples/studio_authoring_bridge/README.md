# Studio Authoring Bridge - synthetic evaluation inputs (candidate v0.1)

Everything in this directory is **wholly synthetic**. It describes no real course, instructor,
institution, student, term, or textbook, and it is not an example of authored teaching content. It
exists so the bridge candidate's request path and the **unchanged** Course Draft kernel v0.2 can be
exercised end to end offline, with no model call and no real source.

Mission: GCS-M3A-SYNTHETIC-AUTHORING-BRIDGE-001 (2026-09-07). Nothing here is accepted, activated,
or authorized for any real use.

## What is here

| File | What it is |
| --- | --- |
| `syllabus.synthetic_two_unit.md` | A synthetic two-unit syllabus. Invented course, invented term. |
| `plan.packet.yml` | The **prepared plan packet** template. `target_root` is the placeholder `<EVALUATION_TARGET_ROOT>`, which the evaluation harness replaces with a path inside its own isolated evaluation root. The packet is never resolved in place. |
| `sources/open-notes-on-variability.md` | A synthetic selectable source, for `bind_sources`. |
| `sources/open-notes-on-intervals.md` | A second synthetic selectable source. |
| `sources/not-text.bin` | A deliberately non-UTF-8 file, so the source-class refusal is proved against a real counterexample rather than a filename. |
| `model_bundle.fixture.json` | A labelled **fake-provider** bundle reply. Its `provenance` block says so in the record itself. |
| `activation_record.template.yml` | The form and test fixture of the bridge's owner activation record; not a decision. |
| `syllabus.synthetic_reading.md`, `.txt`, `.tex`, `.pdf`, `.docx` | The syllabus start's synthetic syllabus (CURR-STUDIO-SYLLABUS-START-V01-001): one invented course, SYN 4201, in the five formats `prepare_syllabus` converts, with the same lines, so that one reading's quotes occur in each format's converted text. The PDF (Helvetica, one text operator per line) and the Word package were built byte by byte with the standard library, and both are committed as bytes. |
| `reading.carrier.fixture.json` | A hand-written reading carrier for that syllabus, labelled in the file itself as not model output: facts, interpretations, proposals for the credit hours (the syllabus does not say) and the starting configuration (P1), and one non-blocking question. |
| `reading.carrier.question.fixture.json` | The same, with the starting configuration as a blocking question and no proposal (CF4). |
| `reading.carrier.invalid.fixture.json` | The same, with a quote the text does not hold and a term end its quote does not state, so `record_reading` refuses it by its codes. |
| `syllabus.stand_ins.pdf` | The PDF stand-ins' synthetic syllabus (CURR-STUDIO-THREE-STEPS-V01-001): SYN 4201's lines, built byte by byte like the PDF above but with a ToUnicode map, so that pdftotext gives a U+0088 before each outcome and unit line (as a LaTeX-made PDF gives for a list bullet) and two U+200B inside words; once the stand-ins read each U+0088 as U+2022 and remove each U+200B, every line holds its words again, so the reading carrier's quotes still occur. Five and two, under Xpdf 4.00 and Poppler 24.04.0 alike. |
| `syllabus.stand_ins_refused.pdf` | The same, plus one line holding two U+0090, a control character the screens still refuse after the stand-ins; its refusal names code point 144, twice. Both PDFs are committed as bytes and were written by the mission's WORK generator `make_stand_in_fixtures.py`. |

## The prepared-packet posture, and the syllabus start

The first slice consumes a **prepared plan packet**, not an arbitrary syllabus. The Course Draft
kernel's own contract is explicit that the operating session supplies syllabus facts and the unit
inventory and that a human reviews both before anything runs; the kernel does not parse arbitrary
syllabus documents. Since 0.10.0 a job may also begin from a syllabus file (the syllabus start): the
bridge converts the one file, records the instructor's consent to one reading, and checks the
reading, which the Studio sends and parses, as an offering record before anything is shown. The
reading itself is model-led and the Studio's; nothing here calls a model. A general course-import
wizard and whole-course scheduling are later work and are not implemented here.

## The fixture reply is not a model output

`model_bundle.fixture.json` was written by the engineering implementer as a structural fixture. It
is **not** an Opus run, not a model-authored draft, and not an example of curriculum quality. Its
prose exists to exercise the kernel's structural completeness and extent measurements. Any capture
or record derived from it must carry the same label.
