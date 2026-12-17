# What is in `examples/`

**Start with [`exemplars/`](exemplars/).** It holds five worked, synthetic courses, each taken through the harness's
ordinary routes from a syllabus to a plan, a recorded approval and a produced draft, with a README that gives the
exact commands, the decisions and whose they are, and what the run found. Every course, person (other than the
approver, Matt Hester), place and number in them is made up.

| Exemplar | Course | Drafts | Open first |
|---|---|---|---|
| [`intro-mechanics/`](exemplars/intro-mechanics/) | Introductory Physics I: Mechanics (SYN-PHYS-1410) | A Course Draft (P5) with four units of lecture notes and two companion labs with their data sets; a tagged, key-free midterm (structure v0.7) with a formula table; a Week 6 Weekly Teaching Guide with a causal diagram | [`README.md`](exemplars/intro-mechanics/README.md) |
| [`intro-biology/`](exemplars/intro-biology/) | Introductory Quantitative Biology (SYN-BIOL-1400) | A Course Draft of lecture notes; a key-free problem set (structures v0.6 and v0.7); a Week 4 Weekly Teaching Guide | [`README.md`](exemplars/intro-biology/README.md) |
| [`intro-data-science/`](exemplars/intro-data-science/) | Introductory Data Science (SYN-DATA-2100) | A lab-led Course Draft (P4) with three computer labs and their data sets; a tagged, key-free problem set (structure v0.7) with a formula table | [`README.md`](exemplars/intro-data-science/README.md) |
| [`environmental-modeling/`](exemplars/environmental-modeling/) | Quantitative Environmental Modeling (SYN-ENVS-2200) | A course-reference Course Draft (P1 reference) of lecture notes; a Week 10 Weekly Teaching Guide with a causal diagram | [`README.md`](exemplars/environmental-modeling/README.md) |
| [`general-chemistry/`](exemplars/general-chemistry/) | General Chemistry I (SYN-CHEM-1402) | A Course Draft (P1) with five units of lecture notes; a tagged, key-free cumulative midterm (structure v0.7) with a formula table and a calorimetry graph; a Week 12 Weekly Teaching Guide with a causal diagram | [`README.md`](exemplars/general-chemistry/README.md) |

Each exemplar's `preview/` folder is the rendered draft course site; open its `index.html` in a browser. To run the
workflows yourself on a fresh copy of a synthetic course, follow
[`docs/instructor-walkthrough.md`](../docs/instructor-walkthrough.md).

## Everything else here is a test fixture

The other 52 folders are regression fixtures: small synthetic inputs, expected outputs and deliberately broken cases
that the validators in `scripts/` read. Their names say which workflow or record family they exercise (for example
`course_draft_fixtures/`, `assessment_draft_fixtures/`, `weekly_instructor_guide_fixtures/`). They are not written
to be read as examples, and changing one changes what a validator expects; see [`scripts/README.md`](../scripts/README.md)
for the validators.

One of them is different in kind: `published_page_snapshots/` holds exact copies of four published course pages, two
of them adapted in part from OpenIntro textbooks, and is under CC BY-SA 3.0, not CC BY 4.0
([`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md)).

## License

Everything under `examples/` is under CC BY 4.0, except `published_page_snapshots/` (CC BY-SA 3.0) and each
exemplar's `preview/site_libs/` (third-party code under its own licenses). [`LICENSE-docs.md`](../LICENSE-docs.md)
says which license covers which files.
