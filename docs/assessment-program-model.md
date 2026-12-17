# Assessment Program kernel — curriculum-agent-v3

> The COURSE-PROGRAM Assessment Production workflow, authorized by mission
> CURR-ASSESSMENT-PROGRAM-PRODUCTION-V01-001 (Matt Hester, 2026-08-16). It is the
> assessment-side sibling of the Course Draft kernel one level up from the single-document path:
> an official syllabus in, ONE plain-language question out, every approved student-facing draft
> produced privately through the ESTABLISHED Assessment Draft path
> ([`assessment-draft-model.md`](assessment-draft-model.md)) as its governed child-document
> producer. It is ADDITIVE beside every existing Assessment Production path: the single-document
> draft-* commands are unchanged and remain the one-assessment path. The operator interface
> offers the three paths in this order — this whole-course path first, the one-assessment
> draft-* path second, the two earlier specialized paths last. RATIFIED STATUS: Matt Hester
> ratified this kernel in-session on 2026-08-18, so it IS the normal whole-course assessment
> workflow. Being offered first is still a presentation choice: nothing routes to it
> automatically — v3 has no natural-language intent router, and an operator selects the explicit
> program-* command deliberately. The ratification settles what the path IS; it did NOT
> authorize integration and did NOT itself authorize a real-course run. The synthetic fixtures'
> doctrine floors and depth roles are test inputs, not ratified real-course pedagogy.
>
> **Corrected 2026-09-08, refined 2026-09-09 — a real-course program HAS been run.** The sentence
> above formerly continued "NO real course program has been run: all evidence is synthetic". That was
> true when written and stopped being true on 2026-08-18, when the MATH 21003 Fall 2026 program was
> **separately approved in-session and produced**. The repository records this as a dated, attributed
> operational example — the first entry of the `real_course_runs` register (approval `apa-f26-math-21003-01-03e3d537`, produced 2026-08-18) in
> [`../migration/operational-migration-status.yml`](../migration/operational-migration-status.yml).
> **That record names a FIRST run; it is not a count.** Nothing in this repository is a run census,
> and establishing an exact total would mean inspecting private products, which no documentation here
> does. Producing drafts is also not reviewing them: assessment validity is deliberately not performed
> on this path and is recorded as a labelled absence, and review of every produced draft remains
> human-reserved.
> Decision basis (Matt Hester's recorded owner decision, decision_source
> explicit_decision_in_session, 2026-08-18):
> [`../decisions/assessment_production/assessment_program_kernel_v01.yml`](../decisions/assessment_production/assessment_program_kernel_v01.yml).
>
> READING THE IMMUTABLE RECORDS. Three governed records were written on 2026-08-16, BEFORE
> Matt decided, and each reserves ratification to him in its own creation-time provenance: the
> compact-quiz anatomy ("It is not a decision the owner has made"; "ratification for
> real-course use remains with him"), the exit-ticket anatomy ("ratification for real-course
> use remains with the owner"), and the 2026-08-16 standing epoch ("its ratification for
> real-course use remains with Matt"). Those sentences were TRUE WHEN RECORDED and are
> IMMUTABLE CREATION-TIME PROVENANCE, not current status: the 2026-08-18 owner decision
> discharges them, and all three artifacts are RATIFIED. They are left byte-preserved because
> a resolved plan binds each profile by `record_sha256` and the selector names the epoch by
> exact path AND digest, so editing a sentence inside one would create a different governed
> artifact under the same name and break its digest lineage. The decision record carries the
> closed `ratification_provenance` overlay that binds each record by path and SHA-256 and
> names the reservation it supersedes. Ratifying these artifacts for real-course use and
> AUTHORIZING A PARTICULAR REAL-COURSE RUN are different decisions: the first is made in that
> record, and the second is never made in advance — **each real-course run is authorized
> separately, and one such authorization was given and exercised on 2026-08-18** (see the dated
> correction below). Ratification authorizes no run by itself.

> **Current standing selection (2026-12-09).** A newly resolved program inherits the standing
> Assessment Draft epoch — since 2026-12-09 the tagged v0.3 PDF appearance for every child and the
> problem-set structure v0.7 for homework children (v0.6 from 2026-11-02) — records the exact epoch it
> measured, and
> threads that epoch into every derived child, so repointing the selector can never invalidate an
> approved program. See [`production-profiles.md`](production-profiles.md).

## 0. What is reused, and what this changed (stated accurately)

An earlier draft of this document called the single-document kernel "untouched". That was not
accurate, and the claim is corrected here. What is true:

- **Reused unchanged**: the established renderer and the whole draft lifecycle — closed
  XeLaTeX/Times composition, the no-install compile posture, rendered-text screening, layout
  evidence, per-compile scratch ownership, atomic staging and promotion, the per-approval
  hash-chained attempt history, and revision/rerender/recovery. The program orchestrator calls
  those seams; it does not reimplement or fork them.
- **Extended additively**: the single-document GRAMMAR and APPROVAL VOCABULARY. `DOCUMENT_FAMILIES`
  gained `exit_ticket` (fifth family); the approval contract and its checker went to 0.2.0 for the
  program-projection vocabulary (`program_authority`, `program_approval_projection`);
  `record_approval` gained one optional keyword argument; and the standing-default epoch machinery
  gained a closed historical-family recognition list so the three recorded epochs stay valid.
- **Unchanged on disk**: every historical epoch record, every v0.1/v0.2/v0.3 profile record, and
  the AP private-drafts core and synthetic review renderer with their fixtures.

Every extension above is additive: an ordinary single-document plan, approval, and package
validate and resolve exactly as they did before, which the Assessment Draft validator holds in
regression.

## 1. The division of labor

- **The syllabus determines the program.** The official syllabus — never the public site — is
  the assessment authority: which families exist, their weights, cadence, dates, and
  allowed-resource conditions.
- **The model interprets and authors** in the operating session: it derives the declared facts
  (each carrying verbatim evidence), expands them into the artifact inventory, and — after the
  human approves — authors each child's key-free content exactly as the single-document path
  always has.
- **Structured records govern** the program plan (`contract:assessment_program_plan`), the one
  approval (`contract:assessment_program_approval`), the derived child plans and approvals, and
  the produced package (`contract:assessment_program_package`).
- **The harness constrains, verifies, and accounts**: byte-binding, deterministic extraction,
  quote verification, calendar arithmetic, digest-bound child derivation, the projection
  invariant, per-child production through the established child path, and exact reconciliation.

## 2. Deterministic syllabus reading

The syllabus is bound by SHA-256 over its raw bytes, and READ deterministically: a PDF through
`pdftotext` (the same tool the kernel already trusts for rendered-text screening, found by
`scripts/_pdf_programs.py`: `CURRICULUM_AGENT_V3_PDFTOTEXT` if it is set, otherwise the first on PATH), anything else
as a strict UTF-8 decode. The extracted text is itself digest-bound into the resolved plan
(`syllabus.extraction.text_sha256`), and every later seam re-extracts and compares — a changed
tool or environment refuses as extraction drift rather than silently re-reading.

**Every declared assessment fact carries verbatim evidence.** Each declared family (name, weight,
cadence, dates, resources, drop policy) and the calendar's term boundaries and no-class
exceptions carry quotes verified whitespace-normalized against the extracted text; a fact the
syllabus does not actually say refuses by name. Weights must sum to exactly one hundred. The
calendar inside the quote-evidenced boundaries is ARITHMETIC — consecutive weeks, each start
exactly seven days on — so no other source can steer the expansion. One honest caveat for PDF
syllabi: extraction preserves typographic ligatures (an "ffi" may extract as one glyph), so
evidence quotes must be drawn from ligature-clean sentences; a quote that cannot be verified
refuses loudly rather than approximately.

## 3. The artifact inventory — complete, or refused

The declared families expand against the declared calendar into an explicit inventory. Every
artifact carries a disposition: **produce** (fully specified — coverage, expectations, balance,
resources, response, and any visible per-artifact structure selection), **hold** (with its
reason), or **defer** (with its reason). Every declared family either expands into artifacts or
carries an explicit no-artifacts note. Nothing is ever silently dropped — a family that expands
to nothing, an artifact in no disposition, or a manifest that does not reconcile refuses.

Each produce-disposition artifact derives ONE child Assessment Draft request plan through a pure
function, resolves it through the established child path (standing defaults from the recorded epoch;
any per-artifact anatomy selection a VISIBLE plan override), and binds the child's canonical
resolved-plan digest into the program plan. The one program approval therefore fixes every child
exactly at the moment the human decides. Since the 2026-08-20 standing-visual epoch, a newly
resolved program RECORDS the exact epoch it measured in its resolution block and threads that
epoch into every child resolution, so the program and its children always measure one epoch and
repointing the current-default selector can never invalidate an approved program; the produced
2026-08-18 program keeps its recorded two-field resolution shape, whose epoch is recovered from
its own bound children and corroborated against the closed pre-visual list.

Since the 2026-11-02 default epoch, a new program's children inherit the tagged v0.3
course-handout appearance unless a child has a visible appearance override (from 2026-09-07 until
then, tagged-v2), and its problem-set children inherit the structure v0.6; since the 2026-12-09
epoch they inherit v0.7, which also refuses two adjacent formulas in a formula table closer than
1.5pt (`validate_v3_assessment_program.py` APG-LIVE). The other four family
pairings and the ratified visual contract are unchanged. Under tagged v0.3 a child whose rendered
table passes the margin, or whose compiled document has any overfull line, refuses; under v0.6 a
problem-set child over its wording caps refuses. Re-planning a program request whose children were
never approved resolves under the new epoch, with new child identities. Production requires the profile's pinned toolchain
root through `--tex-toolchain-root`, and each semantic source declares `document_language` and
informative-figure alternatives. Previously resolved programs retain their own epoch and child
pins. Default selection supplies no plan approval, content-access authority, or accessibility
conformance claim.

## 4. One meaningful approval

`program-plan` emits a digest-scoped resolved program plan, ONE readable summary, and an unfilled
approval template. The summary leads with a concise plain-language account of the proposed
program, then enumerates — never condensed behind a count — every draft it would create (units,
topics, outcomes in full; length, emphasis, resources; where students write; structure, spacing,
and appearance in ordinary language; any deviation from the standing arrangement; the private
folder name), every held and deferred item with its reason, every assumption and open question,
the one private location and its draft-only reach, what the one decision covers (including the
standing child lifecycle: same-plan revision, rerender, and exact reconstruction), and what it
does not create or allow. It ends in exactly one question:

> Approve this Assessment program plan and create the private draft assessments?

**The summary stays readable by a CLOSED per-section budget** (corrected under mission
CURR-ASSESSMENT-PROGRAM-SUMMARY-READABILITY-V01-001; the flat `80 + artifact_count` bound it
replaces refused the first truthful visual-epoch course shape — 58 planned assessments, figures
in five families — at 155 lines against 138, and the only shape that fitted was a plan with no
figures at all). The budget is a structural prediction computed from the resolved plan and its
digest-bound children, never from the composed text: a fixed 36-line skeleton (title and counts,
the two table headers, the arrangements heading, the doctrine section's six fixed statements,
and the closing boundary sections with the one question), plus one line per declared family row
and one per planned assessment row, plus an explicit bounded allowance for each disclosure
section only when the plan carries it — its policy notes, its human-interpreted readings (plus
their four-line introduction), two lines per arranged family and one per visible override, its
per-piece deviations, the two-line standing figure-arrangement statement, one line per
figure-bearing family, one per DISTINCT figure-waiver reason (since 2026-12-12,
CURR-HARNESS-V1-AUDIT-FIX-001: waived assessments that share the same reason stand on one line,
each still named with its title and its own date as its inventory row names it, plus the section's
two-line heading; a reason used once reads exactly as before, and forty waivers sharing one
reason now cost three lines rather than forty-two, so a 46-draft course with 40 waivers fits the
ceiling; the waived-assessment count keeps its cap of 60), one per DISTINCT held or deferred reason
(since 2026-12-08, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001: items that share a disposition and a reason
stand on one line, each still named with its own date, because every one is already a row of the
inventory table; a reason used once reads exactly as before, and the synthetic visual-rich shape
fell from 155 lines to 149), one
per assumption and open question, one per doctrine waiver, and one warnings line. Every
allowance is capped (most caps restate the plan contract's own bounds; the rest close the lists
the contract leaves open), and the whole budget is clamped by an absolute 160-line ceiling that
no formula outcome may exceed — a plan whose governed allowances alone would overrun it refuses
BEFORE composition, so trimming discretionary prose or making families uniform is a plan
revision, never a silent cut. Because the prediction is exact, the seam enforces EQUALITY at
composition: a summary longer than its budget refuses as an overrun, and one SHORTER refuses as
a missing or structurally unaccounted disclosure, in those words. The composed text is then held
to the same census — each table is exactly its two header rows plus one EXACT row per declared family
or planned assessment — the whole expected row re-derived from the resolved plan through
the same closed display projections the composer uses and matched by multiset, so a
drifted share, cadence, date, family, title, disposition, or coverage cell refuses even
when its tokens still appear in another cell, and duplicate titles reconcile by count — and the override explanations, the standing
figure-arrangement statement, and the warnings line are counted exactly — so a priced disclosure
that goes missing, is substituted, or is duplicated — a hidden figure count, waiver, held
reason, assumption, interpreted reading, policy note, boundary section, or swapped table row —
refuses just as loudly as an overrun, even at an unchanged total line count. This is not a weakening
of the human approval surface: the old bound granted 80 free prose lines regardless of shape,
while the corrected core is 36 with every further line tied to one specific disclosed fact the
human must see — low-disclosure plans now bind TIGHTER than before (the synthetic full-term
zero-figure shape dropped from a 135-line bound to 123), and an honest visual-rich plan fits
only by disclosing, never by hiding. Historical resolved plans, approvals, and produced packages
are untouched: the model gates NEW summary composition at plan intake, nothing recomposes a
recorded summary, and a legacy-shaped summary re-measured under the gate still passes.

The composed summary REFUSES ITSELF if machine vocabulary, a record id, a digest, a second
question, or a missing coverage entry slips in. No user is shown YAML, profile ids, hashes,
ledgers, or commands. Since 2026-12-12, quoted syllabus passages printed after "from: " are the
course's words and are not screened as machinery; everything the tool composes still is. In plain
output, `program-plan` ends with "The prepared plan the next steps name: <path>", and
`program-approve` prints "The recorded approval: <path>". `program-approve` RECORDS an affirmative decision a named human already
made — it never decides, and a negative, unclear, or missing response writes nothing. The
approval binds the resolved plan by canonical digest AND filename, the summary the human read by
name AND byte digest, the one target root, and the `private_assessment_program_drafts` scope.

## 5. Child approvals are projections, never decisions

After the program approval, `program-produce` records ONE child approval per produced artifact
through the kernel's ordinary recording seam, extended additively (approval contract 0.2.0):

- the recorded question is the PROGRAM question — the question the human actually answered; the
  per-document question was never posed, and recording it as answered would fabricate a decision;
- the decision source is `program_approval_projection`, distinct from both direct approval and
  the hand-authored explicit-approval-file path, and it travels together with a closed
  `program_authority` block — the program approval by digest-scoped name and id, the program
  plan digest, the program summary the human ACTUALLY read by name and byte digest, and the one
  artifact id; one without the other refuses;
- the child's own summary binding names the DERIVED per-document summary, labeled plainly in the
  contract: derived, never shown;
- **the projection invariant is absolute** — a derived approval may authorize NOTHING that was
  not already fixed by canonical digest inside the approved program plan at the human-decision
  moment. The program approval and its bound summary are re-read fresh from disk before EVERY
  child act; a drifted child plan refuses as child-plan drift; a foreign or edited child
  approval refuses; a revoked program approval halts further projection and production, while
  already-recorded child approvals keep their own standing and are revoked individually — an
  asymmetry the contracts state rather than hide.

## 6. Production, failure recovery, and exact reconciliation

Under the program approval lock, children are produced in plan order through the established
child path — every hardening of the single-document path (byte-bound source re-measurement, closed
composition, no-install compiles, rendered-text screening, atomic staging and promotion,
per-approval hash-chained ledgers) applies per child unchanged. Child target roots are
`<target>/assessments/<artifact_id>`, each a private draft home under the kernel's own target
rules.

**A failed child ends the attempt honestly.** The failure is named in the hash-chained program
attempt history (`_state/assessment_program/approval_exercises/<approval_id>.yml`, in the
harness repository), completed children stand, and NO manifest is written. The next run resumes:
completed children are recognized idempotently, only the remainder is produced. An interrupted
run is settled from the disk state alone before any new attempt — produced when the complete
reconciled program state exists, failed otherwise — and a rerun after full success is
idempotent recognition, never a rebuild.

When every planned production is accounted for, the program writes its records under
`<target>/_state/assessment_program/`: the frozen approved plan and approval, the manifest, the
receipt (binding the manifest by digest), and the run report. **The reconciliation rule is exact
and two-fold**: planned == produced + held + deferred by count AND by identity, reasons on every
hold and deferral, every produced child bound by its plan digest, receipt bytes, and preview
bytes, and nothing unaccounted in the tree (`check:assessment_program_package`).

## 6. Retained course-level doctrine, reconciled

The course-level Assessment Production doctrine already existed and is **retained**. This kernel
reconciles with it rather than duplicating or superseding it: the projections feed the RETAINED
checkers their own record shapes, and those checkers do the judging.

| Retained check | Disposition | When it runs |
|---|---|---|
| `ap_assessment_ecology` | reused as-is | plan time, and again on remeasurement |
| `ap_deep_practice_intensity` | reused as-is | plan time, and again on remeasurement |
| `ap_coverage_binding` | reused as-is | plan time over the produce-disposition artifacts (since 2026-12-08), again on remeasurement, and package time over produced members |
| `ap_package_structure` | reused as-is | package time, over produced members |
| `ap_assessment_validity` | **deliberately not performed** | never — see below |

**The plan carries the human declarations**, and they are part of what the approval binds:
ecology mode and floors, one depth role per declared family, exam-support relationships,
substantive waivers, outcome-to-family coverage intentions with explicit orphans, and the
validity disposition. Anything mechanically knowable — course length, produced status, member
references, coverage status, package accounting — is **derived** from the governed calendar and
the approved inventory and may not be asserted, so a declaration can never disagree with what
the human approved. The projection may never add, remove, rename, merge, or redisposition an
artifact; the approved inventory is the sole universe.

**Gate order.** Plan time: the universe is derived, every artifact is stamped with its governed
occurrence, then ecology and deep-practice run — *before* the child packet directory exists, so a
program the doctrine refuses creates no file at all. The same validation runs again during world
remeasurement. Package time: coverage binding and package accounting run over the members
actually produced, while the incompleteness marker still stands and before any program record is
promoted, so a doctrine failure leaves an incomplete private program, safe to resume.

**The coverage binding is also measured before the approval** (2026-12-08,
CURR-GUIDE-V02-ASSESSMENT-HARDEN-001). Every artifact the inventory dispositions `produce` must be
produced for the package to stand, so whether each produced member will bind to a coverage entry of
its own family is decided by the plan. The plan-time gate runs the retained coverage checker over the
produce-disposition artifacts and refuses, before any child file is written, a coverage map that names
no outcome for a family with assessments to produce (the Spring 2027 v02 run stopped at the package
for exactly this, with 13 members of two families unbound). The plan-structure check, which
`program-approve` and the package check also run, refuses the same plan by name. Held and deferred
artifacts bind nothing and are never refused for it. The recorded plan-time evidence report keeps its
closed shape, so it still lists the coverage binding under package time.

**The cadence column names the weeks a cadence is limited to** (2026-12-08). A weekday cadence that
lists only some weeks reads, for example, "every Friday in weeks 1 to 4 and 6 to 15", so a skipped
week shows as a gap; it used to read "every Friday" and the weeks it left out appeared nowhere. A
biweekly cadence that does not start in week 1 names its start week ("every 2 weeks on Thursday from
week 3"). A cadence over every week reads as before (APG105).

**Validity is deliberately not performed.** The retained validity doctrine wants per-assessment
delivery, item sufficiency, stimulus semantics, and a rendered-semantic review — a reviewer
reading each finished assessment. This drafting path holds none of that and will not manufacture
it, so validity is declared `intentionally_absent` with a substantive rationale. That is a
labelled absence: **not** a pass, success, clean result, or completed validation. `required` and
`optional` refuse, because either would suppress the missing evidence rather than state it. The
absence is visible in the approval summary, the package evidence, the receipt, and the run
report.

**The evidence is recomputed, never trusted.** The manifest carries a closed doctrine-evidence
block; the independent package check re-derives every projection from the frozen plan and the
produced members and compares. Missing, malformed, fabricated, or drifted evidence refuses.

## 6b. Two readings of one produced tree

The program manifest is **immutable original-production evidence**. It records what each produced
child was at the moment the program completed, and it is never rewritten, refreshed, or
reinterpreted. Its page counts are HISTORICAL MEASUREMENTS of that moment, not a requirement that
a later child be the same size.

The one program approval also explicitly covers each child's standing lifecycle — same-plan
revision, same-plan rerender, and exact reconstruction of a lost child draft — so a produced child
may legitimately stop matching that record. Recognition already handles this: `produce_program`
settles such a package as produced and reports the changed children as `child_drift` rather than
unmaking the production, so a covered child act never wedges a history that admits exactly one
production. What was missing was a way for the independent check to say *which kind* of difference
it had found.

**Two readings therefore exist, and they answer different questions.**

| | Default reading | `--current-state` reading |
|---|---|---|
| Question | is this package still byte-for-byte what the manifest accounted for? | is this package, as it stands now, internally consistent with that original? |
| Used by | production, every pre-promotion call, the ordinary `--path` CLI | an operator who asks for it explicitly |
| A changed child receipt | a finding | accepted only with a verified same-plan chain to the manifest's original |
| Unexplained drift | refuses | refuses |

In the current-state reading everything else is applied unchanged — the closed inventory, the
frozen plan and approval, the projection, the manifest and receipt binding, the doctrine evidence,
the completion gate, and the FULL current child package validation. **Only the two comparisons
against the original child receipt and preview are reconciled.** A child is never accepted merely
because its own package check passes.

**One thing IS shared by both readings, and the earlier wording overstated it.** Saying the default
reading was left "untouched" was true of what it compares and false of how it reads. Both readings
now establish **containment before any filesystem access**: every path the check builds is proved
outward-in — the package root first, then each component in turn, each one tested before the next
is appended — so a symlink, junction or other reparse point in **any** ancestor is refused before
it is followed, and a manifest artifact id is judged against the established program artifact-id
grammar before a path is built from it. Nothing resolves a path and then declares the resolved
result safe, because that order follows the very redirect it is meant to refuse. The guard only
ever **refuses** a path that a previous version would have followed: it loosens no comparison,
weakens no snapshot rule, adds no authority, production or bypass mechanism, and leaves the
pre-promotion `allow_incomplete` and `records_override` semantics as they were. The public API is
**backward compatible, not byte-identical** — `validate_path` gained two keyword-only parameters
that default off, and the change above is a behavioural difference on an unsafe path, so an
existing caller is unaffected while a redirected one now refuses.

The refusal covers what a checker can actually observe from one process reading a tree it does not
lock. It is **not** a syscall-level guarantee and **not** protection against an adversary editing
the tree concurrently with the check.

**What a verified successor requires.** Walking `revision_of` from the standing receipt must reach
the exact receipt the manifest recorded, through byte-preserved archived receipts under **that same
child's** own `receipts/` directory. Full SHA-256 values decide everything; the archived filenames
and their twelve-character prefixes are locators only, and a locator disagreeing with the bytes it
names refuses. Every used receipt must recognise its schema, kernel version and runbook, record a
produced mode (a rerender writes no receipt), carry a positive non-boolean sequence that descends
by exactly one at each step, and agree with every other used receipt on the frozen child plan, the
recorded child approval, the assessment identity, and the governed target under the existing target
rule. The anchored original must corroborate the manifest's recorded preview digest, page count and
child plan digest. The original PDF's bytes are **not** archived by the lifecycle and are not
inspected: what is proved is that the receipt the manifest bound describes the same original
production the manifest recorded.

**What refuses.** A missing original or intermediate archive, mutated archived bytes, an
unreachable anchor, an ambiguous or mislocated candidate, a repeated reference, a forged sequence
value, a disagreeing plan, approval, identity or target, a link or path escape, and any malformed
archived record — including a scalar or sequence document, a duplicate key, an unhashable key, a
**mixed-type key at any depth** (a numeric or boolean key placed beside a receipt's ordinary
string keys is refused rather than ignored, at the top level and inside a nested mapping alike),
or invalid UTF-8 — are all controlled findings. A larger sequence or a non-empty `revision_of` is
never sufficient on its own. Traversal is bounded and contained: links and junctions refuse before
anything is read through them, no sibling child or private root is enumerated, and an over-long
chain stops rather than being followed. Missing evidence is reported as an evidence limit; it is
never silently classified as a verified successor, and nothing here fabricates or repairs a missing
archive.

**For previews**, the established child checker's distinction is preserved: a byte-reproducible
production still binds its preview exactly, while a non-reproducible one may legitimately have
different current bytes. An unchanged receipt beside a differing preview is reported as exactly
that — it is not relabelled a revision, and no claim is made that a rerender was historically
executed merely because the current evidence is consistent with one.

**The claim ceiling for this reading, stated exactly.** It is an INTERNAL EVIDENCE CHECK over local
records. It does not authenticate the external approval history, prove that any operation actually
ran, establish irreversible revocation, authorize another operation, or make the local records
tamper-proof; a consistently fabricated history is not excluded by hashes alone. It creates no
production, approval, grant, release or accessibility claim, and it writes nothing. Three things
stay distinct: the **original production evidence** the manifest holds, the **current internal
consistency** this reading measures, and the **human decision** about a changed assessment, which
is reserved and recorded nowhere here. The snapshot differences remain visible in its report even
when it passes, so a reader is never shown a clean line that hides a change.

## 6a. The completion gate — an atomic completion DECLARATION

Stated exactly, because the wording matters: this is **not whole-tree filesystem atomicity**, and
it does **not** promise that a failed run leaves no partial final target. A produced child draft
records its own home and may never be relocated (its receipt is sealed against the attempt
history, and both rerender and revision gate on that path), so the child location contract is
left untouched and a failed run **may leave real, individually governed child draft trees
standing privately** in their approved locations.

What IS guaranteed: **no partial program can validate, be recognized, or be reported as a
completed Assessment Program package.**

The ordering that delivers it:

1. An **owned incompleteness marker** is written before the first child act, binding the plan
   digest, the approval id, the target, and the records-staging location. If it cannot be
   created, **no child is produced**.
2. A **matching** marker resumes deterministically. A **foreign, malformed, drifted, link-backed,
   or uncorroborated** marker refuses without touching the target, and target content carrying
   neither a corroborated marker nor a corroborated completed package is **never adopted**.
3. The five program records are assembled in an **owned staging subtree**.
4. They are promoted by **one atomic rename** into `records/` only after every child exists, the
   inventory reconciles, and the whole package validates.
5. The **marker is removed last** — the single act that makes completion visible.
6. A terminal missing after that removal is **settled exactly once** from the completed evidence
   on disk.

While the marker stands, the package check refuses to call the program anything but an
**incomplete private program, safe to resume**, and recognition returns nothing — however
complete the bytes underneath already are.

## 7. The document families this planner can represent

Exit tickets (the dedicated `exit_ticket` family, added with this kernel), quizzes and exams
(one `quiz_exam` plan family with two recorded anatomies — the standing exam sitting and the
deliberate short-sitting `quiz_compact`, selectable only as a visible override), homework
problem sets, guided worksheets, projects with declared checkpoints (`analytic_project_brief`;
checkpoints the syllabus declares but does not specify are held or deferred with that reason,
never invented), and cumulative finals. Family identity is plan semantics the human approves;
anatomy records control structure and spacing only.

## 8. What does NOT exist

- **No key, solution, rubric, scoring, secure-variant, student-final, delivery, LMS,
  publication, or release path** — the approval's `grants_no_authority` block signs all of it
  false, and the child kernel's key-free discipline applies to every page.
- **No approval minting.** The harness records and refuses; a projection without its recorded
  program approval is refused at every seam.
- **No private-material reading.** Public sources plus newly authored key-free content only.
- **No program-level revision or rerender.** A material program change — the syllabus reading,
  a family, a weight, the calendar, the inventory, any child plan, a source, or the target —
  refuses as MATERIAL DRIFT and takes a re-derived plan and a FRESH approval, at a NEW target:
  same-target program succession is not implemented, and no path here deletes or overwrites a
  governed tree. Producing a held or deferred item later is likewise a new plan and a fresh
  approval, never a quiet continuation. Child revision and rerender remain available per child
  under each recorded child approval through the established draft-revise / draft-render seams,
  which never re-consult the program approval.

## 9. The claim ceiling

Approval attribution is policy-attributed, not cryptographic identity authentication. The
attempt histories are local single-operator evidence, not tamper-proof storage. A verified
extraction, a reconciled manifest, and a clean package check prove that the bounded path did
what its records say — never that the program is well-designed, that any assessment is
statistically correct, well-calibrated, fair, pedagogically suitable, or accessible. Reviewing
every draft, and every decision beyond it, stays with the human.

## 10. The guide planning export (2026-09-12, corrected at V01-002; integrated 2026-09-13; activated 2026-09-23)

Mission CURR-ASSESSMENT-GUIDE-METADATA-V01-001 added ONE Assessment Production-owned reader of
this kernel's records and nothing else: `program-guide-planning-export`
(`scripts/_assessment_program_guide_export.py`;
[`../contracts/assessment_production/assessment_program_guide_planning_export.yml`](../contracts/assessment_production/assessment_program_guide_planning_export.yml);
`check:assessment_program_guide_planning_export`). It writes, for one teaching week, the grammar
0.3.0 Weekly Instructor Guide assessment projection: the opaque artifact id, public label (the
artifact's title, screened), family, meeting placement, SOURCE-DECLARED SETTING, and PLANNED
duration (`expectations.student_time_minutes`, verbatim) of every produce-disposition artifact
the guide's canonical calendar places in that week, plus the provenance a verifier re-derives
against.

- **The normal entry is gated by the seam's own record (V01-002), and ACTIVE since 2026-09-23.**
  The producer contract is the seam's own lifecycle record. The CLI command and its `--verify`
  corroborate that record FIRST — before the program root, the plan, the approval, the summary,
  the schedule, or any output path is touched — and refuse `INACTIVE SEAM` wherever it does not
  corroborate. Until 2026-09-23 it read `lifecycle: proposed`, `activation.record: none recorded`,
  so real-input execution was unavailable. Matt Hester's owner activation of that date
  ([`../decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml`](../decisions/assessment_production/assessment_program_guide_planning_export_activation.2026-09-23.yml),
  schema `integration_seam_activation`) pins the contract's and the check's bytes at 0.3.0 and
  makes the command available for the ordinary Weekly Instructor Guide and Instructor Guide Program
  planning paths.
- **The synthetic evaluation path is isolated and structural (V01-002).** In-process only
  (`evaluate_export_synthetic`, `verify_export_synthetic`; no CLI reaches it), it admits a
  program only when the resolved plan's bound `syllabus.status` is `syllabus_like` — the status
  `program-plan` refuses to resolve, so a resolved and approved plan carrying it can only have
  been built through this kernel's in-process `synthetic_fixture_scope`. The check is made on
  allowlisted read 1 alone, before reads 2..4 and before any write; a program that binds an
  official syllabus refuses there whatever its names, dates, or paths look like. Its records
  carry `execution_scope: synthetic_evaluation`, which the weekly kernel's ordinary path refuses.
- **The setting is declared, never inferred (V01-002).** A family MAY declare `setting: {value:
  in_class | out_of_class, evidence}`; the quote is verified against the bound syllabus text like
  a weight or a cadence (`SYLLABUS EVIDENCE MISMATCH` otherwise) and the approval summary shows
  each declared setting with its passage under "Where graded work happens". A family that
  declares none exports as `undeclared`. An in-class sitting must fall on a class meeting (a
  no-class day or a non-meeting day is a `CALENDAR CONFLICT`); out-of-class work on a declared
  no-class day is `unscheduled`; an undeclared entry on a no-class day still refuses.
  **The setting is declared per FAMILY, not per artifact** (recorded at V01-003, documentation
  only): the grammar carries one `setting` on the family declaration and none on an artifact,
  so a family whose occurrences are sat in class some weeks and completed outside class in
  others cannot be declared truthfully either way — it can only be left undeclared, in which
  case every occurrence exports as `undeclared`, no class time is set aside for any of them,
  and the guide names each as undeclared and assumes nothing. A per-artifact setting is a
  grammar change that no mission has authorized.
- **Verification is byte-exact (V01-002).** `serialize_export_bytes` yields the one byte form
  (UTF-8, LF); a standing export is read as raw bytes, hashed as read, decoded strictly,
  re-derived, and compared bytes-to-bytes — an LF-to-CRLF conversion, an edit, or a non-UTF-8
  byte refuses `EXPORT DRIFT`, and the reported digest is always the digest of the bytes read.
  Re-running the export over a standing file is byte-exact scoped recognition.

- **One supported source.** A resolved program plan under a recorded approval — verified
  through the plan checker, the digest scope in the plan's own filename, and the kernel's own
  `_program_approval_problems` seam, exactly as `program-produce` verifies it. A request plan,
  a child plan, a produced package, a manifest, or a receipt is not a source, and a PRODUCED
  program is not required: nothing in the export states that a PDF exists or that a duration
  was measured.
- **Four reads and nothing else.** The named resolved plan, its approval, the bound summary,
  and the guide's schedule calendar. The dedicated validator intercepts every file-open and
  directory-enumeration primitive during a real export over a program root planted with the
  committed forbidden-file sentinels and asserts the read set.
- **Teaching week from the calendar and the date.** This kernel's calendar is arithmetic — a
  fall-break week still occupies a week number — while the guide's schedule numbers teaching
  weeks and may skip it. The exporter never uses `occurrence.week`: placement is resolved from
  the occurrence DATE against the schedule; a sitting on a day the schedule declares no class is
  a `CALENDAR CONFLICT` and refuses; a date inside no declared week is reported as a gap; no date
  is moved. The validator's fall-break case exports this kernel's calendar week 5 as the
  schedule's teaching week 4.
- **Re-derivable.** `--verify` recomposes the export from the same four inputs and requires
  byte equality; a drifted plan, a substituted approval, a changed calendar, or an edited export
  refuses (`EXPORT DRIFT`, `STALE OR SUBSTITUTED SOURCE`). Since 2026-12-12, `--verify <note>`
  takes only the note, `--plan`, `--input-root` and `--schedule`, and reads the week from the note
  itself; `--week`, `--out-dir` and `--produced-by` are required only when writing a note, and a
  write that lacks one is a usage error naming it.
- **What it is not.** Not a production step, not an approval, not a change to any program
  record, not a real-course action: the activation made the command available, and each real
  program's export is still an operator's deliberate run over a program a named human approved
  (none has run on a real program). Held and deferred artifacts are reported on the result and
  never exported.

The consumer side — how a guide plan binds the export and turns the planned durations into
checkable per-meeting time plans — is the weekly kernel's
([`weekly-instructor-guide-model.md`](weekly-instructor-guide-model.md) §4). Since
CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 (accepted with its V01-002 corrective on 2026-09-23)
the Instructor Guide Program can also carry a week's allocations into its weekly children, which
bind the export exactly as a standalone guide does
([`instructor-guide-program-model.md`](instructor-guide-program-model.md) §13). Until the producer
seam's owner activation of 2026-09-23 either consumer could consume an export only through the
in-process synthetic evaluation seam; since then both admit an ORDINARY export on their ordinary
paths, and a synthetic evaluation export still enters only in process. That mission changed
neither this kernel nor the exporter.

**One line:** an official syllabus becomes a governed program; a human answers one plain-language
question; the model authors each child's key-free content; the established renderer composes,
compiles, screens, and stages every approved private draft; and the program accounts for the
whole plan exactly — produced, held, and deferred — with nothing anywhere able to produce answer
material, touch a course surface, or publish a thing.

> **Visual-stimulus successor (ratified 2026-08-19; STANDING since the 2026-08-20 epoch).**
> Every newly resolved program binds the proposal and the owner activation by exact path
> and digest — inherited from the standing epoch when the program declares none, refused
> on any null, empty, or replaced declaration — judged per produce artifact and copied
> verbatim into every derived child, with the standing arrangement and every figure and
> waiver disclosed in the one program summary; historical programs are untouched. See
> [`assessment-visual-stimulus-model.md`](assessment-visual-stimulus-model.md).
