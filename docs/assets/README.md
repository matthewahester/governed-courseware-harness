# Banners, workflow picture and architecture diagram

All six SVG diagrams are plain-text SVG (no scripts, embedded images, or external references), built in the Gate 1 palette for `governed-courseware-harness` (GCH 1.0, release 1.0.0), and refreshed on 2026-12-17 alongside four retina PNG plates so every README graphic shares unified serif display typography, clean GCH 1.0 terminology (zero pre-1.0 internal revision clutter), and accessible alt text / `<title>`/`<desc>` metadata.

- `banner-o1-light.png` and `banner-o1-dark.png` (2560 × 640, 2× for 1280 × 320): primary README banners pairing the GCH 1.0 title block and K1 mark with the Gate 1 O1 open-book-and-golden-gatebar artwork (originally created for the Governed Courseware visual refresh, CC BY 4.0).
- `exemplar-snippets-light.png` and `exemplar-snippets-dark.png` (1920 × 1040, 2× for 960 × 520): three-panel visual preview plate showing unedited pages rendered directly from the 15-week Physics and Chemistry showcase PDFs under `docs/assets/samples/` (`intro-physics-midterm-1.pdf` page 1, `general-chemistry-midterm-2.pdf` page 3, and `intro-physics-week06-guide.pdf` page 1).
- `samples/` (`intro-physics-midterm-1.pdf`, `intro-physics-week06-guide.pdf`, `general-chemistry-midterm-2.pdf`, `general-chemistry-week12-guide.pdf`): four unedited sample assessment and default-layout weekly guide PDFs from the full 15-week Introductory Physics I and General Chemistry I builds (CC BY 4.0).
- `banner-light.svg` and `banner-dark.svg` (1280 × 320): pure-vector schematic banner variants with the K1 open-book-and-amber-gate mark, `GCH 1.0 · governed-courseware-harness` kicker, two-line summary, `KNOWLEDGE WITH PROVENANCE · RELEASE 1.0.0` signature, and a labelled right-side schematic (`PLANS`, `APPROVAL`, `CHECKS`, `LOCAL DRAFT`, and `PROVENANCE LEDGER · LOCAL ONLY`).
- `workflow-light.svg` and `workflow-dark.svg` (960 × 564): direct instructor path from existing syllabus (`1. Your Syllabus`) through one plain-English approval (`2. One "Yes"`), fenced behind-the-scenes AI drafting and deterministic GCH checks, checked local drafts stopping at `ready_for_human_review`, and manual release (`3. Live Site & LMS`), paired with three role cards separating the AI assistant, GCH 1.0, and the instructor. Drafts are explicitly described as *checked* (evidence for the instructor, never certification; [`OPERATING_RULES.md`](../../OPERATING_RULES.md), section 9).
- `architecture-light.svg` and `architecture-dark.svg` (960 × 806): four-band standalone control-plane diagram showing external drafting (`Instructor + AI Coding Assistant` onboarded via `AGENTS.md` + 5 skills, `Local or Campus Model Server`, and dashed optional `Future Departmental Interface`), explicit versioned seams (`gch CLI & Direct Scripts`, `Courseware Context Gateway`, `Studio Authoring Bridge`) with zero intent routing, `governed-courseware-harness (GCH 1.0)` with its amber approval gate badge, orthogonal Authoring and Assessment Production lanes, and four shared guard invariants, above the crimson `ready_for_human_review` ceiling separating checked local drafts from human authority and the locked Live Site & LMS surface.

## Palette and WCAG 2.2 AA contrast

Palette (Gate 1): Studio Navy `#0B1F33` (dark ground; light display headings and header bars) and `#102A44` / `#14314E` (dark panels); Ivory `#F8F4E9` (light ground; dark display headings); Teal `#0F766E` / `#115E59` (light) and `#2DD4BF` / `#5EEAD4` (dark) for deterministic checks and seams; Amber `#B45309` / `#92400E` / `#78350F` (light) and `#F59E0B` / `#FCD34D` / `#FDE68A` (dark) for human approval and authority; Crimson `#9F1239` (light) and `#FDA4AF` (dark) for hard stops and blocked publish/LMS walls.

All 68 foreground/background pairs across light and dark variants pass WCAG 2.2 AA (minimum text contrast **4.98:1** against the 4.5:1 threshold; minimum meaningful stroke contrast **4.33:1** against the 3.0:1 threshold):

| Role | Foreground on background | Ratio | AA needs |
|---|---|---|---|
| light: title on card | `#0B1F33` on `#FFFFFF` | 16.69:1 | 4.5:1 |
| light: title on ground | `#0B1F33` on `#F8F4E9` | 15.19:1 | 4.5:1 |
| light: body on card | `#1E293B` on `#FFFFFF` | 14.63:1 | 4.5:1 |
| light: body on amber tint | `#1E293B` on `#FFFBEB` | 14.11:1 | 4.5:1 |
| light: body on teal tint | `#1E293B` on `#F0FDFA` | 14.03:1 | 4.5:1 |
| light: body on subtle panel | `#1E293B` on `#F8FAFC` | 13.98:1 | 4.5:1 |
| light: body on crimson tint | `#1E293B` on `#FFF1F2` | 13.32:1 | 4.5:1 |
| light: body on ground | `#1E293B` on `#F8F4E9` | 13.31:1 | 4.5:1 |
| light: band 3 subtitle on navy bar | `#99F6E4` on `#0B1F33` | 13.24:1 | 4.5:1 |
| light: amber title on amber tint | `#78350F` on `#FFFBEB` | 8.75:1 | 4.5:1 |
| light: amber pill / gate badge | `#78350F` on `#FEF3C7` | 8.15:1 | 4.5:1 |
| light: crimson on card | `#9F1239` on `#FFFFFF` | 8.02:1 | 4.5:1 |
| light: muted on card | `#475569` on `#FFFFFF` | 7.58:1 | 4.5:1 |
| light: crimson on crimson tint | `#9F1239` on `#FFF1F2` | 7.30:1 | 4.5:1 |
| light: amber label on card / card 3 header | `#92400E` on `#FFFFFF` | 7.09:1 | 4.5:1 |
| light: muted on ground | `#475569` on `#F8F4E9` | 6.90:1 | 4.5:1 |
| light: teal pill text on pill | `#115E59` on `#CCFBF1` | 6.73:1 | 4.5:1 |
| light: ceiling pill text on pill | `#9F1239` on `#FFE4E6` | 6.68:1 | 4.5:1 |
| light: teal on card | `#0F766E` on `#FFFFFF` | 5.47:1 | 4.5:1 |
| light: teal on teal tint | `#0F766E` on `#F0FDFA` | 5.25:1 | 4.5:1 |
| light: teal on ground | `#0F766E` on `#F8F4E9` | 4.98:1 | 4.5:1 |
| light: amber stroke on ground | `#B45309` on `#F8F4E9` | 4.57:1 | 3.0:1 |
| light: frame rule on ground | `#64748B` on `#F8F4E9` | 4.33:1 | 3.0:1 |
| dark: title on ground | `#F8F4E9` on `#0B1F33` | 15.19:1 | 4.5:1 |
| dark: body on crimson tint | `#E2E8F0` on `#2F1421` | 13.71:1 | 4.5:1 |
| dark: body on ground | `#E2E8F0` on `#0B1F33` | 13.54:1 | 4.5:1 |
| dark: title on card | `#F8F4E9` on `#102A44` | 13.30:1 | 4.5:1 |
| dark: body on amber tint | `#E2E8F0` on `#2B1F0B` | 13.07:1 | 4.5:1 |
| dark: header subtitle on deep navy | `#5EEAD4` on `#071625` | 12.34:1 | 4.5:1 |
| dark: body on card | `#E2E8F0` on `#102A44` | 11.86:1 | 4.5:1 |
| dark: body on teal tint | `#E2E8F0` on `#0C303A` | 11.36:1 | 4.5:1 |
| dark: amber gate badge | `#FDE68A` on `#3B2809` | 11.29:1 | 4.5:1 |
| dark: muted on ground | `#CBD5E1` on `#0B1F33` | 11.24:1 | 4.5:1 |
| dark: amber title on amber tint | `#FCD34D` on `#2B1F0B` | 11.17:1 | 4.5:1 |
| dark: muted on card | `#CBD5E1` on `#102A44` | 9.85:1 | 4.5:1 |
| dark: teal on ground | `#2DD4BF` on `#0B1F33` | 8.97:1 | 4.5:1 |
| dark: crimson on crimson tint | `#FDA4AF` on `#2F1421` | 8.94:1 | 4.5:1 |
| dark: teal pill text on pill | `#5EEAD4` on `#113E48` | 7.86:1 | 4.5:1 |
| dark: teal on card | `#2DD4BF` on `#102A44` | 7.85:1 | 4.5:1 |
| dark: ceiling pill text on pill | `#FDA4AF` on `#451A2B` | 7.74:1 | 4.5:1 |
| dark: teal on teal tint | `#2DD4BF` on `#0C303A` | 7.52:1 | 4.5:1 |
| dark: frame rule on ground | `#8EA2B8` on `#0B1F33` | 6.37:1 | 3.0:1 |

License: CC BY 4.0, for the banners, the workflow picture, the architecture diagram, and this note.

To display the diagram in the reader's light or dark theme, `README.md` embeds it with `<picture>`:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" alt="Architecture of governed-courseware-harness (GCH 1.0): drafting happens outside the harness through an instructor with an AI coding assistant onboarded via AGENTS.md and five workflow skills, a local or campus model server, or an optional future departmental interface. External tools reach the harness only through explicit versioned seams (the gch CLI and direct scripts, the read-only Courseware Context Gateway, and the Studio Authoring Bridge) with zero intent routing. Inside GCH 1.0, deterministic Python separates Authoring and Assessment Production lanes under four shared guards and stops for one recorded human approval. Every output halts at ready_for_human_review; the instructor alone approves, reviews, and publishes manually, and no software lane writes to a live site or LMS.">
</picture>
```
