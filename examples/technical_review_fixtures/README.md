# Technical review fixtures (synthetic)

The fixtures of the technical review of a change, a proposed candidate that nothing selects
(`docs/technical-review-model.md`). Every file here is synthetic: a made-up course, SYN 1010, with made-up names and
dates. No text of a real course.

| Path | What it is |
|---|---|
| `sets/bundle.earlier.yml`, `sets/bundle.later.yml` | two Course Draft bundle records, input root `sets/`, bundle roots `earlier/` and `later/` |
| `sets/earlier/`, `sets/later/` | three short pages and two SVG figures in each; in the later set one page and one figure changed, one figure added, and the protected page (unit 3) unchanged |
| `lists/earlier.sha256`, `lists/later.sha256` | the same pair as digest lists, with roots `sets/earlier` and `sets/later` |
| `brief.yml` | a brief with requests, a rule, protected content, carried findings, items of units 1 and 2, and a coding |
| `brief.edits-only.yml` | the same brief without items or a coding, for sets given as digest lists |
| `brief.references.yml` | a brief of grammar 0.2.0: two reference records, the part `reference_fit` that uses them, and the writer's statement of the number check |
| `references/students.md`, `references/catalog-entry.txt` | the two made-up reference records that brief names |
| `ledger/brief.first.yml`, `ledger/return-first/` | a made-up first review for the findings ledger: a read of the whole course with no change (its kit compares the earlier set with itself), and its return, whose findings stand on one line, on a whole page and nowhere (something absent) |
| `ledger/decisions.md` | a made-up record of the made-up instructor's decisions on that review, which the ledger's cases quote |
| `ledger/brief.second.yml`, `ledger/carry-second.json` | the made-up second review's brief, of grammar 0.3.0: `brief.yml` in every field but its grammar, its earlier findings, which are what the ledger's carry writes for F-001 and F-002 once their change is linked (`carry-second.json`, made by the function's own carry), and its finding set `S1`, the set those two were found in (CURR-TECHNICAL-REVIEW-V03-001) |
| `ledger/own-find.json`, `ledger/own-find-2.json`, `ledger/own-finds.md` | two made-up finds of the writer's own (one of the change's writer, one of the orchestrating session), each in the forms of a return's finding and found in the later bundle record, and the made-up record that holds them and the made-up instructor's words on them (CURR-TECHNICAL-REVIEW-V03-001, R6) |
| `ledger-at-0.2.0/L/`, `ledger-at-0.2.0/out/` | a findings ledger of grammar 0.2.0, made by version 0.2.0's own commands from these fixtures (the ledger script of 0.2.0, then two more decisions and a change), with the decision list and the carry 0.2.0 wrote from it, every path in it relative; the proof shows that 0.3.0 reads it as 0.2.0 did (CURR-TECHNICAL-REVIEW-V03-001) |
| `earlier-return/findings.json` | an earlier review's findings; the briefs carry F-001 and F-002 and leave out F-003 |
| `return/` | one complete good return for the kit built from `brief.yml` and the two bundle records, written mechanically from that kit's own ids and lines; it judges nothing; its one finding names edit `e003`, whose check lists it |
| `cases/cases.yml` | the committed cases: one negative case per rule code (some codes have more), each with a positive twin that differs only in the fault |

The cases TRC001 to TRC076 came with the candidate (CURR-TECHNICAL-REVIEW-V01-001). The corrective
CURR-TECHNICAL-REVIEW-V01-002 added TRC077 to TRC106, each with its twin:

| Cases | What they prove |
|---|---|
| TRC077 to TRC083 | a key written twice is refused in every record read: a brief's top-level block (at check-brief and at build) and a nested field, a bundle record, an earlier findings file, a return file and a coding list |
| TRC084 to TRC086 | the check of a kit names a `_state` folder that holds a file, a linked folder, and a pinned file replaced by a link to a file with the same bytes, and enters or reads none of them |
| TRC087 to TRC103 | the review's table of inputs that ended in a traceback, each now ending in its own code: nesting 100,000 deep in a return file and in a coding, a brief nested 5,000 deep (check-brief and build), a lone surrogate in a brief's words and in a carried finding (each at check-brief and at build), one file under two spellings and a page that would be a folder, a manifest row that names a file by a number, `forms.json` pinned again with a field without a name, a coding list whose scale or entry id is a list, a withheld folder the operating system refuses, and a coding key that cannot be read or does not hold the kit's ids |
| TRC104 | the commands' last line: an exception nobody foresaw, injected into check-brief, is printed under `TOOL_EXCEPTION` |
| TRC105 | a finding that names an edit is listed by that edit's own check |
| TRC106 | a path whose name Windows keeps for a device is refused |

Mission CURR-TECHNICAL-REVIEW-V02-001 added, for the corrective review's points R3 and R7:

| Cases | What they prove |
|---|---|
| TRC107 | an empty `_state` folder in the kit is named and not entered (the twin, an empty folder of another name, is not reported) |
| TRC108, TRC109 | a lone surrogate in a coding and in a coding list is refused by the comparison |
| TRC110 | a digest-list path of 40,000 characters ends in `SET_FILE_MISSING`, not in `TOOL_EXCEPTION` |
| TRC111 to TRC115 | the template of the reviewer's mission file and the brief checked against each other: a placeholder or a block the build does not know, a field the template needs and the brief does not give, and a brief field or part the template does not place (each case changes the world's copy of the template, `in/mission.template.md`) |
| TRC116 to TRC119 | the reference records: a file that does not match its digest or is missing, the part `reference_fit` without records, and records in a brief of grammar 0.1.0 |
| TRC120 | a finding whose place disagrees with its file, line and quote |
| TRC121 to TRC136 | the findings ledger, on the two made-up reviews: a stray file in its folder, a folder that exists, a revision not in the canonical form, a gap in the revisions, a revision that rewrites an entry, a header whose dispositions the derivation does not give, a return check-return does not pass, a return or a finding added twice, an unknown finding, words that do not stand in their record, a record that cannot be read, words not the decider's, a human answer that would resolve a finding, a recheck from a return with no corrections, and an output that exists |

The good return's one finding gained `place: line` with 0.2.0, and its manifest the new digest of `findings.json`.

Mission CURR-TECHNICAL-REVIEW-V03-001 added, for the recheck tied to what the kit carried (R1), the carry by name and
across sets (R5), and the ledgers of 0.2.0:

| Cases | What they prove |
|---|---|
| TRC137, TRC138 | a recheck from a kit that carried the findings in other forms than the ledger holds them, and from one that carried the ledger's very objects under a brief of 0.2.0, which checked them against its earlier set and not their own, is refused |
| TRC139 | the carry told to carry a finding that does not wait for a recheck is refused |
| TRC140 | no command of 0.3.0 writes a revision of a ledger begun at grammar 0.2.0 |
| TRC141 to TRC151 | the finding sets of a brief of 0.3.0: a set a finding names and the brief does not, a set no finding names, a set's record that no longer matches its digest, a `found_in` not of its form or whose prefix the file does not begin with, a file that is not a text file of its set, a quote not on its line there, two sets with one id or one record, a digest list with no root, and finding sets in a brief of 0.2.0 |
| TRC152 | a KIT.yml whose finding sets are not of their form |
| TRC164 to TRC169 | a case for each widened rule of mission 2 that had none (R4): a kit whose `pointers.json` is missing or malformed, or whose `MISSION.md` is missing or not UTF-8; two reference records whose files have one name; a carried finding whose place and file disagree |
| TRC170 | a finding set whose record no longer matches the brief's digest, at build |
| TRC153 to TRC163 | a find of the writer's own (R6): a set not matching its digest or that cannot be read, a file not of its set, a quote not on its line, a place that disagrees with its file, words not in its record, a record that cannot be read, the role of a reviewer, a find file that lacks a field, finds not numbered OWN-001 on, and an entry not of its form |

The ledger stage's second kit is built from `ledger/brief.second.yml` since that mission, so that its recheck is
taken; at 0.2.0 it was built from `brief.yml`, which carries the same ids from `earlier-return/` in other forms.

Every link a case makes points inside the case's own world.

The coding ids of the good return come from the seed `FIXTURE_SEED` in `scripts/check_technical_review_records.py`.
The seed is given to the build command and stands in no kit file. Every file here is pinned `text eol=lf` by one
directory rule in `.gitattributes`, because the bundle records, the digest lists, the briefs and the good return's
manifest bind other files here by their raw SHA-256.

The check's `--self-test` runs these records and cases; `scripts/validate_v3_technical_review.py` runs them again
with its own cases and the zero-write proof. Each run allocates one world through the repository's scratch allocator
(`scripts/_scratch.py`), off this repository, builds each case in a new folder inside it, and discards it at the end;
`--keep-worlds` keeps it for inspection. Nothing else is removed.
