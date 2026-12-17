# Licenses in this repository

This repository is offered under three licenses, split by path. This page is the one place that says which
license covers which files.

| License | Files |
|---|---|
| MIT, the text in [`LICENSE`](LICENSE) | The code and the machine-read records: everything under `scripts/` except its two Markdown files, `handbook/tools/`, and `system-map/build_map.py`; the records under `checks/`, `contracts/`, `controls/`, `control_profiles/`, `decisions/`, `registries/`, `runbooks/`, `starting_configurations/` and `template_profiles/` (except the course artwork in the next row); the YAML and JSON files under `migration/`, `handbook/reference/` and `system-map/`; the `gch/` package; and `requirements.txt`, `pyproject.toml`, `CITATION.cff`, `.gitattributes` and `.gitignore`. |
| CC BY 4.0, [creativecommons.org/licenses/by/4.0](https://creativecommons.org/licenses/by/4.0/) | The prose documentation: every Markdown file outside `examples/`, including this one, `README.md`, `OPERATING_RULES.md`, `docs/`, `handbook/` and `migration/`; the banners and diagrams in `docs/assets/`; and the TeX and PDF files in `system-map/`. The synthetic course artwork in `template_profiles/identity_assets/example_course/` (a mark and two sizes of one banner image), generated for this repository. The examples: everything under `examples/` (the synthetic examples and the validators' fixtures), except the snapshot folder in the next row and the third-party code in the exemplars' rendered previews (below the table). |
| CC BY-SA 3.0, [creativecommons.org/licenses/by-sa/3.0](https://creativecommons.org/licenses/by-sa/3.0/) | `examples/published_page_snapshots/`: copies of published course pages, two of them adapted in part from OpenIntro textbooks. [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) gives the sources. |

`examples/exemplars/*/preview/site_libs/`, in each exemplar's rendered preview, is third-party code under its own
licenses, not CC BY 4.0 and not MIT: the JavaScript and CSS libraries and the icon font
(`bootstrap/bootstrap-icons.woff`) that Quarto bundled into the render. [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)
lists each file with its version and its license as the file states it and as its project states it upstream, with
the MIT and Apache 2.0 texts.

Copyright (c) 2026 Matt Hester, for the files under MIT and CC BY 4.0.

The course artwork belongs to a made-up course. It was drawn for this repository by a deterministic script from
simple original shapes and lettering, with no third-party material, and is offered under CC BY 4.0. Its record,
`template_profiles/presentation_identity.example_course.yml`, pins each file by its hash.
