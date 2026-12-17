# Course Draft instructional-lab fixtures (SYNTHETIC)

Wholly synthetic fixtures for the Course Draft family `instructional_labs` (proposed 2026-09-25, activated for ordinary
plans on 2026-09-26 by Matt Hester's owner record; the fixtures are unchanged by the activation)
(`decisions/authoring/course_draft_instructional_lab_v01_proposal.yml`, model
`docs/course-draft-instructional-labs.md`). They describe no real course, instructor, institution, or student.
Mission CURR-COURSE-DRAFT-LAB-PRODUCTION-V01-001, 2026-09-25.

| Path | What it is |
|---|---|
| `syllabus.lab_led_studio.md`, `plan.lab_led.yml` | a LAB-LED course (SYN 1250, Computing Studio for Mathematics): every unit is a lab, with no notes wrapper |
| `lab_led/` | its bundle root: two lab pages and five student downloads — an R/Quarto task (`reaction-times.csv`, `summarize.R`, `lab01-report.qmd`) and mathematical-writing files (`induction-proof.tex`, `sources.bib`) |
| `syllabus.mixed_bayes.md`, `plan.mixed.yml` | a MIXED course (SYN 3350, Bayesian Reasoning): two notes units under the standing notes baseline, one with a companion lab chosen by explicit curation |
| `mixed/` | its bundle root: an orientation note, a full note with two figures, the companion lab page, and `grid-posterior.R` |
| `bundle.lab_led.clean.yml`, `bundle.mixed.clean.yml` | the manifests; every digest and size is computed from the committed files. `plan_ref` and `plan_digest` are placeholders the validator rebinds to each world's resolved plan |
| `bad/bundle.*.bad.yml` | committed negative manifests, each refused by `check:course_draft_instructional_lab` |
| `authority/synthetic_evaluation.yml` | the committed SOURCE of the synthetic evaluation authority. The kernel never reads it here: the validator copies it to `decisions/authoring/course_draft_instructional_lab_synthetic_evaluation.yml` inside its own disposable repository mirror only. It claims no human decision and admits only the two synthetic (syllabus digest, SYN course id) pairs above |
| `runnable_checks.yml` | validation-only record of the runnable examples and their known results, for the separate named validation action that runs them; never a student surface, never part of a bundle |

The mixed course's lab has a stated statistical purpose: a coarse grid recovers the exact Beta(8, 14) posterior
mean, while the posterior probability that the proportion exceeds one half needs a much finer grid (its error
falls from about 0.06 to under 0.001 across 11, 101, and 1001 grid values).

Every byte-bound file here is pinned `text eol=lf` by exact path in `.gitattributes`. Regenerate the manifests'
digests only through the mission's evidence tools (`make_lab_bundles.py`, `refresh_fixture_digests.py`), never by
hand-editing digests.
