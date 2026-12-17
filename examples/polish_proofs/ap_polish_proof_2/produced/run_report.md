# Run report — AP-owned Polish repair of a synthetic private assessment review (ap_polish_proof_2)

## Run identity

- operation: AP-owned Polish repair; purpose polish; lane assessment_production (repair) / none (inspection)
- runbook: runbook:polish:polish_repair_assessment@0.1.0 (proof-gated PILOT, proof_id ap_polish_proof_2); target surface: private; SYNTHETIC key-free content only
- authorization: produce_private (Matt, ap_polish_proof_2 authorization 2026-07-16) under the named private-content grant grant:ap_polish_proof_2
- resolved by check:run_resolution; the private assessment_pdf_style page-design profile pins the render

## Changed files

- working/assessment_review.tex: APPLIED and LEFT REPAIRED (preimage `8fe85763a51448cdd8e9b298fe24ffeb5aa4895adbe4aee94a529ead4a2b0973` -> postimage `024c7517267152a81f8f15c8a7ee6e9e35047c8ee7ae18875a48fda4e8d8befc`); the committed input .pre.tex is never modified.
  repair: the unguarded response block was replaced with the canonical minipage + \responsearea structure so
  the response label stays with its response area in the rendered PDF (meaning-preserving; no key/score changed).
- rendered evidence: 1 page(s) in isolated temp; response label with area; private-review draft marking present.

## Unresolved issues

- F2 (scoring-scope ambiguity): DEFERRED and human-reserved — whether full credit requires addressing both the
  center and the spread is a rubric/scoring decision for the instructor; not fabricated; resumable.
- the AP production / verification / key-rubric / rendering / delivery / Release-Review executors remain deferred + human-reserved.

## Warnings

- pre-apply layout was a warning (the response block was unguarded); resolved post-apply on ACTUAL rendered page evidence.

## Gates

- owner-scope / private surface / named-grant (read != write) / change-envelope: passed_automated (evidence only).
- rendered pagination/layout (check:pdf_pagination_layout, ACTUAL page evidence): passed_automated (evidence only).
- private key-free boundary scan: passed_automated (no key/solution/score/secure/LMS/student content; off every public surface).

## Human-reserved decisions

- scoring-scope (assessment security), correctness, and the public/private boundary call: PREPARED, ready_for_human_review;
  none finalized by automation. Keys, verification, secure variants, delivery, LMS publication, and release stay human-reserved.

