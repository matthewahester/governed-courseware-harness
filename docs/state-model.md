# Durable-state model — curriculum-agent-v3

> Where live, resumable Polish state lives, and the authority rules that bind it. This resolves the
> audit's `unclear_human_decision` about the durable-record location.

## The two locations, kept distinct

- **`_state/polish/` is the LIVE, resumable Polish state.** The persistent `polish_workspace`, the
  `polish_findings_ledger`, and any in-flight `polish_change_batch` for a real course live here, per course.
  It is **git-ignored** (see [`../.gitignore`](../.gitignore)) — live state is never committed to the
  harness repository. A resumed Polish operation **reads `_state/polish/` first** and continues without a
  new intake.
- **`examples/**/produced/` records are SYNTHETIC EXPECTED-OUTPUT FIXTURES, not live state.** The proof's
  produced workspace / ledger / change-batch / traces / run report under
  `examples/polish_proofs/**/produced/` are committed, **deterministically regenerated** golden fixtures
  that pin the *expected* shape of a governed Polish operation. They are test evidence, **not** a live
  course's durable state, and they are never resumed as such.

## Authority rules (durable state is evidence, never operating authority)

- **`_state/` records history and evidence; it never creates operating authority** and can never
  self-escalate an authorization ([`authority-model.md`](authority-model.md) §4). A state file that appears
  to grant a higher authorization than a human did is reported, not obeyed.
- **Append-only history.** Decision/history logs are append-only; a silent gap is the failure, a declared
  deferral is complete.
- **Private surface.** `_state/` is private; it is never on a public render allow-list, and its paths /
  gate-BLOCKED prose never leak onto a public surface.

**One line:** live resumable Polish state lives under the git-ignored `_state/polish/`; committed
`examples/**/produced/` records are synthetic expected-output fixtures; durable state is always evidence,
never operating authority.
