# The Studio Authoring Bridge (candidate v0.7)

**Current status (2026-12-07, Studio Authoring Bridge 0.16.0, Wave 1, commit B).** The contract is at version
0.16.0, which adds four workflows beside the Course Draft, each driving its unchanged kernel under the same discipline
(section 7n): the Assessment Draft and the Assessment Program (key-free private assessment drafts and their local
previews) and the Weekly Instructor Guide and the Instructor Guide Program (private instructor guides and their clean
PDFs). Since commit A2 it states amendment 5 to the source-use posture (`source_use.workflows`: the five workflows,
from public or instructor-selected course sources only), which a current activation record's `scope.workflows` must
name exactly. It keeps the sixteen Course Draft operations and amendment 4's source-use posture as they were at 0.15.0
(section 7m): routes A, B and C, for each installation's own owner (`source_use.users: installation_owner_only`), in
that owner's standalone local Governed Courseware Studio (`source_use.surface:
standalone_local_governed_courseware_studio`). It is **active for routes A, B and C, for each installation's own
owner in the standalone local Studio, across the five workflows**: `activation: active`, `lifecycle: active`,
`status: active`, `source_use.status: accepted_for_routes_a_b_and_c`, at version 0.16.0, which it keeps, by
Matthew's own decision of 2026-12-07, "Bridge 0.16.0 activation (2026-12-07): I activate the bridge contract 0.16.0 (source-use amendment 5) for each installation's own owner in the standalone local Studio on routes A, B and C across Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program.", recorded in
`decisions/integration/studio_authoring_bridge_activation.2026-12-07.yml` (section 5b). He gave it after his review
and acceptance of Wave 1's commit A, and it activates the contract and check as they stand after commit A2 (section
7n), which he ordered with it. His activations of 2026-10-24 (version
0.9.0), 2026-10-27 (version 0.11.0, the syllabus start of section 7i, which version 0.10.0 added with the mission's
addenda 01 and 02), 2026-10-30 (version 0.12.0, the PDF stand-ins of section 7j), 2026-11-06 (version 0.13.0, routes
A and C, section 7k), 2026-12-02 (version 0.14.0, routes A and C for each installation's own owner, section 7l) and
2026-12-05 (version 0.15.0, routes A, B and C for each installation's own owner in the standalone local Studio,
section 7m) stand, unedited, as the contract's `activation_history` (section 5b), and activate nothing now. The
Studio, a separate application that is not part of the harness's 1.0.0 release, runs its own sealed export of a
harness commit; which contract version that export carries is recorded on the Studio's side. The history of the candidate below is kept as it was written.

Status: **candidate, proposed and inactive**, written for mission
GCS-M3A-SYNTHETIC-AUTHORING-BRIDGE-001 (2026-09-07), corrected under its R1, R2 and R3 repair
missions (2026-09-08), under R4 and R5 (2026-09-09) and R6 (2026-09-10), and carried as a new
uncommitted candidate onto the current canonical base under GCS-M3A-BRIDGE-PREPARATION-001-R7
(2026-09-12), which is preparation for integration and not integration: the R7 candidate is
unreviewed, unaccepted, unintegrated and inactive, and the approved R6 candidate stands
untouched beside it. This document is the concrete protocol and
ownership map required before any bridge code was written. It describes a candidate that is **not
registered as a selected production capability**, whose contract is `lifecycle: proposed` with
`activation: inactive`, and whose normal entry refuses real authoring and real source transmission.

Nothing here authorizes a model call, a real course, a transmission of course source text, an
approval, a release, or an activation. The candidate's only positive execution path is an explicitly
isolated **synthetic evaluation**.

## 1. Why a separate surface exists

The repository already owns two things this bridge must not disturb.

The **Course Draft kernel v0.2** (`scripts/_course_draft.py`, the `draft-*` subcommands of
`scripts/authoring_cli.py`, and the plan/approval/bundle contracts) owns plan resolution, the
approval summary, approval recording, complete-bundle verification, atomic staging, receipts,
revision and local render. The bridge changes none of it and reimplements none of it.

The **Courseware Context Gateway** (`scripts/courseware_gateway.py` and its four companions) owns a
read-only, no-write, no-network, no-subprocess inspection protocol. Authoring needs to write, needs
to run Quarto, and needs minutes rather than seconds. Putting production behind the gateway's
identity would have forced its operation enum open, relaxed its request lifetime, and made its
read-only claim false. The gateway is therefore left exactly as it is, and this is a **separate
transport with a separate identity, a separate operation vocabulary and separate ceilings**.

## 2. Ownership map

| Concern | Owner | Note |
| --- | --- | --- |
| Plan resolution, approval summary bytes | Course Draft kernel (unchanged) | bridge calls, never reimplements |
| Approval recording | Course Draft kernel (unchanged) | `draft-approve` records a decision a human already made |
| Complete-bundle verification, staging, receipts, render, revision | Course Draft kernel (unchanged) | bridge calls, never stubs |
| Source-use permit (which bytes may be sent, to which route, for what purpose, until when) | **bridge** (v3) | a record the kernel does not have and must not grow |
| Job identity, course ownership, bundle versions | **bridge** (v3) | `_state/studio_authoring_bridge/` |
| Model transport, native provider, response carrier parsing | Studio (`authoringModelProvider.ts`) | the bridge never calls a model |
| Approval *presentation*, confirmation, documents, diff | Studio (`authoringController.ts`, `authoringDocuments.ts`) | the bridge never draws UI |
| Generation arbitration (one at a time, shared with chat) | Studio (`claudeSessions.ts`) | the bridge is stateless per process |

The dividing line: **the bridge owns records and kernel invocation; the Studio owns the human, the
model and the window.** Neither owns the other's decisions.

## 3. Transport

- Identity `curriculum-agent-studio-authoring-bridge/v0.1`.
- **One request per process.** One strict JSON object on stdin; exactly one strict JSON object on
  stdout; diagnostics on stderr only.
- **No command-line arguments at all.** Every root, path, identifier and payload travels on stdin.
  A command line is visible in a process listing and is commonly retained in shell history; stdin is
  neither. That is the whole of the claim: request bytes still live in this process's memory.
- Strict UTF-8 both ways. The strict JSON decoder refuses duplicate keys, NaN and the infinities, and
  a trailing second value, so two readers of the same bytes cannot disagree about what was asked.
- Ceilings: **2 MiB** total request, **2 MiB** total response, **64 KiB** stderr. Raw stderr is
  counted and discarded; it never becomes a user-facing explanation.
- Deadlines are the caller's. Since 0.10.0 the contract states each operation's deadline group
  (`operations[].deadline_seconds`) and `capabilities` reports it (`deadlines`): **30 s** for an operation
  that runs no kernel or converter (`capabilities`, `bind_sources`, `reserve_generation`, `job_status`,
  `record_reading_consent`, `reserve_reading`) and **300 s** for one that does (`prepare_syllabus`,
  `record_reading`, `record_answers`, `request_plan`, `resolve_plan`, `record_decision`, `stage_bundle`,
  `produce`, `revise`, `render`). The gateway's 8-second request lifetime is deliberately not inherited.
- **Network is refused at the interpreter level** for the whole request window by a process audit
  hook installed before the request is read. Subprocess and filesystem writes are *not* blocked,
  because the kernel legitimately writes a draft and runs Quarto; the honest claim is narrower than
  the gateway's and is stated as such: *this transport opens no network connection*.

## 4. Closed operation vocabulary

Sixteen operations since 0.10.0 (ten before), and no seventeenth may be added without changing the
contract. There is no arbitrary-command, arbitrary-argument, arbitrary-path, Python-import or filesystem
executor, and **no operation whose name, argument list or destination can come from a source file, the
reading's carrier or a model reply**.

| Operation | Kernel call | What it may do |
| --- | --- | --- |
| `capabilities` | none | report protocol, limits, contract status, deadline groups and the reading's bounds; needs no authorization |
| `prepare_syllabus` | none (the Assessment Program's reading for a PDF; `_docx_text` for Word) | convert the one syllabus file, screen and bound its text, write it and its conversion record (section 7i) |
| `record_reading_consent` | none | record the instructor's consent to one reading of exactly that text |
| `reserve_reading` | none | charge one reading attempt under the standing consent |
| `record_reading` | `offering-check` | compose revision 1 of the offering record from the reading's carrier, keep it only when it checks |
| `record_answers` | `offering-check` | write revision 2 with the instructor's answers as decisions |
| `request_plan` | `offering-plan-request` | write the run choices and derive the plan request |
| `resolve_plan` | `draft-plan` | resolve a prepared plan packet, or the plan a syllabus-start job requested; emit digests and safe display metadata |
| `bind_sources` | none | hash and bind selected UTF-8 sources into a source-use permit |
| `record_decision` | `draft-approve` | record a decision a human already made, bound to plan and summary digests |
| `reserve_generation` | none | revalidate the complete scope and reserve one generation **before any provider call** |
| `stage_bundle` | none | write one immutable, versioned bundle into the job's **own** area, transactionally |
| `produce` | `draft-produce` | create the approved draft and its local preview |
| `revise` | `draft-revise` | swap a revised bundle under the same unchanged approval |
| `render` | `draft-render` | re-render the local preview under the live approval |
| `job_status` | none | read back one job's own metadata and an honest reconciliation verdict |

Closed refusal vocabulary: `malformed_request`, `unknown_key`, `unknown_operation`,
`limit_exceeded`, `contract_inactive`, `authorization_absent`, `authorization_mismatch`,
`scope_drift`, `source_rejected`, `path_rejected`, `job_unknown`, `job_conflict`, `kernel_refused`,
`internal_failure`. A refusal is a well-formed response and a successful transport outcome.

## 5. The activation boundary

Every operation except `capabilities` requires an `authorization` object, and there are exactly two
kinds.

`{"kind": "production"}` is the normal entry. It resolves the contract record's `activation` field
and **refuses `contract_inactive` while that field is not `active`**. That line is the whole runtime
gate: the transport reads nothing else to decide it, and how the line becomes `active` is section 5b.
The refusal happens before any root is read, any source is opened, any kernel call is made and any
process is started.

`{"kind": "synthetic_evaluation", "token": "..."}` is the evaluation entry, and it requires **all
three** of the following independently:

1. the request carries the exact evaluation token constant;
2. the process environment carries `V3_STUDIO_BRIDGE_SYNTHETIC_EVALUATION` set to that same exact
   token, an ambient fact no request field, no source byte and no model reply can set;
3. every root in the request resolves inside the declared `evaluationRoot`, which must itself lie
   outside this repository.

Failing any one refuses `authorization_absent` or `authorization_mismatch`. The three are
deliberately of different kinds — a request field, an ambient environment fact, and a filesystem
containment fact — so that no single mistake on the Studio side can open the path. In the Studio,
the environment variable is set only through a Development/Test-gated dependency seam and is never
derived from configuration, webview input, or a model reply.

`synthetic_evaluation` additionally forces `simulated: true` on every job record it writes and
requires the recorded approver to be a declared fixture name. It cannot record Matthew's approval,
and it cannot be reached from Production or an unknown extension mode.

## 5a. The production path (CURR-STUDIO-BRIDGE-PRODUCTION-V01-001)

While the contract is active, a production job runs the same ten operations as an evaluation, under
four rules.

- **One person per job.** A job's first decision goes through the kernel's own recorder
  (`draft-approve`), whose validation applies v3's name screen to the approver it writes down. Every
  later decision on that job (the re-affirmation of a changed source-use scope, over the approval the
  kernel already holds) must name the same person: the request's `approvedBy`, stripped, must equal
  the `approved_by` of the job's recorded approval file, read under the request's input root and
  verified against the bytes the job recorded for it. Otherwise it refuses `authorization_mismatch`
  before anything is bound, and the refusal names no one. The synthetic path keeps its fixture-name
  rule.
- **A job keeps its kind.** A job records the authorization kind and the `simulated` flag it was
  created with, and nothing rewrites them. Every operation on an existing job compares them with the
  request's at the job lookup itself, and refuses `authorization_mismatch` before any other read,
  kernel call or write; `resolve_plan` looks an existing job up before it calls the kernel. A
  synthetic job is never continued as production, nor the reverse.
- **A first draft only where the kernel will make it.** At its last step, after every unit's sources
  would have gone to the model, the unchanged kernel refuses a first draft whose target its own target
  rule refuses (`resolve_target`: a traversal segment; a drive-relative or UNC path; a link or junction
  on the way, or a real path that differs; a publication, render-output or LMS folder name; a Quarto or
  public-surface marker in the parent lineage, or `_site`, `_book` or `_freeze` beside it; an overlap
  with the engine), and one that already exists unless it verifies as the approval's own produced
  draft. So while a job has not produced, `resolve_plan` (right after the target is confined) and every
  `reserve_generation` (before anything is reserved) refuse `path_rejected` on both, in that order. For
  the first the bridge CALLS the kernel's own `resolve_target` on the target as the plan declares it,
  and mirrors none of it: the rule spans token tables, a lineage walk, link tests and an overlap test,
  and a copy would drift. The refusal names the rule (`public_tree_marker`, `unsafe_folder_name`,
  `link`, `traversal`, `engine_root_overlap` and so on, or `existing_target` with the folder's state),
  and no path. A job that has produced keeps its own draft as its target, and the kernel's own checks
  stay the last guard. This holds on both paths.
- **Capabilities say which state this is.** `capabilities` reports the contract's own `lifecycle`,
  `status` and `activation` as the record states them, read the way the runtime gate reads them;
  `selectedProductionCapability` is true only while the gate reads `active`; and exactly one
  sentence closes the answer: `notActivated` while inactive, `activated` while active ("Production
  drafting and the syllabus reading are active for routes A, B and C only ... for each installation's own owner in
  the standalone local Studio, across five workflows (Course Draft, Assessment Draft, Assessment Program, Weekly
  Instructor Guide and Instructor Guide Program), from public or instructor-selected course sources only (no private
  assessment bank, answer key, rubric or student record) ... Nothing is published ...", since 0.16.0's commit A2;
  the same without the workflows and the sources since 0.15.0's commit A2; "... routes A and C only ... for the
  decision maker's own use ..." before it).
  Since 0.13.0 `contract.routes` and `reading.routes` name the admitted routes, the same in either
  state: `["A", "C"]` (section 7k), and since 0.15.0 `["A", "B", "C"]` (section 7m). Since 0.15.0's commit A2,
  `contract.surface` is the contract's own `source_use.surface` line, the same in either state, and "unknown" when
  the record or the line cannot be read (section 7m). So `contract` carries `id`, `lifecycle`, `status`,
  `activation`, `selectedProductionCapability`, `routes` and `surface`.

## 5b. Activation: one owner decision record, held by the check

**The activated state is two things together.** First, the contract record's own lines in their
active form. Active, as they stand now (0.16.0, since the record of Matthew's activation of 2026-12-07, Wave 1's
commit B), and inactive, as they stood before each activation wrote them (0.8.0 and 0.9.0 the first time, 0.10.0 and
0.11.0 the second, 0.12.0 the third, which kept its version, with `source_use.status: accepted_for_route_a`, 0.13.0
the fourth and 0.14.0 the fifth, each of which kept its version, with `source_use.status:
accepted_for_routes_a_and_c`, and 0.15.0 the sixth and 0.16.0 the seventh, each of which kept its version, with
`source_use.status: accepted_for_routes_a_b_and_c`):

| Line | Inactive | Active (now) |
| --- | --- | --- |
| `version` | `0.16.0` | `0.16.0` (since 0.12.0 the activation keeps the version; before it, the version moved with the activation lines, as the gateway's did) |
| `lifecycle` | `proposed` | `active` |
| `status` | `candidate` | `active` |
| `activation` | `inactive` | `active` |
| `source_use.status` | `proposed_and_inactive` | `accepted_for_routes_a_b_and_c` (since 0.15.0; `accepted_for_routes_a_and_c` from 0.13.0, `accepted_for_route_a` before it) |

Second, exactly one owner decision record,
`decisions/integration/studio_authoring_bridge_activation.<YYYY-MM-DD>.yml`, in the form of the
gateway's `decisions/integration/courseware_gateway_activation.2026-09-11.yml`. Its template is
`examples/studio_authoring_bridge/activation_record.template.yml`, whose values in angle brackets
are placeholders:

| Field | Value |
| --- | --- |
| `schema_type` | `integration_seam_activation` |
| `activation_id` | `studio-authoring-bridge-<YYYY-MM-DD>` |
| `seam` | `contract:studio_authoring_bridge` |
| `decision_maker` | the decision maker's name alone, which must pass v3's name screen (`authoring_draft_grant.non_human_author`, the gate the kernel's own approval check applies) |
| `decision_source` | `explicit_decision_in_session` |
| `decided_on` | the date of the decision, the same as in the record's file name |
| `recorded_by` | the recording interface, never the decision maker |
| `status` | `recorded` |
| `response_verbatim` | the decision maker's own words, not empty |
| `activates` | `contract` and `check`, each by `id`, `version`, `record` path and `sha256` over the record's bytes as committed with the decision; and `protocol: curriculum-agent-studio-authoring-bridge/v0.1` |
| `scope` | `routes: [A, B, C]` (since 0.15.0; `[A, C]` from 0.13.0, `[A]` before it); `route_a`, what route A is (the installation owner's own local official command-line subscription, Claude Code or Codex CLI); `route_b`, what route B is (the installation owner's own key for a cloud HTTPS API, amendment 4 to the source-use posture); `route_c`, what route C is (the installation owner's own model connections at a loopback address, amendments 2 and 4); `users: installation_owner_only` (since 0.14.0, amendment 3; `decision_maker_only` before it); `surface: standalone_local_governed_courseware_studio` (since 0.15.0, amendment 4; `installed_governed_courseware_studio` before it); `workflows: [course_draft, assessment_draft, assessment_program, weekly_instructor_guide, instructor_guide_program]`, exactly the five in that order (since 0.16.0's commit A2, amendment 5); no other key |
| `consumer`, `evidence_basis`, `limitations` | plain statements, as in the gateway's record |
| `human_reserved` | a hosted or multi-user web service and the public web site; any model permission beyond routes A, B and C, and any workflow beyond the five (since 0.16.0); private assessment banks, answer keys, rubrics and other private assessment material, and student records (since 0.16.0, amendment 5); use of an installation by anyone other than its owner and other people's syllabi, each by its own amendment; real-course runs for anyone else; each job's own approvals, rights, publication and release |
| `grants_no_authority` | at least `hosted_multi_user_service`, `real_course_runs_for_others`, `publication`, `model_permission_beyond_routes_a_b_c` and `source_use_widening`, every value `false` (since 0.15.0 `route_b` is no longer among them, because the record activates it, a hosted or multi-user web service has its own key, and `model_permission_beyond_routes_a_and_c` became `model_permission_beyond_routes_a_b_c`; since 0.13.0 `route_c` is no longer among them, and `model_permission_beyond_route_a` became `model_permission_beyond_routes_a_and_c`) |
| `provenance` | `v2_source: none`, `v3_native: true`, `disposition: v3_native` |

**Writing the real record (Part C).** In one commit: set the contract's five lines to the active
form; copy the template to the record path with the decision's date; replace its comment lines with
the record's own statement of what it is, as the gateway's record has; fill `<DECISION_MAKER>` (the
name alone), `<DATE>`, `<RECORDED_BY>` and `<RESPONSE_VERBATIM>` (the words verbatim; a value that
holds a colon followed by a space, a `#`, or a leading quote is written as a quoted YAML string);
and fill the two versions and the two SHA-256s from the contract and the check record as they stand
in that commit. The record lives under `decisions/`, which `.gitattributes` keeps LF, and the two
records it pins carry `-text`, so the bytes it pins are the bytes Git stores on every machine. Then
the check runs, read-only.

**The check holds both states.** `check:v3_studio_authoring_bridge` (`activation_findings` in the
validator) reads the runtime gate's own reading of the contract, the parsed contract and check
records, and every activation record of this seam anywhere under `decisions/`, by name or by
content. It fails, each by its own finding, when: the gate and the parsed record disagree, or either
state's lines are not that state's own (`ACT-STATE`); an active contract has no record
(`ACT-NO-RECORD`) or more than one (`ACT-RECORDS`); the record is not at its path (`ACT-PATH`); it
still holds a placeholder (`ACT-PLACEHOLDER`); a field is missing or wrong, the recorder is the
decider, or `decided_on` is not a real date or not the file's date (`ACT-FORM`); the decision maker
fails the name screen (`ACT-NAME`); a pin does not match the contract's or the check's id, version,
path or bytes as they stand (`ACT-PIN`); the scope is not exactly routes A, B and C, each described, for
each installation's own owner in the standalone local Studio: since 0.14.0, each by its own code, a record that
carries the old users value `decision_maker_only` (`ACT-SCOPE-USERS-OLD`), has no `users`
(`ACT-SCOPE-USERS-MISSING`) or carries any other `users` value (`ACT-SCOPE-USERS-OTHER`), or names the web site as
its surface (`ACT-SCOPE-WEB-SITE`); since 0.15.0, each by its own code, a record that names a route outside A, B and
C, in any case or form (`ACT-SCOPE-ROUTE-UNKNOWN`), any other list of the three, `[A, C]` among them
(`ACT-SCOPE-ROUTES-OTHER`), a surface that names a hosted or multi-user web service (`ACT-SCOPE-HOSTED-SERVICE`), the
0.14.0 surface `installed_governed_courseware_studio` (`ACT-SCOPE-SURFACE-OLD`) or any other surface
(`ACT-SCOPE-SURFACE-OTHER`); since 0.16.0's commit A2, a record whose `workflows` is not exactly the five workflows
in order, with none, a missing, an added or an unknown name, another order or case, a repeat, or a value that is
not a list (`ACT-SCOPE-WORKFLOWS`); and a record that does not say what a route is, or carries another scope key
(`ACT-SCOPE`). `ACT-SCOPE-ROUTE-B` (0.14.0) is retired, since route B is admitted. It fails as well when any
authority is granted, or `hosted_multi_user_service` or `model_permission_beyond_routes_a_b_c` is missing
(`ACT-GRANTS`); or an inactive contract has a record
(`ACT-INACTIVE-WITH-RECORD`). SAB46 applies the rule to this checkout; SAB47 to SAB49 apply it to
test worlds, which are byte copies of the checkout inside the check's own validation world, never
canonical.

**The runtime gate stays the line.** The bridge never reads the record at run time: production
needs the contract's `activation: active`, and nothing else is consulted. The record is enforced by
the check in v3, and the Studio runs only a sealed export of a v3 commit whose checks passed, so an
activation the check refuses never reaches an installed Studio.

**The activation's history (CURR-STUDIO-SYLLABUS-START-V01-001, Matthew's S2).** A new contract version cannot be
activated by an earlier record, whose pins name the earlier bytes, and an earlier record is never edited, moved or
removed. So the contract lists each earlier activation record in `activation_history`, by path and SHA-256, with the
version it activated and the version that superseded it. Today it lists six (the second added by
CURR-STUDIO-THREE-STEPS-V01-001, Matthew's T3, the third by CURR-STUDIO-ROUTE-C-V01-001, his VC5, the fourth by
GCS-REL-G1, his D13, the fifth by GCS-REL-G1B, his Gate 3, and the sixth by Wave 1's commit A of 0.16.0):
`decisions/integration/studio_authoring_bridge_activation.2026-10-24.yml`, SHA-256 `e5e2b565…`, which activated 0.9.0
and is superseded by 0.10.0; `decisions/integration/studio_authoring_bridge_activation.2026-10-27.yml`, SHA-256
`b29bbcc3…`, which activated 0.11.0 and is superseded by 0.12.0; and
`decisions/integration/studio_authoring_bridge_activation.2026-10-30.yml`, SHA-256 `3d7b8975…`, which activated 0.12.0
and is superseded by 0.13.0; and `decisions/integration/studio_authoring_bridge_activation.2026-11-06.yml`, SHA-256
`86f75b6b…`, which activated 0.13.0 for routes A and C, for his own use, and is superseded by 0.14.0; and
`decisions/integration/studio_authoring_bridge_activation.2026-12-02.yml`, SHA-256 `eaeee4b2…`, which activated 0.14.0
for routes A and C, for each installation's own owner, and is superseded by 0.15.0; and
`decisions/integration/studio_authoring_bridge_activation.2026-12-05.yml`, SHA-256 `1bbdec28…`, which activated 0.15.0
for routes A, B and C, for each installation's own owner in the standalone local Studio, and is superseded by 0.16.0.
The check reads the rule this way:

- a listed record whose bytes equal its pin is **history**: it activates nothing, and its pins are not compared with
  today's contract and check;
- every other activation record of this seam under `decisions/` is the one **current** record: none while the
  contract is inactive (`ACT-INACTIVE-WITH-RECORD` otherwise), and exactly one, pinning today's contract and check,
  while it is active (`ACT-NO-RECORD`, `ACT-RECORDS`, and the rules above);
- a listed record whose bytes differ, or that is missing, fails (`ACT-HISTORY`), as does a malformed history entry.

The test worlds carry the listed records too, byte for byte, as the checkout does. GCS-REL-G1B's commit B moved the
contract to its active form at 0.15.0, wrote the record of Matthew's own activation sentence of 2026-12-05, with the
scope of routes A, B and C for each installation's own owner in the standalone local Studio, and kept all five
entries in the history. Wave 1's commit A of 0.16.0 returned the contract to its inactive form and moved that record,
unedited, into the history as its sixth entry (`ACTIVE_TEST_WORLD_VERSION` is 0.16.0). Wave 1's commit B moved the
contract to its active form at 0.16.0, wrote the record of Matthew's own activation sentence of 2026-12-07, with the
scope of routes A, B and C for each installation's own owner in the standalone local Studio across the five
workflows, and kept all six entries in the history. SAB46 applies the rule to this checkout, and SAB65, SAB78, SAB83,
SAB90, SAB98 and SAB110 prove its history cases in test worlds.

## 6. The source-use permit

`bind_sources` produces the record the kernel does not have: **what may be sent, where, why, and
until when.** It binds job and course identity; the resolved plan digest; each selected source's id,
raw byte digest, byte length and delivered-text digest; the fixed model route and the
planning/drafting purpose; the target root and input-root boundary; an expiry; and a bounded
generation allowance.

Limits for v0.1: **at most 8 sources, at most 64 KiB each, at most 128 KiB total.** A source that is
not valid UTF-8, is not a permitted text class, exceeds a ceiling, or whose bytes have drifted since
selection is **refused, never silently truncated or normalized**. Raw source bytes never appear in a
response: a response carries identities, digests, counts and classes only.

Local selection and hashing is not transmission. The permit is re-established, and every selected
source re-hashed, immediately before each generation; drift refuses `scope_drift`. A revision inside
an unchanged plan, source set, route and target reuses the permit and consumes one unit of its
allowance. A changed plan, a new source or a new target is a **material change** that takes a fresh
reviewed scope; the bridge will not extend a permit in place.

## 7. Jobs belong to courses

A job record is written under `_state/studio_authoring_bridge/jobs/<jobId>.json` and carries its
course id from creation. Every subsequent operation must present the same `jobId` **and** the same
`courseId`; a mismatch refuses `job_conflict` before anything else happens. There is no operation
that retargets a job, and no operation that takes a "currently selected course".

Bundle versions are immutable and are written to `<inputRoot>/_bridge/bundles/v<N>/`. Version *N-1*
is retained precisely so a revision can be diffed against what it replaced. A revision is never an
untracked edit to a produced course file: it goes through the kernel's `draft-revise` path.

An interrupted job is reported as interrupted. Restoration reads metadata and **launches nothing**:
no model, no render, no production.

## 7a. What R1 corrected

Seven behaviours in the v0.1 implementation were wrong, and each is now a case in the checker.

**Write confinement.** v0.1 confined `inputRoot` and nothing else. A resolved plan's own
`target_root` was trusted, so an otherwise valid plan could direct the unchanged kernel to produce a
draft outside the granted `evaluationRoot`; and the bundle staging directory was derived from
`inputRoot` without re-resolving its ancestors, so a redirected `_bridge` junction carried bundle
bytes out of the boundary. Every derived destination now passes a canonical containment check that
resolves links in whatever part of the path already exists, **before** its side effect.

**Consent and source permission.** The expiry was recorded and never read; a rebind minted a fresh
permit with a zeroed counter; and the allowance was charged only after a kernel call had already
succeeded, so a provider turn whose completion was uncertain cost nothing. An expiry is now a finite
future instant, enforced on every later generation; the generation count lives on the **job** and
only ever rises; and `reserve_generation` charges it and answers with the source digests that
reservation permits to be delivered, so the bytes a host delivers are the bytes the bridge verified.

**Identity.** Both `jobId` and `courseId` had to be 32 hexadecimal characters. Registered Studio
courses are ordinary UUIDs, so no real registered course could reach this bridge at all. The two
identities now have their own contracts, and identity is validated **before** any kernel side
effect rather than after a plan had already been resolved on disk.

**Transactional staging.** A version directory was created and written into member by member, so a
malformed later entry left an occupied `vN` that no corrected retry could reuse; the version number
came from the job record alone; and the bundle tree and manifest name were scoped to the input root,
so two jobs sharing one prepared root collided. Staging now happens in a job-owned transaction
directory, is validated complete, and is published atomically into a job-scoped tree with a
job-scoped manifest name. A rollback removes only that transaction's own unpublished state.

**Truthful receipts.** `producedVersion` was `len(bundleVersions)` — the newest staged version,
whatever manifest the kernel was actually given. It is now the version whose manifest was supplied,
that manifest's recorded digest is re-verified before the kernel runs, and an older manifest
supplied after a newer version has been staged is refused.

**Recovery.** `job_status` returned too little to reopen anything. It now carries the resolved plan,
the summary, the target, the unit inventory, each retained bundle version with its own root and page
digests, and a reconciliation verdict that says `recoverable` or `refused` and names what is
missing. It reads: it rewrites no history and starts no provider, render, or production call.

## 7b. What R2 corrected

Three behaviours survived R1, and each is now a case in the checker.

**The affirmative decision was not bound to a scope.** R1 bound a source-use *permit* and recorded
an *approval*, but nothing tied one to the other. `bind_sources` could replace the sources, the
route, the purpose, the expiry and the allowance while `approvalRef` stayed exactly where it was,
and `reserve_generation` admitted the job on that old reference. It also compared stored fields
against other stored fields, so a resolved plan, an approval summary or an approval record that had
since been rewritten or deleted changed nothing.

The affirmative act is now bound to **one immutable digest over the complete scope**: job and
course, the resolved plan by kernel digest *and* by that file's own bytes, the exact shown summary
likewise, the approval record the kernel wrote likewise, every bound source's id, class, byte
length, raw digest and delivered-representation digest, the route, the purpose, the input and
target boundary, the expiry, and the allowance. Every reservation and every production re-reads
that evidence off disk, recomputes the whole scope, and refuses unless it is the scope that was
decided.

Binding sources **proposes** a scope and grants nothing; the response says so and says whether the
standing decision covers it. A rebind to different sources, a widened allowance, a later expiry, a
changed route or purpose, and a rewritten or missing plan, summary or approval record each move the
current scope away from the decided one, and nothing generates until a decision is bound to the
scope that now stands. An **unchanged** scope keeps its standing decision, so a technical retry and
an in-scope revision reuse it and no repeated ceremony is introduced.

Two consequences are worth stating plainly. The operator's answer is now an **explicit closed
field** on the decision rather than something inferred from whether the kernel's recorder liked a
free-text response; a `false` answer records nothing and never reaches the kernel. And because the
kernel records **one approval per plan and makes it immutable**, a re-affirmed source-use scope
does *not* ask it for a second one: the existing approval record is left untouched and the bridge
re-binds its own decision over it. The two permissions were always different things, and the
response now says which one was written.

**Job state was not safe under overlapping work.** Every operation read a record, changed it in
memory, and wrote it back with nothing in between, so two overlapping reservations both read one
remaining allowance and both wrote the same successor — one charged generation simply vanished. The
temporary file each write went through had one fixed name shared by every writer. And a production
held its in-memory copy across a kernel call that may run for minutes, then saved that stale copy
over whatever had happened meanwhile.

Each job now has its own lock, held across the whole read-check-write sequence. Contention is
bounded and becomes an ordinary `job_conflict` refusal: **a lock is never broken, and a bounded
wait elapsing is never read as evidence that another process has died.** Each write goes through a
temporary name that write owns outright. A production releases the lock across the kernel call and
settles afterwards against the record *as it then stands*, fenced by a monotonic settlement
sequence, so a late result can neither lower the allowance counter nor replace a newer scope,
reservation, version or receipt; a superseded settlement is recorded and refused rather than
applied. Atomic replacement of one JSON file is not atomicity of a transaction, and nothing here
claims that it is.

**Reconciliation advertised actions it had not validated.** `draftResolvable` was answered from the
retained bundle **directory** and its manifest — the staged input, not the produced output. Every
produced page could be deleted and the job still read as a draft ready to open. The produced
version and a newer merely staged version were not distinguished, so a host reopening a draft used
the newest staged version's digests against pages the kernel had never written. And the bound
source set was not reported at all, so a reconciled job advertised a revision it then refused for
want of a source scope.

Each staged version now records its pages' declared destinations alongside their digests.
Reconciliation checks the file the kernel actually produced, at the destination that produced
version's own manifest declared, against that entry's own digest, and reports `missing` and
`changed` separately. The produced version and the newest staged version are separate facts.
`job_status` reports the produced version's own pages, the decision's identity and whether it still
covers the current scope, and the bound set **by identity and digest only** — the relative paths
stay out, because the host supplied them and holds its own selection, and a host that cannot match
a bound source id to a selection it holds must refuse the revision rather than guess at a path. A
version staged before this repair carries no destinations; that is reported as **unknown**, not as
verified.

## 7c. What R3 corrected

Three more behaviours survived R2, and each is now a case in the checker.

**A decision was bound to whatever scope had arrived, not to the one that was shown.** R2 bound the
affirmative act to a digest over the complete scope, which was the right object — but the request
that carried the answer identified only the plan and the shown summary. It never identified the
*source proposal*. So `op_record_decision` re-read the job and bound the answer to `scope_digest` of
whatever now stood: same plan, same summary, different sources, different route, different
allowance. An answer prepared for proposal A authorized proposal B whenever B had been bound
meanwhile, and the settlement after the kernel call did it again, because the kernel call takes real
time and the job can move while it runs. Re-affirmation was worse still: it called `observe_evidence`
and assigned the result straight into the record, so a resolved plan, an approval summary or an
approval record that had been rewritten silently *became* the new recorded baseline and the old
answer was then bound over it.

`bind_sources` now mints a **proposal identity** — one digest over the exact evidence a presentation
shows: the resolved plan and the approval summary by name and by recorded bytes, the source snapshot
with every selected source's identity and bytes, the route and model, the purpose, the input and
target boundary, the expiry, and the allowance. The host presents that proposal and sends the same
identity back with the answer. `record_decision` compares it against the proposal that now stands,
**under the job lock, before any kernel call and again when the answer settles**. A mismatch leaves
the replacement scope unauthorized.

One thing is deliberately masked out of the proposal identity: the approval record the *kernel*
writes. A first affirmative answer legitimately causes that record to appear, and it is a controlled
output of the transaction the unchanged proposal authorized rather than a change to the proposal, so
masking it lets one proposal survive its own approval. `verify_evidence` independently refuses a
plan, summary or approval record whose bytes have changed, and re-affirmation calls it *first* and
refuses `scope_drift` rather than re-baselining. An approval the kernel has already written may
therefore stand **inert**, with no source-use decision bound over it; it is never rewritten or
deleted to manufacture a rollback.

**A render wrote back the record it had read before the kernel ran.** `op_render` loaded the job,
ran `draft-render` for as long as Quarto takes, and then saved that pre-render copy. Everything the
job gained meanwhile — a reservation and its charge, a re-affirmed decision, a newer source scope,
a newer staged bundle, a settlement identity — was silently replaced. A render settles almost
nothing, which is exactly why holding a whole-record copy across it was so expensive: everything it
wrote back belonged to somebody else.

Render now uses the same three-phase discipline production uses: validate and start under the lock,
release it across the kernel call, and apply **only its own render history** to the record as it then
stands, fenced by a monotonic render sequence. It reports which produced version it actually
rendered *from*, so a preview taken before a newer production is labelled stale rather than
attributed to the newer draft.

**A previous draft could not be told from a bundle nothing was produced from.** The record held one
`producedVersion` and a `bundleVersions` array of everything *staged*, so "the previous draft" had
to be guessed at by stepping back one entry in that array — the wrong version whenever a bundle was
staged and abandoned. Reconciliation now reports the **successful production history** and names the
previous *produced* version as an identity; where it cannot establish one, it says so and a host is
expected to report the limitation rather than borrow a neighbouring entry. Reconciliation also
answers a **complete revision-availability verdict** — expiry, revocation, allowance, decision
coverage, source recoverability and the prior draft's own artifacts — because the presence of a
permit identity is not a permission, and an intact draft under an expired or exhausted permission
must not be advertised as revisable even though it still opens.

**What was NOT reachable, and is not claimed.** A kernel production genuinely overlapping a kernel
render cannot be produced through the real kernel: `draft-revise` refuses while `draft-render` holds
the approval lock, which is the unchanged kernel doing its job. The render cases therefore exercise
the interleavings that *are* reachable — a reservation and a staged bundle landing while a render
runs — and assert that the render rolls back neither the produced identity nor any newer state. The
attempt that established the kernel's own lock is preserved in this mission's evidence.

## 7d. What R4 corrected

Codex's independent review of R3 found two things on the bridge side. Each has a case that fails
against unchanged R3 source and passes here (`SAB37`–`SAB39`, and the R4 regression harness in the
mission's evidence).

**The produced figures were a count.** A version entry recorded each page's destination and digest
and only a *count* of its assets, so nothing downstream could say which figures the produced draft
required, verify that they still stood at the target, or hand a text revision the identities it
would need to carry them forward. `stage_bundle` now records every staged figure by identity — unit,
destination, digest, and the bounded labels the kernel screened, never the bytes — in the version
entry and in its answer; `job_status` reports the produced version's figures as `producedAssets`
(`null` when a version recorded none, which is *unknown* and not "no figures"); and reconciliation
verifies each recorded figure at the destination its version's manifest declared, against the
digest it staged, exactly as it verifies the pages. A missing or changed figure refuses the draft
naming `producedAssets`, withdraws `draftResolvable` and the revision context, and returns when the
bytes are restored. A version that recorded figures without identities keeps its draft openable and
reports `prior_assets_unverified` as the reason no revision context exists.

**Render provenance was the pre-kernel observation.** `op_render` reported `renderedProducedVersion`
as the produced version the record held when the render *started*. That is a statement about the
record, not about the render: a production the kernel completed but the bridge never settled — a
process that died between the kernel call and phase 3, or a late settlement discarded as
superseded — leaves the target holding a newer draft than the record says, and the observation then
attributes a preview of the newer draft to the older version. The kernel refuses to render a drifted
source, so a render that succeeded rendered exactly the source the target's production receipt
describes. After the kernel finishes, the bridge reads that receipt (`_state/course_draft/
production_receipt.yml`) and the render evidence beside it, digests both, matches the receipt against
the `receiptSha256` each settled production recorded, and checks the kernel's reported output digest
against the evidence file. `renderedProducedVersion` names the matched version or is `null`;
`producedVersionAtStart` is reported beside it as the observation it is; `renderProvenance` carries
`verified`, the `reason` when it did not (`receipt_absent`, `receipt_unrecorded`,
`evidence_mismatch`), and both digests; and `matchesCurrentProducedVersion` is true only for a
verified render of the version the job now holds. The job record and `job_status.render` keep the
same facts. The kernel is read, never imported, and the two paths are proved against a real render
by the validator.

## 7e. What R5 corrected

Codex's independent review of R4 found that the render-provenance verifier above still combined
independently valid records. It matched the receipt the target held to a recorded production, and
separately compared the render evidence's output digest to the kernel's result, and called the
chosen production verified when both passed. Nothing established that the receipt and the render
evidence belonged to the same production, or that either belonged to *this* render. The
counterexample: produce two valid versions, render version 2, and — before the bridge's provenance
step — put version 1's retained receipt back at the target while the version-2 render evidence and
the kernel's result stay intact. Both checks pass and version 1 is reported as verified. The
kernel's refusal of a drifted source at render *start* authenticates nothing that is read *after* it
finishes, and `matched[-1]` silently picked the last of several possible rows.

**The binding now rests on the kernel's own evidence, in four links that must all hold.** (1) The
kernel's in-process render result (returned on stdout for this call; not a file) carries the output
digest it promoted. (2) The kernel's append-only, hash-chained attempt history for this job's
approval (`_state/course_draft/approval_exercises/<approval_id>.yml`, which the kernel extends under
its approval lock) *ends* with a `rerendered` terminal carrying that same output digest and closing a
rerender attempt, so this render is the last lifecycle act the kernel recorded and nothing landed
after it. (3) The `produced` event immediately before that rerender is the production the kernel
verified the target against before rendering — it refuses unless the receipt hashes to its latest
produced event — and that event carries the receipt *and* source digests of what was rendered.
(4) Exactly one settled production of this job recorded both digests, from the kernel's own
production envelope at settlement; zero is a production this job never settled, more than one is
ambiguity, and neither is resolved by picking a row. When every link holds, `renderedProducedVersion`
is named and `renderProvenance.binding` states the basis (the history file digest, the render and
production event identities, the production's receipt and source digests, the settled version and
its settlement identity). When any link fails, the provenance is **unknown**: `verified: false`,
`renderedProducedVersion: null`, and `reason` from a closed vocabulary naming the failed link —
`render_output_unreported`, `approval_unrecorded`, `history_absent`, `history_unreadable`,
`render_event_unbound`, `production_event_absent`, `production_unrecorded`, `production_ambiguous`.

**The target's records are observations, never the attribution.** The receipt and render evidence
the target holds after the kernel finishes are still read and reported (`renderProvenance.observations`,
`targetConsistent`), because an operator needs to know when the target has drifted; but they decide
nothing. In the counterexample the render is bound to version 2, the substituted receipt is reported
as an observation that disagrees with the binding, the note says the target changed *after* the
render, and `job_status.render` keeps `renderedReceiptSha256` (the bound production's) and
`targetReceiptSha256AtSettlement` (what the target held) apart. The bridge reads the history
structurally — schema, version, approval id, contiguous sequence, linked events, chain head — and
does **not** recompute the kernel's hash chain, which would reimplement the kernel; the kernel
recomputes it on its next operation and refuses a broken one. What R5 does not reach is stated in
the mission's LIMITATIONS: the history is itself a file read after the kernel returned, protected by
the same repository state as the bridge's own records, and an edit to it between the kernel's return
and the bridge's read is outside the threat this repair addresses.

**What is preserved.** Unknown provenance is an outcome, not a refusal: the produced preview stands,
nothing is re-rendered or deleted, and no approval ceremony is added. Render settlement still applies
only its own render history to the record as it then stands (`SAB42` re-proves that a reservation
and a staged bundle landing during the render survive, with every decision, permit, counter, version
and receipt identical before and after). `producedVersionAtStart`, `currentProducedVersion` and
`renderedProducedVersion` remain three separate facts. Cases: `SAB38` and `SAB39` restated for the
binding, `SAB40` (the counterexample), `SAB41` (missing, changed, ambiguous, and a later act),
`SAB42` (settlement), plus the R5 regression harness in the mission's evidence, which shows R4's
source reporting version 1 and this candidate reporting version 2 with the drift observed.

## 7f. What R6 corrected

Codex's independent review of R5 found that link (2) above still *inferred* which history event
was this render. R5 selected the history's last event when it was a `rerendered` terminal whose
output digest equalled the kernel's in-process result, and bound the call to the production before
it. That equality does not identify this particular render operation: the kernel's in-process
result carries no run identity — only the output digest and the output file list — and two renders
of the same source promote the same digest (its render-evidence file is identical too), so a later
kernel render completing before the bridge's own provenance step makes the last matching event
another operation's, whose run and event identity R5 then reported as this call's. Different source
versions can also render to identical output, in which case the production R5 bound the call to was
another version's.

**This render is now identified by bracketing, and never by output equality.** Under the job lock,
*before* the kernel is started, the bridge reads the kernel's attempt history structurally and
records its event count *N* and its chain head in the render's start marker
(`render.historyAtStart`). After the kernel returns it reads the history again and requires: the
observed prefix still stands (event *N* still carries the observed chain head, so the history was
appended to and not rewritten); and the events appended since hold **exactly one** rerender attempt.
This call's successful kernel run is known to have appended exactly one rerender attempt after that
observation — the unchanged kernel appends `attempt_started(mode=rerender)` under its approval lock
before it renders and returns only after the terminal is recorded — so when exactly one is there it
is this call's, by count, whatever its output digest. The digest is checked afterwards, as
corroboration of an attempt already identified. Two or more such attempts cannot be told apart and
the bridge names **none** of them: the new closed reason `render_event_ambiguous`, with their
sequence numbers reported only as observations. The remaining links are unchanged: the identified
attempt's terminal must carry the in-process digest and be the last event of the history (otherwise
`render_event_unbound`, now with the soundly identified event reported as an observation and no
version attributed), the `produced` event immediately before the attempt is the production the
kernel rendered, and exactly one settled production of this job recorded its digests. A verified
binding states the bracket beside the event identities (`historyEventCountAtStart`,
`historyChainHeadAtStart`, `historyEventCountAtSettlement`, `rerenderAttemptsAfterStart` = 1), and
the note says so: *"after this render began, the kernel's own attempt history (N events at start)
grew by exactly one rerender attempt, and it ends with that attempt's terminal, this render (event
M)"*.

**Why the bracket establishes what it claims.** The observation before the kernel is not itself the
identity of anything; what identifies the render is the *count* of rerender attempts appended after
it, combined with the kernel's guarantee that this call appended exactly one. A rerender that began
before the observation and finished after it contributes only a terminal to the appended events,
never an attempt, so it is not counted; the kernel's own recovery of an interrupted earlier attempt
appends terminals or failures for that earlier run, likewise not counted. Two overlapping render
requests for the same job do **not** both reach `render_event_ambiguous` (the R6 text here said they
did, which was too broad; corrected at R7, and corrected additively for the historical R6 evidence in
the product's `evidence/m3a-r6-disposition/EVIDENCE_CORRECTION.md`, finding F1): the render sequence
is taken when a render starts, so at settlement the earlier-started render finds a newer sequence
and is refused `job_conflict` before any provenance assessment, and the refusal says only that a
newer render *started*, which is all the counter establishes. The later-started render that survives
that fence is verified or ambiguous according to the rerender attempts its own observed history
interval gained; a kernel failure can keep either render from settling. Wall-clock timestamps are
deliberately not used: the kernel stamps a render before it waits for its lock, so stamp order is
not event order.

**What is preserved.** The mixed-receipt counterexample (`SAB40`) still binds to version 2 with the
substituted receipt reported as drift; an unsettled production (`SAB39`) is still
`production_unrecorded`; missing, changed and ambiguous settlement evidence (`SAB41`) keep their
reasons; a later non-render act (`SAB41 (e)`) is still `render_event_unbound`; render settlement
still touches only the render's own history (`SAB42`); an ordinary render is still a verified,
usable preview; and a repeated sequential render of one version is verified and bound to its own
events (`SAB43`, second part). Cases: `SAB43` (the counterexample, over the real kernel with a
direct kernel render as the later operation) and `SAB44` (a different production with identical
output: a real fixture whose output equality is measured and reported, and a labelled synthetic
verifier fixture at the verifier boundary), plus the R6 regression harness in the mission's
evidence, which shows R5's source reporting the later render's event identity and this candidate
reporting `render_event_ambiguous`.

## 7g. What R7 corrected

Codex's static inspection of the approved R6 candidate (finding C1, recorded with Matthew's R6
disposition) found that `_kernel_history_events` parsed one read of the kernel's attempt history and
then obtained the `historySha256` it reports through a second open of the path. The unchanged kernel
replaces that history atomically on every append, so a legitimate kernel operation landing between
the two reads made the bridge report one snapshot's events with a later snapshot's digest -- an
inconsistent evidence binding, though not a wrong attribution, because the bracket argument uses
the parsed events. The R7 regression reproduces this deterministically against unchanged R6 source
(`SAB45` in this candidate's checker; the mission's harness runs the same probes on both trees),
by interposing the replacement at the reader's parse point and at R6's digest point. That is
instrumentation, labelled as such, not a measurement of Windows scheduling.

**One raw snapshot, closed before parsing.** The reader now reads the history's raw bytes once,
closes the handle, decodes them as strict UTF-8, parses them, and reports the SHA-256 of that same
buffer -- line endings included, exactly as the kernel wrote them. The digest therefore identifies
the snapshot the parsed events came from, and the binding a verified render states
(`historySha256` beside `historyEventCountAtSettlement`) is internally consistent by construction.
Nothing else in the reader changed: the structural checks, the strict-UTF-8 refusal, and the
`history_unreadable` / `history_absent` outcomes for an unparseable or unavailable history are the
same, and no lock, retry, environment allowance, generic filesystem API, new operation, or kernel
change was added.

**What this guarantees, and what it does not.** It binds the reported evidence to the history the
bridge actually observed. It does not make the file immutable afterwards; a later kernel operation
may replace it, and the bridge's before/after observation, count-based identification,
output-digest corroboration, prefix check, unique production binding, conservative UNKNOWN
outcomes and kept preview decide provenance exactly as before. It shortens the interval during
which the bridge holds the history open (a raw read rather than a YAML parse over an open stream),
which reduces but does not remove the Windows replacement contention R6 recorded as an unmeasured
concern (finding F2); no claim of collision-free operation is made.

**Metadata made coherent.** At R7 the implementation reported `0.7.0`, the contract record was
`0.7.0` and its `protocol.implementation_version` `0.7.0` (R6 left that field at `0.4.0`, finding
F3; the field has no identified runtime reader), and the check record was `0.8.0` with `SAB45`.
Since the production preparation (section 7h) they are `0.8.0`, `0.8.0`, `0.8.0` and `0.9.0`, with
SAB54. Protocol identity, schemas, the closed operation set, refusal codes, lifecycle and status
posture, and `activation: inactive` were unchanged by R7.

**Deferred, and not changed here.** A refused re-render still leaves the job record's `render`
entry as its start marker (finding F4), and the kernel's stdout is still decoded with the platform
default encoding (finding F5); neither is repaired by this candidate, and no `errors="replace"` was
added. The normal-profile Claude executable path and authentication state are out of this
candidate's scope, as are source rights, real courses, model routes and live authoring.

## 7h. What the production preparation changed (CURR-STUDIO-BRIDGE-PRODUCTION-V01-001)

On Matthew's activation plan (AC5, 2026-10-23) and the mission's addenda 01 and 02 (B1 to B6), the
production path was made ready to activate while the contract stays inactive. Each change is a case
in the checker:

- one person per production job (section 5a; SAB50);
- a job keeps its authorization kind (section 5a; SAB51);
- `capabilities` reports the contract's own state (section 5a; SAB01, SAB47, SAB48);
- activation tied by the check to one owner decision record, with its template (section 5b; SAB46
  to SAB49);
- a first draft only where the kernel will make it: the kernel's own target rule, called early, and
  no folder that already exists (section 5a; SAB53, SAB54).

SAB01 and SAB02 now state their rule for both states. SAB52 measured finding F5 with a non-ASCII
course title. The kernel's standard output held only ASCII bytes, because its JSON escapes every
non-ASCII character, so the platform's default decoding (cp1252 on the test machine) and strict
UTF-8 read it alike, and the title came back intact through the kernel's resolved plan, summary and
approval record. The case passed without a change, so the bridge's decoding was left as it is. The
implementation, the contract record and its
`protocol.implementation_version` are `0.8.0`, and the check record is `0.9.0`; the protocol
identity is unchanged. The contract's own lines stay inactive: the activation itself is Matthew's,
in his own words, recorded as section 5b says.

## 7i. The syllabus start (CURR-STUDIO-SYLLABUS-START-V01-001, 0.10.0)

Step 2 of the course flow Matthew accepted (CF1 to CF10), under the reading posture he accepted (RA1 to RA6). A job may
begin from a syllabus file. The Studio copies the file into the course's plan folder (the input root), sends the
reading and parses its reply; the bridge converts, records, reserves and checks, and **still calls no model**. Six
operations, each of one job, in order:

1. **`prepare_syllabus`** `{inputRoot, syllabusFile}` (300 s). Creates the job for its course in a state before any
   plan, or prepares it again before its reading is recorded; refuses a job that holds a plan, a checked reading or a
   reservation in flight. Converts deterministically (Matthew's S1): a PDF through the Assessment Program's own
   `extract_syllabus_text` (pdftotext page text joined by form feeds; the converter is the `pdftotext` that
   `scripts/_pdf_programs.py` finds: the file `CURRICULUM_AGENT_V3_PDFTOTEXT` names if it is set, otherwise the first
   on PATH, named by its own `-v` answer, for example "pdftotext (Xpdf)" 4.00 or "pdftotext (Poppler)" 24.04.0, which can give
   different text for one PDF), a Word file through `scripts/_docx_text.py` (its rules are in its docstring and the
   contract), and TeX, Markdown and plain text by a strict UTF-8 decode; a leading byte-order mark is removed and
   recorded. Screens the text (characters of categories Cf, Co and Cn, and Cs since addendum 02, which no converted
   text can hold; controls other than tab, line feed, carriage return and form feed; U+FFFD; "ultrathink" and
   "ultracode" in any case; an empty text) and bounds it at 65,536 bytes. Writes `syllabus-text.<sha12>.txt` and
   `syllabus-conversion.<sha12>.yml`, immutably and named by digest. Since 0.12.0 a PDF's text takes the PDF stand-ins
   first, and a character screen's refusal names its character (section 7j).
   Returns sizes, digests, the format, the converter and the screens' result, and no text. The Word reader refuses
   every damaged or unusual file by its own reasons (addendum 01): `not_a_package` (bytes that are not a ZIP package,
   and any archive or decompression error while reading any part, `_rels/.rels` included), `too_many_entries`,
   `no_document_part`, `part_too_large`, `doctype_present` (a document type or an entity declaration in any part,
   whatever its encoding: a byte check refuses one in UTF-8, and expat's own document-type and entity-declaration
   handlers refuse one in any encoding expat decodes, at the declaration's start, so no entity ever expands),
   `nesting_too_deep` (elements nested more than 256 deep, counted before the reader recurses) and `not_xml`. It
   raises nothing else, so a bad Word file is `source_rejected` with the reader's reason.
2. **`record_reading_consent`** (30 s). Records the instructor's consent to one reading of exactly that text (RC1):
   the route (route A; since 0.13.0 route A or C, section 7k), the setting that belongs to it, an attempt cap of 1 or
   2, the syllabus's role as the instructor states it, and the name
   and date. Only `approved` records. The name passes v3's name screen, the recorder is never the approver, and the
   consent expires 24 hours after it is recorded. `reading-consent.<id12>.yml` binds the text's and the conversion
   record's digests.
3. **`reserve_reading`** (30 s). Needs a standing, unexpired consent, re-hashes the files it rests on, and charges one
   attempt, as a generation is charged; the count lives on the job and only rises.
4. **`record_reading`** (300 s). Takes the reading's carrier as DATA in the closed grammar the contract states in full
   (`source_use.reading.carrier`), consumes the reservation either way, keeps the carrier in
   `_bridge/jobs/<jobId>/readings/attempt-<n>/`, composes revision 1 of an ordinary edition-0.3.0 offering record (its
   record id `coi-job-<jobId>`, the syllabus binding with its conversion block, the reading block, v3's own
   classifications), checks it with `offering-check` through its own handling of the kernel's exits, and writes it only
   when it is valid. A valid record returns the card's values within fixed bounds; an invalid one returns its finding
   codes only. Every string of the carrier, at every depth and keys included, passes the syllabus text's screens but
   the empty-text rule, or the carrier is refused `CARRIER_CHARACTER` (addendum 01), as any carrier problem is:
   nothing is composed or recorded, the attempt stays spent, and only codes come back. The screens' invisible
   characters are those of categories Cf, Co, Cn and Cs (addendum 02): Cs is a lone surrogate, one unpaired half of a
   UTF-16 pair, which strict JSON admits as an escape. A carrier holding one is refused `CARRIER_CHARACTER` the same
   way, never `internal_failure`, and never `CARRIER_SHAPE` for the lone surrogate alone, since the carrier's size
   counts it as the three bytes of its generalized UTF-8 form. Its kept `carrier.json` is the same JSON with ASCII
   escapes, for that copy only, so that it reads back to the carrier sent; every other carrier's kept copy is as
   before. The card's own cleaning stays as a second line.
5. **`record_answers`** (300 s). One answer per proposal and per blocking question no proposal answers; writes revision
   2, superseding revision 1 by its digest, each answer a decision in the words shown, kept as proposed or changed by
   the decider (Matthew's ruling CF3), only when `offering-check` passes it; otherwise refuses with the finding codes.
   Every string of the answers (their words, and every string inside their values) passes the same screens, or the
   answers are refused `malformed_request` before anything is written, naming the answer's id, the part and the
   screen, with none of its content (addendum 01); a lone surrogate there is the screen `invisible_character`
   (addendum 02).
6. **`request_plan`** (300 s). Refuses a target the bridge's early rules or the kernel's own target rule refuse, and P4
   and P5 (the bridge carries no labs); writes the run choices (plan id `cdp-job-<jobId>-r2`) and runs
   `offering-plan-request`, whose `--json` refusal now carries its blockers as structured codes; returns the plan
   request's file name. `resolve_plan` then resolves exactly that plan on the same job, which continues as any other:
   `bind_sources` with an empty list binds a permit with no sources, so a unit can draft from the plan alone.

**One person per job.** The consent's name, the answers' decider and the drafting approval's approver are one name;
another refuses `authorization_mismatch`, naming no one, on both paths. **Content-free refusals.** No refusal carries
syllabus text, carrier text or a path. **Inactive.** None of this runs on the production path while the contract is
inactive (SAB69); SAB55 to SAB72 prove the syllabus start on the synthetic path and in the active test world, SAB70
to SAB72 being addendum 01's cases, SAB70 and SAB71 extended to lone surrogates by addendum 02, and SAB66, which runs
after every other case, sweeps every response of the run.

## 7j. The PDF stand-ins and the refused character (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0)

Step 1 of the three steps Matthew accepted (TS1 to TS11), under his "Three steps v3 mission: T1–T5 as recommended, go,
subagent approved" of 2026-10-28. A LaTeX-made PDF syllabus gives pdftotext's text a U+0088 for each list bullet, and
the screens refused it as a control character; in the Studio's measurement of 2026-10-26 (its course-flow-002-design
record), every PDF refusal was that character or a zero width space.

- **The PDF stand-ins (TS3, T1).** In `prepare_syllabus`, for a PDF only, right after the conversion and before the
  64 KiB bound and the screens, each U+0088 is read as U+2022 and each U+200B is removed. The bound therefore measures
  the text that is stored and sent (U+0088 takes two bytes in UTF-8, U+2022 three, U+200B three). Both are counted,
  zeros included, in the conversion record's entry `pdf_stand_ins` `{u0088_read_as_u2022, u200b_removed}` beside
  `byte_order_mark_removed`; `prepare_syllabus` returns them as `pdfStandIns` `{u0088ReadAsU2022, u200bRemoved}` (null
  for every other format), the job's `syllabusStart` keeps them, `job_status` projects them, and
  `compose_reading_record` carries the entry into the offering record, whose contract admits it as optional from
  version 0.4.0. The converter's name and version stay pdftotext's, and nothing re-runs the converter: the text file,
  its digest, the consent, the reservation, the offering check and the plan request all bind the stored text.
- **Nothing else changes in the screens.** `screen_string`, `ALLOWED_TEXT_CONTROLS` and `HIDDEN_MESSAGE_WORDS` are
  untouched, so carriers and answers are screened exactly as before, and every other control character, invisible
  character (direction overrides included), private-use character and U+FFFD is still refused, in a PDF as anywhere.
  TeX, Markdown, plain text and Word take no stand-ins: a U+200B typed into a Markdown syllabus is still refused.
- **The refused character (T2).** A refusal by one of the three character screens (`invisible_character`,
  `control_character`, `replacement_character`) adds two details to `{where, screen}`: `codePoint`, the first refused
  character's code point as an integer (136 for U+0088), and `occurrences`, how many times that code point occurs in
  the converted text after the stand-ins. They are found, only after the screens have refused, by
  `refused_character_detail`, which asks `screen_string` itself one character at a time. No position, no neighbouring
  text and no words travel; the empty-text and hidden-word refusals add nothing; carrier refusals (`CARRIER_CHARACTER`)
  and answer refusals (`{where, answer, part, screen}`) are unchanged. The message no longer points to a text, since
  nothing is written or kept on a refusal.
- **The activation's history (T3).** The 2026-10-27 record joins the 2026-10-24 record in `activation_history` (section
  5b), and the contract and check return to their inactive form at 0.12.0 until Matthew activates it.

SAB73 to SAB78 prove it on synthetic PDFs built byte by byte with a ToUnicode map, under the pdftotext that
`scripts/_pdf_programs.py` finds (`CURRICULUM_AGENT_V3_PDFTOTEXT` if it is set, otherwise the first on PATH), whichever
it is, with every expectation computed from the converter's own output; SAB65 now expects the
two-entry history.

## 7k. Routes A and C (CURR-STUDIO-ROUTE-C-V01-001, 0.13.0)

Step 2 of the order Matthew accepted for route C (CA1 to CA8 of amendment 2 to the source-use posture, route C), under
his "Route C v3 mission: VC1–VC6 as recommended, go, subagent approved" of 2026-11-04. Route C is the decision maker's
own model connections: a model server on his own computer, or the department's server through his own SSH tunnel. For
a drafted unit or a reading on route C the same text as route A goes, in full, to the chosen connection's server, and
nothing else leaves; the connection's key goes only as the `Authorization` header to that server, which v3 never sees,
and the reply is held as route A's (the contract's `source_use.route_c`, which cites the amendment and its disposition
by path and digest). No address, port, key or connection name enters v3.

- **The admitted routes (VC2).** One tuple in the engine, `ADMITTED_ROUTES = ("A", "C")`, is what `capabilities`
  reports as `contract.routes` and `reading.routes` (in place of 0.12.0's `reading.route`) and what
  `record_reading_consent` admits, so the three cannot drift; the contract states the same list as `source_use.routes`
  and `source_use.reading.routes`. The lists are the same in either state, so only `activation` says whether anything
  runs, and a copy of the engine whose one activation line is flipped reports them.
- **The reading's consent on route C (VC3).** The consent takes route "A" or "C"; any other route, "B" or "c"
  included, refuses `authorization_mismatch` with the rule `routes_a_and_c_only`, where the route check stood (after
  the job, its state and the input root). Right after it, the setting must belong to its route: on route C exactly
  the connection's identity, `endpoint:<16 hex>@<12 hex>` (its id and its revision, lower-case, the Studio's own
  grammar); on route A today's setting pattern, never beginning with `endpoint:`. Any other pair refuses
  `malformed_request` before anything is written, with the detail `{where, rule}` and the rule
  `route_c_setting_connection_identity` or `route_a_setting_not_connection_identity`; the response never holds the
  setting. The consent's id hashes the route and the setting, as before, so a connection with a new revision takes a
  new consent (CC3). The consent's words name its route: route A's as before, and route C's in plain words ("your
  own model connection, the one the setting names"), with no address and no identity. `grants_no_authority` is
  unchanged, `other_routes` false among it. `reserve_reading`, `compose_reading_record`, `job_status` and
  `record_reading`'s `routeAdmitted` (the offering record's Course Draft route, not the model route) are unchanged;
  they already carry the consent's route and setting.
- **Drafting's route (VC4).** Unchanged: `bind_sources` takes the Studio's serialized route as an opaque label of at
  most 200 characters (an endpoint route is 144 to 196) and binds it into the permit and its digests, with no parse.
  Drafting's scope is held by the activation record's check, this text and the Studio's gate on the lists.
- **The activation's history (VC5).** The 2026-10-30 record joins the history (section 5b), and the contract and check
  return to their inactive form at 0.13.0 until Matthew activates it. The activation record's form (the check's
  `SCOPE_FORM` and the template) is a record of routes A and C: `routes: [A, C]` with `route_a` and `route_c`,
  `route_c` out of `grants_no_authority`, and `model_permission_beyond_routes_a_and_c` in place of
  `model_permission_beyond_route_a`. The listed records are read by their pins and are not checked against the new
  form.

SAB79 to SAB84 prove it with a visibly synthetic identity (all zeros): the route C consent and its id (SAB79), the
front half on route C through `offering-check` (SAB80), the refused pairs with nothing written (SAB81), the
capabilities' lists in every world (SAB82), the three-entry history and the record's forms (SAB83), and the active
sentence (SAB84). No connection is made, and nothing is sent.

## 7l. Each installation's own owner (GCS-REL-G1, 0.14.0)

Matthew's D13 of 2026-12-01, "D13: amend activation scope to each installation's own owner via G1", his choice of
option (a) in the decision table of the release's standalone web scoping. It is amendment 3 to the source-use posture,
stated in the contract as `source_use.users: installation_owner_only`, with `users_scope` and `users_basis` beside it.

- **What each owner may do.** Draft in their own installed Governed Courseware Studio, on routes A and C only: route A
  through their own Claude Code sign-in, and route C through their own model connections, as amendment 2 describes
  them with the owner in the decision maker's place. Have their own syllabi read, under amendment 1 (the reading's
  scope now names each installation's own owner and that owner's own syllabus).
- **What stays reserved, each by its own amendment.** Route B; the web site; use of an installation by anyone other
  than its owner, and real-course runs for anyone else; other people's syllabi. Also still reserved: each job's own
  approval, which its owner gives in the Studio; every source-rights and licence determination; and publication,
  deployment, LMS action, release and certification.
- **What does not change.** The bridge's run-time behaviour: its operations, keys, refusals, routes and gates. Only
  `IMPLEMENTATION_VERSION` and `protocol.implementation_version` follow the version. The bridge never reads the
  activation record, so who uses an installation is held by the record, its check and the Studio, not by the bridge.
  The `activated` sentence that `capabilities` returns still says "for the decision maker's own use": it is run-time
  text, and changing it is left to a later decision (SAB84 holds it as it stands).
- **The check (`SCOPE_FORM`).** A current record's `users` is `installation_owner_only`. A record that carries the old
  value `decision_maker_only` (SAB85, `ACT-SCOPE-USERS-OLD`), has no `users` (SAB86, `ACT-SCOPE-USERS-MISSING`), carries
  any other value (SAB87, `ACT-SCOPE-USERS-OTHER`), names the web site as its surface (SAB88, `ACT-SCOPE-WEB-SITE`) or
  admits route B, among its routes or described in its scope (SAB89, `ACT-SCOPE-ROUTE-B`), is refused by that code
  alone. SAB49 and SAB83 now expect those codes where their records admit route B, name other users or name a public
  web site; each is still refused.
- **The activation's history.** The 2026-11-06 record joins the history (section 5b), read by its pin, so its users
  scope, the decision maker alone, is not refused (SAB90). The contract returns to its inactive form at 0.14.0 until
  Matthew activates it.

## 7m. Routes A, B and C in the standalone local Studio (GCS-REL-G1B, 0.15.0)

Matthew's Gate 3 of 2026-12-05 ("Standalone Local Web Studio Pivot, superseding D5 and D14 through D18; Source-Use
Posture Amendment 4"): "Harness bridge contract 0.15.0 (G1b): Widen scope for users: installation_owner_only on
surface: standalone_local_governed_courseware_studio across three routes". It is amendment 4 to the source-use
posture, stated in the contract as `source_use.routes: [A, B, C]` with `route_a`, `route_b` and `route_c`, and as
`source_use.surface: standalone_local_governed_courseware_studio` with `surface_scope` and `surface_basis` beside it.
Amendment 3's `users`, `users_scope` and `users_basis` are kept as written.

- **What each owner may do.** In their own standalone local Studio, a single-user web application on their own
  computer, draft and have their own syllabi read on three routes: route A, their own installed, unmodified official
  Claude Code CLI or Codex CLI, which the Studio runs as a local subprocess; route B, their own key for the Anthropic
  Messages API or an OpenAI-compatible HTTPS Chat Completions endpoint, read only from an environment variable they
  name; and route C, their own OpenAI-compatible server at a loopback address, a campus server reached through their
  own SSH tunnel among them, with an optional key from an environment variable they name.
- **What stays reserved.** A hosted or multi-user web service; any model permission beyond routes A, B and C; use of
  an installation by anyone other than its owner, and real-course runs for anyone else; other people's syllabi; each
  job's own approvals, which the Studio enforces; every source-rights and license determination; and publication,
  deployment, LMS action, release and certification.
- **The Studio's obligations, not the bridge's.** Each route's transport; the key's handling (never stored in the
  Studio's configuration or written to a log); strict TLS; the destination and the payload's bounds stated in both
  approvals; the caps on calls and time; and route A's checks (a minimum tested CLI version; tools, MCP servers and
  session persistence turned off; a fresh empty working folder after the instruction-file check; the start and result
  frames verified; a stop on any tool request). The contract names them as the Studio's. The bridge still calls no
  model and opens no connection.
- **What changes at run time, and nothing else.** `ADMITTED_ROUTES` is `("A", "B", "C")`, so `capabilities` reports
  `contract.routes` and `reading.routes` as `["A", "B", "C"]`, and `record_reading_consent` admits route B. A route
  outside them is refused `authorization_mismatch`, with the rule `routes_a_and_b_and_c_only` and the words "the
  reading is permitted on routes A, B and C only" (built from the tuple in plain words; for two routes they read as
  before). On route B the setting is exactly the API connection's identity, `api:<16 hex>@<12 hex>` (lower-case),
  refused otherwise `malformed_request` with the rule `route_b_setting_api_connection_identity`; on route A a setting
  that begins with `api:` is refused as one that begins with `endpoint:` is. Routes A and B have their own consent
  words, with no address, key or identity in them. No operation or refusal code is added or removed.
- **Commit A2 (GCS-REL-G1B-B, before activation; Matthew's twelfth disposition of 2026-12-05, item 1, Q4).** Three
  more run-time changes, and nothing else. The `activated` sentence that `capabilities` returns names routes A, B and
  C, each in amendment 4's words, for each installation's own owner in the standalone local Studio, under the
  recorded owner decision, and keeps its closing claims ("Nothing is published: there is no publication, deployment,
  LMS write or release path here, and a produced draft is not an accepted course."); it no longer says "routes A and
  C only" or "for the decision maker's own use" (SAB84). On route A a setting that begins with `api:` or `endpoint:`
  in any letter case (`Api:`, `API:`, `Endpoint:` and `ENDPOINT:` among them) is refused `malformed_request` with the
  rule `route_a_setting_not_connection_identity`, and routes B and C keep their own rules exactly (RR2, SAB99).
  `capabilities`' `contract` carries one new key, `surface`: the contract's own `source_use.surface` line, read from
  the record (the first line that begins with two spaces and `surface:` inside the top-level `source_use:` block),
  never assumed, and "unknown" when the record is missing or unreadable or the line is absent or empty, so a client
  can refuse to run on anything but the surface it expects (SAB100; SAB01, SAB47 and SAB48 hold it to the parsed
  `source_use.surface`).
- **The check (`SCOPE_FORM`).** A current record's scope is routes exactly `[A, B, C]`, each described, for
  `installation_owner_only`, on `standalone_local_governed_courseware_studio`, and its `grants_no_authority` carries
  `hosted_multi_user_service` and `model_permission_beyond_routes_a_b_c`, each `false`, in place of `route_b` and
  `model_permission_beyond_routes_a_and_c`. Each departure is refused by its own code: `ACT-SCOPE-ROUTE-UNKNOWN`,
  `ACT-SCOPE-ROUTES-OTHER`, `ACT-SCOPE-HOSTED-SERVICE`, `ACT-SCOPE-WEB-SITE`, `ACT-SCOPE-SURFACE-OLD`,
  `ACT-SCOPE-SURFACE-OTHER`, the three users codes, and `ACT-GRANTS` (SAB94 to SAB97). `ACT-SCOPE-ROUTE-B` is retired.
- **The activation's history.** The 2026-12-02 record joins the history (section 5b), read by its pin, so its routes
  `[A, C]`, its surface `installed_governed_courseware_studio` and its `route_b: false` are not refused (SAB98). The
  contract returns to its inactive form at 0.15.0 until Matthew activates it with his own activation sentence, given
  after his review.

SAB91 to SAB98 prove it: the 0.15.0 forms (SAB91); a route B consent with a visibly synthetic API identity (all
zeros), its id, and route A refusing either prefix (SAB92); route B's malformed settings and the routes outside A, B
and C, refused with nothing written (SAB93); the users, routes, surface and grants codes (SAB94 to SAB97); and the
five-entry history (SAB98). SAB49, SAB55, SAB58, SAB81 to SAB83, SAB88 and SAB89 now expect the 0.15.0 forms, and
SAB65, SAB78, SAB83 and SAB90 the five-entry history; each refusal of what stays reserved still holds. Commit A2's
three changes are held by SAB84 (changed), SAB99 and SAB100. No API connection exists, no key is read, and nothing is
sent.

## 7n. Four more workflows beside the Course Draft (Studio Authoring Bridge 0.16.0, Wave 1, commit A)

Matthew's mission of 2026-12-07 starts Wave 1 of 0.16.0 in its inactive commit A, "to expose the harness's existing
ratified **Assessment Production** ... and **Weekly Instructor Guide** ... kernels to the Standalone Local Web Studio
behind the same fail-closed, approval-gated bridge discipline". The contract states it in two new sections,
`workflow_discipline` and `workflows`.

- **What 0.16.0 adds.** Four workflows beside the Course Draft, each driving its UNCHANGED kernel through that
  kernel's own command-line entry: `assessment_draft` (`scripts/_assessment_draft.py`, through
  `scripts/assessment_production_cli.py`), `assessment_program` (`scripts/_assessment_program.py`, through the same
  entry), `weekly_instructor_guide` (`scripts/_weekly_instructor_guide.py`, through `scripts/authoring_cli.py`) and
  `instructor_guide_program` (`scripts/_instructor_guide_program.py`, through the same entry). Their handlers live in
  two sibling modules, `scripts/_studio_assessment_bridge.py` and `scripts/_studio_guide_bridge.py`, over one shared
  engine, `scripts/_studio_workflow_core.py`. `scripts/_studio_authoring_bridge.py` imports them on first use and
  hands a workflow operation to its handler only after its own activation boundary, authorization and kind binding.
  There are thirty-two operations: nine for each single workflow (`<prefix>_resolve_plan`, `_bind_sources`,
  `_record_decision`, `_reserve_generation`, `_stage_source`, `_produce`, `_revise`, `_render` and `_job_status`,
  with the prefixes `assessment` and `guide`) and seven for each program (the same without `_revise` and `_render`,
  with the prefixes `assessment_program` and `guide_program`). The contract's `workflows` section lists each
  operation's closed parameters and its deadline group.
- **What stays as it was.** The sixteen Course Draft operations, their parameters, results, records and ledger; the
  source-use posture (routes A, B and C, `installation_owner_only`, `standalone_local_governed_courseware_studio`);
  the envelope, the refusal codes (none is added) and the protocol identity v0.1; the activation boundary and the
  authorization kinds; and the check's `SCOPE_FORM`. The one change to a Course Draft operation is a refusal: each of
  the sixteen refuses `job_conflict` (rule `job_belongs_to_another_workflow`) for a job id another workflow's ledger
  holds, before it reads its own, as each workflow operation refuses a Course Draft job or another workflow's job.
  The bridge still calls no model and opens no connection; the kernels' own compilers (XeLaTeX, the tagged LuaLaTeX
  toolchain, the Poppler tools and Edge) run as the kernels run them, as local programs.
- **One discipline for each workflow.** `resolve_plan` (the bridge screens the plan as requested, then the kernel
  prepares it and its approval summary), `bind_sources` (a bounded permit over selected local text sources, which
  proposes a scope and authorizes nothing), `record_decision` (the kernel's own recorder writes the approval; the
  bridge binds the affirmative to the complete scope and checks the approval's own scope,
  `private_assessment_draft_and_preview`, `private_assessment_program_drafts`,
  `private_weekly_instructor_guide_package_and_clean_pdf` or `private_weekly_instructor_guide_program`, and that each
  value of its `grants_no_authority` is false), `reserve_generation` (the allowance is spent here), `stage_source` (the
  drafted content, screened, bound to its plan and written once under the input root, at most 512 KiB a document and
  64 entries a program), then `produce`, and where a workflow lists them `revise` and `render`, and `job_status`,
  which reads only. A material change to the plan after the approval is refused `scope_drift` (rule
  `material_plan_change`). Each workflow keeps its own ledger,
  `_state/studio_authoring_bridge/workflows/<workflow>/jobs/<jobId>.json`, beside the Course Draft's
  `_state/studio_authoring_bridge/jobs/`.
- **The assessment surface is key-free.** A plan, staged source or bound source that names private material (a bank,
  a key, a rubric, a solution, a scoring guide, a secure variant, a prior assessment, a private read or a
  private-content grant) is refused `source_rejected` (rule `private_material`, or `private_path` for a source on such
  a path), and each staged source is checked by the kernel's own `source-check` before it is kept. There is NO SILENT
  FALLBACK from a tagged to an untagged appearance: a plan whose resolved `pdf_appearance` is a tagged profile is
  produced, revised and rendered only with `toolchain.texToolchainRoot`, passed to the kernel as its own
  `--tex-toolchain-root`, and is refused `malformed_request` (rule `tagged_toolchain_root_required`) without it,
  before the reservation is spent and before the kernel runs; an untagged plan takes no tagged toolchain root (rule
  `untagged_plan_takes_no_tagged_toolchain`); and the bridge never changes a plan's appearance. In a program, one
  tagged child makes the program need the root, and `produce` reports the artifacts produced, the plan's
  dispositions, whether the produced artifacts are exactly the planned ones (`producedEqualsPlanned`) and the names of
  the program's own records.
- **The guide surface is separate from it.** A guide destination that names an assessment or companion folder is
  refused `path_rejected` (rule `assessment_path`), and a destination that overlaps another workflow surface's recorded
  destination is refused `path_rejected` (rule `assessment_path_collision` or `guide_path_collision`), before any
  kernel runs; private material is refused as on the assessment surface. A program plan whose own ceiling does not
  state `no_binder: true` is refused `authorization_mismatch` (rule `ceiling`) before the kernel runs, and `produce`
  reports the weeks produced, the plan's dispositions, `producedEqualsPlanned`, the kernel's manifest digest and how
  many files named as a binder its target and delivery folders hold (`accounting.binderFiles`). A single guide's
  outputs are the review PDF in its target and the clean PDF at the plan's `delivery.clean_pdf_path`, each by name,
  digest and size.
- **Toolchains are named only on stdin.** `params.toolchain`, on `produce`, `revise` and `render`, is optional and
  holds only the keys its workflow lists (`texToolchainRoot`, `xelatexFolder`, `pdftotextPath`, `pdfinfoPath` and
  `pdffontsPath` for the assessment workflows; `edgePath`, `pdftotextPath`, `pdfinfoPath` and `pdffontsPath` for the
  guide workflows), each an absolute existing path that is not a link. It reaches the one kernel process it is named
  for as that kernel's own option or environment, is never a command-line argument or environment variable of the
  bridge, and is never reported back. `capabilities` reports `workflows` (the five names), `workflowOperations`,
  `workflowDeadlines` (30 seconds for `bind_sources`, `reserve_generation`, `job_status` and a guide's
  `stage_source`, which run no kernel, and 300 seconds for every operation that runs a kernel or a compiler, an
  assessment's `stage_source` among them, whose source the kernel's own `source-check` checks), `workflowLimits` and
  `toolchains`: yes or no for each program the
  kernels look for, as they look for it (`xelatexOnPath`, `pdftotextFound`, `pdfinfoFound`, `pdffontsOnPath` and
  `edgeFound`), and `taggedToolchainRoot: named_per_request`, with no path, version or identity.
- **What a result carries.** Display metadata, file names, digests, byte counts, counts and states only: no drafted
  content, no stderr, and no path but the caller's own declared roots (`job_status` reports the job's `inputRoot` and
  `targetRoot`). A kernel's refusal is `kernel_refused` with its bounded reason, every root and toolchain path in it
  replaced by a label. A kernel's success is structural completeness, not content acceptance, correctness,
  accessibility sign-off or release readiness.
- **The activation's history.** The 2026-12-05 record joins the history (section 5b), unedited and read by its pin,
  activated 0.15.0 and superseded by 0.16.0. The contract returns to its inactive form at 0.16.0 until Matthew
  activates it with his own activation sentence, given after his review.
- **Commit A2: amendment 5 and the workflows scope (before activation; Matthew's answers of 2026-12-07 to commit A's
  three questions).** He accepted commit A and answered: "Yes, add `workflows` to `SCOPE_FORM` (requiring the exact
  five workflows ...) with its own `ACT-` refusal code"; "Yes, add Source-Use Amendment 5 in the 0.16.0 contract
  covering all five workflows on routes A, B and C for each installation's own owner in the standalone local Studio
  (public/instructor-selected course sources only; private assessment banks, answer keys, rubrics, and student records
  remain excluded)"; and that figure attachments may be left out of Wave 1, as a later additive item. So:
  - **Amendment 5 to the source-use posture** (`source_use.workflows`, `workflows_scope` and `workflows_basis`): on
    routes A, B and C, for each installation's own owner in the standalone local Studio, the Studio may draft in the
    five workflows, `course_draft`, `assessment_draft`, `assessment_program`, `weekly_instructor_guide` and
    `instructor_guide_program`. For each of the four added workflows what may leave the Studio on a route is what may
    leave it for a drafted unit: the fixed drafting rules, the approved plan's listed fields and the selected public
    or instructor-selected course sources its own permit binds. Private assessment banks, answer keys, rubrics,
    solutions and every other private assessment material, and student records, are excluded on every route and in
    every workflow, and any workflow beyond the five stays reserved.
  - **The workflows scope.** `SCOPE_FORM` gains `workflows`, the five in the engine's order, and a current record
    whose `scope.workflows` is anything else is refused by its own code, `ACT-SCOPE-WORKFLOWS` (section 5b). The
    template carries the five. The records the history lists are read by their pins and are not held to it.
  - **The active sentence** (`capabilities`' `activated`) also names the five workflows and amendment 5's sources:
    "... for each installation's own owner in the standalone local Studio, across five workflows (Course Draft,
    Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program), from public or
    instructor-selected course sources only (no private assessment bank, answer key, rubric or student record), under
    the recorded owner decision. ..." Nothing else changes at run time.
  - **Figures** stay out of the Assessment Draft's staged source in Wave 1; attaching them is a later additive item.
- **Commit B: the activation (2026-12-07).** Matthew's sentence, "Bridge 0.16.0 activation (2026-12-07): I activate the bridge contract 0.16.0 (source-use amendment 5) for each installation's own owner in the standalone local Studio on routes A, B and C across Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program.", recorded verbatim in
  `decisions/integration/studio_authoring_bridge_activation.2026-12-07.yml` with the scope of routes A, B and C, each
  installation's own owner, the standalone local Studio and the five workflows, activates contract 0.16.0 and check
  0.16.0 as they stand after commit A2, by their SHA-256. The contract keeps 0.16.0 and moves to its active form;
  the six earlier records stay unedited in its history. The Studio runs its own sealed engine, which carries 0.14.0,
  until a Studio package carries a later commit.

SAB101 to SAB110 prove it, through the real transport and the real kernels, in synthetic worlds outside this
repository, with the interpreter's network audit hook on every Python process: the inactive contract refuses each of
the thirty-two operations under production authorization `contract_inactive` before any root is read and admits the
synthetic path for each workflow, and the active contract admits the same requests past the boundary (SAB101); the
capabilities, the unchanged sixteen, the contract's `workflows` section and operations outside the set (SAB102); the
Assessment Draft from plan to render, untagged through XeLaTeX, with a key or rubric in the plan or the drafted
content, a ceiling short of key-free, a private source path and a tagged toolchain for an untagged plan refused, and
a changed plan and a changed resolved plan refused as drift (SAB103); a tagged plan refused without its root before
the reservation is spent and before the kernel runs, with no fallback, and, where `V3_TAGGED_TOOLCHAIN_ROOT` names a
tagged toolchain on the machine that runs the check, produced and rendered tagged (SAB104); the Assessment Program
from its synthetic syllabus to each child draft and the program's accounting, with a revise step, a missing child and
a child carrying a key refused (SAB105); the Weekly Instructor Guide from plan to its clean PDF, a render through Edge
and a revision, with a destination on the assessment surface, private assessment paths in the plan, a document bound
to another plan and a destination overlapping the other surface's in either direction refused before the kernel
(SAB106); the Instructor Guide Program with no binder, and a plan without `no_binder: true`, a revise step and a
missing week refused (SAB107); job ids refused across workflows in both directions, and each ledger holding only its
own jobs (SAB108); no network event, no machine path outside the declared roots, no traceback and no drafted content
in any workflow response (SAB109); and the six-entry history (SAB110). Commit A2 adds SAB111: the contract's
`source_use.workflows`, `SCOPE_FORM`, `capabilities` and the template name the same five workflows, amendment 5's
scope and basis say what it admits and excludes, and a current record with any other `workflows` (none, one, four,
six, another order, another case, a repeat, a name outside the five, one word for all) is refused
`ACT-SCOPE-WORKFLOWS` alone; SAB84 holds the sentence's new words, and SAB98 and SAB110 expect `ACT-SCOPE-WORKFLOWS`
beside their other codes for an earlier record read as the current one. SAB65, SAB78,
SAB83, SAB90, SAB91 and SAB98 now expect 0.16.0 and the six-entry history, and SAB18 admits the three new modules.
Since the 2026-12-09 owner epoch selects the weekly teaching format's second edition (0.2.0, the calm layout), SAB106
and SAB107 stage the weekly teaching validator's Week 5 record held to that edition's caps, check that every weekly
plan they produce from binds the 2026-12-09 epoch and the second edition's pair, and name Poppler's `pdftotext` and
`pdfinfo` through `params.toolchain`, as the Studio does; where the `pdftotext` found is not Poppler's, each checks
instead that production is refused by name and delivers nothing, and says the calm production was not exercised.

## 8. What this candidate does not establish

Passing checks are engineering evidence. This candidate has not been accepted, integrated,
activated, or selected. Version 0.10.0's syllabus start, and version 0.12.0's PDF stand-ins, have read no real
syllabus and sent nothing to any model: their cases convert synthetic syllabi and read hand-written carrier fixtures.
Version 0.13.0's route C has made no connection: its cases name a synthetic identity only. Version 0.14.0 changes who may
use routes A and C and nothing the bridge does; its cases are activation records in test worlds only. Version 0.15.0's
route B has made no connection and read no key: its cases name a synthetic API identity only, and its scope cases are
activation records in test worlds only. Version 0.16.0's four workflows have drafted nothing from a real course: their
cases drive the unchanged kernels over the kernels' own synthetic fixtures, in evaluation worlds outside this
repository, and a kernel's success there is structural completeness only. Its contract stays proposed and inactive; a
human disposition must review the
source-use contract before any live use, and a real-course pilot needs its own named syllabus,
sources, target and approval. Structural validity of a staged draft is not a finding of factual or
pedagogical correctness, rights clearance, accessibility sign-off, or release readiness.
