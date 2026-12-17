# Register index — curriculum-agent-v3 Handbook v0.1

> Non-authoritative (`../README.md`). A **register** is a source-linked account of one critical durable
> Polish record: how it is **initialized**, who **reads** it, who **writes** it, its **clearing / reset**
> behavior, its **persistence**, and its **invariants**. The record shapes themselves are the
> `contract:` records under `../../contracts/polish/`; these pages localize where each record is created,
> mutated, and enforced in the source. Machine-readable form: `../reference/handbook.entries.yml`.

The eight records are the durable spine of the Polish lifecycle — the three original workbench records
(`docs/polish-model.md` §4) plus the closure and reinspection records added on obligation.

| id | Record | Role |
|---|---|---|
| `REG-polish_workspace` | [polish_workspace](polish_workspace.md) | The persistent, resumable workbench: targets, tools, scope, authorization, baselines, questions, focus. |
| `REG-polish_findings_ledger` | [polish_findings_ledger](polish_findings_ledger.md) | Findings + evidence + disposition + human answers + recheck history; the no-change ledger. Deferred findings are never lost. |
| `REG-polish_change_batch` | [polish_change_batch](polish_change_batch.md) | The owner-scoped write record: fixes, single owner/surface/authorization, per-file SHA-256 baseline, preview, rollback info. |
| `REG-polish_repair_handoff` | [polish_repair_handoff](polish_repair_handoff.md) | What must be repaired and what must hold afterwards. Constrains; never authorizes. |
| `REG-polish_recheck_receipt` | [polish_recheck_receipt](polish_recheck_receipt.md) | What actually ran, against what, with what result — re-derived, not believed. |
| `REG-polish_recheck_episode` | [polish_recheck_episode](polish_recheck_episode.md) | The append-only ledger of recheck dispatches, each chained to the last; never overwritten. |
| `REG-polish_finding_closure` | [polish_finding_closure](polish_finding_closure.md) | The reconciled current disposition per finding, from one derivation; with accumulated closure history. |
| `REG-polish_reinspection_link` | [polish_reinspection_link](polish_reinspection_link.md) | Links a superseded operation to the reinspection that carries it forward; grants nothing. |

**Live vs. fixture.** For a real course these records live under the git-ignored `_state/polish/<course>/`
(`docs/state-model.md`); the committed `examples/**/produced/` copies are **synthetic** expected-output
fixtures, not live state. Each register page states the record's persistence precisely.
