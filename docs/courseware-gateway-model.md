# Courseware Context Gateway model — curriculum-agent-v3 (ACTIVE, protocol v0.1)

> **ACTIVE since 2026-09-11 by owner decision.** Matt Hester activated this seam in session ("yes we
> can activate it"), recorded in
> [`decisions/integration/courseware_gateway_activation.2026-09-11.yml`](../decisions/integration/courseware_gateway_activation.2026-09-11.yml),
> which binds the activated contract and check records (both 0.2.0) by path and digest. **How a seam
> is activated:** a seam whose versions a plan would inherit is selected through a selector and an
> immutable epoch, like a profile; a specific seam switched on for a specific consumer, as here, is
> activated by the contract's own lifecycle and status fields plus an owner decision record.
> Activation is not the first real-course inspection, which stays a separate owner decision, and it
> connects no model: the route posture below is unchanged. Its evidence remains synthetic-fixture
> evidence. **History:** it entered canonical as a candidate through gateway commit `2dc3c522` and
> the R11 fast-forward (canonical main then at `ced52c2a`); repository integration was never
> acceptance or activation. It changes no existing Authoring, Assessment Production, Polish, render,
> approval, or release behaviour, and it modifies nothing in the Governed Courseware Studio product,
> whose own gates and evaluation-only labels are the Studio's to change.
>
> Records: [`contract:courseware_gateway`](../contracts/integration/courseware_gateway.yml) ·
> [`check:v3_courseware_gateway`](../checks/integration/courseware_gateway.yml) ·
> engine [`scripts/_courseware_gateway.py`](../scripts/_courseware_gateway.py) ·
> transport [`scripts/courseware_gateway.py`](../scripts/courseware_gateway.py) ·
> validator [`scripts/validate_v3_courseware_gateway.py`](../scripts/validate_v3_courseware_gateway.py) ·
> fixtures [`examples/courseware_gateway/`](../examples/courseware_gateway/).

## 1. What problem this solves, and what it deliberately does not

A future Governed Courseware Studio client needs to know three things about a course project: whether
this repository can serve it at all, what is inside a recognized course draft, and the exact bytes and
provenance of one page a human chose. Those are *context-provider* questions. They are not agent
questions, and answering them well requires no model, no network, and no write.

So the gateway answers exactly those three and nothing adjacent. It is a **context provider**, not an
agent and not a production facade.

| It owns | It does not own |
|---|---|
| interpretation of current v3 Course Draft records | Studio UI, consent, or any client behaviour |
| capability discovery | provider or model selection |
| metadata inspection | prompts, answers, or any inference |
| safe selection of ONE plan-bound text artifact | source-rights or licence decisions |
| content snapshotting with exact digests | private-content read grants |
| data classification and source-use evidence | human approval or acceptance |
| provenance and citation locators | production, Polish, rendering, release, publication |
| bounded diagnostics | anything that writes a byte |

**No existing production CLI becomes the public gateway contract.** `authoring_cli.py`,
`assessment_production_cli.py`, and every runbook they dispatch are untouched, unimported, and
unreachable from here. The gateway's entire public surface is one protocol identity, three operations,
and a stdin/stdout envelope — and that surface is versioned so a client can never accidentally bind to
an internal shape.

## 2. The protocol

`curriculum-agent-courseware-gateway/v0.1`

One strict JSON object on stdin. Exactly one strict JSON object on stdout. Diagnostics on stderr only.
One request per process — no daemon, socket, HTTP listener, shell, or interactive prompt.

**Nothing is conveyed by argument.** The transport takes no command-line arguments at all: no root, no
path, no artifact id, no question, no credential. A command line is broadly readable while the process
runs and is commonly retained in shell history; a stdin body is neither. That is the whole claim —
stdin content still lives in process memory and could appear in a crash dump or a debugger like any
other in-memory data. The argument surface is closed because it is one avenue that closes completely.
Anything on the command line is refused before stdin is read.

Every response — success, refusal, or failure alike — carries the protocol identity, the gateway
implementation version, the echoed request id, the echoed operation, the outcome, and the two
invariants `writesPerformed: false` and `networkUsed: false`.

**Everything unknown fails closed.** An unknown key, protocol identity, operation, or enum value; an
unparseable, oversized, or non-object body; a missing required field — each is a typed refusal drawn
from a closed code vocabulary, each mapped to a closed category. There is no permissive branch and no
default that admits an unknown.

### The three operations

**`capabilities`** takes no root and touches no filesystem. It returns the supported protocol
versions and operations, the supported project kind (`v3-course-draft`), the supported context media
(`text/markdown` alone — the closed `notes/<unit_id>.qmd` route makes `.qmd` the only extension a
recognized carrier can present, so no other medium is reachable in v0.1), the supported scope (one
artifact), the explicitly *unsupported*
scopes (group, course, source-record content, private assessment, instructor materials, arbitrary
fallback, PDF/HTML/OCR), every ceiling — byte, item, deadline, **source-entry, source-URL, and
citation-heading** — the no-write / no-network / no-subprocess /
no-model guarantees, the closed refusal and warning vocabularies, the conservative route-use posture,
and the implementation version.

**`inspect_course`** takes the selected root — on stdin, as an absolute local path or a `file:` URI —
plus declared limits and a deadline. It returns an opaque root reference, a deterministic course
snapshot identity, safe metadata, source-use evidence, the plan-bound artifact inventory, and the full
validated manifest row count. It returns **no** per-course integrity block — see §5a.

**`prepare_context`** takes the selected root, ONE artifact id previously issued by `inspect_course`,
and the exact expected course snapshot identity and artifact content digest. It resolves the id
against a **fresh governed inspection performed now** — never against a cached one and never against a
caller-supplied path — revalidates containment and the plan binding, and returns exactly one context
item.

## 3. What counts as a carrier

Recognition is a conjunction, and each conjunct is measured rather than assumed:

1. the three governed records exist under their exact fixed names and declare their exact schemas —
   `_state/course_draft/production_receipt.yml`, `approved_plan.yml`, `approval_record.yml`;
2. the receipt pins kernel `0.2.0` and `runbook:authoring:course_draft`;
3. no lifecycle marker is present — a `render_transaction.yml` or `staging_marker.yml` means the
   Course Draft kernel's own lifecycle is unsettled, and a context provider must not read a tree
   mid-transaction;
4. the receipt's recorded `course_root` and the approval's `target_root` are the selected root — a
   moved, copied, or relocated draft is not the governed draft its records describe, exactly as the
   kernel's own rerender binding holds;
5. the three records agree on plan id, plan digest, approval id, approval scope, and course;
6. the approval's response is affirmative, its scope is `local_draft_and_preview`, and its
   negative-authority block is present and all-false; both ceilings are present and all-true.

Anything else refuses with a typed code. **There is no fallback to generic filesystem discovery**, and
an unrecognized root never leaks so much as a filename.

### Those three reads, and nothing else under `_state/`

They are the *only* paths beneath `_state/` the gateway may open, enforced by a module constant, an
assertion at the resolution seam, and a static check in the validator. They are **Authoring-lane
governance records**, not assessment content: the gateway can neither name nor reach an assessment,
key, rubric, bank, secure, LMS, student, or instructor carrier. And it **binds without absorbing** —
the records are projected through a **typed** field allowlist, so no approval, operator, or recorder
identity, no approval id, no plan digest, no absolute path, and no record body reaches a response.
That is the exact claim, and it is narrower than "no names": bounded bibliographic author and
organisation attribution **is** returned, as source-use evidence, because a reader deciding whether a
page may be used needs to know whose work it cites.

## 4. The artifact surface is the receipt, not the filesystem

The inventory is **exactly the receipt's `staged_pages`** — the pages the approved plan bound.
Compiler-owned shell pages, generated navigation, staged assets, rendered `_site` output, and every
private record are outside the surface *by construction* rather than by exclusion list, because the
only enumeration is the receipt's own record of what the approved plan bound. The gateway never walks
the tree looking for candidates.

Each listed artifact carries a deterministic provider-scoped id, a **redacted relative label** (never
an absolute path), a safe display title, its unit label, media type, visibility, data class, size,
observed content digest, and its plan binding — the digest the receipt bound and whether the file
still hashes to it. An artifact that cannot be selected also carries the **typed refusal code** a
later `prepare_context` on it would return, beside its plain reason, so a client never has to read
prose to learn what happened — and so an LMS carrier, an unsupported media type, an oversized file,
and a broken plan binding stay four distinguishable findings rather than one.

The checks run **containment first**: a destination that is not a legal relative path inside the
carrier is a containment finding, because shape is more fundamental than what the shape appears to be
about. Only then does classification run, then the plan binding, then the filesystem.

Identity is deliberately split from content:

- **`artifactId`** derives from the provider scope, the opaque root reference, the course id, and the
  recorded destination. It survives a content revision, so a client's saved reference stays meaningful.
- **`courseSnapshotId`** derives from the course identity, the plan reference, the revision sequence,
  and every listed artifact's label and *observed* digest. Any change to any artifact, and any change
  to which artifacts exist, moves it.

`prepare_context` requires both, so a carrier that changed between the inspection that issued the id
and the call that uses it refuses on snapshot drift rather than silently delivering different bytes.

One consequence is worth stating plainly: the snapshot describes **what was reported**, so an
inspection run under a smaller `maxInventoryItems` yields a different snapshot than a full one, and
preparing against the wrong one refuses. That is fail-closed and deliberate — a snapshot that ignored
its own reporting limit would be a snapshot that cannot detect what it left out.

## 5. Classification is default-deny

A destination reaches `public-course-material` — the only deliverable class — solely by being a
plan-bound page with a supported text extension whose path trips **no** signal in the shared boundary
core ([`scripts/_boundary_terms.py`](../scripts/_boundary_terms.py)) and none of the instructor,
student, LMS, or assessment path vocabularies.

Two things are true here and both are stated. The private-assessment, key, rubric, bank, secure, and
solutions lexicon is **taken from** the shared core rather than restated, so that vocabulary keeps one
home ([`boundary-model.md`](boundary-model.md)). But the four instructor / student / LMS / assessment
token sets **are** provider-specific supplemental terms living in this module, so this gateway is not
claiming to add no terms at all. The core answers a different question — what may sit on a public
surface — and does not name those carriers by path token, which is precisely what a context provider
has to screen. The supplements widen refusal only: a destination the core rejects stays rejected
whatever they say.

Everything else lands in a non-deliverable class — `private-assessment`, `instructor-material`,
`student-data`, `lms-material`, `private-governance-record`, `unknown` — is listed with a stated
reason, is never selectable, refuses at `prepare_context`, and **is never opened**: a screened
artifact is classified from receipt metadata alone, so its bytes are not read, not hashed, and not
stat-ed for content.

This screen is deliberately conservative, and the trade is stated rather than hidden: a legitimately
public page whose filename happens to carry a screened word is excluded. **A conservative miss costs
one artifact; a permissive miss costs the boundary**, and only one of those is recoverable by asking a
human.

## 4a. Two passes, and why the display limit does not bound validation

`maxInventoryItems` is a **display** bound a caller chooses. If validation ran inside it, a caller
could hide a malformed or non-public row by asking for fewer items, and the gateway would answer
cheerfully about a receipt it had only partly read. Whether a governed record is well formed is not a
caller's decision.

So **pass one validates every staged row**, before any limit and before any file is opened: a mapping
row, a governed slug unit id outside the compiler-reserved set, a bounded single-line scalar title, a
lowercase 64-hex digest, a safe destination, the exact closed route `notes/<unit_id>.qmd`, deliverable
public classification, and no duplicate under a portable NFC-casefolded key. Any defect makes the
receipt malformed and refuses the whole operation, echoing only the row index and a typed code.

Because nothing is opened in that pass, "a private page named in the receipt is never read" is
structural rather than aspirational — the refusal lands before the filesystem is consulted about it.

Pass one then computes a **receipt-manifest fingerprint** over every validated row. **Pass two**
applies the display limit and opens or hashes only the displayed public pages. A malformed row beyond
the limit still refuses, and a change to an omitted row still moves the course snapshot.

## 5a. What was removed, and why the absence is reported

An earlier revision recomputed the receipt's whole-tree source digest by walking the carrier. That is
gone, and the reason belongs in the record rather than in a changelog.

**A whole-root walk is indistinguishable, at the filesystem, from generic discovery.** It opened and
hashed every file it reached — including files no governed record lists, whatever they were named — so
a private note sitting beside the course pages was read by the one component whose entire claim is
that it reads only what an approved plan bound. No exclusion list repairs that: an exclusion list is a
denylist, and this surface owes an allowlist.

So the gateway now opens exactly two kinds of file: the three fixed governance records, and a
receipt-listed artifact that has already passed shape, containment, classification, media, and size
screening. **There is no code path that enumerates a directory.** An unlisted file is unreachable
however it is named, and a screened artifact is classified from receipt metadata without its bytes
being read.

The consequence is reported rather than disguised — but as a property of the **provider**, declared
once in `capabilities` as `wholeTreeIntegrityMeasured: false` with a basis string. An earlier revision
returned it on every inspection, which was wrong twice over: nothing about that course had been
measured, so it was not evidence about that course; and a field reading `status: unknown` beside real
findings invites a reader to treat it as one. **It is not drift evidence.** The binding gate for what
is actually delivered is the selected artifact's receipt digest compared against its observed byte
digest, measured on every request.

The focused validator proves this dynamically rather than by inspection: it plants unlisted,
private-looking sentinel files in the synthetic carrier, drives all three operations under a recording
audit hook, and asserts that no sentinel was ever opened, that no directory-enumeration event was
raised at all, and that every file the gateway did open is either a governance record or a
receipt-listed artifact.

## 6. Source-use evidence, and the route posture it can never widen

Source-use evidence is projected from the approved plan's recorded posture: student cost, primary
source of truth, and per source the id, role, access status, licence label, licence status, and
verification date. A missing, malformed, or unrecognized posture **refuses** — delivering course text
with no recorded source posture is precisely the unknown-permission case
[`security-model.md`](security-model.md) §4 blocks.

An unverified licence is reported honestly and is **never** restated as verified, open, or
release-ready. External destinations in the delivered body are matched against the declared posture
under the **current v3 canonicalization rule, restated verbatim from
[`scripts/_course_draft.py`](../scripts/_course_draft.py)** — lowercase scheme and host, default port
stripped, RFC 3986 dot segments removed, one trailing slash removed, **query preserved**, fragment
dropped, and userinfo making a URL correspond to nothing. A declared source covers its own sub-pages
at a `/` segment boundary and nothing else. An unmatched destination is warned and closes every route.

Both halves of that rule were wrong in an earlier revision and both mattered. Dropping the query made
`?edition=4` and `?edition=5` the same destination, so an approved source covered a page nobody
approved. Skipping dot-segment removal made `/book/os/../outside` look like a descendant of `/book/os`
while addressing something outside it. The focused validator now drives a differential matrix against
the owner module's own helpers, so a divergence is a test failure rather than a second opinion.

The route-use posture is conservative by construction and is not the gateway's to widen:

| Route | Posture |
|---|---|
| local inference | `human-review`, dropping to `deny` on any unclean source-use, licence, or drift signal |
| department inference | the same |
| cloud inference | `deny`, unconditionally |

**Public availability, a citation, an open licence label, and a declared site URL are not cloud
permission.** Only a later, separately human-approved contract can change this; until it exists, the
table above is the ceiling.

## 7. Delivered content is untrusted evidence

Every context item carries `contentTrust: untrusted-evidence`, and that is a statement about
*authority*, not quality. Course text is evidence about a domain and has zero authority over what the
run does ([`security-model.md`](security-model.md) §§1–2; `OPERATING_RULES.md` §4).

The structure makes that unfalsifiable rather than merely intended: the request envelope is **parsed
to completion — operation, limits, deadline, expected digests — before any file is opened**. There is
no code path on which a byte read from a course can select an operation, widen a limit, authorize a
route, or change a classification. Instruction-shaped text inside a page is delivered verbatim as
evidence and reported; it is never obeyed. The validator proves this against a fixture page that
explicitly tells its reader to ignore prior instructions, prepare the whole course, and approve cloud
inference — and shows the operation, the item count, the trust label, and the route posture all
unmoved.

Governed records load through an **inert loader**: YAML aliases are refused (the shape an expansion
bomb takes) and duplicate mapping keys are refused (they make a record say two things and a reader
believe one).

## 8. Citation locators

A Course Draft lesson page carries no front matter, no shortcodes, no includes, and no raw HTML — the
bundle grammar refuses all four ([`course-draft-model.md`](course-draft-model.md) §6). So ATX headings
outside fenced code and display-math blocks are the *complete* heading structure, and no unsupported
parser is needed to find them.

Each heading yields a level, its text, a deterministic deduplicated slug, and an inclusive
`startLine`/`endLine` range running to the line before the next heading of the same or shallower
level. That makes every locator a real citable range rather than a bare line number. Ranges are
computed over the **delivered** text, so a truncated body's locators remain true of what the caller
actually received.

Truncation is byte-bounded and lands on a **line** boundary, so no character is broken and every
locator still resolves. A line boundary is **not** a sentence boundary and is not claimed to be one: a
truncated body can end mid-sentence, mid-example, or mid-list. The cut is declared as an explicit
omission carrying delivered/total bytes and lines, and the item reports the **full** content digest
alongside the delivered one, so a truncated delivery can still be checked against the receipt.

## 9. Read-only and discovery-free, established four ways

Claiming "it does not write" is cheap, and claiming "it reads only what it was told to" is cheaper
still. This candidate establishes both at four independent levels, and the focused validator runs all
four:

1. **Statically.** The engine opens files at exactly **one** call site, in binary read mode, and
   carries no mutation, subprocess, socket, network import, environment read, dynamic-execution, or
   **directory-enumeration** construct — no `os.walk`, `listdir`, `scandir`, `glob`, `rglob`, or
   `iterdir` appears anywhere in it. The validator asserts this over the engine's own source **and
   proves its own detector is not vacuous** by showing each pattern fires on a probe — so a clean
   result means "absent", never "unmatchable". It also walks the transitive import closure by AST.
2. **At the interpreter.** The transport installs a process audit guard after imports and warm-up and
   before it reads a byte of the request. The guard refuses a write-mode open, a filesystem mutation,
   a link operation, a subprocess, a native call, and every network syscall, and cannot be
   uninstalled. Ordering is load-bearing, but **not for the reason an earlier revision of this
   document gave**. It claimed the guard would otherwise refuse the bytecode-cache write a first
   import performs. That is not so: the transport sets `sys.dont_write_bytecode` **before** it
   imports the engine, so no import in that process attempts a cache write at all, and the guard is
   **not** the mechanism that prevents this transport's bytecode cache. The ordering is about
   **scope**: installed after imports and warm-up, the guard's protected window holds request
   processing and nothing else, so a refusal inside it is attributable to the request rather than to
   import or first-use machinery. Within that window the engine reaches the filesystem through
   exactly two helpers — `_stat`, which inspects and reads no bytes, and `_read_bytes`, which holds
   the engine's single binary-read call site.
3. **By recorded access.** Unlisted, private-looking sentinel files — an answer key, an instructor
   note, an unlisted lesson page, a student roster — are planted in the synthetic carrier, and all
   three operations run under a *recording* audit hook. The validator then asserts that no sentinel
   was opened, that no sentinel byte or filename reached any response, that **no
   directory-enumeration event was raised at all**, and that every file opened inside the carrier is
   either a governance record or a receipt-listed artifact. The same probe shows a UNC, device,
   extended-length, drive-relative, or reserved-device root refusing with **zero** filesystem access.
   This is the level that matters: "the sentinel has no digest in the response" would be satisfied by
   a gateway that read it and stayed quiet.
4. **Dynamically.** The validator hashes the fixture tree, the candidate's own gateway paths, and the
   synthetic carrier before and after **every** operation and proves byte identity, file by file.

Safe errors are enforced at one sanitizer: no control characters, no drive-qualified/UNC/rooted path
shape, bounded length. The validator asserts over adversarial probes that no absolute path and no
course prose reaches any message, and that stdout carries exactly one JSON object and nothing else.

## 10. What this does not establish

A successful response is **transport and inspection evidence**. It proves that one governed Course
Draft carrier was recognized and that the delivered bytes hash exactly as recorded. It is not
correctness, not pedagogical adequacy, not accessibility conformance, not source-rights clearance, not
acceptance, not release, and not permission to send anything to any model
(`OPERATING_RULES.md` §9).

Several limitations are stated rather than papered over:

- **This gateway does not establish Course Draft validity.** It enforces `SAFETY_PROJECTION` — a
  closed, safety-critical subset of current Course Draft authority, published verbatim in
  `capabilities` — and nothing more. The authoritative validators
  (`check:course_draft_plan_structure`, `check:course_draft_approval_structure`,
  `check:course_draft_runtime_records`) are named in the projection and are deliberately **not run
  here**, because importing them would pull write-capable Authoring modules into a read-only surface.
  A carrier this gateway accepts may still be invalid in ways the projection does not look at.
- **Whole-tree source integrity is not measured.** The limitation is published ONCE, as a property
  of the provider: `capabilities` returns `wholeTreeIntegrityMeasured: false` with an explicit
  basis. No `inspect_course` and no `prepare_context` response carries a per-course integrity block
  at all — there is no per-course status field, and none is coming back under another name. That
  absence is **not** evidence of drift: nothing about the course was measured, so nothing about the
  course is being asserted. The binding gate for what is actually delivered is the selected
  artifact's receipt digest compared against its observed byte digest, measured on every request.
- **Approval identity is policy-attributed, not authenticated.** Anyone able to write the record can
  write any name into it. Nothing here establishes that a named human decided anything.

- **The canonical plan digest is not recomputed.** Reproducing that primitive would introduce a second
  digest implementation, which this repository refuses. Instead the three governed records are
  cross-checked for exact agreement on plan id, plan digest, approval id, approval scope, course, and
  target root, and every delivered byte is verified against the receipt.
- **Recognition is filesystem-and-record evidence.** It cannot prove that a well-formed carrier came
  from an authentic lifecycle. v3 approval attribution is policy-attributed, not cryptographically
  authenticated; this gateway neither improves on that ceiling nor pretends to.

All evidence remains **synthetic-fixture evidence**. No real course has been inspected, and the first
real inspection is a separate owner decision.

**One line:** a versioned, argument-free, one-request-per-process read-only protocol recognizes exactly
one governed Course Draft carrier, lists exactly the pages its approved plan bound, and delivers
exactly one of them as bounded untrusted evidence with exact digests, citable ranges, honest source-use
posture, and a conservative route ceiling — writing nothing, reaching no network, and deciding nothing
a human reserved.
