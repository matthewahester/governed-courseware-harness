# Assessment Draft kernel — curriculum-agent-v3

> The NORMAL assessment-draft path, authorized by mission CURR-ASSESSMENT-DRAFT-KERNEL-V01-001
> (Matt Hester, 2026-08-10). It is the assessment-side sibling of the Course Draft kernel
> ([`course-draft-model.md`](course-draft-model.md)): a colloquial request in, one plain-language
> question out, one private key-free PDF preview created. It is ADDITIVE beside the existing
> Assessment Production paths — the AP private-drafts core and the synthetic-only review renderer
> keep their commands, behavior, and fixtures byte-for-byte.
>
> The kernel v0.1 base was extended by the ADDITIVE **response-presentation v0.2 successor**
> (mission CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001, epoch 2026-08-13): successor
> profile records and a successor epoch beside the untouched v0.1 records — the same kernel,
> runtime record shapes unchanged. Section 5a describes what the successor adds and the
> historical-compatibility rule that keeps every pre-v0.2 approval valid.
>
> **Status update (2026-08-16): the multi-assessment extension this document deferred now
> EXISTS, one level up.** The Assessment Program kernel v0.1
> ([`assessment-program-model.md`](assessment-program-model.md), mission
> CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-001) is the course-program orchestrator ABOVE this
> kernel: one official syllabus in, one program approval, every approved draft produced through
> THIS kernel unchanged as the governed child-document producer. Where sections 4 and 9 say the
> ordinary request creates ONE assessment PDF and no multi-assessment packages exist, that
> remains true OF THIS KERNEL — the program path is the documented extension, and an ordinary
> whole-course request routes there. Three additive vocabulary changes arrived with it: a fifth
> document family, `exit_ticket` (its own anatomy record, paired by the 2026-08-16 epoch; the
> three earlier epochs' four-family pairings stay recognized by exact path-and-digest, so every
> recorded approval keeps resolving); a second quiz_exam anatomy
> (`assessment_document_anatomy_quiz_compact`, the deliberate short-sitting quiz structure,
> selectable only as a visible plan override); and the approval contract's 0.2.0
> program-projection vocabulary — a derived child approval carries a closed `program_authority`
> block, the `program_approval_projection` decision source, and the PROGRAM question the human
> actually answered, and may authorize nothing not already fixed by digest inside the approved
> program plan. Ordinary approvals validate exactly as before.

> **Current standing selection (2026-12-09).** New plans — and every Assessment Program child —
> resolve from
> [`assessment_draft_current_default.yml`](../decisions/assessment_production/assessment_draft_current_default.yml)
> at the immutable epoch
> [`assessment_draft_default_epoch.2026-12-09.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml):
> the tagged course-handout PDF appearance **0.3.0** (tagged v0.3: wide tables wrap, and a table past
> the margin or any overfull line refuses), the problem-set structure **0.7.0** for the problem_set
> family, the other four family pairings, and the ratified visual-stimulus contract pair. Prior
> approvals keep their own recorded epochs and profile pins and are never upgraded by a default
> change; plans recorded under the 2026-11-02 epoch keep problem set v0.6, and plans recorded under
> the 2026-09-07 epoch keep tagged-v2 and problem set v0.3. The tagged appearance needs the pinned
> TeX toolchain; a plan may instead name the untagged course-handout appearance standard v2
> **0.2.0** as a visible override, which renders with an ordinary XeLaTeX install. The explicit
> alternatives and the override rules are catalogued in
> [`production-profiles.md`](production-profiles.md).

## 1. The division of labor

- **The model authors** the complete, nested, key-free assessment content in the operating session,
  from the approved plan (`contract:assessment_draft_source`; recorded honestly as
  `model_drafted_under_approved_plan` in private evidence only).
- **Structured records govern** the plan (`contract:assessment_draft_plan`), the profile pins, the
  approval (`contract:assessment_draft_approval`), the receipts, the layout evidence, and the
  attempt history (`contract:assessment_draft_runtime_records`).
- **The harness constrains, composes, compiles, screens, and stages**: a closed block grammar, a
  closed mathematics vocabulary, hash-bound local figures, a closed XeLaTeX/Times mapping, rendered
  position-mark evidence, rendered-text re-screening, and atomic promotion. Assessment writing is
  never reduced to flat one-field-per-heading slots.

## 2. The base case: a request in, one question out

A session interprets a colloquial assessment request ("a review problem set over units 1–3, about
45 minutes, calculator allowed") and public course sources into a resolved plan. Two standing
selections resolve automatically from the recorded owner-decision epoch
([`assessment_draft_default_epoch.2026-12-09.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml)),
without the user naming records:

- the standing **PDF appearance**: the tagged course-handout standard v0.3
  (`template_profile:assessment_pdf_style_course_handout_standard_tagged_v3@0.3.0`), with
  document structure, MathML, source-derived formula text alternatives, and wide tables wrapped;
- the standing **document structure**: the anatomy paired with the requested assessment family
  (problem set, quiz or exam, guided worksheet, analytic/project brief, or exit ticket); for a
  problem set, the formula-row clearance structure v0.7 (the tuned-wording structure v0.6 plus padding
  above and below each formula in a formula table), described at the end of this document.

Standing defaults are VERSIONED, NOT MUTATED: each epoch is immutable, the mutable selector
([`assessment_draft_current_default.yml`](../decisions/assessment_production/assessment_draft_current_default.yml))
names the epoch NEW plans resolve from, and a resolved plan binds the exact epoch it used by path
and SHA-256 — so repointing the selector can never invalidate an existing approval. Both selections
stay overridable through the plan, and every resolution says whether it was a standing default or a
plan override.

`draft-plan` emits a digest-scoped resolved plan, an unfilled approval template, and ONE readable
summary showing: the course and semester, with each public source marked as actually read or
merely named; the assessment type and purpose; EVERY unit, topic, and outcome the plan binds,
enumerated in full (never condensed behind a count — the human approves exactly what is listed);
expected student time, item count, and item-type mixture; the intended
balance of interpretation, computation, visual reasoning, explanation, and transfer; allowed
resources; where students write and what the page therefore carries; the selected document
structure and PDF
appearance in ordinary language; adjustments from the standing baseline; the private output
location and its draft-only reach; unresolved assumptions; what will be created; and what will NOT
be created. It ends in
exactly one question:

> Approve this Assessment draft plan and create the private PDF preview?

The composed summary REFUSES ITSELF if machine vocabulary, a record id, a digest, or a second
question slips in. No user is shown YAML, profile ids, grants, ledgers, hashes, or commands. Since
2026-12-12 the screen refuses machinery phrases, such as "approval record" or "template profile",
rather than everyday words such as approval, profile, digest, kernel, production or receipt, and it
matches a person's name only as a whole word.

## 3. One meaningful approval

`draft-approve` RECORDS an affirmative decision a named human already made — it never decides,
infers, defaults, or auto-confirms one, and a negative, unclear, or missing response writes
nothing. The approval binds the resolved plan by canonical digest AND filename, the summary the
human read by name AND byte digest, the one target root, and the
`private_assessment_draft_and_preview` scope; the approver is distinguished from the recording
interface, and `approved_by` must pass the repository's union human-authorship gate.

That one approval covers: composing the initial key-free assessment; TeX generation; PDF
compilation; bounded structural/layout checks; the local private preview; repair of defects found
during initial production; same-plan revision; same-plan rerender; and exact reconstruction of a
lost draft. A material change to the course identity or source set, assessment family or purpose,
coverage or outcomes, item-count/time/resource expectations, response medium, target root, or a
document-structure/PDF-style pin changes the plan digest and refuses as `MATERIAL DRIFT` at every
seam — a revised plan and a FRESH approval are required.

**The normal path is public-sources-plus-new-content only.** A request naming an existing private
bank, key, rubric, prior assessment, or other private material refuses with the honest explanation
that the separately authorized private-material path is not implemented here. No grant or access
ceremony exists on the ordinary base case.

## 4. The structured source

Nested questions and parts carry a CLOSED block grammar: prose with inline constrained mathematics,
display mathematics, lists, tables, code, callouts, response areas, and figures. The mathematics
translator owns a closed token vocabulary (unknown tokens refuse by name; a run of more than three
bare letters refuses, because juxtaposed glyphs could spell a word past the word-boundary
lexicons). Caller-authored raw TeX, TeX directives, HTML, remote embeds, and arbitrary file
inclusions are refused, never escaped.

Since 2026-12-12: a `$` written directly before a digit, or before a decimal point and a digit, is a
dollar sign ("$12", "$.50"); it prints as one and reads as one in a figure's alternative text. Any
other `$` is refused, because mathematics goes in the constrained math channel. A star as a
superscript prints as a star (`z^*`, `z^(*)`, `t^*_(n-1)`). A double subscript or double superscript
(`x_1_2`, `x^2^3`) is refused with advice. Student-visible text accepts everyday words such as
approval, profile, digest, kernel, production and receipt, and refuses machinery phrases such as
"approval record" and "template profile"; an approver's name is matched only as a whole name.

**Figures** are hash-bound, local, session-input-root-owned PNG, JPEG, or SVG files with a
REQUIRED student-facing description (printed as the figure's caption line). Sources resolve
strictly under the input root (traversal, absolute paths, and symlinks refuse); staged destinations
are kernel-generated names a caller never chooses; PNG/JPEG headers are parsed and bounded; and SVG
is admitted only inside a closed subset (basic shapes, paths, translate/scale, plain text — no
scripts, styles, entities, links, images, or external references) that the kernel translates
deterministically into a static figure. Since 2026-12-12 the subset says plainly what it refuses:
paint (fill or stroke) set on a `<g>` group, a `viewBox` that does not start at 0,0, and path
commands other than M, L, H, V, C and Z (upper or lower case). Numbers with exponents are read
whole, and a `scale()` with a vertical factor keeps the shape's top edge in place. Under a tagged
appearance an SVG figure is drawn at its natural size, one SVG unit to one point, and is not scaled
to fit; a figure wider than its box overflows and is refused at layout, and the refusal names the
figure, its width and the room. **A caller-supplied PDF is not admitted** (corrective 002):
this kernel contains no PDF parser, so it cannot establish that an arbitrary PDF is a static
picture, and the token screen that once stood in for that guarantee was removed rather than
extended. The only PDF that reaches TeX is one this kernel generated from a validated SVG.
Statistics visuals — histograms, scatterplots, boxplots, sampling distributions, study diagrams —
arrive as ordinary session-rendered image files. The ordinary request creates ONE assessment PDF;
multi-assessment packages remain a future extension.

## 5. The course-handout standard

The standing appearance is measured from the Spring 2026 MATH 21003 midterm review PDF (layout,
typography, hierarchy, spacing, and page-composition evidence ONLY — no content was read over or
reused): US Letter, single column, restrained black-and-white, Times New Roman at 12pt with
one-inch margins, a centered title, a clean Name and Date line, a short bold Instructions section,
ordinary numbered questions with lettered subparts, generous question-specific working space,
well-spaced tables and mathematics, a centered page number — plus one deliberate divergence, the
restrained "Draft — instructor review only." footer required while a draft remains a review
candidate. The reference PDF is untagged; **no accessibility property or parity is claimed.**

All four families share that identity. Family selection changes STRUCTURE AND SPACING through the
paired anatomy profile — headings, part labels, item spacing, keep-together behavior, response-
space policy and style — never the visual identity.

## 5a. The response-presentation successor (v0.2, epoch 2026-08-13)

Mission CURR-ASSESSMENT-DRAFT-RESPONSE-PRESENTATION-V02-001 added successor records BESIDE the
untouched v0.1 ones — `assessment_pdf_style_course_handout_standard_v2`,
`assessment_document_anatomy_problem_set_v2`, and the 2026-08-13 epoch that pairs them — and
repointed the mutable selector. Two things changed for NEWLY resolved plans:

**The page identifies its term.** The successor appearance record carries the stacked title
layout: a centered three-line hierarchy — course label, assessment title, term — built
generically from the plan's own `course.label`, `assessment.title`, and `course.term`. Nothing is
hard-coded; a v0.1 appearance keeps its single-line title forever.

**Where students write is a resolved choice.** `response.location` — `on_handout` or
`separate_paper` — is deliberately distinct from the physical medium (both are on paper) and is
never inferred from a title string. Under `separate_paper` (the successor's standing arrangement
for the problem-set family): the policy resolves `declared_only`, NO working areas are laid out,
an authored `response_space` block REFUSES rather than being dropped, questions sit in compact
spacing, and the page prints one compiler-owned instruction ("Complete this review neatly on
separate paper. Number each response and show supporting work.", owned by the anatomy record).
Under `on_handout`, the per-item / per-part / declared-only behavior is unchanged. In every case
the RESOLVED plan's response decisions — never the untouched profile parameter — govern
normalization, expected layout marks, recomposition, and the independent package check
(`effective_anatomy` is the one seam all four consume). Response location and the term the page
shows are MATERIAL PLAN IDENTITY: changing either changes the digest and takes a fresh approval.

**Historical compatibility.** A plan resolved and approved under a recorded pre-v0.2 epoch (the
closed `PRE_LOCATION_EPOCHS` list — currently the 2026-08-10 epoch alone, recognized by the
EXACT record path-and-digest pair its resolution block already binds; the old digest under a
different path, or the old path with a different digest, gains nothing) legitimately carries NO
location fields: that
epoch's vocabulary predates them, and writing them in would change the plan digest and void its
recorded approval. Such a plan re-resolves canonically unchanged at its original digest; every
consumer derives its effective location as `on_handout` internally and never writes the
derivation back; production, revision, rerender, and recovery continue under its unchanged
approval; and the independent package check corroborates the claimed epoch against the nominated
record's bytes on disk (safe resolution beneath `decisions/assessment_production/` only) before
accepting a location-free response block. Both fields must be absent together, and a plan from
any later epoch that lacks them
still refuses — recognition of specific recorded history, never a permissive fallback. The
historical resolved-plan template
(`examples/assessment_draft_fixtures/plan.problem_set.resolved_v01.template.yml` — the v0.1
resolved-plan shape emitted by the committed base, with exactly two environment-dependent profile
digest fields completed from the canonical records at test time) holds this contract in
regression on every checkout, including the forged-epoch refusals and the proof that removing the
seam reproduces the MATERIAL DRIFT refusal; the digest originally recorded at generation is
emitted as a note only, never as portable evidence.

**Versioning.** The plan contract, the plan-structure check, and the normal runbook are semantic
version `0.2.0` — a backward-compatible successor describing the extended vocabulary — while the
runtime `KERNEL_VERSION`, the ledger version and chain seed, every runtime record shape, and the
interpretation of existing approvals and receipts remain `0.1.0` and unchanged. No historical
plan is migrated or normalized.

## 5b. The concise-directions successor (v0.3, epoch 2026-08-14)

Mission CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007 added one further additive
successor beside the untouched v0.1 and v0.2 records: `assessment_document_anatomy_problem_set_v3`
and the 2026-08-14 epoch pairing it with the UNCHANGED v0.2 appearance (the stacked, term-bearing
title stays exactly as §5a describes it). One thing changed for NEWLY resolved problem-set plans:
the page opens concisely. The compiler-owned separate-paper instruction shortens to one sentence —
"Complete this review neatly on separate paper." — and the authored directions are held to ONE
paragraph of at most 240 normalized visible characters, so a practice review's front matter stops
crowding the first questions down the page. Everything else — separate paper, `declared_only`,
compact spacing, no working areas — is §5a's arrangement unchanged.

The limits are carried by two ADDITIVE, CLOSED anatomy parameters (`directions_paragraph_limit`,
`directions_visible_char_limit`; the count is the sum over the authored paragraphs of the shared
normalized projection's edge-stripped length). A record that predates them resolves each absent
key to the historical default — up to four paragraphs of up to 600 characters, 2,400 normalized
characters in total — which is provably identical accept/reject behavior, because the
student-visible character set is closed printable ASCII and normalization never expands it. So
every v0.1 and v0.2 plan validates byte-identically, keeps its historical two-sentence
instruction and directions limits, and re-resolves canonically unchanged at its recorded digest
(held in regression by the portable v0.2 resolved-plan record, whose digest is byte-stable on
every checkout because every record it binds is eol-pinned). Moving an existing plan to the
concise arrangement changes its digest and takes a fresh approval.

## 5c. The standing visual arrangement (epoch 2026-08-20)

Mission CURR-ASSESSMENT-VISUAL-STIMULUS-STANDING-DEFAULT-V01-001 recorded Matt Hester's explicit
in-session decision of 2026-08-20: the ratified visual-stimulus contract v0.2
([`assessment-visual-stimulus-model.md`](assessment-visual-stimulus-model.md)) is the SOLE
STANDING visual arrangement for every newly resolved plan. The 2026-08-20 epoch reproduces the
2026-08-16 epoch's appearance and family pairings unchanged and adds one standing selection:
`standing_defaults.visual_contract`, the exact plan-level pair — contract version, the technical
proposal record, and the separate owner activation record, each pinned by safe path and SHA-256.

For NEWLY resolved plans, the resolver inherits that pair before final validation and identity
calculation whenever the request declares no arrangement, and the activation gate corroborates
the inherited pair exactly as it corroborates a declared one. A new plan cannot opt out: an
explicit null, an empty mapping, a replaced record, a drifted digest, or a different activation
refuses plainly, while a declaration identical to the standing pair resolves to the same plan.
The arrangement is construct-driven, never quota-driven — a `none` commitment with no display
demand carries zero figures; a non-none commitment resolves to planned stimuli or one
substantive visible waiver; a prompt directing students at a named display refuses unless that
display is planned in its own question; decoration satisfies nothing. The approval summary
discloses the standing arrangement, every planned figure, and every waiver in plain language.

Historical compatibility follows the recorded discipline exactly: the four earlier epochs form a
CLOSED pre-visual list, recognized only by exact (path, digest) pairs, and a plan recorded under
one of them carries no arrangement and re-resolves, produces, revises, and rerenders
byte-for-byte at its recorded digest under its unchanged approval. Repointing the selector
changed only new-plan resolution; the standing pair joins the canonical digest of every new
plan, so the same request under the new epoch is a different plan identity and takes a fresh
approval.

**Versioning.** The plan contract advances to 0.4.0 and the normal runbook to 0.3.0 — additive
successors describing the standing arrangement — while the runtime `KERNEL_VERSION`, the ledger
version and chain seed, every runtime record shape, and the interpretation of existing approvals
and receipts remain unchanged. No historical plan is migrated or normalized.

## 6. Rendering: closed, no-install, honestly measured

The kernel compiles through XeLaTeX with the profile-owned Times New Roman mapping: shell escape
disabled, the MiKTeX installer disabled per invocation, no package ever installed, no global TeX or
font configuration changed, and a missing engine, typeface, or package earning a CONTROLLED REFUSAL
naming what is absent. **Every compile runs in its own freshly allocated, exclusively owned scratch
directory and owns that directory's cleanup from the moment it exists** (corrective 002; lifecycle
closed in closeout 003). Allocation happens on the compile's first line, and every path after it —
staging figures, writing the TeX, launching the engine, a timeout, a nonzero exit, a missing PDF,
reading the PDF or log, normalizing, and the evidence reads — is inside the cleanup owner, so a
failure cannot strand a working directory for some later collector to notice — there is none. A
compile returns only
immutable evidence; no caller is handed a path it must remember to tidy. **A render succeeds only
when both compile directories are gone**, and a directory that cannot be safely removed makes the
attempt a flagged failure that names the retained path, never a quiet success — so a successful
receipt records zero retained working directories and the package check enforces it. The scratch
seam's process-exit sweep, which acts only on paths this process registered, remains defence in
depth; it is not the lifecycle, and no result depends on it. Link-backed trees are never followed, removed, or overwritten: the root and every entry
inside it are swept with the project's junction-aware link primitive (symlinks *and* Windows
junctions/reparse points), and a tree failing any ownership proof — outside the scratch root,
unmarked, or link-backed — is retained and named rather than deleted on a guess. Retention goes
through the shared seam's public retention operation, which DEREGISTERS a path and deletes nothing.

The shared scratch seam itself is thread-safe (shared-scratch atomicity 004) and its lifecycle
transitions are linearizable in-process (lifecycle corrective 005), so this kernel carries **no local
scratch lock**. Writability probes are unique per invocation — created exclusively inside the
candidate root and removed by the invocation that created them, never a filename shared by every
thread of a process. One reentrant lifecycle lock — the only lock in the seam, so there is no lock
order to invert — serializes every ownership transition, and `mkdtemp` + marker + registration is one
indivisible step, and so are an explicit `discard()` and each per-path step of the process-exit
sweep — each held across **both** its filesystem work and its registry settlement, so no two
operations can recursively delete one path and every `discard`/`retain`/sweep interleaving has a
decided winner. The cost is stated rather than hidden: a slow tree removal stalls other allocations
for its duration, which is the accepted price of same-process correctness.

**There is no destructive purge** (final closeout 006). Marker-based sweeping of the shared root
deleted directories belonging to *any* process while judging safety from state belonging to *one* —
and the operator invocation that mattered most, `scripts/_scratch.py --purge`, runs in a fresh
process whose registry is empty by construction, so it would have passed its own quiescence test and
deleted a live directory out from under a running validator. `purge()` now refuses always, without
reading or touching the root; the CLI option refuses, removes nothing, and exits nonzero. No
differently named destructive scan replaces it and there is no "this root is isolated" bypass.
Cleanup is exactly and only a process's own registered work: explicit `discard()`, the `scratch_dir()`
context manager, and the process-exit sweep. A removal that fails is never hidden behind a count —
`discard()` returns False and leaves the path registered for the exit sweep to retry, and the exit
sweep, having no later retry, names the survivor through `unremoved()` and excludes it from its swept
count. Intentional retention resolves against that sweep by lock order: a retention landing first
means the sweep never sees the path, while one arriving after the path is settled returns False and
says plainly that it protected nothing. Allocation is atomic from the caller's perspective: it
either returns a marked, registered, **existing** directory or raises with **no residue**, or names
the exact retained path and why cleanup could not safely finish. Every exception after the directory
exists is inside that guarantee, including a failure of registration itself, whether before or after
the entry is inserted; recovery deregisters unconditionally, so no failed allocation leaves a registry
entry, and a partial allocation is never recursively deleted when it holds bytes that allocation did
not create. Where the seam's error does **not** establish whether residue remains, this kernel refuses
without claiming either way rather than guessing.

That is atomicity against exceptions, never against process death, and there are three windows worth
stating plainly: a kill between `mkdtemp` returning and the marker being written leaves an **unmarked**
directory nothing can identify as the seam's (and nothing should guess — deleting unmarked directories
could destroy someone else's data); a kill between the marker and registration leaves a **marked**
directory that is *identifiable* by an operator listing the root; and a kill later leaves a marked,
registered directory, likewise identifiable, since the registry does not survive the process. In none
of these cases does the ordinary interface remove anything, because another process could be active in
the same root. Crash leftovers are **maintenance state for a human**, not garbage a command collects;
discoverability is the whole of what is offered, and it is evidence, not a guarantee. The subprocess
environment is built per invocation and passed explicitly — `os.environ` is never mutated, so
concurrent renders can neither see nor corrupt each other, and the parent process environment is
byte-identical afterwards. Byte reproducibility is
measured by compiling twice in TWO INDEPENDENT directories and comparing after one guarded
trailer-identifier normalization, LOCATION-BOUND (corrective 008) to the single cross-reference
stream object the file's final `startxref` declaration designates: inside exactly that
`/Type /XRef` dictionary, and only when exactly one identifier array decodes cleanly to the
engine's 16-byte shape, the hex spelling is rewritten in place length-preserved and the literal
spelling canonicalizes to the same fixed constant (a length-changing rewrite proven parser-safe —
`startxref` points at the object start, which does not move; the cross-reference stream describes
preceding object starts; the stream payload and its declared /Length are untouched; extracted
text and pages are identical — by negative controls and a real-render round trip; corrective 007
captured both spellings from real compiles of identical inputs). An /ID-shaped span anywhere
else — catalog, content, unrelated dictionary — is never touched, and absent, ambiguous, or
malformed locating structure passes the bytes through unchanged. That is a claim
about those two compiles on this machine at this moment — not about other machines, engine builds,
or times — and a difference is recorded as false rather than rewritten into agreement. The
validators and the package check test that the measurement is RECORDED CORRECTLY — a real typed
boolean equal to the comparison of the two streams actually compiled, drawn through one
validating record-boundary seam that refuses any malformed internal value before a record is
written (never `bool(...)`-coerced). The receipt's observation describes the production and the
layout evidence's the latest render — equal at production, legitimately divergent after a
rerender under a non-reproducible production — and the digest claims are enforced
STATE-SENSITIVELY (corrective 009): every recorded digest must be lowercase 64-hex; in STAGING
the receipt, evidence, and candidate PDF must describe one render result with equal digests and
agreeing observations, true or false alike — a false observation only means the second
independent compile differed, and the receipt still records the first compile's PDF, which is
the staged preview, so no fabricated staging digest can promote; on a STANDING tree the
evidence always binds the current preview, the receipt exactly when it claims a
byte-reproducible production, and governed operations corroborate the receipt's bytes against
the approval ledger before trusting it. Never is the environment-dependent observation required
to be true; an honest false observation is a valid, fully reported outcome. Any owned directory that
could not be proven and removed is
named in the receipt and run report rather than hidden.

Layout evidence is position marks written at shipout (no visible sentinel): split blocks, orphaned
section headings, bottom-margin crowding, keep-together violations, page-count disagreement, and
overfull vertical boxes all fail closed; horizontal overflows are recorded for human review. A page
that would print nothing but the running footer fails closed too (corrective 002), so no page can
reach a student as an accidental blank. A working area that directly follows its prompt rides in the
same unbreakable unit and shows the reference's bare space; any other working area — one the policy
injected at the end of an item, or one separated from its prompt by a table, figure, list, or
callout — carries a compiler-generated label naming the question it belongs to. An item whose first
block is a callout, figure, or table sets its number beside that block, never stranded alone above
it. The
text EXTRACTED from the rendered PDF is re-screened line-break-collapsed through the key-free
lexicon and the machine-vocabulary screen, with the approver and recorder names forbidden.

## 7. The student-visible boundary

The rendered page shows ONLY: the course label and assessment title (plus the course term, where
the pinned appearance carries the stacked title layout), the optional Name and Date
line, concise directions (plus the compiler-owned separate-paper instruction, where the resolved
plan directs work onto separate paper), numbered questions and parts, the assessment's own content
(figures, tables, code, and — on-handout only — response spaces), the restrained draft-review
footer, and the page number. It shows
no run, package, request, card, prompt, or record identifiers; no hashes, paths, filenames, or
commands; no machinery vocabulary; and no answers, solutions, keys, rubrics, scores, point values,
due dates, submission directions, LMS logistics, secure variants, or instructor notes — screened in
the source AND on the rendered bytes.

**Quotation marks (2026-12-13).** TeX prints a straight double quote (`"`) as a closing quotation mark,
so a source that wrote `the "pooled" estimate` printed two closing marks. Typeset text now pairs each
straight double quote by one rule that keeps no state: a quote at the start of the text, or after a
space, an opening bracket or a dash, opens when a character that is not a space follows it; every other
quote closes, so an inch mark (`5' 10"`) keeps its closing mark. A quotation split around a formula pairs
as it reads, because each text run is paired with what stands beside it. Curly quotation marks already
printed correctly and are unchanged, apostrophes are left alone, and the wording measures, which read
the source, count exactly as before. Alternative text and the PDF title are not typeset, so they keep
the straight quote. A draft frozen before this change stays verifiable: when the current composition
does not reproduce its frozen TeX, the package check, a rerender and a recovery try the composition
before the quote pairing and then the one before the audit fix, and accept the first that reproduces
the frozen bytes exactly. A new production, revision or plan always composes with the current rule.

## 8. Production and lifecycle

The draft is built COMPLETE in owned same-volume staging (`.{name}.ad-staging`, ownership-marked),
validated there by the package check, and promoted in one atomic rename. `draft-revise` stages the
complete revised draft and swaps it in with the displaced good tree preserved until the swap
succeeds (superseded receipts kept as lineage).

**The governed trees move through one assessment-owned seam** (mission 007). The Google Drive
mirror stamps the Windows ReadOnly attribute onto directories it syncs, and on such a root the
displacement rename fails with WinError 5 (observed on the first real revision). The revision
displacement, the rollback, and the interrupted-revision restoration therefore all run through
`_move_governed_tree`: the source is link/junction-swept and an existing destination refuses
BEFORE any attribute is touched (nothing foreign is deleted or overwritten); on that specific
failure — a permission error on a root that actually carries the attribute — ONLY the source
root's ReadOnly bit is cleared (never a child, never recursively, never through a shell) and the
identical atomic rename is retried exactly once; a retry that still fails restores the original
attribute in place and refuses by name; a permission failure WITHOUT the attribute is refused
untouched, never reinterpreted; and wherever the tree comes to rest after a rollback or
restoration, the ReadOnly disposition it started with is put back, verified. The seam's
attribute observations are DIAGNOSTIC evidence carried in its returned move evidence and in
validator output (corrective 008) — the historical event vocabulary is not widened, so every
existing history keeps verifying against exactly the fields it was written with. A rollback that
cannot complete is a named `UNRESOLVED ROLLBACK` whose failed terminal says so in its ordinary
meaning text — the displaced tree keeps its receipt and the next governed run settles it from
the DISK state alone. The shared `_authoring_runtime` replacement seam is deliberately
untouched: its blind retry-with-sleep model fits the transient antivirus locks it was built for,
not a persistent attribute, and this kernel's staging trees are its own freshly created
directories.

**Every governed record lands through one atomic-write lifecycle** (corrective 011). The Drive
mirror's filter can transiently deny even a FILE-level rename, and the first integrated validator
run caught exactly that: an unguarded `os.replace` let the denial escape as a raw traceback and
stranded staged bytes. `_write_atomic` now stages complete bytes under a per-invocation unique
name (concurrent calls can neither share nor overwrite one staging file) and performs the one
atomic replacement with a small bounded retry of the transient `PermissionError` alone. Every
OTHER ordinary failure — preparing the parent directory, creating or opening the staging file
(whose descriptor is closed even when the open itself fails), writing the staged bytes, or a
non-transient replacement error — refuses ONCE, unretried, as the same controlled refusal naming
its phase and carrying the original exception as its cause; nothing ordinary escapes the CLI's
`REFUSED:` contract as a raw traceback, while `KeyboardInterrupt` and `SystemExit` pass through
untouched with the staging withdrawn where possible. Nothing is chmod-ed, no shell is invoked,
and the standing destination is never touched until the replacement succeeds; the staged file is
withdrawn on any failure (an unwithdrawable staging file is a named STOP AND FLAG identifying
the residue and the failed phase — or, while a signal is escaping, a note attached to the signal
itself, because the escaping signal is never replaced), and exhaustion is a controlled refusal
carrying the last denial as its cause. TERMINALS FOLLOW THE EVIDENCE, never
precede it: a promoted production or revision whose terminal append is denied is deliberately
left unsettled — appending `attempt_failed` there would be false — and the swapped-in tree (with
its superseded sibling) is the disk evidence the next governed run settles as produced exactly
once; a rerender removes its transaction marker and displaced preview only AFTER the durable
`rerendered` terminal exists, so a denied append leaves a state recovery classifies as
promotion-complete rather than misreading it as "no swap occurred". The settlement pass
classifies the unfinished run BEFORE the displaced-tree ownership pass, so a completed revision's
deferred terminal is recorded first and the superseded-lineage rule then judges the leftover
sibling against a corroborated target.

**A corroborated target authorizes nothing about a sibling** (corrective 008). Where settlement
finds both a standing target and a displaced-previous tree, removal requires the WHOLE recorded
lineage, not the target's corroboration alone: the target's receipt and the latest produced
event agree on the superseded receipt's digest; the displaced tree is link-free; its receipt
hashes to exactly that digest; that digest is a receipt an EARLIER produced event of this same
approval actually recorded; and the displaced receipt names this approval, plan, and target
root. Only that exact superseded tree is ever removed. Anything else — foreign, edited,
misattributed, or unrecorded — is STOP AND FLAG with both trees byte-identical: no attribute
change, no move, no removal. `draft-render` re-creates the preview under the
LIVE unchanged approval — the frozen copies inside the draft are historical evidence; the live
records in the session input root are the authority, a copied or relocated packet does not qualify,
the frozen source must recompose byte-for-byte, and the standing preview must match the binding the
latest recorded event carries. Since 2026-12-12 `draft-render` also accepts a plan whose
`target_root` is written with forward slashes or a different drive-letter case. The preview swap is bracketed by a transaction marker so a hard kill
mid-swap is settled from disk alone: promote-completed, restore-previous, or STOP AND FLAG when the
state is not uniquely explainable — the last good PDF survives every failure. A lost draft tree is
reconstructed under the old approval ONLY when the rebuild reproduces the recorded governed inputs
byte-for-byte (and the recorded PDF hash, when the recorded production was byte-reproducible);
anything else is `RECOVERY MISMATCH` and takes a fresh plan and approval.

The per-approval attempt history (the harness repository's
`_state/assessment_draft/approval_exercises/<approval_id>.yml`) is hash-chained, lock-serialized,
append-only implementation evidence: every act — rerenders included — is a governed attempt with
exactly one terminal, at most one initial production exists per approval, and corrupt or
foreign-version history is reported and left byte-identical. A dead run's lock file is never
auto-released; a human reads the holder information and deletes it.

Since 2026-12-12, pressing Ctrl-C during `draft-produce`, `draft-revise` or `draft-render` stops the
command as an interrupt rather than reporting a controlled refusal; the attempt is still recorded as
ended, and the approval stays usable. In plain output, `draft-plan` ends with "The prepared plan the
next steps name: <path>", and `draft-approve` prints "The recorded approval: <path>".

## 9. What does NOT exist

- **No key, solution, rubric, scoring, secure-variant, student-final, delivery, LMS, publication,
  or release path.** The approval's `grants_no_authority` block signs all of it false.
- **No approval minting.** The harness loads, measures, records, and refuses;
  `validate_v3_assessment_draft.py` discharges the absence of a deciding path.
- **No private-material reading.** The normal path is public sources plus newly authored key-free
  content; anything else refuses by name.
- **No multi-assessment packages** in v0.1; one request, one PDF.

## 10. The claim ceiling

Approval attribution is policy-attributed, not cryptographic identity authentication. The attempt
history is local single-operator evidence, not tamper-proof storage. A clean screen, a reconciled
mark inventory, and a compiled PDF prove that the bounded path did what its records say — never
that the assessment is statistically correct, well-calibrated, fair, pedagogically suitable, or
accessible (the visual reference is an untagged PDF; no conformance is implied). Reviewing the
draft, and every decision beyond it, stays with the human.

**One line:** a colloquial request becomes a governed plan; a human answers one plain-language
question; the model authors the key-free content; the kernel composes, compiles, screens, and
stages one private Times handout PDF — and nothing anywhere in the path can produce an answer key,
touch a course surface, or publish a thing.

> **Visual-stimulus successor (ratified 2026-08-19; STANDING since the 2026-08-20 epoch).**
> Every newly resolved plan binds the proposal and the owner activation by exact path and
> digest — inherited from the standing epoch when the request declares none, refused on any
> null, empty, or replaced declaration — under which visual-reasoning commitments resolve to
> bound stimuli or visible waivers and named-display prompts must be real; plans recorded
> under the four pre-visual epochs are untouched. See section 5c and
> [`assessment-visual-stimulus-model.md`](assessment-visual-stimulus-model.md).

## Semantic-tagged rendering (standing appearance since 2026-09-07; tagged v0.3 since 2026-11-02)

Under a PDF appearance carrying a `semantic_renderer` block (see
[assessment-pdf-style-model.md](assessment-pdf-style-model.md)), the source grammar gains a small,
additive vocabulary and the composed document gains real structure.

New plans inherit tagged v0.3 (tagged-v2 until the 2026-11-02 epoch) unless they declare a visible
appearance override. Production, revision, recovery, and rerender require the pinned toolchain root
supplied for that operation; there is no untagged fallback. This changes no previously resolved
plan. Since 2026-12-12 the refusal for a missing toolchain root says what to do in plain words: name
the folder that holds the toolchain with `--tex-toolchain-root <folder>`, or plan the draft in the
untagged course-handout appearance, written into the plan as a visible override. That is a different
plan, so it needs its own approval. [`production-profiles.md`](production-profiles.md), under
"Available explicit alternatives", names the appearance and version to write.

**Source contract v0.3.0** adds, for a semantic appearance only: `document_language` on the document; and,
on a figure, `alt_text` (alternative text that reaches the PDF and is never printed) beside the
existing `description` (the visible caption). An informative figure must state `alt_text`, and alt
text that merely repeats the caption refuses. A decorative figure declares `decorative: true` and
carries no alt text: its **graphic** is emitted as artifact ink and contributes no `Figure`
element and no alternative text, while its authored `description` is required, is still printed,
and still reaches the structure tree as `Caption` content — so the source block as a whole is
**not** absent from the structure. A decorative figure can never discharge a visual-stimulus
obligation, and decorative state is declared, never inferred. Under the standing ratified
visual-stimulus arrangement every realized figure must bind a planned `stimulus_id`, which this
grammar forbids a decorative figure from carrying, so decorative source figures are presently
unauthorable through a newly governed plan; permitting them under a future visual-contract
successor or removing the feature is an **open owner decision**, unresolved here and exercised
in no rendered case. One new block kind, `link`, admits
descriptive visible text plus one absolute `https` URL; other schemes, credential-bearing
authorities, URL-shaped link text, and malformed URLs refuse, and the URL is never fetched.

**Compatibility is explicit in both directions.** A successor-only field or block under a
historical appearance is refused *by name* rather than silently ignored, so an author never
believes accessibility information was recorded when it would have been dropped. A historical
appearance neither requires nor accepts those fields.

**Determinism.** tagpdf derives the structure-tree namespace URI from the engine's random stream,
so an unseeded run produces different bytes every time. The composer therefore seeds that stream
with expl3's documented `\sys_gset_rand_seed:n`, derived from the approved plan's own digest, in
the recommended range. The namespace becomes a deterministic function of the governed inputs: one
plan always recomposes to the same bytes, while two different assessments still get distinct
namespaces. Nothing is post-processed, and the reproducibility measurement is unchanged.

**Layout evidence is unchanged.** The `.pos` side file keeps its exact `id|page|x_sp|y_sp` record
format and its existing parser; only the engine's primitive names differ. Structure elements are
emitted from the source's own shape, never inferred from where ink landed, and the position marks
themselves contribute no structure content.

**Evidence lifecycle: what is bound, and what is merely observed.** The semantic evidence record
is in two parts. Its IMMUTABLE portion — the rendered PDF's digest, the renderer and engine, the
toolchain *identity*, the declared language, the mechanical observation, and the honest limitations
— is what the render is, and the production receipt binds a digest over exactly that. Its
`run_local` portion — the observed toolchain root, the engine, resolver and inventory paths, the
engine banner, and the effective-resolution answers — records where this particular run found the
toolchain, and sits outside that digest.

The split exists so that a byte-identical toolchain moved to a different absolute path stays the
same toolchain: a draft produced at one root remains valid when rerendered through the same
toolchain at another, because only `run_local` changed. What may not move is the toolchain
identity, which the package check compares against the receipt. Everything else still fails as
before — a hand-edited observation, a swapped PDF, or a different rendered result all break the
binding. Because the receipt is never rewritten, it also carries the production copy of both
portions, so the production truth stays recoverable after a governed rerender has replaced the
standing record.

**Mechanical structure evidence** is recorded in a separate private record
(`contract:assessment_draft_semantic_pdf_evidence`), read back out of the rendered bytes by the
repository's own bounded reader and re-derived by the package check. It is not an accessibility
certificate, an Ally result, or a PDF/UA validation, and it says so in every copy.

### Formula text alternatives (renderer contract 0.2.0)

Added by mission CURR-ASSESSMENT-FORMULA-ALT-HARNESS-V01-001.

Under a renderer contract of `0.2.0` — today,
`assessment_pdf_style.course_handout_standard_tagged_v2.yml`, its successor tagged v0.3 (the standing
appearance since 2026-11-02) and the compact-header candidate — every mathematical
expression the assessment emits additionally carries a readable **text alternative** on its own
`Formula` structure element, beside the MathML the 0.1.0 renderer already produced. MathML is
retained, not replaced.

**No source grammar changes.** The author writes the same constrained notation as before. The
transcription is derived from that already-validated notation during composition, at every seam
that emits mathematics — an inline math run, a display-math block, and a table cell, including
blocks nested inside a lettered part. There is no new field to author, no per-assessment lookup,
and no runtime model or network dependency.

**One sequence, checked twice.** The source traversal that produces the transcriptions and the
composer that emits them are compared as they run: the composer takes each description off the
traversal's queue and refuses if the expression it reached is not the one the traversal listed, or
if the traversal listed mathematics the composer never emitted. Production then re-reads the
rendered PDF and refuses to write a draft whose `Formula` elements do not carry exactly those
transcriptions in that order. The package check independently recomputes them from the frozen
source and compares them against the standing preview's bytes, so a missing, blank, reworded or
**swapped** description refuses — the comparison is positional, because a swap leaves the count
and the multiset intact and changes only the order.

**Historical packages are untouched.** Renderer contract 0.1.0 records exactly the observation it
always did, and the two new observations are never added to it. A 0.1.0 record that carries them
refuses, a 0.2.0 record that omits them refuses, and an unrecognized contract version refuses
rather than inheriting the weaker floor. A tagged v0.1 package therefore keeps its immutable
digest, keeps validating, and is never declared to have failed for lacking alternatives it was
never asked for.

**Standing selection and existing approvals.** The 2026-09-07 owner-decision epoch selected
this profile for new Draft plans and Program children that declare no appearance; the 2026-11-02
epoch selects its successor tagged v0.3, which renders the same way and also wraps wide tables and
refuses any overfull line. Explicit
`pdf_appearance` overrides remain visible. Changing an existing plan to this appearance requires
a newly resolved plan and fresh approval; no prior plan or package is upgraded. The epoch
supersedes the pinned profile's historical dormant/default-selection comments without editing
its bytes. All other authority gates and the current decorative-figure restriction remain.

**What this establishes, and what it does not.** That a transcription is present on every formula
and matches the frozen source is mechanically corroborated from the rendered bytes. That it reads
correctly and helpfully **as mathematics** is a human review and is not performed here. That an
assistive technology speaks it usefully, or that a checking service such as Blackboard Ally
reports any particular result, is an external observation: it is not performed, not predicted, and
nothing is uploaded anywhere.

## The existing-governed-source successor (v0.1, PROPOSED, DORMANT)

Added by mission CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-ORIGIN-V01-002 (2026-09-02), after two
read-only reviews (CURR-ASSESSMENT-TAGGED-PDF-HW03-PILOT-V01-016B and
CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-AUTHORITY-V01-001) found that this kernel could describe a
carried-over assessment only untruthfully: the summary said no prior assessment was read and the
content was written fresh, the receipt said the content was model-drafted under the approved
plan, and the plan grammar had no field through which a prior read, its human authority, or its
lineage could be declared.

**What it is.** A plan MAY carry one optional closed block, `content_origin`, whose only mode is
`existing_governed_source`: the content of an EXISTING governed draft is carried forward under
THIS new plan and re-rendered under the appearance this plan selects, changed only within the
closed vocabulary `plan_binding` (always required), `document_language`, and `figure_alt_text`.
Nothing is authored; nothing else changes.

**Authority is separated from lineage, and the plan carries only lineage.**

| Record | Carries | Nature |
|---|---|---|
| the human access grant FILE (`contract:private_content_access_grant` 0.2.0) | granted_by, granted_on, decision_source `explicit_decision_in_session`, recorded_by (required to differ from granted_by after trimming and case-folding — a policy-attribution comparison of two recorded names, not identity authentication), purpose, scope, read_permission, named_material naming the five prior records, private_root_identity, private_root_fingerprint, revoked/revocation | AUTHORITY — human-supplied; never minted, inferred, defaulted, or transcribed |
| the plan's `content_origin` block | access_grant_ref + SHA-256; proposal and activation refs + SHA-256; private_root_identity (linkage); prior_source_ref (always the produced tree's frozen source), prior_source_sha256, prior_source_id, prior_plan_digest, prior_approval_id + SHA-256, prior_receipt_sha256, prior_pdf_sha256; the conditional program pair; permitted_changes; the derived origin_description | IDENTITY — digests and identities; joins the canonical digest |
| the run (`--prior-draft-root` on draft-plan, draft-produce, draft-revise) | the absolute prior root | RUN-LOCAL — reconciled with the grant's identity and canonical fingerprint, recorded only as observation |
| the receipt | the honest label `existing_governed_source_rerendered_under_approved_plan`, a closed `content_origin` echo, the immutable `access_grant` binding, `prior_root_observation`, and a frozen byte-preserved grant copy at `_state/assessment_draft/access_grant_record.yml` | EVIDENCE of what was honored, never authority |
| the approval | unchanged | the write authorization for one bounded draft; `private_content_access: false` stays truthful because the approval itself grants no read |

The block refuses BY NAME `authorized_by`, `authorized_on`, `granted_by`, `read_permission`,
`purpose`, `prior_draft_root`, any absolute path, and any unknown field: a plan attesting to its
own private-content authority is the self-escalation OPERATING_RULES §5 forbids, and a
model-resolved plan is not where a human's decision lives.

**Order of verification, fixed.** (1) The technical proposal and (2) the SEPARATE owner activation
corroborate under the governed root at resolution — the visual contract's discipline, reused:
closed activation grammar, human decision_maker through the union authorship gate,
`explicit_decision_in_session`, `status: ratified`, a scope closed to exactly
`existing_governed_source_contract` 0.1.0, all-false no-authority flags, and an
`activates_contract` naming exactly the pinned proposal digest. (3) The grant file is loaded from
the session input packet without following links and must hash to the plan's binding; (4) it is
validated through the strict 0.2.0 file-record entry point — dated form required here, unrevoked,
recorder distinct from grantor (compared after trimming and case-folding), every intended read
inside named_material, every textual scalar an actual string, and a revocation block whose keys mix
types refused as a finding rather than as a Python ordering error. (5) The run-supplied prior root must
be absolute, not itself link-backed, and disjoint from the session and the target; its canonical
fingerprint must equal the grant's binding BEFORE anything beneath it is enumerated, and only a
root that matches is then swept for link-backed entries. (6) Every prior record is confirmed
inside the grant's named material. (7) Only then are the five prior records opened and hashed: the frozen
source, plan, approval, receipt, and PDF against the plan's digests; the prior plan's canonical
digest recomputed; the prior approval and receipt required to name the same approval and plan;
program lineage required to agree exactly when the prior approval was a projection (and forbidden
otherwise) without claiming the new plan is a projection; the prior draft required to be an
ORIGINALLY authored governed draft (no chaining); and the new plan required to equal the prior
frozen plan field for field except plan_id, target_root, pdf_appearance (with its lifted
description and selection provenance), and the block itself — visual_stimuli included, every asset
digest included. At production, revision, and recovery the source is compared canonically against
the prior frozen source and may differ only within the permitted vocabulary, with source_id
unchanged. The loads of the grant and the prior records refuse a duplicate key, an unhashable
(list- or mapping-valued) key, and a mapping tag placed on a scalar or sequence node, at any depth,
each as a controlled refusal rather than a traceback.

**What the human reads.** With the block, the summary is composed from the VALIDATED human grant
and the corroborated prior records, never from the plan's `content_origin` block alone (corrective
V01-004). After the fixed-order verification completes, the kernel builds a closed, ephemeral
origin-facts mapping — grantor, grant date, separate recorder, and verbatim purpose (surrounding
whitespace removed) from the live grant; the prior assessment title from the prior frozen plan;
the prior production date from the prior receipt's `produced_on` stamp — and hands it to the
summary composer only. Nothing infers, defaults, or copies those facts from the plan. The summary
then names the earlier private draft by title and production date; says who gave the permission and
when; says who separately wrote it down, as a different party from the one who gave it; quotes the
permission's stated purpose exactly; and states the permitted kinds of difference as the CEILING
they are at planning time — never as changes already made, and never with an "everything else is
unchanged" observation before any candidate source exists: everything outside the ceiling must
match the earlier draft exactly when the draft is created, or the draft is refused. Each figure is
described as a condition of creation (it must be carried over byte-for-byte or the draft is
refused), never as a planning-stage observation. A summary for a plan with the block refuses
itself when the facts are absent, incomplete, unknown-keyed, wrongly typed, or carry a missing or
malformed date, and the same machine-vocabulary and one-question screens apply to the grant-derived
text, verbatim purpose included. It never says that no private material was read, never says the
content was written fresh, and never calls a carried-over figure newly drawn. Without the block,
every summary is byte-identical to what the kernel composed before this successor existed (the
validator pins the committed v0.2 template's summary bytes), and supplying origin facts to such a
summary refuses.

**Where the origin facts land, stated exactly (corrective V01-006).** The ephemeral mapping itself
is serialized into no record: no new authority-bearing block carrying it enters the plan, the plan
digest, the approval template, or the source, and the validator asserts that neither the resolved
plan nor the approval template gains any origin or authority field. That is not a claim that the
underlying values reach no durable record — they are bound and, in part, recorded by records that
already exist. The plan binds the grant file and every prior record by SHA-256, so each fact is
pinned transitively; the summary's SHA-256, which the approval pins, binds the wording the human
read; the production receipt's `access_grant` block records `granted_by` and `granted_on` (never
the purpose or the recorder); the frozen byte-preserved grant copy at
`_state/assessment_draft/access_grant_record.yml` preserves the supplied grant bytes — grantor,
date, recorder, and purpose included — and joins the governed digest; and the assessment title is
an ordinary field of every governed plan. Those retained records are evidence of what a production
honored, never newly created authority: the live external grant remains the only authority, and it
is re-read and revalidated before every governed operation that depends on it — planning,
production, revision, recovery, and rerender — exactly as the grant contract states; recording an
approval depends on no grant and re-reads none (next paragraph).

**Approval recording, stated exactly (corrective V01-008).** `draft-approve` (`record_approval`) is
the one operation on this path that does not depend on the grant, and it does not re-read it. It
validates the resolved plan structurally, refuses a program projection over a plan that carries
`content_origin`, requires the digest-scoped summary to exist beside the plan, records a named
human's exact affirmative decision, and binds the summary's bytes by SHA-256. It does not re-read
the live grant, does not open the prior package, and does not contextually re-corroborate the
activation record. The approval itself grants no private-content read, so its
`private_content_access: false` stays truthful. The dependent operations that follow re-establish
the applicable authority themselves: production, revision, recovery, and rerender each re-read and
revalidate the live grant and re-corroborate the proposal and activation at resolution, and
production, revision, and recovery re-verify the run-supplied prior root and the prior records. An
approval recorded after the grant was revoked or the activation removed cannot be exercised while
that required authority remains unavailable: each dependent operation re-evaluates the live
authority when it runs.

**"Produced on", stated exactly (corrective V01-006).** The prior date the summary states is the
prior receipt's `produced_on` stamp, which the kernel writes at initial production, revision, and
recovery alike. It is the date of the prior draft's latest governed production — not an
original-creation timestamp — so the summary says "produced on", never "created on", and for a
revised or recovered prior draft it states the revision's or recovery's date. Carrying over a prior
package therefore requires a usable stamp of the form `YYYY-MM-DDTHH:MM:SS`; a prior receipt that
lacks one, or carries a malformed, date-only, or YAML-typed one, refuses at `draft-plan`
(`prepare_plan`), at `draft-produce` for initial production and exact recovery, and at
`draft-revise` (both through `_verify_world`), because every one of those seams runs the same
`_verify_content_origin`. `draft-render` reads no prior record and is unaffected. Every receipt this
kernel has ever written carries the stamp; no receipt field is added or renamed for this.

**The stored stimulus relationship is unchanged.** `fresh_course_grammar` keeps its ratified
meaning — drawn in the course grammar, not direct reuse of a bound public teaching source — and is
technically truthful for a carried-over figure. Assessment lineage is expressed and verified
through `content_origin` (the new plan's stimuli must equal the prior plan's, digests included), not
through the visual vocabulary and not through wording alone.

**Dormant means dormant.** The proposal record
(`decisions/assessment_production/assessment_draft_existing_source_contract_v01_proposal.yml`) is
`proposed`; no activation record exists; no grant exists; no plan is approved. Every real plan
carrying the block refuses while the activation is absent, non-ratified, malformed, non-human,
drifted, or scoped elsewhere. A program-derived child plan may never carry the block and a program
projection may never approve one. Three distinct human acts remain for any real run — doctrine
activation, a prospective grant, and approval of the newly resolved plan — and none is performed by
anything in this repository.

**Rerender, revision, recovery.** `draft-render` recomposes the frozen source and reads no prior
record, so it takes no prior root — but it re-reads the LIVE grant, so an edited or revoked
permission (which changes the bound bytes) and a missing activation both stop it, and the frozen
grant copy must still be the bound bytes. `draft-revise` and exact recovery re-run the complete
verification, prior root included. The grant is validated at every use; it is not single-use (a
read grant has no exercise ledger) and it does not expire — no expiry engine exists or is implied.

**"Revocable", stated exactly.** A changed live grant has different bytes, and an approved plan
binds the grant by SHA-256 and is immutable. Adding a revocation block to a grant an existing plan
already binds therefore surfaces first as `GRANT DRIFT` at every governed seam — planning, production,
revision, recovery, and rerender — because the bytes no longer hash to the binding; the revoked
status is judged only when a grant's bytes are the bound ones, so a NEWLY bound grant that carries
`revoked: true` refuses as revoked. In neither case does an immutable plan silently accept edited
grant bytes: "revocable" means the human can withdraw the permission by editing the file and every
operation under the old plan then stops, not that a revocation is reconciled into a standing plan.
Honoring a re-issued or amended grant takes a revised plan and a fresh approval.

**What the standalone package check proves, and what it does not.** `check_assessment_draft_package`
loads the frozen in-package grant copy with the ORDINARY YAML loader, validates the resulting closed
mapping through the strict 0.2.0 grant-record entry point, and checks its digest against the frozen
plan's binding and the receipt's binding. It does not independently prove that the external grant
parsed free of duplicate or unhashable keys — the governed producer's strict loader did that before
the bytes were frozen — and it re-corroborates only the frozen plan's proposal and activation PINS
under the governed root. `prior_root_observation` proves the recorded inventory and the four
plan-bound record digests; its observed absolute root and fingerprint are run-local typed
observations that the standalone check does not re-authenticate against any root. The governed
caller, not the package check, re-reads and revalidates the live grant and the run-supplied prior
root before every operation that depends on them, and re-establishes the activation at each
resolution.

**Known gaps, deferred (corrective V01-006).** Two limits of this successor are disclosed here
because coherent synthetic fixtures are not enforcement. (1) Chronology: no rule compares the
prior receipt's production date with `granted_on` or with the planning date, so a "prior" package
whose receipt is stamped in the future, or after the grant that names it, is not refused; the only
orderings enforced are `activated_on` on or after `proposed_on`, `revoked_on` on or after
`granted_on`, and `granted_on` not after today. Whether a reusable grant covers only an
already-produced version of a package or also its later governed revisions and recovery, whether
calendar dates or timestamps would be compared, and what ordering would be required are decisions
reserved to the owner before activation. (2) Summary presentation: the grant's `purpose`,
`granted_by`, and `recorded_by` are interpolated verbatim into the Markdown summary with no
printable-character, newline, or Markdown screen — the grant-record validator types and trims them
and requires a substantive purpose, nothing more — so a multi-line purpose whose later line is a
bulleted or numbered question would evade the one-question screen, and approval-like prose passes
the machine-vocabulary screen because "approval" is exempted there. The ordinary plan's
`assessment.purpose` has the same inherited gap on every summary. Neither gap blocks recording this
dormant candidate; both block activation and any real grant.

**Versioning and compatibility.** The plan contract advances to 0.5.0, the source contract to 0.4.0
(documentation only; its grammar is unchanged), the runtime-records contract to 0.3.0, the runbook
to 0.5.0, and both structural checks to 0.3.0; `contract:private_content_access_grant` advances
additively to 0.2.0 with the AP-core inline acceptance untouched. The runtime `KERNEL_VERSION`, the
ledger version and chain seed, every historical record shape, the approval contract and checker,
every epoch, the selector, every profile, the visual module, and the program kernel are unchanged.

**Claim ceiling.** Dormant mechanical support and synthetic lineage/refusal evidence only. This
successor establishes no doctrine adoption, no grant, no plan approval, no real-course authority,
no tagged-profile activation, no accessibility or PDF/UA conformance, no Blackboard Ally result, no
assistive-technology usability, no pedagogical correctness, no student-final readiness, no delivery
authority, and no release readiness. The MATH 21003 Fall 2026 Homework 3 tagged-PDF pilot remains
stopped; resuming it is a separate human decision.

## The formulas-and-wording successor (problem set v0.5, an explicit alternative)

Added by mission CURR-ASSESSMENT-FORMULAS-WORDING-V01-001 (2026-11-01), after the Fall 2026 MATH 21003
Homework 6-8 redraft wrote its sets in the course notes' own terms and formulas and met five limits
of this kernel. The record is `template_profile:assessment_document_anatomy_problem_set_v5` 0.5.0. It
copies the problem-set v0.4 record in every field but its id, version, title, note and provenance and
its intake `spacing_summary` (which says "the whole set" where v0.4 says "the whole review"), changes
the separate-paper line, and adds five optional anatomy parameters. **No epoch pairs it**: the
2026-11-02 owner decision made its tuned successor v0.6 (below) the standing problem-set structure
instead, and a plan reaches v0.5 only by naming it as a visible `document_structure` override. Each parameter is optional, and its absence is today's
behavior byte for byte, so every older record validates, composes and recomposes exactly as before.

**Formulas in the notes' own notation (`math_vocabulary`).** `closed_core`, the default, is the
historical vocabulary, unchanged. `course_notation` adds two things:

- nine upright abbreviations, `RR`, `OR`, `NNT`, `NNH`, `RD`, `PPV`, `NPV`, `CI` and `df`, set with
  `\mathrm{}` and read aloud as written, as `SE` is. A wrong-case spelling (`or`, `Or`) refuses by
  name;
- `text(...)`, which sets a few words or a number inside a formula, in a subscript or superscript as
  anywhere else (`phat_(text(pool))`). Its argument is 1 to 40 characters, counted as written: ASCII
  letters, digits and single spaces, a hyphen with a letter or digit on each side (`text(p-value)`,
  `text(two-sided)`), and a comma only as a thousands separator, so every run of digits and commas
  that holds a comma is 1 to 3 digits followed by groups of a comma and exactly 3 digits
  (`text(rate per 100,000)`, `text(2,500,000)`). It is set as written with `\text{}`, and read aloud
  with each hyphen as a space and each thousands comma dropped ("p value", "rate per 100000"), so the
  spoken alternative keeps its alphabet of letters, digits, spaces and decimal points. The spelling
  guard does not count its letters. Each other form refuses by name, with its own message: an empty
  argument; a leading, trailing or double space; a hyphen at either end, beside a space or beside
  another hyphen (two hyphens print as a dash, so the page would not show what was written); a comma
  anywhere else (`risk, treated`, `1,5`, `1000,000`); any other character; a nested call; or a bare
  `text`. A hyphen beside a comma leaves that comma outside a thousands group, so the comma's message
  names it.

Each `text(...)` argument passes the student-text gates as written, the key-free and
machine-vocabulary screens among them, and those two screens again as it is read aloud and with its
hyphens removed, because the key-free screen reads a hyphen as a space: `text(ru-bric)`,
`text(black-board)` and `text(tem-plate)` refuse as "rubric", "blackboard" and "template". The whole
formula is then screened again in context, in five readings: the spoken alternative, the formula as
printed, the formula as printed without its subscripts and superscripts, and each printed reading
with the hyphens inside its `text(...)` words removed (a minus sign between tokens stays). So
`text(answer) = 42`, harmless word by word, refuses as "answer=42", and so do `text(an-swer) = 42` and
`text(an-sw) text(er) = 42`. The edition reaches the translator and the describer through a context
variable that `validate_document`, `build_document_tex` and the few readers of formula alternatives
set from the anatomy for the length of their work. The signatures tests replace,
`document_math_alternatives(document)` and `_Composer.math_alt_prefix(self, notation, what)`, are
unchanged.

**The formula table (`formulas_permitted`).** A block `{kind: formulas, rows, caption?}` with 1 to 10
rows, each `{name, notation}` (a name of at most 60 characters and a formula translated in the
anatomy's edition) or `{name, text}` (a formula the notes give in words, at most 80 characters). It is
set as a two-column table headed "Quantity" and "Formula", with the global tagged header row, and its
formulas are set in display style, so a fraction prints at full size. It carries a table's marks,
page rule and width rule, so `wrap_columns` wraps it and the right-edge gate measures it, and its
formulas carry their spoken alternatives in reading order. Under every structure without the
parameter, `formulas` is an unknown kind and refuses with the historical closed-grammar message.

**Stem paragraphs (`question_paragraph_indent`).** `first_only`, the default, is today's layout:
only a stem's first paragraph hangs beside the question number. Under `all`, every later text
paragraph of a text-first stem starts at that paragraph's left edge (2.6em), with and without the
unit boxes of `keep_parts_together`. A stem that opens with a display was already indented and is
unchanged.

**The separate-paper line.** The v0.5 record prints "Complete your work neatly on separate paper." It
names no document type, because the structure serves homework and review sets alike. v0.6 keeps the
same line.

**Callout bodies (`callout_math`).** Under v0.5 a callout body text block may carry runs with
formulas; they render, and their alternatives are walked in reading order. Under every other
structure a callout body that carries runs is refused at validation, naming the callout. Before this
successor such a body passed validation and then failed when the page was set, so the refusal is the
one verdict change for older structures, and it touches only an input that could never render.

**Wording measures (`wording`).** Budgets that warn (setup paragraphs at most 60 words, parts 35,
sentences 30, two task verbs per part), caps that refuse (a setup over 120 words, a part over 70),
watch phrases that warn ("display below", "piles up", "tail area", "null claim", "mismatch
statistic", "false alarm", "pair of means"), and arithmetic-instruction patterns that warn ("multiply
... and add", "square each", "the sum over", "divide one total by the other", "add those squares").
All of it is data in the record. The definitions:

- measured prose is a question's own text blocks, each formula run counting as one word: each setup
  text block is one setup paragraph, and a part's prose is all its text blocks. Tables, formula
  tables, captions, code, figures, lists, callouts, displayed formulas, alternative text and the
  directions are not measured;
- a word is a maximal run of non-space characters;
- a sentence ends at a period, question mark or exclamation mark, optionally followed by closing
  quotation marks or a closing parenthesis, when whitespace and then a capital letter, an opening
  parenthesis or an opening quotation mark follow, and at the end of every text block;
- a task verb is a word on the record's list that opens a clause: the first word of a sentence, or a
  word after a semicolon, colon or comma, or after "and" or "then", counted per part;
- a watch phrase matches its words in order, in any case; an arithmetic pattern matches within one
  sentence, each "..." standing for one to eight words.

The caps refuse in `validate_document`, so production, the package check and `source-check` all
refuse there, and no draft exists. The measures and warnings go to a `## Wording` section of the run
report of a draft produced under v0.5; a warning never refuses and never changes the PDF. The package
check recomputes the section from the frozen source and refuses a report that disagrees, or one that
carries the section under a structure without wording budgets. `source-check` prints the same lines
before anything is produced (see
[`assessment-production-model.md`](assessment-production-model.md)).

**What this establishes, and what it does not.** Synthetic evidence that the new vocabulary, block,
layout rule, callout rule and measures behave as written, and that every older record is unchanged.
It establishes no real-course run or approval, and no claim about pedagogy, wording quality,
accessibility or readiness. Whether a sentence or a formula reads
well to a student remains a human judgment.

## The tuned-wording successor (problem set v0.6)

Added by mission CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001 (2026-11-02), after the v0.5 wording
measures were run over the real Fall 2026 MATH 21003 sets (the September Homework 1-8, Homework 6-8
revision 4, and the 40 exit tickets and quizzes). The record is
`template_profile:assessment_document_anatomy_problem_set_v6` 0.6.0. It copies the v0.5 record in
every field but its id, version, title, note and provenance, its intake `structure_summary` (which
states the wording rules plainly), and two anatomy parameters: `math_vocabulary` and `wording`. It is
a new record, so v0.5's bytes, measures and compositions are unchanged. **Status:** the standing
problem-set structure of the 2026-11-02 owner-decision epoch
([`assessment_draft_default_epoch.2026-11-02.yml`](../decisions/assessment_production/assessment_draft_default_epoch.2026-11-02.yml)),
paired with the tagged appearance v0.3, until the 2026-12-09 epoch paired v0.7 in its place. Plans
recorded under the 2026-11-02 epoch keep it; plans recorded under earlier epochs keep their own
structures. Under it a
setup over 120 words, a part over 70 words or with more than 4 tasks, and a hyphen between two
digits inside `text(...)` refuse, and every other wording measure only warns.

**Ranges inside `text(...)` (`math_vocabulary: course_notation_ranges_with_to`).** This edition is the
course notation of v0.5 with one rule more: a hyphen with a digit on both sides refuses, with a
message that says to write the range with "to" (`text(ages 18 to 24)`). So `text(1,000-2,000)`,
`text(ages 18-24)` and `P(text(ages 18-24))` refuse, while a hyphen beside a letter stays admitted
(`text(COVID-19)`, `text(100,000-person)`, `text(p-value)`). Under v0.5's `course_notation` edition a
range still reads as two numbers ("ages 18 24"), as before. The check runs after the other hyphen
checks and before the comma check, so a range written with thousands separators is named as a range.
Every message that states what `text(...)` admits states the rule of the edition in force:
`MATH_TEXT_RULE` for v0.5 and `MATH_TEXT_RULE_RANGES_WITH_TO` for v0.6.

**The tuned wording (`wording`).** The v0.6 record carries v0.5's keys and five optional ones. Each
optional key that is absent leaves its rule as v0.5 measures it, so v0.5 measures, warns, refuses
and reports byte for byte as before.

- **Setup budget.** A setup paragraph warns over 80 words (v0.5: 60). The setup cap stays 120 words.
- **Quotations (`budgets.quote_words`).** A quotation is the text between `` and '' inside one text
  block. Its words are left out of the part budget, which warns when a part has more than 35 words
  outside its quotations, and each quotation has its own budget of 25 words. The part cap still
  counts every word and refuses a part over 70.
- **Tasks (`budgets.part_tasks`, in place of `part_task_verbs`; `caps.part_tasks`).** A task is a task
  verb that opens a clause (v0.5's rule) or a question, a sentence that ends with a question mark (a
  closing parenthesis or quotation mark may follow). Nothing inside a quotation is a task. A part
  with more than 2 tasks warns, and a part with more than 4 is refused. The cap was calibrated on the
  real sets: the largest revision 4 part has 4 tasks, so 4 refuses no part of revision 4, while
  Homework 5 Question 1(a) (9 tasks) and Question 4(c) (5 tasks), the two parts a student found hard
  to follow, are refused.
- **Watch phrases and glosses (`watch_glosses`).** Watch phrases are terms the current notes do not
  use as the homework does; they always warn. Glosses are plain words the notes themselves use beside
  a standard term; each warns only when none of its standard terms appears in the same setup (all its
  paragraphs) or the same part, and a gloss inside a watch phrase that already warned there is not
  warned twice. Watch phrases and glosses may join two words with a hyphen (`precision-weighted`);
  standard terms may carry capitals (`Type I error`) and match in any case. The record pairs each
  gloss with its standard terms from the notes (the published `intro-stats` repository at `33816fc`): "false alarm"
  with Type I error, false positive and specificity (week 12 lines 50 and 241, week 10 line 179);
  "tail area" with p-value (week 12 line 102, week 13 line 200); "pile up" and "piles up" with
  sampling variability and the null, bootstrap and sampling distributions (week 11 lines 47, 50, 55
  and 67); "mismatch" with chi-square and expected counts (week 13 lines 200 and 290); and "middle
  value" with median (week 3 lines 47 and 99).
- **Arithmetic patterns (`arithmetic_patterns_warn: unless_formula_printed`).** The patterns still
  warn, but stay quiet in a setup or part that prints a formula (a displayed formula, a formula
  table, or a formula with a relation such as `=`, `<` or `approx`, in a text block or a callout body)
  and in every setup and part of a question that carries a formula table.

The run report's `## Wording` section, and what `source-check` prints, state these rules plainly
under v0.6: the budgets and caps line names the quotations and tasks, and one line each states the
quotation rule, the task rule, the watch phrases with the glosses and their standard terms, and the
arithmetic rule. The plan summary's structure line says which caps refuse. Under v0.5 the lines are
v0.5's own.

**The separate-paper line.** Unchanged from v0.5: "Complete your work neatly on separate paper." The
owner may choose other words before the merge; another line would be another record.

**What this establishes, and what it does not.** Synthetic tests and measurements on the real sets
show that the rules behave as written and that v0.5 is unchanged. The warnings remain advisory and
mechanical; whether a part reads well to a student remains a human judgment.

## The formula-row clearance successor (problem set v0.7, selected 2026-12-09)

Added by mission CURR-GUIDE-V02-ASSESSMENT-HARDEN-001 (2026-12-08), after the Spring 2027 MATH 21003 v02
assessment program run, where a formula table's denominator or tall parenthesis came within 0.5 to
0.7pt of the radical bar in the row below and nothing measured it. The record is
`template_profile:assessment_document_anatomy_problem_set_v7` 0.7.0. It copies the v0.6 record in every
field but its id, version, title, note and provenance, and adds one anatomy parameter,
`formula_row_padding_pt` (1.0). It is a new record, so v0.6's bytes, measures and compositions are
unchanged. **Status:** registered on 2026-12-08 and paired by Matt Hester's owner epoch of 2026-12-09
(`decisions/assessment_production/assessment_draft_default_epoch.2026-12-09.yml`), which moves only
the problem_set pairing from v0.6 to v0.7 and copies the appearance, the other four pairings and the
visual contract from the 2026-11-02 epoch. A plan bound to an earlier epoch keeps its own pins; a
v0.6 pairing stays reachable only as a visible `document_structure` override recorded as
`plan_override`. `validate_v3_assessment_draft.py` AD114 holds the live default (every family plans
through the real selector and binds the 2026-12-09 epoch; the problem set inherits v0.7 by its
digest), and AD111 is now the 2026-11-02 epoch's historical control, threading that epoch.

**What the parameter does.** The v0.6 table opens its rows with `\arraystretch{1.6}`, which enlarges
each row's strut. A display-size fraction or radical taller than the strut sets its row by its own
height, so two such formulas in adjacent rows could nearly touch. Under v0.7 each formula is set in a
box, and the box is padded by `formula_row_padding_pt` above and below. A row in words is not boxed,
so it still wraps in a paragraph column. Its extent is taken as an ordinary text line. Every measured
cell carries the row strut. The parameter's range is 0.5 to 4.0 points, and it requires
`formulas_permitted: true`. Absent, the table composes byte for byte as v0.5 and v0.6 compose it, and
nothing is measured.

**The measurement.** For each pair of adjacent rows, the engine writes one `APFORMULAGAP` line to the
compile log. The line gives the clearance between the two entries' boxes: the space below the upper
entry inside its own row, plus the space above the lower entry inside its own row. A row is at least as
tall as its strut, and a taller cell elsewhere in the row only adds space, so this is a lower bound.
A box encloses its glyphs, and a radical's box includes the space above its bar, so the printed
clearance is at least the measured one. The render screen (`_render_and_screen`) reads the expected
rows from the composed TeX. It refuses a clearance under `FORMULA_ROW_MIN_CLEARANCE_PT` (1.5pt), and it
also refuses a measurement that is missing, unknown, or reported twice with different values. The
refusal goes through the same layout path as every other layout problem, so the approved plan is
unchanged and the source is revised and retried. The package checker recomposes the TeX byte for byte,
so it confirms the padding is present. It does not recompile, so it does not repeat the measurement.

**Measured.** On a synthetic table of a standard deviation, a standard error, a t statistic and a row
in words, the same TeX at v0.6's geometry (padding set to zero) measures 1.12pt between the standard
error and the t statistic, which the screen refuses. v0.7 measures 2.12pt there, and at least 2.0pt in
every row of a wide table that wraps and of the AD101 fixture's two real formula tables. In both
renderers each formula keeps one tagged Formula element with its alternative, in reading order.

**What this establishes, and what it does not.** The clearance is a geometric measure of boxes, not of
ink. It shows that adjacent formulas no longer crowd each other at the size the profile prints. It
does not judge legibility at other sizes, and it certifies no accessibility or readiness.
