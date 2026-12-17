# Names

The harness was built under the working name curriculum-agent-v3 and is released as governed-courseware-harness.
Its standard short name is GCH (GCH 1.0 for release 1.0.0), and its command is `gch`.
The rename covers prose only. The pages written for the release use the new names; every identifier keeps its old
name, so nothing that reads one breaks.

## Release version and internal format revisions

The harness ships as one product release: GCH 1.0, version 1.0.0, the version in `pyproject.toml` and
`CITATION.cff`. That is the version to name when you install, cite or report on the harness.

Inside the release, each contract, template profile and starting configuration, and each workflow kernel, keeps its
own `0.x.0` format revision, such as the Course Draft kernel's 0.2.0 or the neutral site presentation's 0.8.0. The
numbers stay on purpose. A resolved plan records the exact revision of each record it resolved against, with that
record's SHA-256; the plan's approval binds the plan by its digest, and a production receipt binds the plan, the
approval and the profiles it used. Renumbering a record to 1.0.0 would change its bytes, and every plan, approval
and receipt that binds it would stop verifying. A change is made as a new revision beside the old one
([`production-profiles.md`](production-profiles.md), section 7), so earlier plans keep verifying.

A revision number names one edition of one record. It is not a release number, and it does not say whether the
record is in use. [`production-profiles.md`](production-profiles.md) lists the revisions new plans take by default
and the alternatives a plan can choose, and the architecture map in [`system-map/`](../system-map/README.md) gives
the versions of the workflow kernels, the seam contracts and the standing profiles.

## Old names and new

| In older text | Now |
|---|---|
| `curriculum-agent-v3`, "v3", "the v3 harness", "Curriculum Agent v3" | governed-courseware-harness |
| Governed Courseware Studio, "the Studio", "GCS" | governed-courseware-studio |
| `curriculum-agent-v2` | unchanged: the frozen, private predecessor the harness was migrated from ([`migration/PROVENANCE.md`](../migration/PROVENANCE.md)) |

In older records, `governed-courseware-studio` can also mean the Studio's private development repository or one of
its evidence folders. Those references are history.

## Where the old name stays

The dated design records under `docs/`, the governed records (under `decisions/`, `contracts/`, `checks/`,
`migration/` and the other record folders), and the comments and messages in `scripts/` keep the name they were
written under. Many of those records are pinned by SHA-256 or bound into an approval, so editing their text would
break what depends on them.

These identifiers keep the old name on purpose:

- Environment variables: `CURRICULUM_AGENT_V3_SCRATCH`, `CURRICULUM_AGENT_V3_PDFTOTEXT`, `CURRICULUM_AGENT_V3_PDFINFO`,
  `CURRICULUM_AGENT_V3_PUBLISHED_ROOT`, `CURRICULUM_AGENT_V3_SYNTHETIC`, `CURRICULUM_AGENT_V3_LAB_AUTHORITY`,
  `CURRICULUM_AGENT_V3_ACTIVATION`, and `V3_TAGGED_TOOLCHAIN_ROOT`.
- Temporary folders, under the system temp folder: `curriculum-agent-v3-scratch` (marked by a
  `.curriculum-agent-v3-scratch-dir` file) and `curriculum-agent-v3-validator-runs`.
- File names and fields: the validators `scripts/validate_v3_*.py`, `migration/provenance.v3.yml`, the four
  registries named `registries/*.v3.yml`, and the provenance field `v3_native`.
- Contract, check and protocol IDs, such as `check:v3_studio_authoring_bridge`, `check:v3_courseware_gateway`,
  `check:v3_courseware_product_view` and `registry:expected_skips_v3`, and the protocols
  `curriculum-agent-studio-authoring-bridge/v0.1`, `curriculum-agent-courseware-gateway/v0.1` and
  `curriculum-agent-syllabus-reading/v0.1`.
- In governed-courseware-studio: the gateway provider value `curriculum-agent-v3-local`, the settings
  `governedCourseware.gateway.v3Root` and `governedCourseware.authoring.v3Root`, and the engine pin's field
  `v3Commit`.

Some record IDs end in `_v3` because they number a profile's own version, not because of the old name: for example,
`template_profile:assessment_pdf_style_course_handout_standard_tagged_v3` is the tagged PDF appearance, version 0.3.0.

## One legacy modifier ID

The Course Draft modifier `stats_visual_intensive`, offered by starting configurations P1 and P2, is general to
quantitative STEM courses. Its reason in those configurations reads "Quantitative course taught through data
displays and graphs: {what this course's units show with them}"
([P1 0.2.0](../starting_configurations/course_draft_p1_lecture_without_labs.0.2.0.yml), and the same in its current
successor, [P1 0.3.0](../starting_configurations/course_draft_p1_lecture_without_labs.0.3.0.yml)), and the Course Draft
baseline describes it as "Statistics or visually intensive material: normally 3-8 meaningful visuals"
([`course_draft_baseline.yml`](../control_profiles/course_draft_baseline.yml)). Its ID keeps `stats_` because
versioned configurations, plans and fixtures name it.
