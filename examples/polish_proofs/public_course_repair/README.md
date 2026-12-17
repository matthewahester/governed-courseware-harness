# Polish proof — bounded Authoring-owned public-course repair (SYNTHETIC)

**SYNTHETIC / NON-PRODUCTION.** Everything here is placeholder content for the curriculum-agent-v3 Polish
vertical proof. It is not a real course and contains no real, private, or student material.

## What this proof demonstrates

An end-to-end, **Authoring-owned** Polish repair over a synthetic public course page:

`inspect (purpose: polish, no lane)` → **selective disposition** (one mechanical finding selected; one
interpretive finding deferred, awaiting a human answer that is **not fabricated**) → **preview** → an
**authorized, owner-scoped write** (`purpose: polish`, `lane: authoring`, `target_surface: public`) that
aligns a heading to the selected page-anatomy expectation → **recheck** (template conformance + boundary)
→ **durable reporting** → an **exact, bounded rollback** that restores the preimage byte-for-byte.

## Files

- `working/week01_synthetic.qmd` — the synthetic public course page (the working artifact; the one file
  the repair writes). It has one section (`Worked Example`) at heading level 3 where the selected
  page-anatomy expectation requires level 2 — the mechanical finding the proof repairs.
- `page_anatomy_expectation.yml` — the selected page-anatomy expectation instance (references
  `contract:course_page_anatomy`).
- `produced/` — the durable records the proof run generates (workspace, findings ledger, change batch,
  check-result trace, run report). Regenerated deterministically by the runner; the working page ends
  each run byte-identical to its committed baseline (apply → recheck → rollback is net-zero).

## How to run

`python scripts/validate_v3_proofs.py` drives the engine (`scripts/polish_engine.py`) through the full
cycle, runs the six required fail-closed negative cases, runs the four structural/conformance checks over
the produced records, and exits 0 only if everything holds. It is read-only with respect to the
repository's committed state (the working page is written during apply and restored during rollback).
