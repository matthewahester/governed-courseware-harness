# Changelog

What each release of governed-courseware-harness (GCH) contains. The version is the one in `pyproject.toml` and
`CITATION.cff`.

## 1.0.0 (GCH 1.0), 2026-12-17

The first release.

**Workflows.** Each one stops for a named person's approval of its plan, and nothing it makes goes past
`ready_for_human_review`.

- Course Draft: a local draft course website and its preview, from a saved reading of a syllabus and one
  of the starting configurations P1 to P5.
- Assessment Draft and Assessment Program: one private, key-free assessment PDF, or a whole term's.
- Weekly Instructor Guide and Instructor Guide Program: one private weekly teaching guide and its teacher PDF, or a
  whole term's.
- The Polish Toolkit: previewed, approved repairs to drafts that already exist.

**Defaults for new plans.** Each is set by an owner decision in `decisions/` and listed in
[`docs/production-profiles.md`](docs/production-profiles.md).

- Course Draft, since 2026-12-12: the neutral site presentation.
- Assessments, since 2026-12-09: the tagged PDF appearance and the current problem-set structure.
- Weekly guides, since 2026-12-09: the teaching format's second edition, with the calm layout.

**Ways in.**

- Four commands in `scripts/`, and the optional `gch` command that runs them. `gch doctor` reports what it finds on the
  machine.
- An [instructor walkthrough](docs/instructor-walkthrough.md), and for AI coding assistants [`AGENTS.md`](AGENTS.md) and
  five workflow skills in `.agents/skills/`.
- Two versioned seams for outside clients: the read-only courseware gateway and the Studio Authoring Bridge, the
  bridge active for one kind of client.

**Examples and checks.**

- Five synthetic courses in [`examples/exemplars/`](examples/exemplars/), with their plans, approvals, sources and
  rendered drafts.
- A validation suite that runs on synthetic fixtures. The harness was tested on Windows 11 only.
- An [architecture map](system-map/README.md) and an operator handbook, both explanatory.

**Not in this release.**

- Nothing publishes, deploys or writes to an LMS. Those steps, and sign-off on correctness, accessibility and source
  rights, stay with a person.
- Technical Review and the courseware product view are in the tree as proposed candidates. Neither is active.

**Version numbers.** 1.0.0 is the release. The contracts, profiles, starting configurations and workflow kernels
inside it keep their own `0.x.0` format revisions, because resolved plans pin them by SHA-256
([`docs/naming.md`](docs/naming.md#release-version-and-internal-format-revisions) says more);
[`docs/production-profiles.md`](docs/production-profiles.md) and the [architecture map](system-map/README.md) list
them.

**Lineage.** GCH was built under the working name curriculum-agent-v3, after a private predecessor, curriculum-agent-v2.
Identifiers keep the old name on purpose ([`docs/naming.md`](docs/naming.md)), and
[`docs/development-history.md`](docs/development-history.md) says where the earlier history is kept.
