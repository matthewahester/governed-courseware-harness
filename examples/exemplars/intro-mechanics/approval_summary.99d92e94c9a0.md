# Course draft plan — Introductory Physics I: Mechanics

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

- 4 units, Spring 2027, running 2027-01-19 to 2027-04-30.
- Meeting pattern: Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science Hall 204).
- Top of every page: Home, Syllabus, Schedule.
- Down the left: Notes, Labs, Resources.
- Under Notes: Overview, then the 4 units that have notes, in order.
- Under Labs: Overview, then the 2 labs in unit order; each lab page links the files it uses.
- Under Resources: Overview only, for now — one page listing the readings and tools. More pages appear there only if this course later has them.
- Deliberately absent: nothing optional is being left out.
- Not produced by this draft: a syllabus requirement (kept private), which this draft does not produce, as you decided on 2026-12-14.
- Not produced by this draft: a syllabus requirement (kept private), which this draft does not produce, as you decided on 2026-12-14.
- Not produced by this draft: a syllabus requirement (kept private), which this draft does not produce, as you decided on 2026-12-14.
- Not produced by this draft: a syllabus requirement (kept private), which this draft does not produce, as you decided on 2026-12-14.

### 3. Teaching depth

- Units with notes keep the standard teaching depth:
  - About 2400 to 4800 words of teaching prose in each ordinary unit.
  - At least 1 complete worked example per unit, normally 2 including one that transfers the same reasoning to a new setting.
  - 2 to 5 meaningful figures or other representations per unit.
- Labs are held to their own lab targets, not to the notes targets:
  - Lab 1: Cart on an Inclined Track: about 500 to 4000 words of lab guidance, at least 3 ordered task steps, at least 1 checkpoint, and a worked demonstration.
  - Lab 2: Spring Stretch and Energy Conservation: about 500 to 4000 words of lab guidance, at least 3 ordered task steps, at least 1 checkpoint, and a worked demonstration.
- These are targets for how much gets written, not judgments about whether the teaching is any good; reading the draft stays with you.

### 4. Sources and access

- No supporting open sources are recorded.
- Cost to students: none. Everything a student needs is on the course site.
- The LMS stays authoritative for section logistics and graded details; nothing here changes that.

### 5. Output behavior

- Built into this folder on this machine: D:/gcs-exemplars/intro-mechanics/course-draft
- A local preview of the site is built in the same step, with code execution switched off.
- Nothing is published, uploaded, deployed, or written to the LMS.

Everything above is a setting, not a decision already taken: say what you would like changed and I will redo this list before anything is created.

## Course shape

- Introductory Physics I: Mechanics (SYN-PHYS-1410), 4 credits, Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science Hall 204).
- Delivery: a non-standard delivery form (in_person), meeting as three 50-minute lectures and one weekly in-person lab session per week.
- Term: Spring 2027, 2027-01-19 through 2027-04-30, 4 units.
- Purpose: Students learn to read motion graphs, draw free-body diagrams, track forces and momentum, and use work and energy to predict how real physical objects move instead of just plugging into formulas blindly.
- Audience: first-semester pre-health, biology, technology and general STEM majors who have College Algebra and Trigonometry; no calculus is assumed
- Built from the syllabus file syllabus.md.

## What students will be able to do

- Describe 1D and 2D motion using position/velocity/acceleration graphs and constant-acceleration equations.
- Draw clean free-body diagrams and apply Newton's three laws to blocks, ramps, pulleys, and friction problems.
- Analyze collisions and mechanical systems using conservation of energy, work, power, and linear momentum.
- Model simple harmonic motion (springs and pendulums) and read basic experimental data tables and plots.

## Important constraints

- Zero textbook cost; the free public course site holds everything students need to study; a basic non-programmable scientific calculator is the only tool required. Graded work, its timing and its submission stay in the LMS and never appear on the site. This is a synthetic demonstration course: no real university, instructor or student stands behind it.

## Unit plan

- unit-01: Motion in One and Two Dimensions (displacement, velocity and acceleration graphs, free fall, projectile motion) — with a companion lab: Lab 1: Cart on an Inclined Track
- unit-02: Forces and Newton's Laws (inertia, free-body diagrams, static and kinetic friction, tension, inclined planes, circular motion)
- unit-03: Work, Energy and Momentum (work by constant forces, kinetic, gravitational and spring potential energy, conservation of energy with friction losses, impulse and one-dimensional elastic and inelastic collisions) — with a companion lab: Lab 2: Spring Stretch and Energy Conservation
- unit-04: Oscillations and Review (Hooke's law, simple harmonic motion, energy exchange in springs and pendulums, synthesis review)

## Labs

- The labs below come from the syllabus. Every lab is ungraded practice; graded work stays in the LMS.
- Lab 1: Cart on an Inclined Track (unit-01; a companion to the unit's notes).
  - Purpose: Estimate a cart's acceleration down a low-friction inclined track from a small synthetic motion-sensor dataset, by reading position-time and velocity-time graphs and comparing the slope with g sin(theta).
  - Why it is here: The syllabus names Lab 1, Cart on an Inclined Track, as the ungraded companion practice lab for Part I (from the syllabus).
  - Time and setup: about an hour, in class or at home; students need a spreadsheet program.
  - Files students download: cart_incline_motion.csv (dataset: About twenty-five synthetic time, position and velocity readings from a motion sensor watching a cart roll down an inclined track, the data every task uses).
- Lab 2: Spring Stretch and Energy Conservation (unit-03; a companion to the unit's notes).
  - Purpose: Find a spring's constant from synthetic force-stretch measurements, then follow kinetic, spring potential and total energy through a synthetic oscillation record and describe the small loss that friction causes.
  - Why it is here: The syllabus names Lab 2, Spring Stretch and Energy Conservation, as the ungraded companion practice lab for Part III (from the syllabus).
  - Time and setup: about an hour, in class or at home; students need a spreadsheet program.
  - Files students download: spring_force_stretch.csv (dataset: About ten synthetic force and stretch measurements for one spring, used to estimate its spring constant); spring_oscillation.csv (dataset: About twenty-five synthetic time, position and velocity readings from a cart oscillating on that spring, used to follow its energy).
- Lab files are plain text (R scripts, data tables, Quarto and LaTeX sources) served with the site. Building the preview never runs them; students run them on their own machines.

## How this plan was put together

- Site appearance: Governed Courseware live course-site family, with labs — an explicit selection recorded on this plan.
- Teaching depth: Course Draft standing instructional baseline — an explicit selection recorded on this plan.
- Lab depth: Course Draft instructional-lab baseline (candidate) — an explicit selection recorded on this plan.
- Labs: planned under the lab path as its owner activated it.

## Where each setting came from

- Apart from what this run supplied (the plan id, the target folder, and each lab's own details), everything in this plan comes from one saved reading of the syllabus: facts it states (quoted briefly), my readings of it, the starting configuration you chose for this course, and your decisions.
- Course: Introductory Physics I: Mechanics (SYN-PHYS-1410): the name from the syllabus ("SYN-PHYS-1410 — Introductory Physics I: Mechanics"); the number from the syllabus ("SYN-PHYS-1410 — Introductory Physics I: Mechanics").
- Term and dates: Spring 2027, 2027-01-19 to 2027-04-30: the term from the syllabus ("Spring 2027 (Synthetic Demonstration Course — no real university, instructor, or students)"); the start from the syllabus ("Classes start Jan. 19, 2027."); the end from your decision of 2026-12-14 ("The last day of class is April 30, 2027.").
- Credits and meetings: 4 credit hours, meeting Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science Hall 204): the credits from the syllabus ("Credits: 4 credit hours."); the meetings from the syllabus ("Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science ...").
- Delivery: in person, read as other, meeting as three 50-minute lectures and one weekly in-person lab session per week: from my reading of the syllabus ("Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science ..."); the delivery form from my reading of the syllabus ("Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science ..."); the contact pattern from my reading of the syllabus ("Lecture: MWF 10:00–10:50 AM (50 min) | Lab: Thursdays 2:00–3:50 PM (in-person, Science ...").
- Purpose, audience and constraints: the purpose from the syllabus ("Students learn to read motion graphs, draw free-body diagrams, track forces and momentum, ..."); the audience from my reading of the syllabus ("This is a first-semester algebra- and trig-based mechanics course for pre-health, biology, ..."); the constraints from my reading of the syllabus ("Everything students need to study is posted on the free public course site (zero textbook ...").
- Outcomes: 4 outcomes: 4 from the syllabus.
- Unit plan: 4 units, unit-01, unit-02, unit-03, unit-04: from my proposal from the syllabus ("Part I (Weeks 1-4): Motion in 1D and 2D — displacement, velocity, acceleration graphs, ..."); the starting configuration asks for one unit per unit the syllabus names.
- Starting configuration: "Lecture course with companion labs on chosen units", chosen for this course only and never a default: your decision of 2026-12-14 ("Use P5, lecture with companion labs, version 0.3.0, with Lab 1 on Part ...").
- Site appearance and teaching depth: set by that starting configuration.
- Course shape: lecture notes for every unit, with a companion lab on the units the unit plan chooses: from the starting configuration.
- Labs: Motion in One and Two Dimensions, Work, Energy and Momentum each carry a lab, placed in the unit plan I proposed from the syllabus: Motion in One and Two Dimensions rests on the syllabus ("The syllabus names Lab 1, Cart on an Inclined Track, as the ungraded ..."); Work, Energy and Momentum rests on the syllabus ("The syllabus names Lab 2, Spring Stretch and Energy Conservation, as ..."). Each lab's title, purpose, workload, setup and files, any demonstration, and any lab-target adjustment with its reason were supplied for this run.
- Sources: 0 source(s): from my reading of the syllabus ("Everything students need to study is posted on the free public course site (zero textbook ...").
- Changing any of this means a new revision of that reading and a fresh approval of the plan.

## Site presentation

- Governed Courseware live course-site family, with labs — a public course site: landing page with course overview, syllabus summary, schedule, unit notes, labs with their files, and resources, with the site's own typography and styling.
- Sections appear only for what this course actually has (weekly unit notes, labs).
- Presented as the current offering: the term, its dates, and the delivery mode appear on the site in words; no meeting days, times, or number or length of meetings appear anywhere on it.

## Production targets

- Teaching depth: Course Draft standing instructional baseline.
- Each ordinary unit with notes: about 2400-4800 words of teaching prose, 2-5 meaningful visuals, at least 1 complete worked example(s) (normally 2 including a transfer example).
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

- Local draft at: D:/gcs-exemplars/intro-mechanics/course-draft
- A local preview of the site is built as part of the same operation, with code execution disabled. Nothing is published or uploaded anywhere.

## What this one approval covers

- Confirming this plan as shown, generating the local draft, the internal checking and repair that gets it to a complete state, and building the local preview with code execution disabled.
- Technical retries, content revisions under this same plan, preview rebuilds, and exact reconstruction of this draft if the folder is lost all reuse this one approval.
- A material change to the plan itself — the course, its units, its targets, its sources, its presentation, or where it is created — needs a revised plan and a fresh approval.

## What this approval does not allow

- No publication, no deployment, no LMS updates, and no release.
- No correctness acceptance, no accessibility sign-off, and no rights decisions — those stay with you, separately, after you review the draft.

Approve this Course draft plan and create the local draft and preview?
