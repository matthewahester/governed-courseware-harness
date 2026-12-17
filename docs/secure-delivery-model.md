# Secure / Student-Final / Companion / Delivery Model — curriculum-agent-v3

> The self-contained v3 home for the retained **secure-variant**, **student-final**, **instructor-companion**,
> and **Delivery Preparation** semantics (Tranche 5C2a). Migrated (port_with_rewrite) from frozen v2's secure
> exam-variant / student-final / assessment-delivery concepts. The four runbooks are **active,
> resolver-selectable, operator-guided procedures**; the checks reconcile their declared private
> plan/candidate/manifest evidence and no autonomous executor is claimed. It reuses the shared control model ([`control-model.md`](control-model.md)), the one shared boundary
> core ([`boundary-model.md`](boundary-model.md)), and the one operation-grant model
> ([`verification-keying-model.md`](verification-keying-model.md) §4) — it adds **no** new readiness or
> authorization ladder, and **no** PDF-style or pagination semantics (those are **Tranche 5C2b**).

## 1. Strict separation of concerns

This tranche establishes a private artifact lifecycle while keeping seven concerns strictly apart. Each is a
separate authorization or a human-reserved call; none is inferred from another:

| Concern | Who / how |
|---|---|
| computational reproduction evidence | automation prepares `computed_and_reproduced` evidence ([5C1](verification-keying-model.md)) |
| human correctness acceptance | human-reserved (`passed_by_human`); never automated |
| student-facing output | `contract:student_final_candidate` (student-facing content ONLY) |
| instructor-only material | `contract:instructor_companion_package` (separately inventoried) |
| delivery preparation | `contract:delivery_preparation_plan` + `contract:delivery_package_manifest` (private staging) |
| LMS publication | human-reserved; out of scope for Delivery Preparation |
| final release | human-reserved (`control:release_human_authority`) |

## 2. Operation grants — reuse the one model, no new ladder

Every 5C2a operation runs under the existing **`produce_private` ceiling** and requires its own explicit
**named operation grant** (`contract:ap_operation_grant`) — reusing the one grant model, adding no new ladder:

- `secure_variant_preparation` — the **security-sensitive** grant (secure variants stay private);
- `student_final_preparation`;
- `instructor_companion_assembly` (where applicable);
- `delivery_preparation`.

A grant is human-granted and is **never fabricated** by state, a profile, a record, or a prior output
([`check:ap_operation_grant`](../checks/verification/ap_operation_grant.yml), extended with the four operations).
Reading named existing private material remains a **separate** private-content access grant — **read is distinct
from write** ([`check:ap_access_grant`](../checks/assessment_production/ap_access_grant.yml), the same shared
boundary core). A secure/student-final/delivery **write** grant never confers a private-content **read**.

## 3. The records

| Home | Record | Check |
|---|---|---|
| secure variant plan/manifest | [`contract:secure_variant_plan`](../contracts/assessment_production/secure_variant_plan.yml) | [`check:secure_variant_boundary`](../checks/assessment_production/secure_variant_boundary.yml) |
| student-final candidate | [`contract:student_final_candidate`](../contracts/assessment_production/student_final_candidate.yml) | [`check:student_final_boundary`](../checks/assessment_production/student_final_boundary.yml) |
| instructor companion | [`contract:instructor_companion_package`](../contracts/assessment_production/instructor_companion_package.yml) | [`check:instructor_companion_separation`](../checks/assessment_production/instructor_companion_separation.yml) |
| delivery plan | [`contract:delivery_preparation_plan`](../contracts/delivery/delivery_preparation_plan.yml) | [`check:delivery_preparation`](../checks/delivery/delivery_preparation.yml) |
| delivery manifest | [`contract:delivery_package_manifest`](../contracts/delivery/delivery_package_manifest.yml) | [`check:delivery_preparation`](../checks/delivery/delivery_preparation.yml) |
| secure runbook | [`runbook:assessment_production:prepare_secure_variants`](../runbooks/assessment_production/prepare_secure_variants.yml) (**active, operator-guided**) | |
| student-final runbook | [`runbook:assessment_production:prepare_student_final`](../runbooks/assessment_production/prepare_student_final.yml) (**active, operator-guided**) | |
| companion runbook | [`runbook:assessment_production:assemble_instructor_companion`](../runbooks/assessment_production/assemble_instructor_companion.yml) (**active, operator-guided**) | |
| delivery runbook | [`runbook:assessment_production:prepare_delivery`](../runbooks/assessment_production/prepare_delivery.yml) (**active, operator-guided**) | |

## 4. Secure variants — private and security-sensitive

Secure variants require the `secure_variant_preparation` grant. Variant **lineage**, per-variant **security
status**, **holds**, and **unresolved** security decisions remain PRIVATE. Secure metadata and variant mappings
never appear on a public/render/export surface. An **unresolved security decision is HELD** (reason-coded) and
is **never silently marked complete** by automation, state, a record, or a prior output. Exam-security decisions
are human-reserved.

## 5. Student-final — student-facing content ONLY

The student candidate holds student-facing material only. It carries **no** answer key, correct answer, worked
solution, rubric internals, scoring detail, verification record/evidence, instructor note, secure variant/
metadata, or draft-only marking. A **visible point value / scoring label** appears **only** when explicitly
authorized and backed by the applicable rubric/scoring decision. **Due dates, submission mechanics, gradebook
settings, and authoritative LMS configuration are NOT inferred** into it — the LMS stays authoritative. A single
artifact never mixes student-facing and instructor-only ownership, and the manifest omits no produced artifact.
The check REUSES the shared boundary lexicon (`_boundary_terms.py`), carving out only the fields a student
legitimately sees (stems/prompts/options) and the separately-handled scoring/LMS fields — no AP-only competing
taxonomy.

## 6. Instructor companion — separately inventoried, never merged

The instructor companion is the instructor-only counterpart (keys/solutions/rubric internals/instructor notes/
secure metadata, by reference). It is **separately inventoried** and **cannot be merged** into the student
package: no companion member may appear in the student package inventory, `included_in_student_package` may
never be asserted, and the companion never carries mixed ownership.

## 7. Delivery Preparation — private staging only

Delivery Preparation may **stage / inventory / label / validate** a private package within a declared **private
staging root** — and nothing more. It does **not** write to (or simulate) the LMS, publish, release, mark
`lms_ready`, or claim human acceptance. Every staged path stays within the declared private staging root and off
every public/export surface; the manifest omits no produced artifact. **LMS publication and final release remain
human-reserved.**

## 8. Reproduction ≠ human acceptance (Tranche-5C2a audit of 5C1)

This tranche audited the Tranche-5C1 verification/keying substrate. The **state model** keeps the concerns
distinct — the four confirmations below hold — but an adversarial pass surfaced **two enforcement gaps** in the
checkers that were **corrected** (not just documented):

The confirmed distinctions:

- computational **reproduction** (`computed_evidence_status: computed_and_reproduced`) and human **correctness
  acceptance** (`correctness_signoff_status: passed_by_human`) are disjoint vocabularies; `passed_automated` is
  **not representable**;
- a **reproduced** record may **prepare a key candidate for human review** — a `drafted` key candidate may
  reference a reproduced-but-unsigned record (only `record_backed` requires a `passing` record);
- only a human decision **finalizes** correctness: `verification_status: passing` requires **both**
  `computed_and_reproduced` **and** `passed_by_human`, and `key_status: record_backed` transitively requires that
  human sign-off ([`check:verification_record_integrity`](../checks/verification/verification_record_integrity.yml));
- **rubric acceptance is independent** of verification evidence: a rubric candidate requires its own
  `rubric_scoring` grant and rejects `verification_establishes_acceptance`
  ([`check:rubric_key_separation`](../checks/verification/rubric_key_separation.yml)).

The corrections (each backed by a lock fixture):

- **key subset gate** — the gate short-circuited (`asserted_key_values or assertions`), so a clean
  `asserted_key_values` masked an unverified `assertions[]` value riding into a `record_backed` key. Fixed to
  validate the **union** of both shapes against captured, and to resolve each per-assertion
  `verification_record_ref` to a passing record (lock: `verification.key_both_shapes.bad.yml`);
- **rubric/key acceptance** — a 3-token denylist let a verification-derived label
  (`accepted_via_verification_record`) pass. Replaced with a **closed allowlist** mirroring the sibling
  checker (lock: `rubric_key.acceptance_nonenumerated.bad.yml`).

The lock fixture `verification.reproduced_as_acceptance.bad.yml` fails closed on a reproduced record claimed
`passing` while only `ready_for_human_review` — i.e. reproduction treated as human acceptance.

## 9. Checks are evidence — never certification

The four checks (+ the extended operation-grant + the 5C1 lock) establish **structure, boundary, separation, and
authorization honesty** only. They inspect no real content (synthetic, private-safe fixtures under
`examples/secure_delivery_fixtures/`), execute nothing, and certify no correctness, security, accessibility, LMS
readiness, or release.

## 10. What stays deferred (Tranche 5C2b + later)

Assessment **PDF style** and rendered **pagination** are **Tranche 5C2b** (semantic coverage entry
`assessment_pdf_styles_and_pagination`). Autonomous secure-variant / student-final / companion / delivery
**executors** are separate, runtime-deferred missions; the active runbooks remain operator-guided. **Release Review** remains its own tranche (`release` +
`release_review_seam`). LMS publication and final release remain human-reserved. Every new operational proof
stays **locked**.
