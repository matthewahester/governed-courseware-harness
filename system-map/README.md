# system-map: an architecture map of GCH 1.0

This folder describes how `governed-courseware-harness` (GCH 1.0, package version 1.0.0, command `gch`) is put
together. Start with the two PDFs:

- [`system-map.pdf`](system-map.pdf), five pages: the parts of the harness, from where a person starts to where the
  harness stops.
- [`course-production-map.pdf`](course-production-map.pdf), two pages: how each workflow goes from a syllabus to a
  draft, step by step.

> **Explanatory, never authority.** Nothing here tells a run what it may do, and no workflow uses this folder
> (`OPERATING_RULES.md`, sections 4 and 9). Where the map and the repository disagree, the repository is right.
> The map describes commit `9ced269` of the author's private development repository, dated 2026-12-16
> ([`docs/development-history.md`](../docs/development-history.md) explains why that id does not resolve in the
> public one).

For the reasons behind the design, read [`docs/architecture.md`](../docs/architecture.md). To use the harness, read
[`docs/instructor-walkthrough.md`](../docs/instructor-walkthrough.md).

## The files

| File | What it is |
|---|---|
| `system-map.pdf`, `course-production-map.pdf` | The two maps, on A3 pages |
| [`findings.md`](findings.md) | What the map shows, in a page |
| [`open-questions.md`](open-questions.md) | What is still unsettled, and what the map does not cover |
| `map-data.yml` | The parts, their files, how they connect, and every count and version the map states. Written by hand |
| `module-flow.yml` | The five workflow paths: their steps, commands, contracts and hand-offs. Written by hand |
| `build_map.py` | Checks the two data files against the repository and generates the two `.tex` files |
| `system-map.tex`, `course-production-map.tex` | Generated. Change the data or the script, not these |

## Checking the map

From the repository root, in the environment the main [README](../README.md) sets up:

```powershell
.venv\Scripts\python system-map\build_map.py
```

It writes nothing and ends with `MAP CURRENT`, or names each thing that is out of date: a file that has moved, a count
or a version that has changed, a command that no longer exists, a `.tex` file that is not what the data generates, or
a PDF that was not compiled from the `.tex` beside it. It is not part of the validation suite. A passing check says
the map is current, not that the harness is correct, and it cannot check the sentences in the data files. Those were
read against the code by hand.

## Updating it

1. Change `map-data.yml` or `module-flow.yml`. When the map moves to a newer commit, change `basis` too.
2. Generate the two `.tex` files:

   ```powershell
   .venv\Scripts\python system-map\build_map.py --write
   ```

3. Compile both with pdfLaTeX, outside the repository, and copy the PDFs back. Three passes settle the equal card
   heights. The packages it uses are `tcolorbox`, `tikz`, `hyperref`, `lmodern`, `geometry` and `colortbl`.

   ```powershell
   $out = Join-Path $env:TEMP "gch-map"
   New-Item -ItemType Directory -Force $out | Out-Null
   foreach ($name in "system-map", "course-production-map") {
     1..3 | ForEach-Object { pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$out" "system-map/$name.tex" }
     Copy-Item "$out\$name.pdf" system-map
   }
   ```

4. Look at every page, then run the check again.

The `.tex` files carry no date or file id, so the same source gives the same PDF with the same TeX installation. These
two were compiled with MiKTeX-pdfTeX 4.27 (MiKTeX 26.5).
