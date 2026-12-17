# Open questions

What was still unsettled at commit `9ced269`, and what the map does not cover. This page is explanatory and governs
nothing (`OPERATING_RULES.md`, sections 4 and 9).

## 1. Records that disagree

### 1.1 The migration proof gate

Two migration records give different states for the same gate:

- `migration/v2-v3-semantic-coverage.yml` (`migration_gates`) says the gate for new operational proofs is **unlocked**
  since 2026-07-16, for exactly three named proofs: `public_course_repair`, `polish_discovery_resumption` and
  `ap_polish_proof_2`.
- `migration/SEMANTIC-MIGRATION-CLOSURE.md` says the gate is **locked**, that only `public_course_repair` is
  authorized, and that authorization for further proof work is not yet given. Those lines describe the state when the
  migration closed, and the page says that a later record is the source for current execution status.

The check that enforces the gate, `scripts/check_semantic_coverage.py`, reads the first record and refuses any proof
beyond the three. So nothing runs on the wrong value, but a reader can be misled. Changing either record changes what
the repository says about an authorization, so it is the owner's decision. The map does not make it.

## 2. What the map does not cover

- **Whether each check is right.** The map counts the registered checks and the validators. It does not judge whether
  each one catches what it says it does.
- **How the code behaves on a real course.** Everything here was read from the code, the records and the synthetic
  examples. No private course material was opened.
- **Every file.** The map names the main files of each part. `migration/provenance.v3.yml` lists them all.
- **The older procedures.** The intake, secure-variant, delivery-preparation and release-review runbooks are in
  `runbooks/` and the validators exercise them. The map names them once and does not draw them.
