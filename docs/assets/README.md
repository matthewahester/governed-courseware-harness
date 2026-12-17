# Banners, workflow picture and architecture diagram

`banner-light.svg` and `banner-dark.svg` are this repository's README banner, in a light and a dark variant (1280 × 320): the product mark (an open book with an amber gate bar down its gutter and a ring head), the name Governed Courseware Harness, two lines on what it does (it resolves each plan against versioned contracts and profiles, stops for one recorded approval, and records what it produced), and at the right a drawing of three stacked documents, an amber marker for the one recorded approval, a panel of validator cells, a closed box and a ledger strip.
`workflow-light.svg` and `workflow-dark.svg` are one picture, in a light and a dark variant (960 × 554), of the path one draft takes: the course syllabus; one approval of a plain-English plan summary; behind the scenes, a draft written by any AI assistant or by hand, and the harness's checks on it; a local draft that stops at `ready_for_human_review`; and the instructor publishing it by hand. Three cards below say what the AI assistant, the harness and the instructor each do and do not do.
`architecture-light.svg` and `architecture-dark.svg` are one diagram, in a light and a dark variant (960 × 734), of the harness as a standalone control plane, read from top to bottom: drafting outside the harness (an instructor with a coding assistant, a local model server at a loopback address, and a future departmental interface, drawn dashed because it is not activated); the versioned seams (the command-line verbs, the read-only Courseware Context Gateway, and the Studio Authoring Bridge at contract 0.16.0); governed-courseware-harness, with its Authoring and Assessment Production lanes, its four guards and its one recorded approval; the ceiling at `ready_for_human_review`; and below it the instructor and the LMS, which no software lane writes to.
All six are plain-text SVG (no script, image or outside reference), in the Gate 1 palette of the release preparation, and each carries a title and a description for screen readers.

The diagram was redrawn on 2026-12-10 for the harness's standalone release. The pair it replaces showed the Governed Courseware Studio pinning a sealed engine, and was shared with the Studio. Both the diagram and the banners are now this repository's own.
The workflow picture was added on 2026-12-15. It calls a draft "checked", not "verified": a passed check is evidence for the instructor, not a certificate ([`OPERATING_RULES.md`](../../OPERATING_RULES.md), section 9).

Palette (Gate 1): Studio Navy `#0B1F33` (the dark background; headings in the light variant) and `#102A44` (boxes in the dark variant); Ivory `#F8F4E9` (the light background; headings in the dark variant); Teal `#0F766E` (light) and `#2DD4BF` (dark), for arrows and accents; Amber `#B45309` (light) and `#F59E0B` (dark), in the diagram for the instructor's approval only.
Text and rules use slate: `#334155` and `#475569` in the light variant, on white `#FFFFFF` boxes; `#CBD5E1` and `#94A3B8` in the dark variant; lines are `#64748B` (light) and `#8EA2B8` (dark).
The workflow picture adds crimson, `#9F1239` (light) and `#FDA4AF` and `#FB7185` (dark), for what is stopped or closed to software; its amber marks what the instructor does, its body text is `#1E293B` (light) and `#E2E8F0` (dark), and its boxes are filled with pale (light) or deep (dark) tints of these colors.
Contrast, by WCAG 2.2 relative luminance, each foreground on the fill it sits on (AA: 4.5:1 for text under 24 px, 3:1 for strokes that carry meaning); a stroke in the workflow picture is listed once, on the fill it stands out from least:

| Variant | Foreground on background | Use | Ratio | AA needs |
|---|---|---|---|---|
| diagram, light | `#0B1F33` on `#FFFFFF` | headings and box titles in the boxes | 16.69:1 | 4.5:1 |
| diagram, light | `#0B1F33` on `#F8F4E9` | the layer's heading; the ceiling's label and its rule | 15.19:1 | 4.5:1 |
| diagram, light | `#334155` on `#FFFFFF` | body text in the boxes; box rules | 10.35:1 | 4.5:1 |
| diagram, light | `#334155` on `#F8F4E9` | box rules against the page (strokes) | 9.42:1 | 3:1 |
| diagram, light | `#475569` on `#F8F4E9` | the layer's subtitle and the footer | 6.90:1 | 4.5:1 |
| diagram, light | `#0F766E` on `#FFFFFF` | the harness's parts line; the seams' rule | 5.47:1 | 4.5:1 |
| diagram, light | `#0F766E` on `#F8F4E9` | the arrows and their label on the page; the seams' rule against the page | 4.98:1 | 4.5:1 |
| diagram, light | `#B45309` on `#FFFFFF` | the approval labels and the gate marker | 5.02:1 | 4.5:1 |
| diagram, light | `#64748B` on `#FFFFFF` | the lane and guard rules, and the dashed box's rule (strokes) | 4.76:1 | 3:1 |
| diagram, light | `#64748B` on `#F8F4E9` | the dashed box's rule against the page and the footer rule (strokes) | 4.33:1 | 3:1 |
| diagram, dark | `#F8F4E9` on `#102A44` | headings and box titles in the boxes | 13.30:1 | 4.5:1 |
| diagram, dark | `#F8F4E9` on `#0B1F33` | the layer's heading; the ceiling's label and its rule | 15.19:1 | 4.5:1 |
| diagram, dark | `#CBD5E1` on `#102A44` | body text in the boxes | 9.85:1 | 4.5:1 |
| diagram, dark | `#94A3B8` on `#0B1F33` | the layer's subtitle and the footer | 6.51:1 | 4.5:1 |
| diagram, dark | `#2DD4BF` on `#102A44` | the harness's parts line; the seams' rule | 7.85:1 | 4.5:1 |
| diagram, dark | `#2DD4BF` on `#0B1F33` | the arrows and their label on the page; the seams' rule against the page | 8.97:1 | 4.5:1 |
| diagram, dark | `#F59E0B` on `#102A44` | the approval labels and the gate marker | 6.81:1 | 4.5:1 |
| diagram, dark | `#8EA2B8` on `#102A44` | box rules, the lane and guard rules, and the dashed box's rule (strokes) | 5.58:1 | 3:1 |
| diagram, dark | `#8EA2B8` on `#0B1F33` | box rules against the page, the dashed box's rule and the footer rule (strokes) | 6.37:1 | 3:1 |
| banner, light | `#0B1F33` on `#F8F4E9` | the title | 15.19:1 | 4.5:1 |
| banner, light | `#334155` on `#F8F4E9` | the two lines and the signature | 9.42:1 | 4.5:1 |
| banner, light | `#0F766E` on `#F8F4E9` | the repository name | 4.98:1 | 4.5:1 |
| banner, dark | `#F8F4E9` on `#0B1F33` | the title | 15.19:1 | 4.5:1 |
| banner, dark | `#CBD5E1` on `#0B1F33` | the two lines and the signature | 11.24:1 | 4.5:1 |
| banner, dark | `#2DD4BF` on `#0B1F33` | the repository name | 8.97:1 | 4.5:1 |
| workflow, light | `#0B1F33` on `#FFFFFF` | the rough-draft box's title | 16.69:1 | 4.5:1 |
| workflow, light | `#FFFFFF` on `#0B1F33` | the harness card's header | 16.69:1 | 4.5:1 |
| workflow, light | `#0B1F33` on `#F0FDFA` | the local-draft box's title | 16.01:1 | 4.5:1 |
| workflow, light | `#0B1F33` on `#F8FAFC` | the syllabus box's title | 15.95:1 | 4.5:1 |
| workflow, light | `#0B1F33` on `#F8F4E9` | the picture's title | 15.19:1 | 4.5:1 |
| workflow, light | `#F8F4E9` on `#0B1F33` | the behind-the-scenes header | 15.19:1 | 4.5:1 |
| workflow, light | `#1E293B` on `#FFFFFF` | body text in the rough-draft box and the cards | 14.63:1 | 4.5:1 |
| workflow, light | `#1E293B` on `#FFFBEB` | body text in the approval box | 14.11:1 | 4.5:1 |
| workflow, light | `#1E293B` on `#F0FDFA` | body text in the local-draft box | 14.03:1 | 4.5:1 |
| workflow, light | `#1E293B` on `#F8FAFC` | body text in the syllabus box | 13.98:1 | 4.5:1 |
| workflow, light | `#1E293B` on `#FFF1F2` | body text in the publishing box | 13.32:1 | 4.5:1 |
| workflow, light | `#FFFFFF` on `#334155` | the AI assistant card's header | 10.35:1 | 4.5:1 |
| workflow, light | `#334155` on `#F1F5F9` | the first step's label | 9.45:1 | 4.5:1 |
| workflow, light | `#78350F` on `#FFFBEB` | the approval box's title | 8.75:1 | 4.5:1 |
| workflow, light | `#78350F` on `#FEF3C7` | the second step's label | 8.15:1 | 4.5:1 |
| workflow, light | `#9F1239` on `#FFFFFF` | what a failed check stops, and the cards' crossed lines | 8.02:1 | 4.5:1 |
| workflow, light | `#9F1239` on `#FFF1F2` | the publishing box's title and last line | 7.30:1 | 4.5:1 |
| workflow, light | `#475569` on `#F8FAFC` | the syllabus box's last line | 7.24:1 | 4.5:1 |
| workflow, light | `#92400E` on `#FFFFFF` | the publishing arrow's label; the instructor card's ticked line | 7.09:1 | 4.5:1 |
| workflow, light | `#FFFFFF` on `#92400E` | the instructor card's header | 7.09:1 | 4.5:1 |
| workflow, light | `#475569` on `#F8F4E9` | the subtitle and the footer | 6.90:1 | 4.5:1 |
| workflow, light | `#92400E` on `#FFFBEB` | the approval box's last line | 6.84:1 | 4.5:1 |
| workflow, light | `#0F766E` on `#FFFFFF` | the checks box's title; the harness card's ticked line | 5.47:1 | 4.5:1 |
| workflow, light | `#0F766E` on `#F0FDFA` | the local-draft box's last line | 5.25:1 | 4.5:1 |
| workflow, light | `#334155` on `#F8FAFC` | the syllabus icon (strokes) | 9.90:1 | 3:1 |
| workflow, light | `#9F1239` on `#FFF1F2` | the publishing box's rule and lock (strokes) | 7.30:1 | 3:1 |
| workflow, light | `#475569` on `#F8F4E9` | the syllabus, rough-draft and AI assistant rules (strokes) | 6.90:1 | 3:1 |
| workflow, light | `#0F766E` on `#F8F4E9` | the teal rules, arrows and icon (strokes) | 4.98:1 | 3:1 |
| workflow, light | `#B45309` on `#FEF3C7` | the amber rules, arrows and icon (strokes) | 4.51:1 | 3:1 |
| workflow, light | `#64748B` on `#F8F4E9` | the frame, the panel's rule, the header rule and the first step's label (strokes) | 4.33:1 | 3:1 |
| workflow, dark | `#F8F4E9` on `#0B1F33` | the picture's title | 15.19:1 | 4.5:1 |
| workflow, dark | `#E2E8F0` on `#2F1421` | body text in the publishing box | 13.71:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#102A44` | the rough-draft box's title | 13.30:1 | 4.5:1 |
| workflow, dark | `#E2E8F0` on `#2B1F0B` | body text in the approval box | 13.07:1 | 4.5:1 |
| workflow, dark | `#FDE68A` on `#2B1F0B` | the approval box's last line | 12.94:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#0C303A` | the local-draft box's title | 12.74:1 | 4.5:1 |
| workflow, dark | `#5EEAD4` on `#071625` | the behind-the-scenes header | 12.34:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#14314E` | the syllabus box's title | 12.10:1 | 4.5:1 |
| workflow, dark | `#E2E8F0` on `#102A44` | body text in the rough-draft box and the cards | 11.86:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#163554` | the first step's label | 11.43:1 | 4.5:1 |
| workflow, dark | `#E2E8F0` on `#0C303A` | body text in the local-draft box | 11.36:1 | 4.5:1 |
| workflow, dark | `#FDE68A` on `#3B2809` | the second step's label | 11.29:1 | 4.5:1 |
| workflow, dark | `#CBD5E1` on `#0B1F33` | the subtitle and the footer | 11.24:1 | 4.5:1 |
| workflow, dark | `#FCD34D` on `#2B1F0B` | the approval box's title | 11.17:1 | 4.5:1 |
| workflow, dark | `#E2E8F0` on `#14314E` | body text in the syllabus box | 10.79:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#1E3A5F` | the AI assistant card's header | 10.47:1 | 4.5:1 |
| workflow, dark | `#FCD34D` on `#102A44` | the publishing arrow's label; the instructor card's ticked line | 10.14:1 | 4.5:1 |
| workflow, dark | `#CBD5E1` on `#14314E` | the syllabus box's last line | 8.96:1 | 4.5:1 |
| workflow, dark | `#FDA4AF` on `#2F1421` | the publishing box's title and last line | 8.94:1 | 4.5:1 |
| workflow, dark | `#F8F4E9` on `#0F4C5C` | the harness card's header | 8.65:1 | 4.5:1 |
| workflow, dark | `#FEF3C7` on `#78350F` | the instructor card's header | 8.15:1 | 4.5:1 |
| workflow, dark | `#2DD4BF` on `#102A44` | the checks box's title; the harness card's ticked line | 7.85:1 | 4.5:1 |
| workflow, dark | `#FDA4AF` on `#102A44` | what a failed check stops, and the cards' crossed lines | 7.73:1 | 4.5:1 |
| workflow, dark | `#2DD4BF` on `#0C303A` | the local-draft box's last line | 7.52:1 | 4.5:1 |
| workflow, dark | `#CBD5E1` on `#14314E` | the syllabus icon (strokes) | 8.96:1 | 3:1 |
| workflow, dark | `#FDA4AF` on `#0B1F33` | the publishing box's lock (strokes) | 8.83:1 | 3:1 |
| workflow, dark | `#2DD4BF` on `#14314E` | the teal rules, arrows and icon (strokes) | 7.14:1 | 3:1 |
| workflow, dark | `#F59E0B` on `#0C303A` | the amber rules, arrows and icon (strokes) | 6.52:1 | 3:1 |
| workflow, dark | `#FB7185` on `#102A44` | the publishing box's rule (strokes) | 5.43:1 | 3:1 |
| workflow, dark | `#8EA2B8` on `#163554` | the frame, the panel's rule, the header rule, the first step's label, and the syllabus, rough-draft and AI assistant rules (strokes) | 4.79:1 | 3:1 |

License: CC BY 4.0, for the banners, the workflow picture, the diagram and this note.
To show the diagram in the reader's light or dark theme, a README at the repository root embeds it like this (the banner and the workflow picture in this repository's README are embedded the same way):

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" alt="Architecture: drafting happens outside governed-courseware-harness, by an instructor with a coding assistant, a local model server, or a future departmental interface. It reaches the harness only through versioned command-line verbs and the gateway and bridge seams. Every output stops at ready_for_human_review; the instructor alone approves each plan, reviews, releases and publishes, and no software writes to an LMS.">
</picture>
```
