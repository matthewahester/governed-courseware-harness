# Course draft plan — Quantitative Environmental Modeling

## Current setup — change anything below before I build

### 1. Site appearance

- Appearance: **Governed Courseware live course-site family, as a course reference**.
- What that looks like: The same shell as the published course sites in this family: a dark pinned top bar carrying the course mark, a floating left sidebar of units, a wide illustrated banner on the front page with the course name and a one-line description under it, a contents rail on lesson pages, and a three-part footer. It presents the course as a reference, with no term, dates, or meeting times.
- Colour: warm stone paper, near-black headings, one iron-orange accent, muted crystal-blue quote rule.
- Type: Inter and system sans for text, JetBrains Mono for code, relaxed 1.65 line height.
- Course mark: none selected, so the top bar shows the course name as text.
- Front page: a text banner carrying the course name and a one-line description; no course artwork is selected.
- Reading aids: lesson pages carry a contents list on the right; the front page uses a wide banner without that rail. Headings are linkable, scrolling is smooth, and outside links open in a new window.
- Footer: the year and course name, and a note that this is a draft site.
- Presentation: a course reference, not a current offering. Students see no term, dates, meeting times, delivery mode, or calendar year anywhere on the site, which says so in these words: "This site is a reference for the course, not the site of a current offering, so it gives no term, dates, or meeting times. If you are taking the course, your section's syllabus and the LMS have its schedule and logistics."
- The term and dates below stay in this plan and its private records; the reference site shows none of them, and each source line says separately whether its access and its licence were checked.

### 2. Course organization

- 3 units, Spring 2027, running 2027-01-19 to 2027-04-30.
- Meeting pattern: Tuesday and Thursday, 75 minutes.
- Top of every page: Home, Syllabus, Schedule.
- Down the left: Notes and Resources.
- Under Notes: Overview, then all 3 units in order.
- Under Resources: Overview only, for now — one page listing the readings and tools. More pages appear there only if this course later has them.
- Deliberately absent: no Labs section, because this course has no labs component.
- Not produced by this draft: the syllabus asks for "The problem sets, the modeling project and the final exam are described, with their due ...", which this draft does not produce, as you decided on 2026-12-12.

### 3. Teaching depth

- About 2400 to 4800 words of teaching prose in each ordinary unit.
- At least 1 complete worked example per unit, normally 2 including one that transfers the same reasoning to a new setting.
- 3 to 8 meaningful figures or other representations per unit.
- Adjusted for statistics / visually intensive material: Quantitative course taught through data displays and graphs: box-model stock-and-flow diagrams, decay and logistic growth curves, and causal pathway diagrams from land use to lake oxygen.
- These are targets for how much gets written, not judgments about whether the teaching is any good; reading the draft stays with you.

### 4. Sources and access

- No supporting open sources are recorded.
- Cost to students: none. Everything a student needs is on the course site.
- The LMS stays authoritative for section logistics and graded details; nothing here changes that.

### 5. Output behavior

- Built into this folder on this machine: D:/gcs-exemplars/environmental-modeling/course-draft
- A local preview of the site is built in the same step, with code execution switched off.
- Nothing is published, uploaded, deployed, or written to the LMS.

Everything above is a setting, not a decision already taken: say what you would like changed and I will redo this list before anything is created.

## Course shape

- Quantitative Environmental Modeling (SYN-ENVS-2200), 3 credits, Tuesday and Thursday, 75 minutes.
- Delivery: a standard three-credit lecture course (in_person), meeting as two 75-minute meetings per week.
- Term: Spring 2027, 2027-01-19 through 2027-04-30, 3 units.
- Purpose: Students learn to build and question the small quantitative models that environmental scientists use every day: a lake treated as a box with water and nutrients flowing through it, a pollutant that decays at a steady rate, a population of algae that grows until something limits it, and a chain of causes that runs from a rainstorm on a farm field to a fish kill in a lake downstream.
- Audience: second-year students in environmental science, biology, geography and engineering who have taken college algebra and one semester of introductory biology or chemistry
- Built from the syllabus file syllabus.md.

## What students will be able to do

- Set up a mass balance for a lake or a reach of river, compute a residence time and a steady-state concentration, and say what each assumption in the model buys and costs.
- Describe first-order decay, exponential growth and logistic growth with equations and graphs, and recognize reinforcing and balancing feedback loops in a written description of a system.
- Draw a causal diagram that runs from land use and weather to runoff, nutrient loading, algal blooms and low oxygen, and use it to say which comparisons in observational data could mislead because a common cause drives both of the things being compared.

## Important constraints

- Zero student cost; the public course site is the primary source of truth; graded work stays in the LMS, which remains authoritative for section logistics and graded details. This is a synthetic demonstration course: no real offering, institution, instructor, watershed, or student stands behind it.

## Unit plan

- unit-01: Stocks, flows and box models (mass balance, residence time, steady state, a phosphorus model of a single lake)
- unit-02: Rates, decay and feedback (first-order decay and half-life, exponential and logistic growth of algae, reinforcing and balancing feedback loops)
- unit-03: Causal pathways in watersheds (land cover and storm runoff, nutrient export coefficients, from nitrogen load to algal blooms and low bottom-water oxygen, common causes that can make a comparison mislead)

## How this plan was put together

- Site appearance: Governed Courseware live course-site family, as a course reference — an explicit selection recorded on this plan.
- Teaching depth: Course Draft standing instructional baseline — an explicit selection recorded on this plan.

## Where each setting came from

- Apart from what this run supplied (the plan id, the target folder, and each lab's own details), everything in this plan comes from one saved reading of the syllabus: facts it states (quoted briefly), my readings of it, the starting configuration you chose for this course, and your decisions.
- Course: Quantitative Environmental Modeling (SYN-ENVS-2200): the name from the syllabus ("SYN-ENVS-2200, Quantitative Environmental Modeling, is offered by the Department of ..."); the number from the syllabus ("SYN-ENVS-2200, Quantitative Environmental Modeling, is offered by the Department of ...").
- Term and dates: Spring 2027, 2027-01-19 to 2027-04-30: the term from the syllabus ("It is a 3-credit course, taught in Spring 2027."); the start from the syllabus ("Classes begin Tuesday, January 19, 2027."); the end from the syllabus ("The last day of classes is Friday, April 30, 2027.").
- Credits and meetings: 3 credit hours, meeting Tuesday and Thursday, 75 minutes: the credits from the syllabus ("It is a 3-credit course, taught in Spring 2027."); the meetings from the syllabus ("The class meets Tuesday and Thursday, 75 minutes, in person.").
- Delivery: in person, read as standard three credit, meeting as two 75-minute meetings per week: from my reading of the syllabus ("The class meets Tuesday and Thursday, 75 minutes, in person."); the delivery form from my reading of the syllabus ("There are no lab sections: each meeting mixes a short lecture with modeling at the board ..."); the contact pattern from my reading of the syllabus ("The class meets Tuesday and Thursday, 75 minutes, in person.").
- Purpose, audience and constraints: the purpose from the syllabus ("Students learn to build and question the small quantitative models that environmental ..."); the audience from my reading of the syllabus ("The course is written for second-year students in environmental science, biology, ..."); the constraints from my reading of the syllabus ("All course materials are on the public course site at no cost, and graded work stays in ...").
- Outcomes: 3 outcomes: 3 from the syllabus.
- Unit plan: 3 units, unit-01, unit-02, unit-03: from my proposal from the syllabus ("Unit 1 (weeks 1-5): Stocks, flows and box models - mass balance, residence time, steady ..."); the starting configuration asks for one unit per unit the syllabus names.
- Starting configuration: "Lecture course without labs, as a course reference", chosen for this course only and never a default: your decision of 2026-12-12 ("SYN-ENVS-2200 uses the P1 reference variant, lecture without labs, ...").
- Site appearance and teaching depth: set by that starting configuration.
- Adjustment: statistics / visually intensive material: from the starting configuration, with its reason completed for this course.
- Course shape: lecture notes for every unit, no labs: from the starting configuration.
- Sources: 0 source(s): from my reading of the syllabus ("The course notes on the public course site are the course text; no textbook is required.").
- Changing any of this means a new revision of that reading and a fresh approval of the plan.

## Site presentation

- Governed Courseware live course-site family, as a course reference — a public course site: landing page with course overview, syllabus summary, schedule, unit notes, and resources, with the site's own typography and styling.
- Sections appear only for what this course actually has (weekly unit notes); there is no Labs section because this course has no lab family.
- Presented as a course reference rather than a current offering: no term, dates, meeting times, delivery mode, or calendar year appear on the site, and it says so plainly.

## Production targets

- Teaching depth: Course Draft standing instructional baseline.
- Each ordinary unit: about 2400-4800 words of teaching prose, 3-8 meaningful visuals, at least 1 complete worked example(s) (normally 2 including a transfer example).
- These are extent and completeness targets for the draft, not judgments of teaching quality or correctness; reviewing the actual teaching stays with you.

## Adjustments

- Adjustment for statistics / visually intensive material: Quantitative course taught through data displays and graphs: box-model stock-and-flow diagrams, decay and logistic growth curves, and causal pathway diagrams from land use to lake oxygen
- With the adjustment(s) above, each ordinary unit plans for about 2400-4800 words and 3-8 meaningful visuals.

## Sources and student access

- The course site is the student's primary source of truth, at zero student cost.
- No supporting open sources are recorded.

## Qualifications and unresolved items

- None recorded.

## Where the draft will be created

- Local draft at: D:/gcs-exemplars/environmental-modeling/course-draft
- A local preview of the site is built as part of the same operation, with code execution disabled. Nothing is published or uploaded anywhere.

## What this one approval covers

- Confirming this plan as shown, generating the local draft, the internal checking and repair that gets it to a complete state, and building the local preview with code execution disabled.
- Technical retries, content revisions under this same plan, preview rebuilds, and exact reconstruction of this draft if the folder is lost all reuse this one approval.
- A material change to the plan itself — the course, its units, its targets, its sources, its presentation, or where it is created — needs a revised plan and a fresh approval.

## What this approval does not allow

- No publication, no deployment, no LMS updates, and no release.
- No correctness acceptance, no accessibility sign-off, and no rights decisions — those stay with you, separately, after you review the draft.

Approve this Course draft plan and create the local draft and preview?
