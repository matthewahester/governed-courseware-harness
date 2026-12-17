# Technical Review Model (proposed candidate, version 0.3.0)

> A **proposed candidate**, selected by nothing. It was built under mission CURR-TECHNICAL-REVIEW-V01-001 (2026-11-13)
> as the first step toward a review structure in the agent, from two technical reviews that were run by hand on
> 2026-11-12, and repaired before its merge by the corrective CURR-TECHNICAL-REVIEW-V01-002 (2026-11-13). No runbook
> selects it, no consumer reads it, and no review uses it. Its first real use, a runbook for it, and its activation
> are each Matt Hester's separate decisions. Version 0.2.0 came with mission CURR-TECHNICAL-REVIEW-V02-001
> (2026-11-16): the reviewer's mission file written from one template, the findings ledger of one offering's
> revision with one rule for closing a finding, the list of decisions for the human, and the corrective review's
> points R1 to R4 and R7. Version 0.3.0 came with mission CURR-TECHNICAL-REVIEW-V03-001 (2026-11-17): a recheck
> recorded only for a finding the review's kit carried exactly as the ledger holds it, the carry by name and across
> sets, a find of the change's writer or of the orchestrating session in the ledger, the lines that link to a
> removed file among the pointers, a case for every rule, and a standing case against the line-ending class. It is
> still a proposed candidate that nothing selects.

## 1. The function in plain words

A **technical review** is an independent reader's check of a change to a set of course files: whether the content is
right, whether earlier findings were corrected, and whether the change does what was asked. It ends in findings. It
accepts nothing.

Version 0.1 is the model-free core of that function. Given two pinned sets of course files and a brief, it computes
and proves the list of edits between the sets, pairs the worked examples, transfer examples and practice questions of
the units the brief names, makes a coding list that hides the version, renders the brief into the requests file a
reviewer reads, and writes the pinned kit with the forms of the return. When the reviewer's return comes back, it
checks that the return is complete and well formed, and it compares two codings. Nothing is sent to any model, and
no tool sends anything to anyone.

Version 0.2 writes the reviewer's mission file into the kit from one template, filled from the brief and the kit
(section 7b), and keeps, outside the repository, the findings ledger of one offering's revision: the findings of
every checked return and what happened to each, in numbered revisions that only add (section 7c), with one rule
for when a finding closes (section 7d) and the list of decisions that wait on the human (section 7e).

Version 0.3 records a later review's recheck only for a finding that review's kit carried exactly as the ledger
holds it (section 7f), lets one brief carry findings found in more than one set, each checked against its own set
(section 7g), enters a finding of the change's writer or of the orchestrating session, marked as such (section
7h), lists the lines that link to a file the change removed (section 7b), and reads a ledger begun at 0.2.0 as
0.2.0 read it (section 7i).

## 2. Where it sits

It is a review-phase function, `purpose: review`, lane-less, as Release Review is
([`release-review-model.md`](release-review-model.md)). It owns no course or assessment domain and has no write path
into one. Its records are three shared contracts and one check, all `lifecycle: proposed`, `status: candidate`:

| Record | Contract | What it is |
|---|---|---|
| brief | [`contract:technical_review_brief`](../contracts/shared/technical_review_brief.yml) | the authored record of what the reviewer judges against |
| kit | [`contract:technical_review_kit`](../contracts/shared/technical_review_kit.yml) | what the reviewer receives, pinned, with its manifest `KIT.yml` |
| return | [`contract:technical_review_return`](../contracts/shared/technical_review_return.yml) | what the reviewer writes back, in the forms `forms.json` states |
| ledger | [`contract:technical_review_ledger`](../contracts/shared/technical_review_ledger.yml) | the findings of one offering's revision and what happened to each (0.2.0) |

The check is [`check:technical_review_records`](../checks/shared/technical_review_records.yml)
(`scripts/check_technical_review_records.py`). The rules are in `scripts/_technical_review.py`, the commands in
`scripts/technical_review_cli.py`, the focused proof in `scripts/validate_v3_technical_review.py`, and the synthetic
fixtures in `examples/technical_review_fixtures/`. Since 0.2.0 the template of the reviewer's mission file is
`scripts/technical_review_mission_template.md`, and a fourth contract, the findings ledger's, joins the three.

A real review's records live outside this repository: the brief and the return in the offering's records folder,
the kit and the withheld folder in a mission folder. The tools write nothing in the repository and nothing under any
`_state`, take no lock, record no history and remove nothing. The proofs (the validator and the check's
self-test) allocate their worlds through the repository's scratch allocator, `scripts/_scratch.py`, off the
repository, and discard them at the end, as the repository's other proofs do; `--keep-worlds` keeps them.

## 3. The words

These words are this function's own and are defined only here and in its contracts:

- **set:** a folder of files pinned by SHA-256. The **earlier set** and the **later set** are the two a review compares.
- **edit:** one contiguous difference between an earlier file and its later file.
- **item:** a worked example, a transfer example or a practice question of a unit page.
- **brief:** the record of what the reviewer judges against.
- **kit:** what the reviewer receives: pinned copies, the lists, the requests file and the forms.
- **return:** what the reviewer writes back, in fixed forms.

Findings use the agent's existing words: `finding_class` with Polish's classes (`mechanical`, `interpretive`,
`correctness_sensitive`, `human_reserved`), and `priority` and `confidence` as `low`, `medium`, `high`.

## 4. The order of a review

1. **The two sets.** Each is a Course Draft bundle record with its input root (files taken at each entry's `source`
   and placed in the kit at its `dest`, so a page's links to its figures resolve inside the kit), or a digest list
   (lines of `<sha256> *<relative path>`) with its root folder. A listed file that is missing or does not match its
   digest, a file the record or list does not name, a path that leaves the root, and a link anywhere in the root are
   refused. So are two paths of one set that differ only in case, or of which one is a folder of the other, and a
   name that Windows cannot write (a character such as `:`, a device name such as `CON`, a name ending in a space or
   a dot), before anything is written and on every platform: **a kit has to be writable on Windows**, where case is
   not told apart and one path cannot be a file and a folder at once.
2. **The brief**, authored by the person preparing the review, in a closed grammar: the requests in the words of the
   person who said them, the rules every file must still meet, protected content written as ideas, the course facts,
   the earlier findings to recheck, the units and the coding scale, the parts, any changes to the forms, and what is
   withheld. `surface` must be `public`.
3. **The kit**, built by `technical_review_cli.py build` (or checked first with `--check`, which writes nothing).
4. **An independent reviewer, outside the harness,** given the kit, whose mission file the build wrote, and the pins
   file's digest, by the human. Sending a kit to a reviewer is the human's act, under the data-class rules.
5. **The check of the return**, by `technical_review_cli.py check-return` (the check's `--return` mode is the same).
6. **The human's decisions** on each finding, recorded in the findings ledger in his own words. Nothing in this
   function makes one.

## 5. The edit rule, exactly

The edit list is computed from the two sets, never taken from the writer's change list, so it is the whole difference
by construction and works for any two sets, however the later one was made.

- A file only in the later set is one edit of kind `file added`; only in the earlier set, `file removed`. A file is
  text when it is valid UTF-8 with no NUL byte; a non-text file whose bytes differ is `binary file replaced`, with
  both digests and no text.
- Text files are compared on lines that keep their own line endings, split on LF only, so CRLF stays inside a line
  and a missing final newline is kept.
- Lines are matched with `difflib.SequenceMatcher`, blank lines as junk, so they are never anchors, and autojunk off.
- A run of changed lines between two unchanged non-blank lines is one run; unchanged blank lines inside it do not end
  it.
- A run is split by paragraph. Taking the run's paragraphs in order from the front, an earlier paragraph and its later
  counterpart that are alike (a ratio of 0.6 or more after whitespace is normalized) become an edit of their own when
  the blank lines before them are the same in both files; then, from the back, the same with the blank lines after
  them. A pair that is byte-identical gives no edit. What is left in the middle is one edit, without the blank lines
  both files share at its two ends. So a reworded paragraph or list item is its own edit, two reworded neighbors are
  two edits, and a rewritten passage is one. A reworded paragraph whose blank lines changed on one side only becomes
  two edits (the blank lines and the paragraph); one whose blank lines changed on both sides stays inside one edit.
- Edits are `text replaced`, `text inserted` or `text removed`, with ids `e001`, `e002` and so on, in order of path and
  position. Each carries its path, its unit when a bundle record gives one, the line where its removed text starts in
  the earlier file and the number of lines, the same for its added text in the later file, the nearest heading at or
  above it in each file, the removed and added text exactly, and for a `.qmd` page the prose words removed and added
  by the Course Draft kernel's own counter.

Before anything is written, the build proves that applying each file's edits in order to its earlier bytes gives its
later bytes, byte for byte; that no two edits overlap; that the files that differ are exactly the files that carry an
edit; and that each edit's stated lines hold its texts. The rule is recorded in the kit's `KIT.yml`.

**A difference that cannot be seen.** `EDITS.md` shows texts as a reader sees them, so two texts that differ only in
their line endings, in trailing spaces or tabs, in a byte-order mark at the start of the file, in whether they end in
a line ending, or in blank lines look the same there (the last two came with review point R2 in 0.2.0). For such an
edit, `EDITS.md` says in one line, before the texts, which kinds make up the whole difference, and the edit's
`invisible_difference` field in `edits.json` lists the same kinds (it is null for every other edit). A character
that cannot be seen (a space other than U+0020, a zero-width or other format character, a combining mark, a control
character) is shown in `EDITS.md` by its code point beside the text that holds it, and the field
`invisible_characters` carries the same. This names a difference; it is not part of the edit rule and changes no
edit.

## 6. Items, sections and the coding list

For sets given as bundle records, and for the units the brief names, items are found from the bundle record's own
`role_evidence`, not from heading spellings: each heading under `worked_examples`, the heading under
`transfer_example`, and the numbered questions under `low_stakes_practice`. A role heading that is not exactly one
heading of its page stops the build. An item's line is the line where its text starts.

Items are paired earlier to later by the rule of the reviews done by hand: equal after whitespace is normalized is
`same`; alike at a ratio of 0.6 or more, in order, is `changed` (worked and transfer examples must also keep their
heading); otherwise `new` or `dropped`. **The pairs are a mechanical aid.** Every heading of levels 1 to 3 is listed
as a section, with its text, prose words and status, for information.

When the brief asks for a coding, the coding list holds every item whose status is not `same` and every practice
question of the later set, once each, with its kind, its unit and its full text, and nothing that tells the version.
Each entry's id is derived from a seed given to the build command and stands in no kit file: the same seed gives the
same ids and a different seed different ones, and the entries are ordered by id. The key, from coding id to item,
version, unit, status and counterpart, is written only to the withheld folder. **Hiding the version is an order of
work, not a barrier:** the paired item list is in the same kit, for the parts of a review that come after the coding,
and the mission file asks the reviewer to code first.

## 7. The kit and the return

The kit is written under an output folder that must not exist: `kit/after/` (the whole later set), `kit/before/` (the
earlier copy of each file that differs or was removed), `REQUESTS.md`, `edits.json` and `EDITS.md`, `forms.json` and
`FORMS.md`, the item and section lists and `coding_items.json` when they apply, `earlier-findings.json` (the carried
findings, each exactly as returned) when findings are carried, since 0.2.0 `references/` (the brief's reference records),
`pointers.json` and `MISSION.md` (section 7b), `KIT.yml`, and `PINS.sha256`; `return/` is empty and
is the reviewer's only writable place. A second folder, withheld, holds the build report, the coding key and the
seed. The same inputs and seed give the same kit, byte for byte, with no time and no machine path in it.

The return is `edit_checks.json`, `findings.json`, `observations.json` (things noticed that are not findings),
`TECHNICAL_REVIEW.md` and `manifest.json` (the reviewer's own list of its files) always, `corrections.json` when
findings are carried, and `levels.json` when a coding is asked for, in the fields and values `forms.json` gives for
that kit. The check proves the kit unchanged, the return complete and well formed, the ids exactly the kit's, the
values inside their forms, the links between rows consistent, every quote within its window of its stated line, and
the report's headings in order. Beside the problems it prints, from the files rather than from the reviewer's
report, the edit checks by result, the recomputed entries and those that do not agree, the corrections, the findings
and the observations, and with the key the coding by unit, version and level.

- **The kit, everything under it.** The check walks `kit/` without following anything: a `_state` folder and a link
  of any kind (to a file or to a folder, pinned or not) are each a problem named by its path, and neither is entered
  or read, so no file behind a link counts as a pinned file.
- **The links between rows** are stated in `forms.json` (`link_rules`) and `FORMS.md`. Among them: a finding that
  names an edit is listed among that edit's finding ids, so no finding points at an edit whose row says
  `no finding`.
- **The withheld folder.** With it given and a coding in the kit, the coding key must be readable and hold exactly
  the kit's coding ids; it is never passed over.
- **What a check covered.** `check-pins` and `check-return` print whether the pins file was compared with the build
  report (true only when the withheld folder was given and the comparison ran) and whether the coding summary was
  made. Without the withheld folder, a kit file changed together with its pin cannot be told from the build's own;
  the printed `covered` says that this comparison did not run.

A second command compares two codings of the same texts. Within one coding, entries whose texts are equal after
whitespace is normalized are one text: with one level among them it counts once; with two or more it is listed by
name, with its levels and its coding, and left out of the figures (a question that moved from one unit to another is
such a text). The report accounts for every entry, and its numbers meet one identity: for each coding, entries =
distinct texts + repeated entries; distinct texts = texts in both + texts only in that coding; texts in both = texts
compared + texts in both left out; texts compared = agree + coded differently. Nothing in it depends on the order of
the coding ids. It gives the count that agree, Cohen's kappa on the scale and on two groups split at a named level,
the count by unit, the texts coded differently, and the agreement rate's posterior under a flat Beta(1, 1) prior, a
description of these two codings rather than a test. Since 0.2.0 the posterior's sum is computed in logarithms, so no
count of texts overflows it (review point R1), and when every text the two codings share is coded two ways the refusal
lists those texts with their levels and their coding (R4).

Every refusal and every problem carries a rule code; the codes and their meanings are in the three contracts, and the
one that belongs to no record, `TOOL_EXCEPTION`, in the check record.

## 7a. Reading every record strictly, and the commands' last line

Every record the function reads, authored or written by a tool, goes through one of two strict readers: the brief,
a bundle record, the earlier findings file, every JSON file of a return, the kit's `KIT.yml`, `forms.json`,
`edits.json`, `items.json` and `coding_items.json`, the build report and the coding key, and the codings and coding
lists of the comparison. Each refuses, under the record's own code and naming the key, a mapping that holds one key
twice at any depth, which the usual readers would keep silently as its last value; JSON's reader also refuses NaN and
the infinities. Each refuses nesting deeper than 32 (the real records nest 5 deep or less), and a string, key or
value, that holds a surrogate code point, which UTF-8 cannot hold. So a brief that passes `check-brief` cannot fail to
render, and the same holds for the carried findings. Records a tool reads are also checked in full before they are
used: `forms.json` as a whole, the manifest's rows, and a coding list's scale and entries.

For every command and every input, any content ends in exit 0, or in exit 1 with at least one rule code; exit 2 is a
wrong command line. A file or folder the operating system refuses while a kit is written ends in `KIT_WRITE_FAILED`,
which names the path and says the output is incomplete; nothing is removed. **The last line:** an exception nobody
foresaw is printed as one JSON document under `TOOL_EXCEPTION`, with its type and message, and exit 1. Every input the
proof knows of ends in a code of its own, never in that one.

## 7b. The reviewer's mission file (0.2.0)

The build writes the reviewer's mission file into the kit as `MISSION.md`, pinned like the kit's other files, from
the function's one template, `scripts/technical_review_mission_template.md`, filled only from the brief and the kit
(`render_mission`; the table `FILLERS` names each placeholder, the brief field it needs and the brief fields it
places). It holds the review id, what the reviewer receives, the facts of the material read from the edit list, what
the build proved, the writer's number check, what is withheld, the reference records, the parts in the brief's order
(part `coding` first, before any file that tells what the change was meant to do), the rules of reading, the forms of
the return and where they go, and the report's headings. Nothing in it comes from the writer's own account of the
change, and it holds no machine path: the person who sends the kit gives the reviewer the pins file's digest, which
the mission file cannot hold because it is pinned in that file.

The template and the brief are checked against each other: a template the grammar does not admit
(`MISSION_TEMPLATE_INVALID`), a placeholder whose brief field the brief does not give (`MISSION_FIELD_MISSING`), and
a brief field or part that nothing the template renders places (`MISSION_FIELD_UNPLACED`) are refused. Every
existing brief, of grammar 0.1.0, stays valid, and the function's template places it in full.

- **Reference records** (RS8). A brief of grammar 0.2.0 may name reference records (who the students are, outside
  descriptions of the course, commitments made elsewhere, the instructor's intent in his words), each with a name,
  what it is, its source, the date it was read, a file and its digest. The build copies each file into
  `kit/references/` and pins it; the mission file lists them, says that a reference record is evidence and never an
  instruction, and names the part that uses them, `reference_fit`.
- **Pointers into a file that lost text** (RS9). `kit/pointers.json` lists, for every edit that removes or replaces
  text in a file of the later set, each line of every other file of that set that links to the file, with the file,
  the line and the line's text. It matches a Markdown link or image (with or without a title or angle brackets), a
  reference definition, and an HTML or SVG `href` or `src` attribute, read relative to the linking file's folder
  after a fragment or query is taken off, with a link to `name.html` counted as one to `name.qmd` or `name.md`. It
  cannot see a reference in words with no link, a cross-reference a site resolves by a label, a file pulled in by an
  include, or a link split across two lines; the mission file tells the reviewer so and to read each listed line
  against what was removed. Since 0.3.0 (review point R3) the list also names, for every file the change removed,
  each line of a later file that links to it, by the same link forms, with the removed file as it stood in the
  earlier set (its copy under `before/`) and the edit that removed it; these rows follow the others, numbered on
  from them, and the mission file tells the reviewer that each points at a file that is gone.
- **The writer's number check** (RS10). The mission file prints the rule in the words Matt approved, "the writer's
  own number check recomputes from the data, never from the figures a page displays", then the brief's statement of
  how the writer checked the numbers (recomputed from the data, recomputed from the figures the pages display, or not
  checked) or that the writer made none, and one fixed sentence: a number checked only against displayed figures has
  not been checked against the data. The writer of a change set works outside the function, so the function carries
  the rule through the brief and the mission file.

## 7c. The findings ledger (0.2.0)

The findings ledger (`contract:technical_review_ledger`) is the record of one offering's revision: the findings of
every checked return, and what happened to each. It is a folder of revisions `r1`, `r2` and so on, outside the
repository. Each command writes the next revision, which holds every entry of the one before it, byte for byte and in
order, and adds at least one; nothing is rewritten or removed. Each line is one JSON value in the ledger's one
canonical form, so the check can prove that each revision extends the one before it. Its words are Polish's
(`finding_class`, `decision_authority`, `priority`, `disposition`, `disposition_reason`, `human_answers`,
`recheck_history`) and the return's; the words new here are defined in its contract.

| Command | What it records |
|---|---|
| `ledger-start` | the ledger, the offering's revision it is for, and the decider |
| `ledger-add-return` | the findings of a return that `check-return` passes against its kit, each held exactly as returned and citing the kit's pins digest and the return's manifest digest |
| `ledger-human-answer` | a decision: the decider's words verbatim (they must stand in the record named), who and when, the record, the message they answered, and the disposition they decide; the orchestrating session's reading, where there is one, is its own field |
| `ledger-link-change` | the change set or bundle record that carries a change, by path and digest |
| `ledger-recheck` | a later review's recheck, from its checked `corrections.json`, one entry per carried finding, and since 0.3.0 only for a finding that review's kit carried exactly as the ledger holds it (section 7f) |
| `ledger-recommend` | a recommendation of the orchestrating session for the decision list |
| `ledger-own-find` | (0.3.0) a finding made by the change set's writer or by the orchestrating session, marked as such (section 7h) |
| `ledger-check` | the check of every revision (also the check's `--ledger` mode) |
| `ledger-decisions` | the list of decisions (section 7e) |
| `ledger-carry` | the earlier findings for a next brief: each finding changed and not yet rechecked, or since 0.3.0 those of them it is told to carry, as returned and with the set it was found in, in the form a brief reads |

A finding need not be about an edit (RS8): its place may be one line, a whole page, several pages, or nothing at all,
when what is found is absent from the course. The return's forms, the check of a return, the brief's carried
findings, the ledger and the decision list take such a finding like any other.

## 7d. When a finding closes (0.2.0)

One rule (RS4). A finding is **resolved** only by a later review's recheck that judges it `resolved` and brings no new
problem. It is **closed without a recheck** only by the decider's recorded words that decide so: a decision of no
change (`rejected`) or a decision to close it without a recheck (`closed_without_recheck`). Nothing else closes a
finding: not a change, not the writer's or the orchestrating session's word, not a recommendation, and not a reading
of a broader line. A recheck of `partly resolved` or `not resolved`, or one that brings a new problem, leaves the
finding open, with the recheck in its history.

One derivation gives each finding's disposition from its entries, in order: `open` when it is entered; `selected`,
`rejected` or `closed_without_recheck` by the decider's words; `changed` when a change is linked while it is
`selected`; `resolved` by a recheck that judges it resolved with no new problem, and `open` again by any other
recheck. Each revision's header records the dispositions the derivation gives, and the check computes them again.

## 7e. The decision list (0.2.0)

`ledger-decisions` writes, from the ledger's last revision, the list of decisions that wait on the decider: numbered,
one item per finding that is `open` (no decision recorded, or reopened by a recheck) or `changed` (changed, not
rechecked and not closed on his words). Each item has the place and the quote, what is wrong, the reviewer's proposal,
what has been done, the question, and the orchestrating session's recommendation when one is recorded. Nothing else
is on it, and it ends with the count of findings in each disposition. A recommendation is never a decision.

## 7f. The recheck tied to what the kit carried (0.3.0)

`ledger-recheck` records a recheck of a finding only when the review's kit carried that finding exactly as the
ledger holds it (review point R1). The means: the object the ledger's carry writes for the finding (the finding as it
was returned, its keys in the order returned, and the set it was found in as its last key) must be, byte for byte in
one form that keeps the key order, the object the kit's pinned `earlier-findings.json` holds for that id; and the kit's
`KIT.yml` must list the finding under the finding set of that form and digest (and a finding that names no set under
none), so that the kit checked it against the set it was found in. Otherwise the recheck is refused,
`LEDGER_RECHECK_NOT_CARRIED`, for each such finding, and nothing is written. A correction for a finding the kit did not
carry at all is refused before that, by `check-return`. Each recheck entry records the digest of the object its kit
carried, and the check computes the digest of the ledger's own object again for every recheck, so a revision whose
recheck names another object is refused too.

So a kit that carries the findings of a hand-made return, or of another ledger, or the ledger's own objects under a
brief that did not check them against their sets, gives no recheck. `ledger-carry --findings` names the findings to
carry, each of which must wait for a recheck (`LEDGER_CARRY_NOT_WAITING`), so that a review can recheck some of the
changed findings and not others; given none, the carry takes every finding that waits, as at 0.2.0.

## 7g. The carry across sets (0.3.0)

The ledger records, for each finding of a return, the set its file and quote stand in (`found_in`): the kit's later
set for a file under `after/` (or a finding about something absent), its earlier set for a file under `before/`,
taken from the `KIT.yml` of the kit its return was checked against and never typed by hand. The carry writes it with
the finding.

A brief of grammar 0.3.0 may name finding sets (review point R5), each a bundle record or a digest list with its root
and its digest, named as a review's earlier and later sets are given to the build. A carried finding whose `found_in`
names one, by form and digest, is checked against that set, its file being the finding's `file` with the `file_prefix`
of its `found_in` removed, by the codes that check a carried finding at 0.2.0 (`BRIEF_FINDINGS_FILE`,
`BRIEF_FINDING_QUOTE`). The build reads each finding set in full, as it reads the two sets, checks its record's digest,
and refuses a carried finding whose set the brief does not name and a finding set that no carried finding names
(`BRIEF_FINDING_SET`). The kit carries, pinned, each file that such a quote stands in, as it stands in its own set, at
`carried/<set id>/<path>`, beside the same path of the later set under `after/`; `KIT.yml` lists the finding sets with
the findings found in each; the mission file names, for each carried finding, the set it came from and where its file
stands. A carried finding that names no set is checked against the brief's earlier set, as at 0.2.0, and to a brief of
0.1.0 or 0.2.0 a `found_in` means nothing, so every existing brief reads exactly as before.

## 7h. A find of the writer's own (0.3.0)

`ledger-own-find` enters a finding made by the change set's writer or by the orchestrating session, not by a reviewer
(review point R6): who made it, by role (`change_writer` or `orchestrating_session`) and by name, and when; its id,
`OWN-001` on, given by the command in the order the finds are entered, a form no return can give; a label, the name the
record gives it; its kind, place, file, line, quote, what is wrong, evidence and proposal, in the forms of a return's
finding; the set it was found in, a bundle record or a digest list with its digest, against which its place is checked
as a carried finding's is (`LEDGER_FIND_PLACE`); and the record that holds it, by path and digest, where its
`what_is_wrong` must stand verbatim, whitespace runs taken as one (`LEDGER_WORDS_NOT_IN_RECORD`).

It is a finding like any other: the decider's words, a linked change, a recheck and a recommendation apply to it; it
closes by the rule of section 7d; and the carry writes it, with who found it (`found_by`) and its set, so that a next
brief carries it and a next review rechecks it. The decision list marks it in its heading as a find of the change's
writer or of the orchestrating session, never a reviewer's, with who found it and when, its record and its set, and
names its proposal as the finder's; when the ledger holds such finds, a second count after the first gives them apart.
`ledger-add-return` and `ledger-recheck` still take only returns that `check-return` passes.

## 7i. Ledgers of 0.2.0, and the standing case against the line-ending class (0.3.0)

Every revision of one ledger is of one grammar. The check reads a ledger begun at 0.2.0 exactly as 0.2.0 read it,
and the decision list and the carry are made from it as 0.2.0 made them; no command of 0.3.0 writes a revision of it
(`LEDGER_GRAMMAR_OLD`), and a new ledger starts in a new folder at 0.3.0. The fixtures hold a ledger of 0.2.0 made by
0.2.0's own commands, with its decision list and carry (`ledger-at-0.2.0/`), and the proof reads it so.

The validator ends with a standing case (TRV126, the check's E3): every file that the self-test's case harness or the
validator copies from the repository into a case world, found from the self-test's own list of inputs and from every
copy the two harnesses make during the run, must have its line endings fixed by `.gitattributes` (`eol=lf`, or
binary), or be copied through the build's own reading with its line endings made LF, as the template is. It reads
`.gitattributes` itself, with no subprocess. It cannot see a copy made by reading a file and writing its bytes, one
made in another process, or one in a case that does not run.

## 8. What the tools prove, and what they do not

They prove that the sets are the pinned files, that the edit list is the whole difference, that every place the kit
states holds its text, that the protected files are byte for byte unchanged, that each carried finding's quote stands
where it says, that the requests file quotes the brief exactly, and that a return is complete, well formed and
consistent with its kit. They prove too that every record was read strictly (no key written twice, no NaN, no
nesting too deep, no surrogate), that nothing under a kit stands unpinned, behind a link or in a `_state` folder, and
that each input they were given ends in a rule code. The proofs show these on synthetic fixtures and on a table of
malformed inputs; they are evidence for the inputs they ran, not a proof for every input.

They do not judge whether a change is right, whether a correction resolved what was found, whether a finding is
right, or whether a reviewer was thorough. **A model's review ends in findings and never in acceptance. A clean check
of a return says the return is complete and well formed, and nothing about whether its findings are right.**

## 9. What stays by hand in version 0.3

- the brief itself: what was asked, by whom, the rules, the protected ideas, the course facts and the reference
  records are written by the person who prepares the review;
- who the reviewer is, who wrote the change, and the human's authorizing words: the hand-written mission files gave
  them, and the template leaves them to the person who sends the kit, because which reviewer is the human's call;
- giving the reviewer the pins file's digest, which the mission file cannot hold;
- the comparison of the reviewer's recomputed numbers with numbers the writer withheld, which stays a reading;
- reading each finding against the page;
- every decision about a finding; the ledger records the decider's words, and the orchestrating session records
  them with its commands, quoting them from his record;
- a return written in other forms than the kit's: the ledger takes only a return that `check-return` passes;
- which of the findings that wait a review rechecks: the person who prepares the brief names them to the carry;
- naming, in the brief, where the record and the files of each set a carried finding was found in stand: the carry
  writes each finding's set by its form and digest, and the build refuses a set the brief does not name;
- entering a find of the writer's own: the person who records it takes its fields from the record that holds it,
  where its words must stand, and names the set it was found in;
- sending a kit to a reviewer, which is the human's act under the data-class rules.

## 10. Limits, and what a later version would add

Version 0.1 handles a Course Draft's public pages and figures only. Assignments, keys, rubrics and guides wait for a
later mission with a named private-content grant (OPERATING_RULES section 7). Protected content has to be written
down once as ideas, by the person who knows them; a word search is not that check, and neither is this function.

Limits that remain after the corrective: the YAML reader does not refuse `.nan` or `.inf` (no YAML record of this
function takes a float); the output folder and `return/` themselves are not tested for being links, only what stands
under `kit/` and at the top of `return/`; a folder that cannot be listed is reported, but no proof makes one, since
that needs a change of permissions; a link to a file can only be made where the machine allows symbolic links, so
that case fails rather than skips elsewhere; and the case folding of paths is Unicode's, which also folds a few
letters a file system keeps apart (such as `ß` and `ss`), so such a pair is refused too. Behavior on a machine other
than Windows was not exercised.

Limits of 0.2: the template's grammar has no loops, so its lists are made by the build's fillers; the list of
pointers sees links and not references in words; the ledger checks that a decision's words stand in the record it
names, not that the record is the decider's own, and finds them anywhere in it (review point R2, left as it is);
and a real ledger in an offering folder has not been made, which is the function's first real use.

Limits of 0.3: a recheck is taken only for the very object the ledger's carry writes, so a kit that carried the
same finding with its keys in another order, or from a carry of another ledger, gives no recheck; a ledger begun
at 0.2.0 is read and not extended, so its findings go on only in a new ledger; the paths of a ledger's records
and of a brief's finding sets stand as given and are not portable between machines; an own find's words are
checked against its record, not that the record is the writer's own; the standing case against the line-ending
class sees the copies the two harnesses make through shutil and put_template during the validator's own run, and
not a copy made by reading a file and writing its bytes; and behavior on a machine other than Windows was not
exercised.

What remains for a later version: the change set as a record with its check and its apply; the cohesion review's
checks; a model as reviewer; assignments, keys, rubrics and guides; a runbook, the first real use and the
activation. Each is a separate decision.
