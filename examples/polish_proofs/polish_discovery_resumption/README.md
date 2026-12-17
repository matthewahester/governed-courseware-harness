# Proof 3 — persistent, interactive Polish discovery + cross-session resumption (SYNTHETIC)

**Authorized proof** (`polish_discovery_resumption`) under Matt's explicit, narrow gate authorization
([`migration/proof-3-authorization.md`](../../../migration/proof-3-authorization.md)). It demonstrates end-to-end
that a Polish run can **discover** issues on a synthetic public course page, **stop for a real human answer**
(not fabricate one), **resume in a separate OS process** entirely from durable state, apply a **bounded
owner-scoped repair**, and leave a **durable, resumable** result — with a legitimate finding still deferred.

Everything here is **synthetic public-course** content. No private/AP content, no rendering, no release.

## The artifact and its three findings

`input/week01_se.pre.qmd` (the pristine input) carries exactly three issues:

- **F1 — mechanical:** the `Worked Example` heading is at level 3; the page anatomy expects level 2. (Selected.)
- **F2 — terminology/notation:** the standard error is written inconsistently (`S.E.`, `SEM`, `se(x-bar)`).
  This needs the instructor's convention, so discovery marks it **`awaiting_human`** and asks one question.
- **F3 — pedagogy enhancement:** the Practice section has a single exercise; a second would help. A legitimate
  finding that stays **deferred** (owner-decided), never lost.

## The two-process cycle (each phase a separate `python` process)

`scripts/proof3_polish_resumption.py <phase>` is invoked once per phase by
[`scripts/validate_v3_proof3.py`](../../../scripts/validate_v3_proof3.py); each reads the durable workspace under
`_state/polish/<run>/` (gitignored live state) from disk — no shared memory:

1. **discover** — resolves controls/profile/template via the bounded resolver; writes the workspace + findings
   ledger + baseline; selects F1; marks F2 `awaiting_human` + asks Q1; defers F3; **stops** without touching the
   artifact or inventing an answer.
2. **resume** — a *new process* loads the workspace/ledger/baseline from disk; records the supplied human answer
   (`input/human_answer.yml`) **scoped to F2 only** (rejecting a wrong/over-broad/model-authored answer); flips
   F2 `awaiting_human → answered`; leaves F1 selected and F3 deferred.
3. **repair** — a *new process* resolver-produces the plan, builds a target manifest + per-file SHA-256 preimages
   + a previewed diff, applies the F1 heading fix + the F2 terminology fix (the human-answered notation
   `SE(\bar X)` in prose, `\sigma/\sqrt{n}` at first definition) through the hash-gated owner-scoped write engine,
   rechecks, writes the governed run report + traces, and **leaves the repair applied**.
4. **reinspect** — a *new process* reloads durable state and confirms the result: F1 resolved, F2
   answered+applied+resolved, F3 deferred, full session history, post-repair baseline matches the artifact, no
   fabricated human decision, no lost finding.

## Committed evidence

- `working/week01_se.qmd` — the **canonical repaired artifact**, left applied and rechecked.
- `produced/` — snapshots of the final workspace, findings ledger, human-decision trace, change batch, check
  trace, run report, resolved plan/control-set, baseline, and session log. Refreshed by
  `python scripts/validate_v3_proof3.py --emit`.

Run `python scripts/validate_v3_proof3.py` (no `--emit`) to re-run the live two-process cycle, recheck the
committed evidence, and exercise the fifteen fail-closed negative cases. Exit 0 = all hold.
