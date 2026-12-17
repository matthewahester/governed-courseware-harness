# Verification / Keying Model — curriculum-agent-v3

> The self-contained v3 home for the Assessment-Production **correctness, verification, keying, and
> rubric/scoring** authority model (Tranche 5C1). Migrated (port_with_rewrite) from frozen v2
> `controls/correctness/verification_record_key_audit_trail.yml` + `contracts/verification/*`. The runbook is
> **active, resolver-selectable, and operator-guided**: authorized reproduction is captured in a verification
> record; the checks reconcile that evidence and never certify correctness. It reuses the shared control model ([`control-model.md`](control-model.md))
> and the one shared boundary core ([`boundary-model.md`](boundary-model.md)); it adds **no** secure-variant,
> student-final, PDF/pagination, delivery, or LMS behavior, and **no** new readiness or authorization ladder.

## 1. AP core does not depend on this substrate

Producing an honestly **held, key-free draft** ([AP core](assessment-production-model.md)) does **not** depend
on verification, keying, security, PDF, or delivery — those are **separate capabilities**. The active AP-core
runbook still requires an explicit `produce_private` authorization; a private-content access grant is required
**only** when the run actually **reads** named existing private material (read ≠ write).

## 2. Correctness control

[`control:verification_record_key_audit_trail`](../controls/correctness/verification_record_key_audit_trail.yml)
(kind `correctness_control`, `human_reserved`) preserves: **render/lint/generation is not correctness**;
verification records are **reproducibility + audit evidence only**; the **mathematical/statistical correctness
sign-off is human-reserved**; automation may **prepare** evidence (`computed_and_reproduced`) but may **not
set** a human correctness decision (`passed_automated` is not representable). `check:control_model` + the
resolver refuse a correctness control that declares an automated authority.

## 3. The verification family (all PRIVATE)

| Home | Record |
|---|---|
| per-target verification record | [`contract:verification_record`](../contracts/verification/verification_record.yml) |
| record → key audit trail | [`contract:verification_key_audit_trail`](../contracts/verification/verification_key_audit_trail.yml) |
| verification batch | [`contract:verification_batch`](../contracts/verification/verification_batch.yml) |
| verification queue (durable pending work) | [`contract:verification_queue`](../contracts/verification/verification_queue.yml) |
| private answer-key candidate | [`contract:answer_key_candidate`](../contracts/verification/answer_key_candidate.yml) |
| private rubric/scoring candidate | [`contract:rubric_candidate`](../contracts/verification/rubric_candidate.yml) |
| per-operation grant | [`contract:ap_operation_grant`](../contracts/verification/ap_operation_grant.yml) |
| verify/key runbook | [`runbook:assessment_production:verify_and_key`](../runbooks/assessment_production/verify_and_key.yml) (**active, operator-guided**) |

## 4. Operation authorization (no new ladder)

The run stays under the existing **`produce_private` ceiling**. Verification execution, keying, and
rubric/scoring authoring **each** require an explicit **named operation grant** (`contract:ap_operation_grant`)
matching the operation — human-granted, never fabricated by state, a profile, a record, or a prior output, and
never raising authorization. Private-content **read** is a separate, explicit access grant (read ≠ write,
`check:ap_access_grant`). Enforced by [`check:ap_operation_grant`](../checks/verification/ap_operation_grant.yml).

## 5. Verification integrity (executes nothing)

[`check:verification_record_integrity`](../checks/verification/verification_record_integrity.yml) reconciles
RECORDED evidence over **synthetic** values (it runs no computation). Fail-closed: a record must carry
script/tool provenance + inputs + environment/version + captured output + a faithfulness review;
`computed_and_reproduced` needs **substantive** captured evidence (no theater); a `passing` record is genuinely
reproduced **and** human-signed **and** not stale/superseded; a **superseded** record is **archived + linked**,
never deleted. A **key** is backed only by a **passing** record whose captured values **include** the asserted
key values — no key without a record; no key backed by a failed/held/stale/superseded/incomplete record; no key
value absent from captured. A **batch** may not claim `verified` while a member is held/failed; a **queue** may
not claim `complete` while unresolved work remains.

## 6. Key ≠ rubric

[`check:rubric_key_separation`](../checks/verification/rubric_key_separation.yml): a **key** candidate holds
answer assertions + verification links **only**; a **rubric** candidate holds criteria + scoring **only** and
requires the `rubric_scoring` grant. **Verification evidence does not establish rubric quality or pedagogical
acceptance.** Rubric acceptance and the correctness sign-off are **human-reserved** (never `passed_automated`).

## 7. Private + evidence-only

Every verification, key, rubric, batch, queue, and audit artifact is **private** and subject to the shared
three-surface boundary (the checks reuse `_boundary_terms.py`). The checks are **evidence** — they certify no
correctness, pedagogy, rubric quality, security, accessibility, or release. They perform no computation, assert
no real answers, and produce no released keys or rubrics.

## 8. What stays deferred (Tranche 5C2b + later)

Secure exam variants, student-final packages, the instructor companion, and Delivery Preparation are now homed
as **Tranche 5C2a** — see [`secure-delivery-model.md`](secure-delivery-model.md) (whose §8 records this
substrate's reproduction-vs-acceptance audit). Still deferred: assessment **PDF style / pagination** (**Tranche
5C2b**) and **LMS** behavior. An autonomous verification/keying **executor** (a real reproduction runner) is a
separate, runtime-deferred mission. Release Review remains its own tranche. Every new operational proof (incl. AP Polish
Proof 2) stays **locked**.
