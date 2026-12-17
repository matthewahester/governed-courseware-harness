# Studio Authoring Bridge: integration status note (R7 source set)

Recorded 2026-09-12 under mission GCS-M3A-R7-INTEGRATION-001, revision 1, and corrected the same
day under its continuation GCS-M3A-R7-INTEGRATION-001-R1, revision 1, to accompany the
integration of the approved bridge R7 source set into this repository. This note is a status
record. It authorizes nothing, activates nothing, and certifies nothing.

## What was integrated

The fourteen files of the bridge candidate that Matt approved on 2026-09-12 ("approved", recorded
by Codex in the Governed Courseware Studio product at `evidence/m3a-r7-disposition/DISPOSITION.md`
after Codex's independent review in `CODEX_REVIEW.md`):

- `scripts/_studio_authoring_bridge.py` (implementation **0.7.0** as integrated, **0.8.0** since the
  production preparation below), `scripts/_studio_authoring_state.py`,
  `scripts/studio_authoring_bridge.py` (the one-request-per-process transport),
  `scripts/validate_studio_authoring_bridge.py` (the checker, SAB00-SAB45 as integrated, SAB00-SAB54 since);
- `contracts/integration/studio_authoring_bridge.yml` (record **0.7.0** and `protocol.implementation_version`
  **0.7.0** as integrated, both **0.8.0** since; protocol identity
  `curriculum-agent-studio-authoring-bridge/v0.1`, frozen);
- `checks/integration/studio_authoring_bridge.yml` (record **0.8.0** as integrated, **0.9.0** since);
- `docs/studio-authoring-bridge-model.md` (candidate v0.7);
- the seven wholly synthetic evaluation inputs under `examples/studio_authoring_bridge/`.

Their bytes are exactly the reviewed bytes. The approved source manifest is the product's
`evidence/m3a-r7/records/R7_CANDIDATE_MANIFEST.json`, SHA-256
`11d20dba96a2d9be214b28e9ec77b8ec85e3e3ff257fb6441f2bcaefd4bfad5c` (fourteen sources; its 66
synthetic runtime records are NOT integrated and remain in the R7 worktree). The bridge module's
own SHA-256 is `35ae9cdc53ac32bd5fbd8ef8a89a7f8994dfd6fa369d4ee0441133877de94877`. The R7 return
manifest is `evidence/m3a-r7/RETURN_FILE_MANIFEST.txt`, SHA-256
`5ae0d484dbf33af0785c5756522aa16dae1cfa197f523b83ca8c80479b09c7da`. The exact-path `.gitattributes`
block added with this note keeps those bytes unconverted through Git storage and checkout; that is a
representation policy, not a runtime guarantee.

## What the authority fields say, unchanged

`contracts/integration/studio_authoring_bridge.yml` is integrated with **`activation: inactive`**,
**`lifecycle: proposed`** and **`status: candidate`** exactly as reviewed. The normal production
entry therefore still refuses `contract_inactive` before any read, kernel call or process; the only
positive execution path remains the explicitly isolated synthetic evaluation. Activation is a
separate human disposition that this integration neither makes nor implies, and no activation
record exists or is invented here. Installation of any Studio build, live model turns, real-course
use, source transmission, and release are likewise separate decisions.

## What the approval rests on, and its limits

R7 corrected the R6 history reader so that the parsed attempt-history events and the reported
`historySha256` derive from one raw-byte snapshot with the handle closed before parsing (Codex's
finding C1), made the render-sequence fence's wording accurate ("started", not "settled"; F1), and
made the implementation, contract and protocol versions coherent (F3). The candidate's full checker
ran on this repository's base commit under the 2026-09-10 standing Course Draft defaults through the
real transport and the real, unchanged kernel: 46 distinct cases (SAB00-SAB45), 53 executions, zero
errors, every partition under its cap. That evidence is retained in the product's `evidence/m3a-r7/`
and was not rerun for this integration, whose source bytes, base and relevant defaults are unchanged.

Limits recorded with the approval: the C1 regression interposes the replacement deterministically at
the reader's program points and does not measure the race under real scheduling; the Windows
replacement-at-parse evidence applies to the recorded platform and promises no collision-free
operation (F2 remains an unmeasured concern, narrowed by the shorter open interval); the render
digest change across bases is an inference consistent with the presentation default, not an
isolated experiment; and the plan record's embedded planning timestamp is wrong (the additive
erratum in `evidence/m3a-r7-disposition/EVIDENCE_CORRECTION.md` states the narrower evidence).
Nothing here is a pedagogical, rights, accessibility, real-course or live-model finding.

**Deferred, unchanged by R7 and by this integration:** F4 (a refused re-render leaves the job
record's `render` entry as its start marker) and F5 (the kernel's stdout is decoded with the
platform default encoding). Both are separately scoped follow-ups.

## The separate Studio component

The Governed Courseware Studio is a separate product with its own approved identity: the R6
package `artifacts/governed-courseware-studio-0.1.0-m3a-r6.vsix`, SHA-256
`8bde976e4d38208793e26fb4545d1852136e9f280022eb9d0e2196cf26c77c0d`, approved for its reviewed
offline synthetic behaviour and not installed (the installed build remains M2D). Its protocol
boundary is unchanged by R7. No Studio rebuild, package or installation is part of this integration.

## Reading the candidate documents' own wording

The integrated `docs/studio-authoring-bridge-model.md` and the checker describe the candidate as
"unreviewed, unaccepted, unintegrated" or "parked". That wording was accurate at delivery time and
is preserved deliberately: those files are the reviewed bytes and are not rewritten to describe
later events. The later state is described by the human disposition
(`evidence/m3a-r7-disposition/`), which records that the source set was approved, and by the
integration returns in the Studio product: `evidence/m3a-r7-integration/` records the first
integration attempt (GCS-M3A-R7-INTEGRATION-001), which staged this source set and stopped before
commit because the bootstrap validator requires provenance and foundation-registry entries that the
original packet omitted; `evidence/m3a-r7-integration-r1/` records the continuation
(GCS-M3A-R7-INTEGRATION-001-R1) that added exactly those entries, and its actual outcome. A candidate
that is staged or committed on the integration branch is not integrated until that continuation
return verifies the fast-forward into canonical main; throughout, `activation: inactive`,
`lifecycle: proposed` and `status: candidate` remain unchanged. Where those documents and this note
differ about state, the later record describes the later state.

## The production preparation (CURR-STUDIO-BRIDGE-PRODUCTION-V01-001, 2026-10-23 and 24)

Recorded under that mission's Part A, on Matt's activation plan (AC5) and its addenda 01 and 02 (B1 to B6).
It changes the bridge, not its authority: the contract's own lines stay `activation: inactive`,
`lifecycle: proposed`, `status: candidate` and `source_use.status: proposed_and_inactive`.

- **What changed.** One person approves and re-affirms a production job; a job keeps the
  authorization kind it was created with; `capabilities` reports the contract's own state; a first
  draft goes only where the kernel will make it (the bridge calls the kernel's own `resolve_target`
  early, then refuses a folder that already exists); and activation is tied, by the check,
  to one owner decision record in the gateway precedent's form, whose template is
  `examples/studio_authoring_bridge/activation_record.template.yml`. The model document's sections 5a,
  5b and 7h describe each. The checker gained SAB46 to SAB54, and SAB01 and SAB02 now state their rule
  for both states.
- **Versions.** The implementation, the contract record and its `protocol.implementation_version`
  moved to 0.8.0, and the check record to 0.9.0; the protocol identity is unchanged. Part C moves the
  contract record to 0.9.0 with its activation lines.
- **The R7 identities above are history.** Five of the fourteen files changed their bytes (the engine
  module, the checker, the contract, the check record and the model document), and one fixture was
  added. The exact-path `.gitattributes` block still stores each file's committed bytes unconverted;
  it is a representation policy, not a claim that the bytes are R7's.
- **Finding F5.** Measured by SAB52 with a non-ASCII course title. The kernel's standard output held
  only ASCII bytes, because its JSON escapes every non-ASCII character, so the platform's default
  decoding (cp1252 on the test machine) and strict UTF-8 read it alike, and the title came back
  intact through the kernel's resolved plan, summary and approval record. The case passed without a
  change, so the bridge's decoding was left as it is. Finding F4 remains deferred.
- **Not done here.** No activation, no decision record, and no Studio change. The merge into canonical
  and the activation are Matt's own later decisions.

## The activation, and the syllabus start (2026-10-24 and 25)

- **Activated, 2026-10-24.** Matt's decision "Bridge activation: I activate route A for my own use"
  (`decisions/integration/studio_authoring_bridge_activation.2026-10-24.yml`, commit `6bb3266`) activated
  contract 0.9.0 and check 0.9.0 for route A, and the installed Studio runs its own sealed engine of
  that commit.
- **The syllabus start, 0.10.0 (CURR-STUDIO-SYLLABUS-START-V01-001, Part A).** Six operations take a job from
  a syllabus file to a plan request (the model document's section 7i): conversion in v3 (Matt's S1),
  the reading's consent, its reservation, the reading recorded as an offering record the offering
  kernel has checked, the instructor's answers, and the plan request. The offering record gains grammar
  0.3.0 (converted text as the evidence text, CF5; proposals and their dispositions, CF3), and
  `authoring_cli.py offering-plan-request` its structured `blockers`. The contract and check move to
  0.10.0, and the contract returns to its inactive form; the 2026-10-24 record stays, byte for byte,
  as the contract's `activation_history`, which the check reads as history (Matt's S2; the model
  document's section 5b). Canonical's bridge therefore reads inactive from the merge of this change
  until Matt activates the new version, as 0.11.0, after the review of RC1 to RC7 across the syllabus
  start's two halves (RA5). The installed Studio is not affected: it runs its own sealed engine.
- **Versions.** The contract and the check record are 0.10.0, `protocol.implementation_version` and the
  module's `IMPLEMENTATION_VERSION` 0.10.0; the protocol identity stays v0.1, because the envelope and
  the refusal codes are unchanged.

## The second activation, and the three steps' v3 half (2026-10-27 and 28)

- **Activated, 2026-10-27.** Matt's decision "Syllabus start activation: I activate the syllabus reading and the new
  bridge contract for my own use on route A" (`decisions/integration/studio_authoring_bridge_activation.2026-10-27.yml`,
  commit `11404cf`) activated contract 0.11.0 and check 0.11.0 for route A, the syllabus start included, and the
  installed Studio runs its own sealed engine of that commit.
- **The PDF stand-ins and the refused character, 0.12.0 (CURR-STUDIO-THREE-STEPS-V01-001, Part A, on Matt's "Three
  steps v3 mission: T1–T5 as recommended, go, subagent approved").** In `prepare_syllabus`, for a PDF only, each U+0088
  is read as U+2022 and each U+200B removed before the 64 KiB bound and the screens, counted in the conversion record
  (`pdf_stand_ins`), returned (`pdfStandIns`), projected by `job_status` and carried into the offering record, whose
  contract moves to 0.4.0 to admit the entry as optional; a character screen's refusal names its first refused
  character's code point and count (the model document's section 7j). The screens themselves are unchanged. In the
  same mission the Course Draft kernel's revise and render moves clear Drive's ReadOnly attribute on the root they move
  (`docs/course-draft-model.md`), which the bridge reaches through `revise` and `render` unchanged.
- **The activation's history.** The 2026-10-27 record joins the 2026-10-24 record in the contract's
  `activation_history`, byte for byte, and the contract returns to its inactive form, so canonical's bridge reads
  inactive from the merge of this change until Matt activates 0.12.0 in his own words (its Part C, after the review of
  the Studio's half). The installed Studio is not affected: it runs its own sealed engine.
- **Versions.** The contract and the check record are 0.12.0, `protocol.implementation_version` and the module's
  `IMPLEMENTATION_VERSION` 0.12.0, and the activation keeps 0.12.0; the protocol identity stays v0.1.

## The third activation, and route C's v3 half (2026-10-30 and 2026-11-04)

- **Activated, 2026-10-30.** Matt's decision "Three steps activation: I activate the bridge contract 0.12.0 for my own
  use on route A" (`decisions/integration/studio_authoring_bridge_activation.2026-10-30.yml`, commit `2ff96ba`)
  activated contract 0.12.0 and check 0.12.0 for route A, the syllabus start with the PDF stand-ins included, and the
  installed Studio runs its own sealed engine of that commit.
- **Routes A and C, 0.13.0 (CURR-STUDIO-ROUTE-C-V01-001, Part A, on Matt's "Route C v3 mission: VC1–VC6 as
  recommended, go, subagent approved").** Under amendment 2 to the source-use posture (route C, CA1 to CA8), the
  contract admits routes A and C for drafting and the syllabus reading, for the decision maker in the installed Studio
  (the model document's section 7k): the reading's consent takes route C with the connection's identity as its
  setting and refuses any other route, or a setting that does not belong to its route; `capabilities` names the
  admitted routes (`contract.routes` and `reading.routes`, in place of `reading.route`). Drafting's route is unchanged:
  the Studio's serialized route, bound into the permit unparsed.
- **The activation's history.** The 2026-10-30 record joins the 2026-10-24 and 2026-10-27 records in the contract's
  `activation_history`, byte for byte, and the contract returns to its inactive form, so canonical's bridge reads
  inactive from the merge of this change until Matt activates 0.13.0 for routes A and C in his own words (its Part C,
  after the review of the Studio's half). The installed Studio is not affected: it runs its own sealed engine.
- **Versions.** The contract and the check record are 0.13.0, `protocol.implementation_version` and the module's
  `IMPLEMENTATION_VERSION` 0.13.0, and the activation keeps 0.13.0; the protocol identity stays v0.1, because the
  envelope and the refusal codes are unchanged.

## The fourth activation, and each installation's own owner (2026-11-06 and 2026-12-02)

- **Activated, 2026-11-06.** Matt's decision "Route C activation: I activate the bridge contract 0.13.0 for my own use on
  routes A and C" (`decisions/integration/studio_authoring_bridge_activation.2026-11-06.yml`, commit `7200414`)
  activated contract 0.13.0 and check 0.13.0 for routes A and C, for his own use, and the installed Studio runs its own
  sealed engine of that commit.
- **Each installation's own owner, 0.14.0 (GCS-REL-G1, on Matt's D13 of 2026-12-01, "D13: amend activation scope to each
  installation's own owner via G1", and his go of 2026-12-02).** Amendment 3 to the source-use posture
  (`source_use.users: installation_owner_only`) admits each installation's own owner in place of the decision maker
  alone: each owner drafts in their own installed Studio, on routes A and C only (route A through their own Claude Code
  sign-in, route C through their own model connections), and has their own syllabi read (the model document's section
  7l). Route B, the web site, use of an installation by anyone other than its owner, real-course runs for anyone else,
  other people's syllabi, each job's own approval, every source-rights and licence determination, and publication,
  deployment, LMS action, release and certification stay reserved. The bridge's run-time behaviour is unchanged. The
  check holds a current record's `users` to the new value and refuses the old value, a missing value, any other value,
  a surface that names the web site and route B, each by its own code (SAB85 to SAB89).
- **The activation's history.** The 2026-11-06 record joins the 2026-10-24, 2026-10-27 and 2026-10-30 records in the
  contract's `activation_history`, byte for byte, and the contract returns to its inactive form, so the bridge reads
  inactive on this change until Matt activates 0.14.0 in his own words. The installed Studio is not affected: it runs
  its own sealed engine.
- **Versions.** The contract and the check record are 0.14.0, `protocol.implementation_version` and the module's
  `IMPLEMENTATION_VERSION` 0.14.0, and the activation keeps 0.14.0; the protocol identity stays v0.1, because the
  envelope and the refusal codes are unchanged.

## The fifth activation, and routes A, B and C in the standalone local Studio (2026-12-02 and 2026-12-05)

- **Activated, 2026-12-02.** Matt's decision "G1 activation (2026-12-02): I activate the bridge contract 0.14.0 for
  each installation's own owner on routes A and C." (`decisions/integration/studio_authoring_bridge_activation.2026-12-02.yml`,
  commit `1b21e4c`) activated contract 0.14.0 and check 0.14.0 for routes A and C, for each installation's own owner
  in the installed Studio. The Studio runs its own sealed engine, which carries 0.14.0.
- **Routes A, B and C in the standalone local Studio, 0.15.0 (GCS-REL-G1B, on Matt's Gate 3 of 2026-12-05, "Harness
  bridge contract 0.15.0 (G1b): Widen scope for users: installation_owner_only on surface:
  standalone_local_governed_courseware_studio across three routes", and his go of the same day).** Amendment 4 to the
  source-use posture admits, for each installation's own owner in their own standalone local Studio, route A (their
  own local official command-line subscription, Claude Code or Codex CLI), route B (their own key for a cloud HTTPS
  API) and route C (their own OpenAI-compatible server at a loopback address) (the model document's section 7m). A
  hosted or multi-user web service, any model permission beyond routes A, B and C, use of an installation by anyone
  other than its owner, real-course runs for anyone else, other people's syllabi, each job's own approvals, every
  source-rights and license determination, and publication, deployment, LMS action, release and certification stay
  reserved. At run time the bridge admits route B, whose consent setting is exactly the API connection's identity
  (`api:<16 hex>@<12 hex>`), refuses a route A setting that begins with `api:` as it refuses one that begins with
  `endpoint:` (in any letter case since commit A2, GCS-REL-G1B-B), refuses any other route by the rule
  `routes_a_and_b_and_c_only`, and gives routes A and B their own consent words; since commit A2, its `activated`
  sentence names routes A, B and C for each installation's own owner in the standalone local Studio, and
  `capabilities` reports the contract's own `source_use.surface` as `contract.surface` ("unknown" when it cannot be
  read). Nothing else changes, and it still calls no model and opens no connection. Each route's transport, the key's
  handling and the command-line checks are the Studio's. The check holds a current record to routes `[A, B, C]`, the
  owner and the standalone local Studio, and refuses each departure by its own code (SAB91 to SAB98); commit A2's
  three changes are held by SAB84, SAB99 and SAB100.
- **The activation's history.** The 2026-12-02 record joins the 2026-10-24, 2026-10-27, 2026-10-30 and 2026-11-06
  records in the contract's `activation_history`, byte for byte, and the contract returns to its inactive form, so the
  bridge reads inactive on this change until Matt activates 0.15.0 with his own activation sentence, after his
  review. The Studio is not affected: it runs its own sealed engine, which carries 0.14.0.
- **Versions.** The contract and the check record are 0.15.0, `protocol.implementation_version` and the module's
  `IMPLEMENTATION_VERSION` 0.15.0, and the activation keeps 0.15.0; the protocol identity stays v0.1, because the
  envelope and the refusal codes are unchanged.

## The sixth activation (2026-12-05)

- **Activated, 2026-12-05.** Matt's decision "G1b activation (2026-12-05): I activate the bridge contract 0.15.0 for
  each installation's own owner in the standalone local Studio on routes A, B and C."
  (`decisions/integration/studio_authoring_bridge_activation.2026-12-05.yml`, GCS-REL-G1B-B's commit B) activates
  contract 0.15.0 and check 0.15.0, as they stand after commit A2, for routes A, B and C, for each installation's own
  owner in the standalone local Studio. The 2026-12-02 record stays in the history. The Studio runs its own sealed
  engine, which carries 0.14.0, until a Studio package carries a later commit.

## Four more workflows beside the Course Draft, 0.16.0 (2026-12-07, Wave 1, commit A)

- **What 0.16.0 adds (Matt's mission of 2026-12-07, Wave 1, commit A, inactive).** Four workflows beside the Course
  Draft, each driving its UNCHANGED kernel through that kernel's own command-line entry under the bridge's own
  discipline (the model document's section 7n): `assessment_draft` (`scripts/_assessment_draft.py`),
  `assessment_program` (`scripts/_assessment_program.py`), `weekly_instructor_guide`
  (`scripts/_weekly_instructor_guide.py`) and `instructor_guide_program` (`scripts/_instructor_guide_program.py`),
  with thirty-two operations between them. Their handlers live in two sibling modules,
  `scripts/_studio_assessment_bridge.py` and `scripts/_studio_guide_bridge.py`, over one shared engine,
  `scripts/_studio_workflow_core.py`; `scripts/_studio_authoring_bridge.py` imports them and hands each workflow
  operation to its handler only after its own activation boundary, authorization and kind binding. The three new
  modules are under `scripts/`, so the engine export carries them, and `migration/provenance.v3.yml` lists them.
- **What each workflow holds to.** A bounded source-use permit, an affirmative decision bound to one complete scope
  and recorded by the kernel's own recorder, the allowance spent at reservation, staged content screened and written
  once, a settlement fence, and its own job ledger under `_state/studio_authoring_bridge/workflows/<workflow>/jobs/`.
  The assessment surface is key-free (no bank, key, rubric, solution or other private material, in a plan, a staged
  source or a source path), and a tagged appearance is produced only with the tagged toolchain root the request names,
  never by a silent fallback to an untagged profile. The guide surface never points at an assessment path or overlaps
  an assessment destination, and a guide program holds `no_binder: true`. A toolchain path is named only in the
  request on stdin and is never reported back; `capabilities` reports the workflows, their closed operations, their
  deadline groups (30 seconds for an operation that runs no kernel, 300 seconds for one that runs a kernel or a
  compiler), the limits and yes-or-no
  toolchain flags with no path. A result carries no drafted content, no stderr and no path outside the caller's own
  declared roots, and a kernel's success is structural completeness, not acceptance.
- **What stays as it was.** The sixteen Course Draft operations, their records and their ledger, except that each now
  refuses `job_conflict` for a job id another workflow's ledger holds; the source-use posture (routes A, B and C, for
  each installation's own owner, in the standalone local Studio); the envelope and the refusal codes; and the
  interpreter's network audit hook. The bridge still calls no model and opens no connection.
- **The activation's history.** The 2026-12-05 record joins the 2026-10-24, 2026-10-27, 2026-10-30, 2026-11-06 and
  2026-12-02 records in the contract's `activation_history`, byte for byte, and the contract returns to its inactive
  form, so the bridge reads inactive on this change until Matt activates 0.16.0 with his own activation sentence,
  after his review. The Studio is not affected: it runs its own sealed engine, which carries 0.14.0.
- **Commit A2: amendment 5 and the workflows scope (Matt's answers of 2026-12-07 to commit A's questions).** The
  contract states amendment 5 to the source-use posture (`source_use.workflows`, `workflows_scope`,
  `workflows_basis`): the five workflows, on routes A, B and C, for each installation's own owner in the standalone
  local Studio, from public or instructor-selected course sources only, with private assessment banks, answer keys,
  rubrics and student records excluded. The check's `SCOPE_FORM` gains `workflows`, exactly the five in order, and a
  current record with any other value is refused `ACT-SCOPE-WORKFLOWS` (SAB111); the template carries the five. The
  active sentence also names the five workflows and amendment 5's sources; nothing else changes at run time. Figure
  attachments for the Assessment Draft stay out of Wave 1, a later additive item. The contract stays inactive.
- **Checks.** SAB101 to SAB110 prove the four workflows through the real transport and the real kernels in synthetic
  worlds outside this repository; SAB65, SAB78, SAB83, SAB90, SAB91 and SAB98 expect 0.16.0 and the six-entry history,
  and SAB18 admits the three new modules.
- **Versions.** The contract and the check record are 0.16.0, `protocol.implementation_version` and the module's
  `IMPLEMENTATION_VERSION` 0.16.0, and the activation keeps 0.16.0; the protocol identity stays v0.1, because the
  envelope and the refusal codes are unchanged.

## The seventh activation (2026-12-07)

- **Activated, 2026-12-07.** Matt's decision "Bridge 0.16.0 activation (2026-12-07): I activate the bridge contract 0.16.0 (source-use amendment 5) for each installation's own owner in the standalone local Studio on routes A, B and C across Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program."
  (`decisions/integration/studio_authoring_bridge_activation.2026-12-07.yml`, Wave 1's commit B) activates contract
  0.16.0 and check 0.16.0, as they stand after commit A2, for routes A, B and C, for each installation's own owner in
  the standalone local Studio, across the five workflows amendment 5 names. The 2026-12-05 record stays in the
  history. The Studio runs its own sealed engine, which carries 0.14.0, until a Studio package carries a later commit.
