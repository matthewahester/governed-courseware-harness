# Course Draft starting-configuration fixtures (SYNTHETIC; candidate kind)

Negative fixtures for the PROPOSED record kind `course_draft_starting_configuration`
(`contracts/authoring/course_draft_starting_configuration.yml`, checked by
`scripts/check_course_draft_starting_configuration.py`). Mission CURR-SYLLABUS-TO-PLAN-V01-001, 2026-09-26.

The governed configurations themselves live in `starting_configurations/`, one immutable file per version. Nothing
here is a configuration, and no course, instructor, institution, or student is described.

| Path | What it is |
|---|---|
| `bad/*.yml` | one degraded copy of the committed P1 (`course_draft_p1_lecture_without_labs`) or P4 (`course_draft_p4_lab_led`) per refusal class, each with its own `bad_<name>` id. The first line of every file is `# expect: <text>`: the checker's self-test requires the file to be refused with a message containing that text, so a fixture refused for some other reason fails the self-test |

The refusal classes: `standing` not false; `chosen` not `per_course`; an unknown top-level or settings key; a missing
key; a version that is not a quoted string; one forbidden key for each forbidden category (syllabus fact, identity,
term, section, instructor, calendar date, assessment weight, source posture, target root, Assessment Program,
Instructor Guide, and delivery nested inside the family shape); a modifier the baseline does not record; a reason
template with no slot or with two; an exception kind the baseline does not recognize; a stale profile version; a
forbidden synthetic-fixture profile; a baseline of the wrong kind in the notes slot and in the lab slot; a lab-led
shape without a lab baseline; a notes-only shape with a lab baseline; a notes-only shape under the site layout for
courses with labs; a lab-led shape under the standing site layout; a flipped `grants_no_authority` flag; a
predecessor outside `starting_configurations/`; and an unknown unit rule or family shape.

The self-test also refuses in-memory degradations of P1 and P4 (every forbidden key at the top level and inside
`settings`, and every `grants_no_authority` flag, among others); those are not committed as files.

Every file here is UTF-8 with LF line endings. Nothing in this folder is read by the Course Draft kernel.
