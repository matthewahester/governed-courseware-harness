# Using the harness with an AI coding assistant

You can operate the harness through a local AI coding assistant, such as Claude Code, Codex CLI, Cursor or Gemini
CLI, instead of typing every command yourself. The harness itself calls no model and depends on no AI vendor: it
applies the same checks whichever assistant, or person, wrote the text it checks.

A full semester of about 15 weeks is a main use: a course website, every assessment the syllabus calls for, and a
teaching guide for each week. Section 4 explains how to build one in batches.

This page covers the settings and habits that keep such a session safe and smooth. The commands themselves are in
the [instructor walkthrough](instructor-walkthrough.md), and the rules any assistant follows are in
[`OPERATING_RULES.md`](../OPERATING_RULES.md).

## 1. Before you start: the rules the assistant reads

Open your assistant in the root folder of your clone. The repository gives it a short map,
[`AGENTS.md`](../AGENTS.md), which points to `OPERATING_RULES.md` and to five workflow skills under
`.agents/skills/`: a Course Draft, one assessment, a whole semester's assessments, one weekly guide, and a whole
semester's weekly guides. Tools that read `AGENTS.md` pick it up as they start. Two small files bring it to tools
that look for a file of their own name: [`CLAUDE.md`](../CLAUDE.md) and [`GEMINI.md`](../GEMINI.md), which each
import `AGENTS.md`. Some assistants also find the skills folder by themselves; any assistant reads a skill when
`AGENTS.md` sends it there.

How each tool loads these files is the tool's own behavior and can change between versions. If yours shows no sign
of having read them, start your first message with one sentence:

> Read `AGENTS.md` and `OPERATING_RULES.md` first, then run `gch doctor`.

`gch doctor` reports the Python, the PyYAML pin, Git, the tool settings, whether Quarto is on `PATH`, and whether
the `pdftotext` the harness will use is Poppler's (the default weekly guide layout needs it). It does not look for TeX
or Edge.

## 2. Permission mode: keep the assistant asking before it runs commands

The most important setting is how much the assistant may run without asking you:

- **Use the normal interactive mode**, where the assistant asks before it runs a terminal command (some tools let it
  edit files freely while still asking about commands).
- **Do not use modes that skip permission prompts or run unattended**, for example Claude Code's
  `--dangerously-skip-permissions`, or any setting that lets shell commands run without asking.

**Why: the harness cannot tell who read the summary.** Each plan ends in a summary and one question, and recording
the answer (`draft-approve`, `program-approve`, `weekly-guide-approve`, `weekly-guide-program-approve` or
`polish approve`) is your step. The harness checks the approver's name: it refuses names containing words that mark a
machine, such as Claude, GPT, Gemini, Copilot, Codex, Cursor, LLM, assistant, bot or agent, and an unfilled template
placeholder. That word list does not catch every tool's name, and no check can tell whether you actually read the
summary before your assistant ran `draft-approve --approved-by "Your Name"`. Keeping the prompts on means the
assistant stops at the summary and waits for your own words in the chat.

## 3. Reasoning effort: use the highest setting for anything you will teach from

Most assistants let you choose the model and how hard it thinks. For course pages, figures, assessments and weekly
guides, use the strongest model you have at its highest setting (`max`, or the highest your tool offers), both for the
first draft and for revisions. This is practical guidance from using the harness, not something the harness checks.

| Step | Suggested setting | Why |
|---|---|---|
| Writing or revising notes, figures, assessments and weekly guides | strongest model, highest setting | The harness checks form, not depth. A lower setting tends to stop just past the minimum length, draw sparser figures and leave word-budget warnings. |
| A single routine command (`gch doctor`, `draft-render`) | any | The result is the same. Lower it here only to save usage, and raise it again before the next piece of writing. |

**What we saw.** One model drafted two of the example courses, mechanics at `high` and chemistry at `max`. The
mechanics units run 2,444 to 2,728 words, just over the 2,400 minimum, and its weekly guide kept 11 word-budget
warnings. The chemistry units run 3,550 to 3,595 words, its figures carry more labels, and its weekly guide has no
warnings. Both passed every check. They are different subjects, so this is an observation, not a controlled comparison.

## 4. A full semester: build it in batches

An assistant can lose track of details in a long chat, so build a 15-week course in batches, all at the highest
setting. Finish one batch, look at its figures and pages, and fix what you find before starting the next.

| What | Plans and approvals | One batch | What to look at |
|---|---|---|---|
| Course website | One for the whole site | 3 or 4 units | The text of each page, and every figure (SVG) opened as a picture. The site is built once, after the last batch. |
| Assessments (an Assessment Program) | One for every quiz, assignment and exam | The next few in the plan's order | Every page of the new PDFs, which are made batch by batch. |
| Weekly guides (an Instructor Guide Program) | One for each batch, or one for the whole term | 3 to 5 weeks | Every page of the new PDFs. A plan's PDFs are made together, once all its weeks are written. |

You can give each batch a fresh chat. The syllabus reading, the approved plan and the finished batches are all in your
folders, so ask the assistant to read those first.

## 5. Habits that prevent quiet mistakes

- **One course per chat session**, or start fresh between courses. In one long thread, unit numbers, policies and
  example numbers from the first course can creep into the second.
- **Give the assistant your syllabus as it is.** Markdown, a Word export, pasted text or a departmental table all
  work. A careful assistant quotes the facts it takes from it and **stops to ask you** when a required detail (term
  dates, meeting length, which starting configuration) is missing or unclear. The decisions in the syllabus reading
  are recorded in your name.
- **Keep your working folders outside the clone**, with plain names, for example `C:\courses\phys-1410` for inputs
  and `C:\drafts\phys-1410` for drafts. A draft folder named like `site`, `public`, `docs` or `lms` is refused.
- **Look at every result yourself.** Open the draft site's `_site\index.html` in your browser, and read every page of
  each assessment and guide PDF. A passing check means the material meets the harness's mechanical rules; it does not
  mean the formulas, units or reasoning are right.

### What a good pre-plan dialogue looks like

Before it writes a plan, a careful assistant tells you what it found in the syllabus and asks you to decide. If yours
goes straight to a plan, ask for these four things first:

- **Calendar and weights, added up.** It counts the weeks, meetings, holidays and exam days against the term dates,
  and adds the grade weights. "The weights come to 105" and "Week 9 has no class day left" are cheap to settle now.
- **Labs beside lectures.** It sets each lab next to the lecture it depends on, and names any lab that comes before
  its topic is taught.
- **Open textbooks, checked today.** It opens each book's own page and reports the license and address it finds there.
  A line in an old syllabus may name a license or a link that has since changed.
- **A dated site or an undated one.** An *offering* site carries one term's calendar; a *course reference* site prints
  no term or dates, so you can keep it from year to year. Compare the two before you approve: changing later takes a
  new plan and a new approval.

It then lists what it still assumes, and waits for your answers.

## 6. Starter prompts

You do not need to know the record formats or the command flags. With `AGENTS.md` loaded, ordinary requests work:

**Checking the setup:**
> Run `gch doctor` and `gch check`, and tell me in plain words what is missing before we start.

**A whole semester:**
> Here is my syllabus for a 15-week course: `C:\courses\stat-210\syllabus.md`. I want a course website, every
> assessment, and a teaching guide for each week. Run `gch doctor`, read the syllabus, and ask me about anything
> missing or unclear. Then suggest an order and batches for the work, and start with the website plan. Stop at its
> approval summary so I can read it.

**A course website from a syllabus:**
> Here is my syllabus at `C:\courses\stat-210\syllabus.md`. Run `gch doctor`, read the syllabus, and ask me about
> anything missing or unclear, including which starting configuration fits, before you make the Course Draft plan.
> Stop at the approval summary so I can read it.

**A student problem set PDF:**
> Using our course folder `C:\courses\stat-210`, help me plan a student problem set PDF (no answer keys or rubrics) on Units 1 to 3 with a short
> formula table. Tell me whether the pinned tagged TeX Live tree is available for `--tex-toolchain-root` or whether
> we should plan the untagged appearance, and stop at the approval summary before writing any problems.

**A weekly teaching guide PDF:**
> Let's make a private Week 6 teaching guide in the default layout for the course in `C:\courses\stat-210`. Show me
> the privacy statement in the instructor-input record so I can give it in my own name, then the plan summary, and
> wait for my approval before writing the guide.

## 7. When something is refused

A refusal is normal and protective: the harness stopped before doing the step, and nothing half-done is left behind.
When one of a semester's assessments or guides is refused, the finished PDFs stay, and the same command carries on
from there once you fix it.
The Course Draft, Assessment Draft and weekly guide commands print `REFUSED:` and exit with code 2; Polish prints
`FAIL-CLOSED:`. Ask the assistant to run the same command with `--json` added, which prints the refusal as one
`error` field, fix the input or the text, and check again. Section 12 of the
[instructor walkthrough](instructor-walkthrough.md) explains the refusals a newcomer is most likely to meet.
