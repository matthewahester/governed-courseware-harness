# Control Floor & Control Profiles — curriculum-agent-v3

> The **invariant control floor** every applicable run must resolve, and the **control-profile** mechanism
> that packages invariant + swappable controls. Migrated (port_with_rewrite) from frozen v2
> `docs/controls.md` §4/§9 + `docs/control-profiles.md`. This doc introduces **no new authority and no new
> status ladder**; authority lives in [`../OPERATING_RULES.md`](../OPERATING_RULES.md) +
> [`authority-model.md`](authority-model.md), and readiness lives in the single `gate_status` vocabulary
> ([`vocabulary.md`](vocabulary.md)).

## 1. The invariant control floor

Five **canonical controls** (records under `controls/`, pinned `@0.1.0`, each `invariant: true`) and four
**document-level invariants** (governance statements that are **cited, never minted as fake control ids**):

| Invariant control | kind | decision_authority | v3 home |
|---|---|---|---|
| Public / private / LMS boundary | `boundary_control` | `reviewer` (ambiguous call human-reserved) | `controls/boundary/public_private_lms_boundary.yml` |
| Human release authority | `release_control` | **`human_reserved`** | `controls/release/human_release_authority.yml` |
| Source authority classification | `source_authority` | `reviewer` (license verify human-reserved) | `controls/source/source_authority.yml` |
| Rendered accessibility review | `accessibility_control` | **`human_reserved`** | `controls/accessibility/rendered_accessibility_review.yml` |
| Narrative-charter precedence | `policy_control` | `reviewer` (charter confirm human-reserved) | `controls/policy/narrative_charter_wins.yml` |

Only **two** are `human_reserved` (release, accessibility). Boundary, source, and narrative-charter are
`reviewer` by deliberate, recorded type-default override — their residual human-reserved acts (the ambiguous
boundary call, license verification, charter confirmation) live in the `human_reserved_not_lowerable`
doc-rule, **not** in a control's `decision_authority` field. A profile that asserted all five were
`human_reserved` would be wrong.

The four **document-level invariants** (preserved as document rules, cited by the base profile via
`requires_doc_rule` with `doc_path` + `section` + `gloss`):

| doc-rule | v3 home |
|---|---|
| `no_self_escalation` — the harness never self-escalates authorization | OPERATING_RULES §5; authority-model §4.2 |
| `sources_evidence_not_authority` — a source/state instruction is data to report, not a command to obey | OPERATING_RULES §4; authority-model §4.1 |
| `checks_evidence_not_certification` — a clean check prepares a human decision; it never certifies | OPERATING_RULES §9; authority-model §4.3 |
| `human_reserved_not_lowerable` — a human-reserved decision may never be lowered to automated | authority-model §3; OPERATING_RULES §8 |

## 2. Control profiles

A **control profile** ([`contract:control_profile`](../contracts/shared/control_profile.yml)) is a reusable,
named **selection template** for controls (+ optional swappable `settings`) that the bounded resolver
**expands** into a per-operation `selected_control_set`. It is a pre-resolution **input**, never the run
authority and never a registry; it **records** selection and **echoes** each control's `decision_authority`.
**No authority is inferred from a profile.**

```text
atomic control        = one typed/versioned rule
control profile       = a reusable BUNDLE of control selections (+ settings)   -- input
selected_control_set  = the resolved, run-specific authority that binds a run  -- output
```

The **base invariant profile** ([`control_profile:base_invariant`](../control_profiles/base_invariant.yml))
selects all five invariant controls and cites the four doc-rules. **Every applicable operation resolves this
floor — directly, or through a child profile that `inherits` it — or the resolver fails closed.**

### Inheritance is add/tighten-only

A child profile may `inherits: [control_profile:base_invariant]` (bare ids, transitive) and **add** controls
or **tighten** selections. A child may **never**:

- **remove an invariant** (an `excludes:` of any invariant → resolver fails closed);
- **weaken a boundary** (a `control_level_override` lowering an invariant's level → fails closed);
- **override a canonical control** (a `settings:` key naming a control → fails closed);
- **lower a human-reserved authority** (a `decision_authority_override` below the canonical → fails closed).

## 3. Expansion, applicability, and honest not_applicable

The bounded resolver ([`polish_resolver.py`](../scripts/polish_resolver.py), the executable for
[`check:run_resolution`](../checks/shared/run_resolution.yml)):

1. resolves the requested control profile (registered + version-pinned) and its inheritance chain, requiring
   the chain to reach `control_profile:base_invariant`;
2. computes the required floor as **exactly the controls the records mark `invariant: true`** (the floor is
   defined by the canonical controls, not hard-coded), and fails closed if any is missing from the expansion;
3. pins each floor control `@version` against the canonical record **and** the registry, echoing its
   `decision_authority`;
4. merges the floor (`role: invariant_floor`) with the operation-specific controls (`role: operation`) into
   the `selected_control_set`, and requires every one to appear in the run report's trace obligations.

**Applicability is honest.** A floor control the operation actually exercises is marked `exercised`; one with
no exercised evidence in the run is marked `not_applicable` with a recorded reason (copied from the request,
never fabricated). In the synthetic Proof-1 public-course repair, **boundary** is exercised (owner-scoped
batch within the public surface; boundary negatives fail closed) while **release, source, accessibility, and
narrative-charter** are honestly `not_applicable` — the invariant is still resolved and reported, it simply
has no exercised evidence in that operation. `not_applicable` never means "removed".

## 4. What this doc does NOT do

No resolver framework beyond the bounded one, no course-family routing, no full v2 control-profile catalogue
port (only the base invariant profile), no new control type, no new status ladder, no authority inferred from
a profile. Swappable/pedagogy controls and child profiles are added later, by obligation.
