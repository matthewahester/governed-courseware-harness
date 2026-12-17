# Polish change-set authorization — curriculum-agent-v3

> A **preview-bound**, reusable authorization layer for Polish writes. It separates the **human
> decision** (a short, plain-language approval) from the **audit-grade authorization record** the
> harness materializes behind it. It extends the existing Polish workbench + external-operation
> adapter minimally; it introduces no fourth proof, no new owner lane, and no general permission
> framework. Read [`polish-model.md`](polish-model.md) and [`authority-model.md`](authority-model.md)
> first — this file refines the **apply** step of that model, nothing above it.

## 1. The governing invariant (what this tranche adds)

> **Every Polish write is bound to the exact previewed change set it was approved for, by an immutable
> canonical preview digest. An approval authorizes one bounded, coherent, previewed batch — no more.**

Concretely: a course-writing `apply` is refused unless a write authorization names the **canonical
preview digest** of the change batch being applied. If the preview is altered after approval (its
transform, target, lane, surface, ceiling, findings, or expected bytes change), its digest changes and
the earlier approval no longer matches → **fail closed**. This closes the gap the Integral Transforms
pilot exposed: previously a grant bound only to *operation + finding + target*, so a re-previewed
transform under the same finding/target would still have applied.

The user-facing principle is unchanged in spirit but now realizable simply:

```text
show the proposed change → ask one clear question → record the decision precisely → apply only what was approved
```

## 2. Two events, never one untyped state

A single natural human response ("Yes, apply it.") may create **two linked, typed records**, never one
blurred flag:

| event | record | who decides | who materializes |
|---|---|---|---|
| **substantive answer** (what the notation/wording should be) | a `passed_by_human` **answer** decision on the finding | the human (`--answer`) | the interface |
| **write authorization** (apply this exact preview) | a `passed_by_human` **write-authorization** decision + the durable grant | the human (`--by`) | the interface |

They are linked by the shared `authorized_preview_id`. A finding that is *not* `awaiting_human`
produces only the write-authorization event.

## 3. Plain-language approval → durable record (decision ≠ materialization)

The primary path is the operator command **`approve --by "<human>" --response "<their words>" [--answer "<text>"]`**. It:

1. requires a **previewed** change batch on disk (no preview → refuse);
2. requires an **affirmative** response, given literally and never assumed (`--response` is required since
   2026-12-12; a decline is recorded, never applied);
3. computes the canonical **preview digest**;
4. if a finding is `awaiting_human`, records the **substantive human answer** (scope auto-named to the
   finding; `answered_by` = the human; `human_supplied: true`);
5. **materializes** the `polish_write_authorization` grant — derived entirely from the previewed batch +
   spec — bound to the preview digest;
6. records the **write-authorization** decision (`passed_by_human`).

The grant is a record of a human decision; it is **not** claimed to be hand-authored. Provenance makes
the distinction explicit and is mandatory on a materialized grant:

```yaml
authorized_by:        Matt Hester            # the human who decided (never a machine/model/state/report)
decision_maker:       Matt Hester            # the human, restated for the record
decision_source:      direct_human_approval  # vs. explicit_grant_file (a hand-authored advanced grant)
recorded_by:          polish_operator_interface   # the interface that WROTE the file (not the decider)
authorized_preview_id: <canonical digest>    # binds this approval to one exact preview
```

A machine may *materialize* the record but may never be the `authorized_by`/`decision_maker`
(`non_human_authorizer` gate, reused unchanged). The hand-authored explicit grant file
(`decision_source: explicit_grant_file`) remains available as the **advanced / audit** path; it is no
longer the only conceptual path.

## 4. Exact-preview binding — the canonical digest

The digest is a SHA-256 over a deterministic JSON serialization of exactly the authorization-bearing
fields (nothing volatile):

- `operation_id`
- `artifact_root_id` (the spec's declared, root-relative artifact_root — machine-independent)
- canonical target paths: `course_target` (policy) + `sandbox_target` (physical `_state` working copy)
- `owner_lane`, `target_surface`, `authorization_ceiling`
- `finding_refs` (sorted)
- `transform_kind` + `transform_payload` (the bounded replacement or single-file unified diff)
- `preimage_canonical_sha256`, `postimage_canonical_sha256`
- `required_checks` (sorted)
- `source_line_endings`, `output_line_ending_policy` (see §6)

The digest is recomputed **fresh** at apply time from the reviewed declarative repair record over the
current sandbox preimage — never trusted from the persisted batch — then required to equal the grant's
`authorized_preview_id`. Same materialization policy governs **preview → expected-postimage → apply →
recheck → rollback**.

## 5. Batch coherence — one approval, one coherent batch

One approval may cover a batch of changes only when every change shares a compatible: **owner lane ·
target surface · authorization ceiling · private-content posture · commit/publication boundary ·
substantive risk category**. Changes that differ materially on any of these are **split** into separate
single-authorization batches (never one heterogeneous approval). The reusable predicate
`change_batch_coherent(descriptors)` states this rule; `enforce_owner_scope` already fails closed on a
mixed owner/surface manifest, and the predicate adds the ceiling/posture/boundary axes. This is a
structural rule, not an optimizer.

## 6. Line-ending & byte-identity model (explicit hash semantics)

Each hash now has one stated meaning. `scripts/polish_lineends.py` is the single source:

```yaml
source_bytes_sha256:          # raw bytes of the external source (course) file, as-is on disk
source_line_endings:          # lf | crlf | none  (mixed / non-utf8 -> fail closed, unsupported)
utf8_bom:                     # whether the source carried a UTF-8 BOM
canonical_text_sha256:        # sha256 of the LF-normalized, BOM-stripped canonical text (== the
                              #   working copy's bytes; == the repair record's preimage_sha256)
output_line_ending_policy:    # preserve_source (default): a future PROMOTE re-materializes the source's
                              #   own endings/BOM; the governed _state write itself is always canonical LF
expected_output_bytes_sha256: # bytes a PROMOTE to the live source would produce under the policy
```

Doctrine:

- The **governed `_state` working copy is always canonical LF**, staged through the LF-normalizing
  `stage_artifact` — never `shutil.copyfile` (which preserved CRLF and made expected-postimage and
  physical-byte conventions disagree in the pilot). Preview/apply **fail closed** if the working copy is
  not byte-identical to its canonical form.
- The repair record's `preimage_sha256`/`postimage_sha256` **are** canonical-text hashes; the model
  records the raw-source and expected-output hashes alongside so a future live promotion is
  byte-deterministic.
- Ambiguous or unsupported representation (mixed line endings, non-UTF-8) is **fail-closed**, not
  silently normalized.

Fixtures cover LF, CRLF, final-newline-present, final-newline-absent, a UTF-8 BOM, and a mixed-ending
file (which must fail closed).

## 7. Sandbox vs. live artifact (both governed; see §13 for the full model)

> **Superseded by §13.** In the current tranche **Apply writes the live artifact-root working tree**, not
> only the `_state` sandbox. `_state` is internal preparation; there is no user-facing "Promote" step for
> the working-tree write.

- **Prepare** touches only the `_state` sandbox (canonical LF postimage + digest + byte-identity); the live
  artifact root is unchanged.
- **Apply** materializes the `_state` postimage internally, then writes the **live artifact-root file**
  (TOCTOU-verified raw + canonical preimage, materialized per the output line-ending policy, atomic
  temp-sibling replace, live raw-byte postimage verified). Both `sandbox` and `live_artifact` states are
  traced separately and never blurred.
- Governed **rollback restores BOTH** the live artifact and the sandbox from the `_state` preimage archives,
  byte-for-byte — **not** `git restore`.
- **Commit / publish / deploy / LMS** are **separate, later authority** — never included in Apply.

## 8. User-facing verbs (interface concept, not a new authority)

Four understandable actions orient the interaction; they are presentation over the existing run grammar,
not a competing authority model or a new owner lane (no `refine`/`refinement`):

| verb | meaning | write authority |
|---|---|---|
| **Inspect** | read-only examination | none |
| **Prepare** | create findings + a previewed proposed change (canonical `_state` postimage) | none (artifact root untouched) |
| **Apply** | write one approved, preview-bound change set into the **live artifact-root working tree** | requires the preview-bound authorization |
| **Commit / Publish / Deploy** | commit / publish / deploy / release / LMS | separately governed; **not** included in Apply |

## 9. Progressive disclosure (one state, three views)

`ExternalOperation.decision_views(run)` derives three levels from the same durable state:

- **normal** — files affected · change type + count · public/private surface · private-access used? ·
  commit/publish included? · reversible? · unresolved human-sensitive issues · the one approval question.
- **detailed** — grouped diff, reasons, findings, required checks, warnings, open questions.
- **audit** — preimage/postimage/preview digests, manifest, the authorization record + provenance, state
  transitions, full check traces, rollback provenance.

## 10. Independent authorities preserved (none implies another)

Unchanged and re-asserted: public inspection · **named** private-content inspection · **apply** an exact
previewed write · **commit** · **deploy/publish** · **LMS** update · human correctness / accessibility
sign-off are all distinct. An approval to **apply** never confers private-read, commit, or publication.

## 11. Files changed & negatives (pre-registration)

**Changed / added:**

- `scripts/polish_lineends.py` (new) — line-ending model + explicit hash semantics.
- `scripts/polish_workbench.py` — canonical preview-digest primitive; batch-coherence predicate;
  canonical-working-copy guard helpers.
- `scripts/polish_external.py` — record the line-ending model at stage; store the preview digest in the
  batch at preview; enforce the digest + canonical-working-copy guard at apply; `approve(...)` +
  `decision_views(...)`; extend the write-authorization decision with digest + decision_source/recorded_by.
- `scripts/polish_cli.py` — `approve` and `show` commands; four-verb help.
- `contracts/polish/polish_external_operation.yml` — document the extended grant fields + the
  line-ending/hash model + the sandbox-vs-live boundary (record shape only).
- `docs/polish-model.md`, `README.md`, `OPERATING_RULES.md` — preview-binding + four verbs; correct the
  stale "only Proof 1 / no Proof 2–3" banners to the frozen set of exactly three proofs.
- `examples/polish_external/synthetic_write/lineendings/*` (new) — LF/CRLF/final-newline/BOM/mixed fixtures.
- `scripts/validate_v3_polish_authorization.py` (new) — the focused positive + negative suite.
- `migration/provenance.v3.yml` — provenance for every new file.

**Negatives that must fail closed:** apply without approval · approval for a different preview digest ·
preview altered after approval · approval for a different operation · a different target · a different
owner lane/surface · a batch crossing public/private · a batch crossing Authoring/AP · write approval
used as private-read · write approval used as commit/publish · a state/report/model manufacturing an
approval · unsupported/ambiguous line endings · raw-byte preimage changed after preview · sandbox/live
target mismatch or escape · rollback without the exact governed preimage.

## 12. Non-goals (unchanged)

No fourth proof; no widened proof ceiling; no enterprise role system; no per-family authorization schema;
no per-file approval within a coherent batch; no executable code in any spec/record; no self-authorizing
state/report/fixture/model; no real private content; no commit / publish / deploy / LMS in this layer.

---

# 13. Live artifact-root Apply (pre-registration + model)

> Redirection of §7/§8: **Apply now writes the external artifact-root working tree** (the course/package
> file), not only the `_state` sandbox. `_state` is internal preparation infrastructure, not a second
> approval ceremony. Commit / Publish / Deploy / LMS remain separate, later-authorized actions — Apply is
> **not** called "Promote."

## Invariant added

> **No external artifact-root write occurs without an authorization bound to the exact current preview
> digest, and Apply materializes exactly the approved postimage into the live working tree under the
> recorded output line-ending policy — verified by raw-byte hash, atomically, reversible by exact governed
> bytes.**

`authorized_preview_id` is now **required** for every general external write grant (both the plain-language
`approve` path and the advanced `explicit_grant_file` path). The legacy digest-optional bypass is removed;
a grant without the exact preview digest fails closed.

## State transitions

```text
Inspect   read-only
Prepare   preview only — canonical _state postimage + digest + byte-identity; artifact root UNCHANGED
Apply     under an exact-preview grant: (1) materialize the canonical _state postimage (sandbox), then
          (2) write the LIVE artifact-root target — TOCTOU-verify the live raw + canonical preimage
          immediately before writing, materialize per output policy, atomic temp-sibling replace, verify
          the live raw-byte postimage == expected_output_bytes; on any failure restore exact live+sandbox
          bytes and fail closed
Recheck   focused checks against the applied result + live-integrity check; on failure roll back live +
          sandbox and resolve nothing
Rollback  governed exact-byte restore of BOTH the live artifact and the sandbox from _state archives
          (never git), ledger reconciled
Commit / Publish / Deploy / LMS   NOT included in Apply; separate authority
```

## Sandbox vs live (both governed, never blurred)

The live write reuses the **same shared workbench** (`apply_change_batch` / `rollback_change_batch`) with
`root = artifact_root` and a distinct `<op>-live` batch whose preimage archive lives under
`_state/polish/<run>/preimages/<op>-live/` (governed rollback source — **not** `git restore`). Trace blocks:

```yaml
sandbox:                        # the canonical _state working copy
  target: working/<file>
  preimage_sha256:              # canonical LF preimage
  postimage_sha256:             # canonical LF postimage
  state: applied | rolled_back
live_artifact:
  artifact_root:                # declared, root-relative
  target:                       # course-relative
  source_bytes_sha256:          # raw live preimage (== previewed source identity; TOCTOU-checked)
  expected_output_bytes_sha256: # materialized per output policy
  actual_output_bytes_sha256:   # verified after the atomic write
  line_ending_policy:
  state: applied | rolled_back | failed
  rollback_state: available | exercised | unavailable
```

## TOCTOU + escape protections at the live boundary

Immediately before writing, the live target is re-read and the workbench `verify_preimages` gate confirms
the current live raw bytes still equal the **previewed** `source_bytes_sha256` (a live change after preview
fails closed). The live target is resolved with `realpath` and must remain within the declared artifact
root and writable scope, must not match an excluded/private path (case-folded), and must not escape via
lexical `..`, absolute path, symlink, or Windows junction/reparse point. The write is atomic (temp sibling
+ `os.replace`) so a partial/interrupted write never leaves a half-written target.

## Batch scope (explicit limit)

The general **authorization** model remains multi-file/coherent-batch. **Live Apply in this tranche is
constrained to a single target per operation** (the external repair is one bounded change); the constraint
is explicit and fail-closed (the sandbox manifest is hard-bound to one working copy; the live batch carries
exactly one manifest entry). A coherent multi-file live batch with atomic all-or-nothing restore is a
recommended next mission, not built here.

## risk_category is descriptive, not authorization-bearing

`coherence.axes.risk_category` is **derived deterministically from the findings' `finding_class`** (trusted
inspection metadata), never asserted by the operation spec or request, and validated against a fixed
allowed set. It is a batch-coherence **label** with **no authority effect** — it gates nothing and cannot
be self-lowered to obtain a more permissive path.

## Files expected to change

`scripts/polish_engine.py` (atomic write) · `scripts/polish_external.py` (required digest; live write +
live rollback + traces; risk derivation; digest binds the output policy/BOM; recheck/report/views) ·
`scripts/polish_cli.py` (apply/rollback output + live-aware rollback) · `.gitattributes` (narrow LF pin for
`examples/polish_external/**`) · the external-operation contract + this doc + `docs/polish-model.md` ·
`examples/polish_external/synthetic_write/write_authorization.yml` (add the required digest field, dynamic)
· `scripts/validate_v3_live_apply.py` (new focused suite) · `scripts/validate_v3_cli.py` +
`scripts/validate_v3_polish_authorization.py` (migrate to the required digest) · `migration/provenance.v3.yml`.

## Known limitations (explicit, not overstated)

- **Live Apply is single-target** per operation (the general *authorization* model stays multi-file/coherent-batch;
  live application is constrained + fail-closed). A coherent multi-file live batch with atomic all-or-nothing
  restore is a recommended next mission.
- **Reparse-point redirection is closed for the static case, not for a concurrent race.** `_live_abspath` resolves
  the `realpath`, refuses a redirect to a different in-root path, and re-checks exclusion on the resolved path — so
  a junction/symlink present at check time fails closed on both apply and rollback. The write itself goes through
  the shared workbench (`os.path.join(root, target)` + atomic `os.replace`), so a co-resident process with write
  access to the artifact root could in principle swap a junction in the window between the check and the write.
  That adversary already holds write access to the target tree and only defeats attestation on a byte-identical
  decoy; it is **outside the operative threat model** (tampered `_state`/spec/batch + out-of-band content change).
  Fully closing it needs handle-based (fd-pinned) atomic writes, which `os.replace` does not offer — deliberately
  **not built here** (no transactional filesystem). The **content** TOCTOU (any real out-of-band content change)
  always aborts, bound to the digest-anchored canonical preimage.
- **No cryptographic user identity.** "Human" authorship is a policy gate (`non_human_authorizer`), not
  authentication.

## Negatives that must fail closed (this tranche)

Live Apply without authorization · grant without `authorized_preview_id` · different digest · altered
preview · live raw preimage changed · live canonical preimage changed · different operation / artifact-root
identity / target / lane / surface / ceiling · additional unapproved file · private target without a named
grant · write-auth used as private-read / commit / publish / deploy / LMS · mixed/unsupported line endings ·
CR introduced into canonical text · corrupted output policy · sandbox `_state` escape · live artifact-root
escape · symlink / junction escape · manifest tampered after preview · expected live postimage mismatch ·
partial write · recheck failure without successful rollback · rollback without a governed live preimage ·
rollback restoring wrong bytes · declined approval performs no live write · request self-lowering risk.
