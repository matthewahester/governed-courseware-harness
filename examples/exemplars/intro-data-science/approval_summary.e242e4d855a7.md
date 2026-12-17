# Course draft plan — Introductory Data Science

## Current setup — change anything below before I build

### 1. Site appearance

- Appearance: **Governed Courseware live course-site family, with labs**.
- What that looks like: The same shell as the published course sites in this family: a dark pinned top bar carrying the course mark, a floating left sidebar with a Labs section listing every lab (and a Notes section when the course also has notes), a wide banner on the front page with the course name and a one-line description under it, a contents rail on lesson and lab pages, and a three-part footer.
- Colour: warm stone paper, near-black headings, one iron-orange accent, muted crystal-blue quote rule.
- Type: Inter and system sans for text, JetBrains Mono for code, relaxed 1.65 line height.
- Course mark: none selected, so the top bar shows the course name as text.
- Front page: a text banner carrying the course name and a one-line description; no course artwork is selected.
- Reading aids: lesson pages carry a contents list on the right; the front page uses a wide banner without that rail. Headings are linkable, scrolling is smooth, and outside links open in a new window.
- Footer: the year and course name, and a note that this is a draft site.
- Presentation: the current offering. Students see the term, its dates in words, and the delivery mode in words, but no meeting days, times, or number or length of meetings, because one site can serve several sections; in their place the site says: "Your section's meeting days and times are in its syllabus and in your course's learning management system." Each source line says separately whether its access and its licence were checked.

### 2. Course organization

- 3 units, Spring 2027, running 2027-01-19 to 2027-04-30.
- Meeting pattern: Tuesday and Thursday, 75 minutes.
- Top of every page: Home, Syllabus, Schedule.
- Down the left: Labs and Resources.
- Under Labs: Overview, then the 3 labs in unit order; each lab page links the files it uses.
- Under Resources: Overview only, for now — one page listing the readings and tools. More pages appear there only if this course later has them.
- Deliberately absent: no Notes section, because this course has no weekly unit notes component.
- Not produced by this draft: the syllabus asks for "The due dates and instructions for all graded work are posted in the LMS.", which this draft does not produce, as you decided on 2026-12-12.

### 3. Teaching depth

- Labs are held to their own lab targets, not to the notes targets:
  - Lab 1: Summarizing bike-share trip durations: about 500 to 4000 words of lab guidance, at least 3 ordered task steps, at least 1 checkpoint, and a worked demonstration.
  - Lab 2: Fitting a line to apartment rents: about 500 to 4000 words of lab guidance, at least 3 ordered task steps, at least 1 checkpoint, and a worked demonstration.
  - Lab 3: Resampling a cafe spending sample: about 500 to 4000 words of lab guidance, at least 3 ordered task steps, at least 1 checkpoint, and a worked demonstration.
- These are targets for how much gets written, not judgments about whether the teaching is any good; reading the draft stays with you.

### 4. Sources and access

- No supporting open sources are recorded.
- Cost to students: none. Everything a student needs is on the course site.
- The LMS stays authoritative for section logistics and graded details; nothing here changes that.

### 5. Output behavior

- Built into this folder on this machine: D:/gcs-exemplars/intro-data-science/course-draft
- A local preview of the site is built in the same step, with code execution switched off.
- Nothing is published, uploaded, deployed, or written to the LMS.

Everything above is a setting, not a decision already taken: say what you would like changed and I will redo this list before anything is created.

## Course shape

- Introductory Data Science (SYN-DATA-2100), 3 credits, Tuesday and Thursday, 75 minutes.
- Delivery: a standard three-credit course taught through labs (in_person), meeting as two 75-minute lab sessions per week.
- Term: Spring 2027, 2027-01-19 through 2027-04-30, 3 units.
- Purpose: Students learn to work with real-looking data from start to finish: to clean and summarize a table, to describe how two variables move together, and to say how much a number computed from a sample could change from one sample to the next.
- Audience: first- and second-year undergraduates in any major; college algebra is the only prerequisite
- Built from the syllabus file syllabus.md.

## What students will be able to do

- Summarize a quantitative variable with a histogram, a box plot, and the mean, median, standard deviation and interquartile range, and choose the summary that suits its shape.
- Describe the relationship between two quantitative variables with a scatter plot, the correlation and a least-squares line, and check the line with a residual plot.
- Estimate a mean or a proportion with a confidence interval, by resampling and by formula, and explain what the confidence level does and does not promise.

## Important constraints

- Zero student cost; the public course site is the primary source of truth; graded work stays in the LMS, which remains authoritative for section logistics and graded details. This is a synthetic demonstration course: no real offering, institution, instructor, or student stands behind it.

## Unit plan

- unit-01: Exploring and summarizing data (distributions, center and spread, histograms and box plots, comparing groups) — this unit is a lab: Lab 1: Summarizing bike-share trip durations
- unit-02: Relationships and fitted lines (scatter plots, correlation, least-squares lines, residuals) — this unit is a lab: Lab 2: Fitting a line to apartment rents
- unit-03: Sampling variability and confidence intervals (sampling distributions, the standard error, bootstrap intervals, intervals built with a critical value) — this unit is a lab: Lab 3: Resampling a cafe spending sample

## Labs

- The labs below come from the syllabus. Every lab is ungraded practice; graded work stays in the LMS.
- Lab 1: Summarizing bike-share trip durations (unit-01; the lab is the unit's teaching).
  - Purpose: Summarize forty synthetic bike-share trip durations with a histogram, a box plot and numerical summaries, and compare members with casual riders.
  - Why it is here: The syllabus teaches Unit 1 through Lab 1, Summarizing bike-share trip durations, an ungraded lab (from the syllabus).
  - Time and setup: about one class meeting, in class or at home; students need a spreadsheet program.
  - Files students download: bike_trips.csv (dataset: Forty synthetic bike-share trips with the rider type, the kind of day and the trip duration, the data every task uses).
- Lab 2: Fitting a line to apartment rents (unit-02; the lab is the unit's teaching).
  - Purpose: Describe how monthly rent rises with apartment size in thirty synthetic listings, fit a least-squares line, and check it with a residual plot.
  - Why it is here: The syllabus teaches Unit 2 through Lab 2, Fitting a line to apartment rents, an ungraded lab (from the syllabus).
  - Time and setup: about one class meeting, in class or at home; students need R.
  - Files students download: apartment_rents.csv (dataset: Thirty synthetic apartment listings with the size in square feet and the monthly rent in US dollars, the data every task uses).
- Lab 3: Resampling a cafe spending sample (unit-03; the lab is the unit's teaching).
  - Purpose: Resample forty synthetic cafe purchases to see how much a sample mean varies, and build a bootstrap interval and a critical-value interval for the mean amount spent.
  - Why it is here: The syllabus teaches Unit 3 through Lab 3, Resampling a cafe spending sample, an ungraded lab (from the syllabus).
  - Time and setup: about one class meeting, in class or at home; students need R.
  - Files students download: cafe_spending.csv (dataset: Forty synthetic cafe purchases with the amount spent in US dollars and the part of the day, the data every task uses).
- Lab files are plain text (R scripts, data tables, Quarto and LaTeX sources) served with the site. Building the preview never runs them; students run them on their own machines.

## How this plan was put together

- Site appearance: Governed Courseware live course-site family, with labs — an explicit selection recorded on this plan.
- Teaching depth for notes: not used, because every unit of this course is a lab.
- Lab depth: Course Draft instructional-lab baseline (candidate) — an explicit selection recorded on this plan.
- Labs: planned under the lab path as its owner activated it.

## Where each setting came from

- Apart from what this run supplied (the plan id, the target folder, and each lab's own details), everything in this plan comes from one saved reading of the syllabus: facts it states (quoted briefly), my readings of it, the starting configuration you chose for this course, and your decisions.
- Course: Introductory Data Science (SYN-DATA-2100): the name from the syllabus ("Course: SYN-DATA-2100, Introductory Data Science"); the number from the syllabus ("Course: SYN-DATA-2100, Introductory Data Science").
- Term and dates: Spring 2027, 2027-01-19 to 2027-04-30: the term from the syllabus ("Term: Spring 2027"); the start from the syllabus ("Classes begin Jan. 19, 2027."); the end from the syllabus ("Classes end Apr. 30, 2027.").
- Credits and meetings: 3 credit hours, meeting Tuesday and Thursday, 75 minutes: the credits from the syllabus ("Credits: 3 credit hours"); the meetings from the syllabus ("Meetings: Tuesday and Thursday, 75 minutes, in a computer lab").
- Delivery: in person, read as standard three credit, meeting as two 75-minute lab sessions per week: from my reading of the syllabus ("Delivery: in person; every meeting is a hands-on lab session, so the course is lab-led"); the delivery form from my reading of the syllabus ("Delivery: in person; every meeting is a hands-on lab session, so the course is lab-led"); the contact pattern from my reading of the syllabus ("Delivery: in person; every meeting is a hands-on lab session, so the course is lab-led").
- Purpose, audience and constraints: the purpose from the syllabus ("Students learn to work with real-looking data from start to finish: to clean and summarize ..."); the audience from my reading of the syllabus ("Audience: first- and second-year undergraduates in any major; college algebra is the only ..."); the constraints from my reading of the syllabus ("All course materials are on the public course site at no cost; graded work stays in the ...").
- Outcomes: 3 outcomes: 3 from the syllabus.
- Unit plan: 3 units, unit-01, unit-02, unit-03: from my proposal from the syllabus ("Unit 1 (weeks 1-5): Exploring and summarizing data - distributions, center and spread, ..."); the starting configuration asks for one unit per week.
- Starting configuration: "Lab-led course", chosen for this course only and never a default: your decision of 2026-12-12 ("SYN-DATA-2100 uses P4, lab-led, version 0.3.0, with no modifiers.").
- Site appearance and teaching depth: set by that starting configuration.
- Course shape: a lab for every unit, with no lecture-note pages: from the starting configuration.
- Labs: Exploring and summarizing data, Relationships and fitted lines, Sampling variability and confidence intervals each carry a lab, placed in the unit plan I proposed from the syllabus: Exploring and summarizing data rests on the syllabus ("The syllabus teaches Unit 1 through Lab 1, Summarizing bike-share trip ..."); Relationships and fitted lines rests on the syllabus ("The syllabus teaches Unit 2 through Lab 2, Fitting a line to apartment ..."); Sampling variability and confidence intervals rests on the syllabus ("The syllabus teaches Unit 3 through Lab 3, Resampling a cafe spending ..."). Each lab's title, purpose, workload, setup and files, any demonstration, and any lab-target adjustment with its reason were supplied for this run.
- Sources: 0 source(s): from my reading of the syllabus ("The labs on the public course site are the course text; no textbook is required.").
- Changing any of this means a new revision of that reading and a fresh approval of the plan.

## Site presentation

- Governed Courseware live course-site family, with labs — a public course site: landing page with course overview, syllabus summary, schedule, labs with their files, and resources, with the site's own typography and styling.
- Sections appear only for what this course actually has (labs).
- Presented as the current offering: the term, its dates, and the delivery mode appear on the site in words; no meeting days, times, or number or length of meetings appear anywhere on it.

## Production targets

- Teaching depth for notes: not used, because every unit of this course is a lab.
- Each lab: about 500-4000 words of lab guidance in at least 3 substantial sections, at least 3 ordered task steps, 1-2 checkpoints, a worked demonstration unless the plan says why not, and a clear statement of what students make.
- These are extent and completeness targets for the draft, not judgments of teaching quality or correctness; reviewing the actual teaching stays with you.

## Adjustments

- None: every unit with notes runs on its baseline unchanged, and every lab on the lab baseline.

## Sources and student access

- The course site is the student's primary source of truth, at zero student cost.
- No supporting open sources are recorded.

## Qualifications and unresolved items

- Lab pages are measured for their structure (purpose, setup, inputs, a task sequence, checkpoints, reflection, and what students make), never for how well they teach.
- Approving with these open means the draft may proceed while they stay unresolved; they are shown as qualifications on the draft and are never restated as settled.

## Where the draft will be created

- Local draft at: D:/gcs-exemplars/intro-data-science/course-draft
- A local preview of the site is built as part of the same operation, with code execution disabled. Nothing is published or uploaded anywhere.

## What this one approval covers

- Confirming this plan as shown, generating the local draft, the internal checking and repair that gets it to a complete state, and building the local preview with code execution disabled.
- Technical retries, content revisions under this same plan, preview rebuilds, and exact reconstruction of this draft if the folder is lost all reuse this one approval.
- A material change to the plan itself — the course, its units, its targets, its sources, its presentation, or where it is created — needs a revised plan and a fresh approval.

## What this approval does not allow

- No publication, no deployment, no LMS updates, and no release.
- No correctness acceptance, no accessibility sign-off, and no rights decisions — those stay with you, separately, after you review the draft.

Approve this Course draft plan and create the local draft and preview?
