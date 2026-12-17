# What the map shows

Eight things that stand out about GCH 1.0 at commit `9ced269`, with the files that show them. This page is explanatory
and governs nothing (`OPERATING_RULES.md`, sections 4 and 9). The counts are those of `map-data.yml`, which
`build_map.py` checks; the rest was read by hand.

1. **There are three drafting workflows and one shape.** Course Draft, Assessment Draft and the Weekly Instructor
   Guide all go plan, approval, writing, production. The plan step ends in one question, a named person answers it, and
   the approval is bound to that plan by SHA-256. The content is written outside the harness, by a person or an AI
   assistant, and production checks it again before building anything.

2. **The two programs do not draft anything themselves.** The Assessment Program and the Instructor Guide Program
   account for a whole term under one approval, then make each document with the Assessment Draft kernel or the weekly
   guide kernel. So there is one way to make an assessment PDF and one way to make a guide, whether the instructor asks
   for one or for a semester.

3. **The kernels are still large files.** 27 domain modules and two shared helpers now live in `scripts/_gch/`, but
   the four kernel files they came from hold between about 2,700 and 6,100 lines each. They import every moved name
   back, so other code still calls the kernel file and not the modules.

4. **A few modules carry many paths.** 40 scripts import the boundary module (`_boundary_terms.py`), 37 import
   `polish_workbench.py`, 16 the name screen, and 15 each the resolver (`polish_resolver.py`) and the key-free guard.
   A change to one of them reaches several workflows at once.

5. **Defaults change by decision, not by editing code.** A new plan reads its defaults from the current owner epoch in
   `decisions/` (2026-12-12 for Course Draft, 2026-12-09 for assessments and for guides). A plan already made keeps the
   epoch it recorded, which is why the older epochs and profiles stay in the repository.

6. **Two things in the tree are not active.** Technical Review (0.3.0) and the courseware product view (0.1.1) are
   proposed candidates. They have records and tests, and nothing selects them. The read-only courseware gateway and the
   Studio Authoring Bridge are active, the bridge for one kind of client, and the harness depends on neither.

7. **Nothing here publishes.** Every run stops at `ready_for_human_review`. Sign-off on correctness, accessibility and
   source rights belongs to a person, and so does publishing, deploying and putting anything in an LMS. No code does
   those steps.

8. **Most of the repository is evidence.** 126 contracts, 110 registered checks, 39 validators, and the synthetic
   courses and fixtures they run on. A passing check prepares a person's decision. It does not certify a course.

## What changed since the first map

An earlier version of this folder, from July 2026, described the harness when only the Polish operations could run. The
workflows above were built after it, so its component graph, classifications and evidence register were retired rather
than updated. Of the three record disagreements it listed, two have since been settled in the documents concerned, and
one is still open: [`open-questions.md`](open-questions.md), section 1.1.
