# Format and Course Consistency Polish — curriculum-agent-v3

> The first reusable **Polish tool family**. It compares what a course's existing artifacts
> **structurally are** against a declarative **course-family profile**, and turns the differences into
> durable Polish findings and targeted questions. It writes nothing. Doctrine is
> [`../controls/policy/polish_format_consistency.yml`](../controls/policy/polish_format_consistency.yml);
> the operation is [`../runbooks/polish/polish_format_consistency.yml`](../runbooks/polish/polish_format_consistency.yml);
> the record shapes are in [`../contracts/`](../contracts/).

## 1. Why the family exists

Reviewing a course against a profile written for a **different** course family manufactures false
findings. The generic public-page profile (`template_profile:page_anatomy_public_course_page`) expects a
visible Markdown H1 plus *Overview* / *Worked Example* / *Practice*. Applied to a course whose title comes
from YAML front matter and whose sections are named differently, it reports every page as broken — dozens
of "missing title" and "missing section" findings, none of them real.

The fix is not a per-course checker. It is one analyzer that reads a **declarative description of the
family it is reviewing**.

## 1a. One family, two scopes

Format and Course Consistency is **one family with two scopes**. They share the analyzers, the profile
vocabulary, the typed outcomes, and the observation-is-not-judgement discipline. They differ in **what is
being reviewed**, and therefore in what a finding can honestly be *about*.

| | **Course Review** | **Curriculum Sweep** |
|---|---|---|
| reviews | one course, one artifact root, one profile | the public-course **portfolio**, one bounded read-only pass |
| finding subject | **course-native** — this page, this role, this profile version | **portfolio-native** — coverage and agreement *across* courses |
| evidence | the artifacts, read at inspection time | the registry, plus per-course **summaries** with a basis |
| writes | repair is a separate, separately-authorized operation | **nothing, ever** — no lane, no writable scope, no repair path |
| status | **implemented** — the existing runtime | **implemented for its first vertical** |

Splitting them into two families would fork the profile semantics. Collapsing them into one scope would
let a portfolio question be answered from one course's evidence, or a course-level defect be asserted from
a summary nobody re-derived.

A **portfolio-native** finding is about coverage and agreement: a registered course with no course-family
profile; a profile pinned at a version no longer canonical; two courses in one declared family whose
profiles disagree about a shared role or preferred label; a course whose last review is missing or stale.
It names the courses it concerns and asserts nothing about their pages. A sweep that concluded *page X of
course Y is malformed* would be asserting an artifact-level fact from portfolio-level evidence — that
claim needs a Course Review, and the sweep's job is to **route** to one, not to pre-empt it.

**Registry authority.** A sweep iterates a **named, authoritative** course registry and nothing else.
Membership is a recorded fact with an owner, never something the harness infers. It may not be discovered
by scanning for things that look like courses (a planted directory would join the portfolio), may not be a
detached list kept inside the control or a sweep spec (a second, drifting definition), and may not be read
off how often a course appears in state or profile coverage — **frequency is not membership**, and a
department policy inferred from usage statistics is invented authority. Absent an authoritative registry a
sweep does not guess: it reports the registry absent and stops.

**Summaries and caches.** A sweep may consume a per-course **summary** instead of re-reading every
artifact, because re-inspecting a portfolio to answer a coverage question is disproportionate. Three
rules bound it. A summary is **evidence with a basis** — it records the artifact state, profile, version,
and time it describes, so it can be shown stale. It is **never a substitute for the artifact** — a claim
needing artifact-level evidence is routed, not answered. And a **stale summary is reported stale**, never
silently used and never silently refreshed. That is the same discipline a recheck episode's basis already
carries ([`polish-closure-model.md`](polish-closure-model.md) §4a); a cache that could quietly answer for
the artifact would reintroduce, at portfolio scale, the trust-for-evidence substitution this family exists
to remove.

**Deep-review routing.** When a sweep meets something it cannot settle at portfolio scope — a suspected
course-level inconsistency, a missing or stale summary, an unresolved profile decision, an absent profile
— it records a portfolio-native finding naming the course and stating what a Course Review would have to
establish. Routing raises no course-level finding, opens no repair, grants no authorization, and selects
nothing.

## 1b. The first sweep vertical: Course Shell and Profile Health

The sweep's first vertical is built ([`../scripts/polish_curriculum_sweep.py`](../scripts/polish_curriculum_sweep.py),
`runbook:polish:polish_curriculum_sweep`). It reads each active course's **top-level public shell** — the
landing page and navigation, syllabus and schedule discoverability, instructor/contact presentation,
top-level local links, and currentness signals — plus the health of that course's profile binding.

**Identity is not a path.** `registries/course_portfolio.v3.yml` records stable `course_id`s, deployment
evidence, sweep membership, and optional profile bindings; it contains no filesystem path and means the
same thing on every machine. Where a checkout sits is a **separate, per-machine binding file**, declared
**explicitly** — a sweep never discovers a course by finding something that looks like one — and
**verified** against the registry's recorded site URL before a directory is read as that course. Without
that cross-check a mis-aimed binding would review one course under another's identity and name the wrong
course in every finding it produced. An unbound, missing, or mis-aimed checkout is **reported**, never
silently skipped: a course quietly dropped from a portfolio pass is a course nobody looked at, reported as
clean.

**The summary and its basis.** Each resolved course yields a `contract:course_shell_summary` carrying a
**cache basis**: the analyzer id and version, the control ref and version (read from the control *record*,
so it cannot drift from the doctrine it names), the profile binding *and the profile artifact's digest*,
and a `public_input_digest` covering three things — the exact file set read, their bytes *hashed at the
moment they were read*, and **the resolution verdict of every link and navigation target**. That last part
is the one worth stating plainly: a link's verdict depends on a file that is *never opened*, so deleting a
linked page leaves every opened byte identical. Without it the basis would not move, the cache would hit,
and a real `top_level_link_failure` would vanish — while a repaired link would be reported broken forever.
Reuse requires **every** field to match, all-or-nothing, because a summary's fields were computed together
against one basis and mixing a fresh field into a stale record would describe a moment that never happened.

A summary also records a **verified zero** private-path count. The exclusions are probed *behaviourally*
in **both** shapes — nested and bare-name — because the shell scan tests a bare filename, so a list of
only directory-bearing globs would read as thorough while matching nothing where it is actually applied.
A summary that cannot show its zero is refused, not annotated.

**The six finding kinds** are the complete set: `source_unavailable`, `shell_unresolved`,
`discoverability_gap`, `top_level_link_failure`, `currentness_conflict`, `profile_binding_invalid`. A
seventh is not a new feature but a **wider claim**, and belongs in the control before the code —
`check:curriculum_sweep_summary` fails if the engine's set grows.

Two things are deliberately **not** findings. Ordinary **profile absence** is one aggregated coverage
figure: authoring is deferred, and ten identical urgent findings would bury the six real kinds. A **stale
cache** is recomputed: staleness is a fact about a cache, not about a course.

**Currentness is conflict, not absence.** Only two signals that *disagree* raise anything. Most of a real
portfolio states no term at all, and treating silence as a defect would flag nearly everything.

**Still not built:** cross-course family agreement and review-recency questions. The scope permits them;
this vertical does not implement them, and nothing here authorizes them.

## 1c. When a completed inspection's controls move

Both scopes pin the version of every control they select, so a completed operation stops being resumable
the moment a governing control is revised — correctly, because resuming it would run today's work under
yesterday's controls. A persisted plan is therefore classified into one typed state
(`current · superseded · tampered · malformed · unsupported`), and only a **superseded** one may be carried
forward: a **reinspection** mints a new operation identity, pins the current controls, profiles, and
registry inputs, re-establishes the live artifact basis, runs this same analyzer, and links back to the
historical operation, which stays byte-for-byte as it was. A prior human answer carries as binding only
while its complete authority basis holds — including every control the run **exercised**, at the same ref
*and* the same version; otherwise it is preserved as historical context and the question is reopened. The
doctrine is `policy:polish_format_consistency` §`reinspection_rules`; the model is
[`reinspection-model.md`](reinspection-model.md).

## 2. The four layers (never collapsed)

```text
artifact extraction   →   structural observation   →   profile evaluation   →   findings + questions
scripts/polish_page_anatomy.py                     scripts/polish_profile_eval.py    scripts/polish_format_consistency.py
```

| Layer | Answers | Never does |
|---|---|---|
| **Extraction** | what syntax is on the page | interpret it |
| **Observation** (`contract:polish_structural_observation`) | *what exists*: title sources, headings with a deterministic normalized form, features, page shape | decide whether it is correct |
| **Evaluation** | *how it compares* with the selected profile — one typed outcome per expectation | create a finding, write state, or certify |
| **Findings** | which outcomes a human should act on, and what stays as preserved evidence | repair anything |

**observation ≠ profile evaluation ≠ finding ≠ repair.** Each boundary is load-bearing: an observation of a
page that a profile dislikes is still a correct observation; an evaluation that finds a difference is not
yet a finding; a finding is not yet a change.

## 3. The first analyzer: page anatomy

Given a public lesson page it records the title sources (YAML title, Markdown H1 count), every heading
(level, observed label, normalized label, anchor, order, line), page features (callout classes, figures,
tables, code blocks, internal links, asset refs), and the page shape. It refuses to open a private-marked
path at all (case-insensitively, because a differently-cased private directory is the same directory on a
case-insensitive filesystem). Every course artifact is hashed **before** the inspection begins and
re-hashed **after** it ends, and the two are compared — so "no course file changed" is a verified
before/after fact carried in the audit view, not an assertion about the absence of a write path.

Label **normalization** is a closed, deterministic rule set — drop a trailing attribute/anchor block, NFKC,
`&` → `and`, every unicode dash → `-`, casefold, collapse whitespace, drop trailing punctuation. No
stemming, no stop-words, no distance, no model inference. Two labels that differ in wording stay different.

## 4. Semantic role ≠ display label

A profile declares **semantic roles** (`role_id`) separately from the **labels** that denote them
(`preferred_label`, `accepted_labels`, `accepted_anchors`). Matching runs in one of three governed modes:

| mode | matches |
|---|---|
| `exact` | byte-equal after the attribute block is stripped |
| `normalized` | equal under the normalization above |
| `normalized_prefix` | normalized observed label begins with the candidate **and** the remainder begins with a profile-declared separator |

So `Convention and verification audit` and `Convention & verification audit` both bind to the role
`convention_verification_audit`. The evaluator then reports **role present · preferred label differs · low
severity** — never "missing section". A heading that matches **two** roles is reported as ambiguous
(`insufficient_evidence`); the engine will not choose the convenient one.

## 5. Variants

A profile names page variants and the rules that select them. Two selector sources:

- `profile_declared_path_pattern` — durable profile data, **trusted**;
- `artifact_metadata` — reads the page itself, and may be **decisive only for a variant that relaxes
  nothing**.

Whether a variant relaxes anything is **computed by the engine** from the profile's own applicability data,
never declared. A page therefore cannot assert its way into an easier variant; the attempt is refused and
recorded, and the page falls back to the non-relaxing default. Two matching variants, or none with no
default, is `unresolved` — the page is reported for review rather than evaluated against a guessed variant.

## 6. Applicability and posture

`required · advisory · optional · topic_dependent · not_applicable · human_decision_pending` describe **how**
an expectation applies. They are not a second readiness ladder and are never conflated with `gate_status`,
control level, or decision authority. An absent advisory, optional, or not-applicable expectation is **not
a failure**.

A `required` expectation is blocking **only when grounded**: its `authority_basis` must name an inherited
control that the profile declares *and* the run's selected control set actually **exercises** (mere
presence in the plan is not enough — the invariant floor is pinned on every run), or an **independent
human profile decision** (§6a). Otherwise the engine evaluates it at **advisory** posture and records the
downgrade; the normal view reports how many expectations are advisory, so a systematically demoted profile
is visible rather than silently permissive. Writing `required` in a profile cannot, by itself, create
blocking authority.

**A preferred-label difference is posture-independent.** When a role is present and its matched alias
differs from the family's preferred label, that is a mechanical style observation about the label, not a
claim that the role is required. It is capped at `low` severity, is never a gate, and is emitted whether
the role is required or advisory — which is why the first real acceptance case produces one even though
every profile-only required role is downgraded.

## 6a. A profile never authorizes itself

Three things are deliberately separated, because collapsing them lets the reviewed artifact write its own
licence:

```text
course-family profile       →  defines expectations
profile SELECTION decision  →  this profile applies to this course and scope
profile POSTURE decision    →  these named profile-only expectations are blocking
```

The last two are **human decisions recorded outside the profile**
(`contract:polish_course_family_profile_decision`). A profile may not carry `approved_by`, `approval_ref`,
`human_approved`, `profile_approved`, or `selected_for_course` — all five are refused, statically by
`check:course_family_page_profile` and again at runtime by `profile_authority_escalations`. `lifecycle` is
descriptive metadata and grounds nothing.

A decision grounds an expectation only when **every** binding holds: it names this **course identity**,
this **profile id**, this **profile version**, a scope the **profile itself declares** (an
`expectation_group` written on the expectations, or one of the profile's own open `decision_id`s), a
**human** `decision_maker`, a governed `decision_source`, and — when it answers one of the profile's open
decisions — one of the options that decision actually offered. A stale version, a different course, an
invented scope, or a model-authored decider all fail closed, and the rejected decision is **disclosed**
rather than silently ignored.

Two limits on what a decision can do, so it stays a *binding* rather than a second authority layer:

- it may not weaken an expectation grounded in an **inherited control** — that is the department's, not
  the family's, to relax;
- it may not **invent** a requirement. Where the profile declares an expectation advisory, optional, or
  not-applicable for a variant, that stands. A decision grounds a `required` the profile declared, and
  answers a decision the profile left open.

Nothing else can supply this grounding: not an operation spec (an FC spec that grows a write or posture
field is refused, not ignored), not a report, not durable state, not a fixture, not an observation record,
and not analyzer output. The only route in for a real run is a human answer through
`wb.record_human_answer`, which refuses a non-human answerer, refuses an answer that precedes its
question, requires the scope to name the finding, and refuses a silent overwrite — and the decision it
carries is re-verified against the pinned profile on every load.

## 7. Typed evaluation outcomes

`conforms · advisory_difference · probable_inconsistency · intentional_exception · not_applicable ·
human_decision_needed · insufficient_evidence`.

Only `probable_inconsistency`, `human_decision_needed`, and `insufficient_evidence` become findings.
Everything else is **preserved** in the ledger's no-change ledger: intentional exceptions with their
rationale, advisory differences, not-applicable expectations, conforming roles, and **refuted candidates**
— the findings a different profile would have raised here, recorded with the evidence that refutes them.

The **engine** owns the outcome type and the finding class. A profile may tune a **severity** only, and
only downward within the engine's per-kind ceiling.

## 8. Unresolved human decisions

A profile may carry open family decisions it does **not** answer. While a decision is unresolved, every
expectation it affects is evaluated at the decision's conservative posture (never `required`), no blocking
failure is emitted for absence, and the operation raises **one targeted question** carrying the exact
decision, its evidence, the affected expectations, the options and their consequences, the recommended
option, and the current conservative behaviour. The finding sits at `awaiting_human` until a real human
answers; a resumed session does not re-ask.

## 9. What a profile is, and is not

A course-family profile (`contract:course_family_page_profile`, `template_kind:
course_family_page_anatomy`) **packages**: a title policy · semantic structural roles · labels and aliases
· applicability · variants · advisory expectations · permitted exceptions.

It **does not provide**: operating authorization · write authorization · correctness certification ·
accessibility certification · release authority.

That is enforced twice — statically by `check:course_family_page_profile` and again at runtime by
`polish_profile_eval.profile_authority_escalations` before any evaluation runs — so a profile cannot slip
through either door alone. Every profile must carry an explicit `grants_no_authority` block whose five keys
are all `false`.

It extends the existing template/profile architecture rather than forking a parallel one: a course-family
profile is an ordinary canonical `template_profile` record, in the same registry, pinned by the same
bounded resolver, selected through the same `contract:template_profile_selection`. A separate
`template_kind` means a selection asking for a course-family profile **cannot** resolve the generic page
profile, and vice versa.

## 10. The workflow

```text
select course and profile
  → inspect                 (read-only; no lane writer, no writable scope)
  → create observations     (one per artifact; judges nothing)
  → evaluate                (variant → role binding → typed outcomes)
  → create findings/questions
  → preserve exceptions and negative evidence
  → later: select a finding and repair it through ordinary Polish Prepare → approve → Apply → recheck
```

The last step is a **separate, separately-authorized owner-scoped operation** with its own preview,
preview-bound approval, apply, and recheck. This entry type has no writable scope and no
write-authorization path, and `preview` / `approve` / `apply` fail closed on it. That is deliberate: a
read-only inspection has no writer, and a repair has exactly one owner
([`polish-model.md`](polish-model.md) §3).

## 11. Reporting

Three levels, all derived from **one** durable state:

- **normal** — scope, profile, pages inspected, variants recognized, probable inconsistencies, advisory
  differences, intentional exceptions, unresolved decisions, **how many profile expectations are currently
  advisory**, whether any write occurred, and the next useful decision;
- **detailed** — findings grouped by type, affected pages, roles, observed vs preferred, variant
  resolution, exception rationales, open questions, refuted candidates, and **advisory grounding grouped
  by expectation** (group, variant, pages evaluated / conforming / differing, human-decision status);
- **audit** — corpus hashes (staged and course-original), profile id/version/lifecycle, inherited
  controls, the observation index, role-matching and variant-selection evidence, finding ids and
  lifecycle, preserved negative evidence, run state, the untouched verification, and **every individual
  page-by-expectation downgrade event**.

**Rich internal evidence is not verbose ordinary interaction.** The first real run downgrades 134
individual page-by-expectation evaluations. All 134 are retained — in the audit view and in
`observations/` — but the normal view reports *9 expectations currently advisory*, because a human asking
"what is advisory here" wants the expectations, not 134 near-identical lines. Aggregation never hides an
unresolved human decision: each grouped row carries its `human_decision_status`, and a decision that was
recorded but did **not** bind is surfaced with its reasons.

## 12. The first real instance

`template_profile:course_family_page_anatomy_reading_guide_unit_note` is the **first real course
family** the analyzer was validated against — the acceptance case, not the architecture. No independent
human decision has been recorded for it, so its profile-only expectations are evaluated at advisory
posture, and it carries one open decision about the posture of the family's pedagogical devices, which the
harness records and does not answer.

`template_profile:course_family_page_anatomy_synthetic_contrast_family` is a deliberately opposite
synthetic family (H1 required, YAML title optional, different vocabulary, an optional section, a
topic-dependent section, a non-relaxing metadata-selected variant, strict role order). Its required roles
really are grounded — **not** by anything it says about itself, but by a separate decision record,
`examples/course_family_profile_fixtures/decisions/contrast_family_decision.yml`. Deleting or staling that
record returns every one of its profile-only expectations to advisory, which is precisely the property
under test. It exists so the validator can prove the same analyzer evaluates materially different families
correctly — that the family semantics live in the profiles, not in the code.

Both claims are executable: `polish_page_anatomy.family_specific_tokens()` returns the course-family terms
found in a module that claims to be generic, and the focused validator asserts it is empty for all three
engine modules (with a positive control proving the detector works).

## 13. Validation

`python scripts/validate_v3_format_consistency.py` — 15 positive and 18 negative cases over the generic
engine, plus `python scripts/check_course_family_page_profile.py --self-test` (every canonical profile
accepted; 27 bad fixtures, each carrying one intended governance defect and each rejected for that
defect's own reason).

## 14. Limitations

Structural page/format anatomy only. **Evidence, not certification.** A clean inspection prepares a human
decision; it never certifies one. Pedagogical quality, mathematical and statistical correctness,
accessibility conformance, source legality, and release readiness are all outside this family and stay
exactly where they were.
