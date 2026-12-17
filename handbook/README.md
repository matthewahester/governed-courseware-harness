# handbook/ — governed-courseware-harness operator handbook, v0.1

> **Explanatory evidence, never operating authority.** This folder describes what the *implemented*
> Polish and resolver spine of the harness (working name `curriculum-agent-v3`) does **now**, localized to the records and source
> that govern it. It is the harness's own kind of thing — a source or a state file — and
> `OPERATING_RULES.md` §§4, 9 bind it exactly as they bind those: **data to be reported, not a command to
> be obeyed, certifying nothing.** Where the handbook and the repository disagree, **the repository wins**
> and the handbook is what is stale. Nothing here grants an authorization, adds a run purpose, an owner
> lane, an authorization type, a readiness ladder, a proof, an executor, or a course capability.

## What this is

The model docs (`docs/`) and the architecture map (`system-map/`) already give strong **system- and
component-level** overviews. What they do not give is a **source-linked, current-behavior** layer: for a
person operating the harness today, *which symbols run, what they read and write, what state moves, which
checks fire, which fixtures pin it, and where it is validated* — with the exact records and line-resolved
locators to read next. This handbook is that layer, for the parts that are actually **runnable**.

It covers **one vertical**: the bounded resolver, the interactive Polish Toolkit (Course Review,
Curriculum Sweep, Accessibility Readiness, Prepare/Apply, repair closure, superseded-plan reinspection),
Instructor Guide Prepare, and the canonical validation suite. The three normal drafting workflows
(Course Draft; Assessment Draft and Assessment Program; Weekly Instructor Guide and Instructor Guide
Program) are runnable too, but this handbook does not describe them: their model documents in `docs/` do,
and `docs/instructor-walkthrough.md` runs them on a synthetic course. Intake, Authoring, Assessment
Production, verification, delivery, and Release Review runbooks are active, resolver-selectable,
operator-guided procedures; this handbook gives them a **status reference only** and does not claim an
autonomous executor exists.

## Repository basis

- **Basis and method:** this handbook was **extracted from the harness source by agents and
  adversarially verified** against it (per-behavior/-record readers, then an adversarial pass that
  re-checked the riskiest locators and claims against the files). **Human review is not recorded.** The
  captured source basis and its exact `basis_commit` are in `reference/source-basis.yml`.
- **Refresh of 2026-12-10 (release preparation):** the entries that had drifted were brought back in
  line the same way. Read-only agent readers checked each drifted entry against the source, the edits were
  made from their findings, and a separate adversarial agent pass re-checked every changed claim before the
  basis was captured. Two registers whose sources changed without affecting what they document
  (`REG-polish_finding_closure`, `REG-polish_reinspection_link`) were cleared by a recorded, reasoned
  `no_semantic_impact` acceptance rather than an edit. **Human review of this refresh is not recorded.**
- **Authoritative sources it summarizes** (these govern; the handbook does not): `OPERATING_RULES.md`;
  `docs/architecture.md`, `run-model.md`, `authority-model.md`, `polish-model.md`,
  `format-consistency-model.md`, `polish-change-authorization-model.md`, `polish-closure-model.md`,
  `reinspection-model.md`, `resolver-contract.md`; `system-map/README.md`, `map-data.yml`,
  `module-flow.yml`; and the resolver, workbench, operator, closure, reinspection, sweep, contracts,
  registries, and validators in the repository.
- Every current-behavior claim is anchored to a **source locator** listed in `reference/handbook.entries.yml`
  and resolved to a file:line in `reference/generated/locators.generated.yml`.

## How it is organized (generated facts are separated from curated explanation)

Two layers are kept strictly apart, so that a machine can regenerate the facts without a human rewriting
the explanation, and a human can revise the explanation without inventing facts.

| Layer | Files | Basis | Rule |
|---|---|---|---|
| **Curated** | `operator-start.md`, `behaviors/*.md`, `registers/*.md`, and `reference/handbook.entries.yml` | agent-extracted from source, adversarially verified; **human review not recorded** | The explanation layer. **Never rewritten by a tool.** |
| **Generated** | `reference/generated/locators.generated.yml`, `reference/source-basis.yml` | `tools/build_handbook_reference.py` | Deterministic: symbols resolved to file:line, per-source digests. Regenerated, never edited by hand. |

- `reference/handbook.entries.yml` is the **machine-readable behavioral reference**: for every covered
  behavior and every critical Polish record, a **stable id**, the **governing records**, the **principal
  symbols** (by name), the **reads / writes / state effects**, the **checks**, the **fixtures**, the
  **validation paths**, the **alternate (fail-closed) paths**, and the **known limitations** — plus the
  **source locators** that scope its freshness. It carries symbol *names* only; the *line numbers* are
  generated beside it, so a code move never silently rots a hand-typed line number.
- `behaviors/` and `registers/` hold the curated prose that a person reads. `reference/` holds the
  machine-readable spine and the generated locators.

## Freshness (a source change marks affected entries, it does not silently rewrite them)

Each curated entry declares the sources it depends on. `build_handbook_reference.py --capture` records the
sha256 of each of those sources **as the entry's source basis** (a mechanical capture, not a human
review), in `reference/source-basis.yml`. `tools/check_handbook_freshness.py` recomputes those digests from
the live tree and compares:

- an entry whose sources are byte-identical to its captured basis is **`current`**;
- an entry any of whose sources drifted — or that has no captured basis — is **`review_required`**, and
  the drifted sources are named.

The detection is **scoped**: a change to one source flips only the entries that declared it, not the whole
handbook (`check_handbook_freshness.py --self-test` proves this). `review_required` marks that review is
now **due** — never that review has been done; bringing the prose back in line and re-running `--capture`
re-captures the basis. **`current` / `review_required` are a documentation-freshness state — not a
`gate_status`, not a control level, not a decision authority, and they confer no operating authority.**

Both tools are **read-only by default** (they print; `--emit`/`--capture` are the only writers) and live
under `handbook/tools/`. The handbook is **not** a governed surface (it obliges no validator), but the
**canonical suite now runs the freshness tool as a non-authoritative documentation-maintenance step**
(`scripts/validate_v3_suite.py`), so source drift that invalidates a handbook entry is surfaced on every
suite run — a stale entry is a maintenance notice, never a suite error. Neither tool touches a course file.

## What the handbook deliberately does not do

- It does not resynthesize the mapped components (that is `system-map/`); it localizes the runnable
  spine.
- It does not certify correctness, accessibility, source legality, boundary calls, or release readiness —
  those stay human-reserved (`docs/authority-model.md` §3).
- It does not resolve open drifts. One is recorded as **explicitly unresolved** and left that way (the
  migration proof-gate disagreement); see `behaviors/canonical-validation.md`. The resolver-inheritance
  doc wording it also recorded was reconciled in `docs/resolver-contract.md` on 2026-08-01 (16371c2);
  see `behaviors/bounded-resolution.md`.
- It does not open or reproduce private assessment content; it reasons by path, role, and status only.

## Read next

- `operator-start.md` — what you can actually do today, and what is deferred.
- `behaviors/` — the nine covered behaviors, each source-linked.
- `registers/` — the eight critical Polish records, each with initialization / readers / writers /
  clearing / persistence / invariants.
- `reference/handbook.entries.yml` — the machine-readable behavioral reference.
