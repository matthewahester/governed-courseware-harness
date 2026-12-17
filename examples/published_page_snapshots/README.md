# Pinned snapshots of published course pages

Exact copies of the published pages that six validator cases were calibrated against, taken from the
published course repositories at a named commit (see [`PROVENANCE.yml`](PROVENANCE.yml) for the
repository, commit, path, and blob id of every file). Captured 2026-09-15 by mission
CURR-SUITE-BASELINE-V01-001.

| Fixture root | Source | Pinned commit | Read by |
|---|---|---|---|
| `intro-stats/` | `github.com/matthewahester/intro-stats` | `8b221ea` (2026-07-26, the last commit before the 2026-08-10 rewrite) | `run_plan` RP09, `authoring_preview` AW32, `profile_calibration` C1, C2, D3, E5 |
| `statistical-inference/` | `github.com/matthewahester/statistical-inference` | `47f059a` (2026-07-11; pages unchanged since 2026-07-02) | `profile_calibration` C1, C2, E5 |

Each tree holds exactly the pages those cases read plus the local figure assets the pages reference (the
observer probes a referenced asset for existence only). Nothing else from the course roots is copied.

Each of the three validators keeps one advisory case (`RP16`, `AW44`, `L1`) that compares the live page in
a local checkout of the published repositories, when one is present, with its snapshot and reports drift by
name; it never fails and never writes. The validators find that checkout in the folder the environment
variable `CURRICULUM_AGENT_V3_PUBLISHED_ROOT` names; unset, or naming no folder, the live page is reported
ABSENT. Whether the pinned bytes become the standing meaning of the
calibration cases is recorded by the owner in the author's private development records; this tree records
provenance, not that decision.

Read-only posture: the source repositories were not written, staged, committed, rendered, or moved.
