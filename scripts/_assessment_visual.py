"""_assessment_visual — the visual-stimulus successor contract (v0.2) of Assessment Production.

WHY THIS EXISTS. The first real Assessment Program run (MATH 21003 Fall 2026, 2026-08-18) produced
49 approved drafts of which 36 declared `balance.visual_reasoning: moderate` — and not one carried
a single figure, while rendered prompts directed students at named displays that were not on the
page. This module is the closed successor contract that makes that gap visible and refusable.

THE CONTRACT, STATED PLAINLY.

- Visuals are CONSTRUCT-DRIVEN, never quota-driven. An assessment may legitimately carry no
  figure; a `none` visual-reasoning plan may still carry a truthful data reference or structural
  support — but never an interpretation target, because that would contradict its own declared
  balance. A decorative image satisfies nothing and refuses by name.
- THE SUCCESSOR ACTIVATES ONLY BY OWNER RECORDS, AND BOTH NOW EXIST. `visual_contract` does not
  activate by version string: it must bind the technical PROPOSAL record by safe repository
  path and SHA-256, and a SEPARATE owner ACTIVATION record by safe path and SHA-256, and the
  activation must truthfully authorize exactly that contract digest. Matt Hester's 2026-08-19
  activation record ratifies the committed proposal, so v0.2 is RATIFIED and OPERABLE: ordinary
  plan resolution, CLI use, production, and package validation corroborate the real pair under
  the governed root. Synthetic validation reaches the refusal grammar through a narrowly scoped
  in-process authority root that no CLI surface can supply.
- BINDING IS QUESTION-LOCAL. Every planned stimulus carries an exact placement (its item, and
  its part where the plan puts it inside one); every realized figure carries the stimulus_id it
  realizes; and a named-display demand is satisfied only by the correctly bound stimulus in its
  own question scope — one unrelated plot elsewhere satisfies nothing, and multiple same-kind
  displays in one scope refuse as ambiguous unless the binding disambiguates them. Student-facing
  prose never carries stimulus ids or harness vocabulary; the ids live in the governed records.
- RECONCILIATION GOVERNS EVERY APPROVED FIELD: stimulus id, byte digest, format, description,
  width, placement, and source relationship. Changing a description or a width without a new
  plan refuses; swapping two same-kind figures between questions refuses; moving the right
  figure to the wrong question refuses. The package check re-derives all of it from the frozen
  plan and frozen source.
- Fresh drawing and direct teaching reuse are DIFFERENT declared relationships, corroborated
  against the bytes of the plan's own bound sources — never inferred, never silent.
- The renderer boundary is UNCHANGED and this module cannot widen it: locally bound PNG, JPEG,
  or admitted-subset SVG only; raw PDF remains unadmitted. The guard below is an explicit raise,
  never an `assert`, so optimized Python cannot strip it.

VERSIONING AND HISTORY. The two human acts that make the successor operable happened on
2026-08-19: Matt Hester ratified the committed proposal and authored the separate activation
record this module corroborates. Since the 2026-08-20 standing-default epoch (a third, separate
owner decision), the ratified pair is the SOLE STANDING visual arrangement: a newly resolved
Assessment Draft or Assessment Program plan inherits it before final validation and identity
calculation, and cannot opt out by omission, null, an empty mapping, or a replaced pair. History
is inert: a plan recorded under one of the closed pre-visual epochs carries no `visual_contract`
and validates, resolves, remeasures, and recomposes exactly as recorded. Neither activation nor
standing selection grants any assessment-plan approval, real-course-run authority, correctness
certification, accessibility certification, publication, or release authority.

WHAT THIS MODULE DOES NOT DO. It renders nothing and certifies nothing human-reserved: the five
rendered-review limits stay pending_human_review, and assessment validity remains intentionally
absent. The demand grammar is lexical evidence, not semantics.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import re
from pathlib import Path

import yaml

import _ap_doctrine as ap
import _assessment_draft_content as adc
import authoring_draft_grant as _adg

CONTRACT_KEY = "visual_contract"
STIMULI_KEY = "visual_stimuli"
WAIVER_KEY = "visual_waiver"
CONTRACT_VERSION = "0.2.0"
# the contract binds its OWN technical record and a SEPARATE owner activation, each by safe
# repository path and SHA-256 — a bare version string activates nothing
CONTRACT_KEYS = ("version", "contract_record", "contract_sha256",
                 "activation_record", "activation_sha256")

PROPOSAL_SCHEMA = "assessment_production_implementation_proposal"
ACTIVATION_SCHEMA = "assessment_visual_contract_activation"
ACTIVATION_KEYS = ("schema_type", "activation_id", "decision_maker", "decision_source",
                   "activated_on", "status", "activates_contract", "ratified_scope",
                   "grants_no_authority")
ACTIVATES_KEYS = ("record", "sha256")
# an activation is an OWNER decision: this repository's explicit owner-decision source,
# and no other, is what a ratified activation may carry
OWNER_DECISION_SOURCE = "explicit_decision_in_session"
RATIFIED_STATUS = "ratified"
SCOPE_KEYS = ("activates", "contract_version")
SCOPE_ACTIVATES = "visual_stimulus_contract"
# the authorities a contract activation explicitly does NOT grant; every one must be
# declared false, and a single true is a refusal, never a grant
NO_AUTHORITY_KEYS = ("standing_default_epoch", "selector_repoint", "real_course_run",
                     "assessment_plan_approval", "publication", "release",
                     "correctness_certification", "accessibility_certification")
# keys whose PRESENCE in a technical proposal would dress it as an owner decision
OWNER_ATTRIBUTION_KEYS = ("decision_maker", "decided_on", "decision_source")
DECISION_ROUTE = "decisions/"

# The renderer's format boundary is the kernel's own. This is an EXPLICIT raise, not an assert:
# `python -O` strips asserts, and a stripped guard would let a widened format set import quietly.
STIMULUS_FORMATS = adc.FIGURE_FORMATS
if tuple(sorted(STIMULUS_FORMATS)) != ("jpeg", "png", "svg"):
    raise RuntimeError(
        "the safe renderer format boundary changed (%r); the visual-stimulus contract is written "
        "against locally bound PNG, JPEG, and admitted-subset SVG only, and it refuses to load "
        "against a widened kernel rather than silently trusting it" % (STIMULUS_FORMATS,))

DISPLAY_KINDS = ("histogram", "dot_plot", "boxplot", "scatterplot", "residual_plot", "bar_chart",
                 "line_chart", "pie_chart", "forest_plot", "funnel_plot", "probability_tree",
                 "distribution_display", "diagram")

NOUN_TO_KIND = {
    "histogram": "histogram",
    "dot plot": "dot_plot",
    "dotplot": "dot_plot",
    "boxplot": "boxplot",
    "box plot": "boxplot",
    "scatterplot": "scatterplot",
    "scatter plot": "scatterplot",
    "residual plot": "residual_plot",
    "bar chart": "bar_chart",
    "bar graph": "bar_chart",
    "line chart": "line_chart",
    "line graph": "line_chart",
    "pie chart": "pie_chart",
    "forest plot": "forest_plot",
    "funnel plot": "funnel_plot",
    "probability tree": "probability_tree",
    "tree diagram": "probability_tree",
    "null distribution": "distribution_display",
    "bootstrap distribution": "distribution_display",
}

ROLE_INTERPRETATION = "interpretation_target"
STIMULUS_ROLES = (ROLE_INTERPRETATION, "data_reference", "structure_support")
DECORATIVE_ROLE = "decorative"
REL_FRESH = "fresh_course_grammar"
REL_REUSE = "direct_teaching_reuse"
SOURCE_RELATIONSHIPS = (REL_FRESH, REL_REUSE)

STIMULUS_REQUIRED = ("stimulus_id", "display_kind", "role", "source_relationship", "description",
                     "format", "sha256", "print_constraints", "placement")
STIMULUS_OPTIONAL = ("reused_from_source_id",)
PRINT_KEYS = ("width_fraction", "grayscale")
GRAYSCALE_VALUES = ("designed_for_grayscale",)
PLACEMENT_REQUIRED = ("item",)
PLACEMENT_OPTIONAL = ("part",)

STIMULUS_ID_RX = re.compile(r"^vs-[0-9]{1,2}$")
ACTIVATION_ID_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{2,60}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
ITEM_ID_RX = re.compile(r"^item-[0-9]{1,3}$")
PART_ID_RX = re.compile(r"^part-[0-9]{1,2}$")

DEFAULT_WIDTH_FRACTION = 0.7  # the figure block's own default, mirrored for effective comparison

HUMAN_REVIEW_LIMITS = ("grayscale_legibility", "color_only_encoding", "label_size",
                      "answer_revealing_annotations", "supports_question")


def _parse_date(value):
    try:
        return datetime.datetime.strptime(str(value or ""), "%Y-%m-%d").date()
    except ValueError:
        return None


def active(container):
    """Whether the successor contract is DECLARED on this plan or program artifact container.
    Declared is not operable: operability requires the corroborated activation below."""
    return isinstance(container, dict) and container.get(CONTRACT_KEY) is not None


def record_path_problems(text, what):
    """Pure shape rules for one pinned governed-record path: relative, forward, non-traversing,
    inside decisions/."""
    problems = []
    value = str(text or "").strip()
    if not value:
        return ["%s names no record path" % what]
    if "\\" in value:
        problems.append("%s uses backslash separators; a pinned record path is written with "
                        "forward slashes" % what)
    normalized = value.replace("\\", "/")
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", value):
        problems.append("%s is absolute; a pinned record is named relative to the governed root"
                        % what)
    if ".." in normalized.split("/"):
        problems.append("%s traverses upward" % what)
    if not normalized.startswith(DECISION_ROUTE):
        problems.append("%s is outside the governed %s route" % (what, DECISION_ROUTE))
    return problems


# =====================================================================================================
# THE ACTIVATION GATE — a declared contract is inert until BOTH pinned records corroborate
# =====================================================================================================
def _resolve_pinned_record(root, reference, pinned_sha, what, problems, is_link):
    problems += record_path_problems(reference, what)
    if problems:
        return None
    normalized = str(reference).replace("\\", "/")
    probe = Path(str(root))
    for part in normalized.split("/"):
        probe = probe / part
        if is_link(probe):
            problems.append("%s traverses a symlink or junction at %s" % (what, probe))
            return None
    path = str(probe)
    if not os.path.isfile(path):
        problems.append("%s names no existing record under the governed root; the successor is "
                        "unratified and nothing here invents its authority" % what)
        return None
    real_root = os.path.realpath(str(root))
    if not os.path.realpath(path).startswith(real_root + os.sep):
        problems.append("%s escapes the governed root" % what)
        return None
    data = open(path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != str(pinned_sha or ""):
        problems.append("%s does not hash to its pinned digest; a drifted authority record "
                        "corroborates nothing" % what)
        return None
    try:
        record = yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        problems.append("%s is not readable YAML: %s" % (what, exc))
        return None
    if not isinstance(record, dict):
        problems.append("%s is not a mapping" % what)
        return None
    return record


def authority_problems(contract, authority_root, *, is_link=os.path.islink):
    """Corroborate one declared visual_contract against the governed records it pins. Empty
    list = the successor is truthfully activated for exactly this contract. The shape of the
    contract block itself is assumed pre-validated (visual_plan_problems); everything here is
    the record-level truth: the pinned proposal really is a proposal, the pinned activation
    really is a SEPARATE, dated, owner-sourced, scope-closed activation that authorizes exactly
    this digest and explicitly grants none of the authorities that stay human-reserved."""
    problems = []
    if not isinstance(contract, dict):
        return ["the visual contract is not a mapping"]
    contract_ref = str(contract.get("contract_record") or "")
    activation_ref = str(contract.get("activation_record") or "")
    if contract_ref.replace("\\", "/") == activation_ref.replace("\\", "/"):
        problems.append("the contract record and the activation record are the same file; the "
                        "technical proposal and the owner activation are SEPARATE records by "
                        "construction")
        return problems
    proposal = _resolve_pinned_record(authority_root, contract_ref,
                                      contract.get("contract_sha256"),
                                      "the pinned contract record", problems, is_link)
    activation = _resolve_pinned_record(authority_root, activation_ref,
                                        contract.get("activation_sha256"),
                                        "the pinned activation record", problems, is_link)
    proposed_date = None
    if proposal is not None:
        proposed_date = _parse_date(proposal.get("proposed_on"))
        if proposed_date is None:
            problems.append("the pinned contract record carries no valid proposed_on date "
                            "(YYYY-MM-DD); an activation date cannot be judged against a "
                            "proposal that does not date itself")
        if proposal.get("schema_type") != PROPOSAL_SCHEMA:
            problems.append("the pinned contract record is not a technical implementation "
                            "proposal (schema %r); a record presented as operative authority is "
                            "refused, not obeyed" % proposal.get("schema_type"))
        if str(proposal.get("status") or "") != "proposed":
            problems.append("the pinned contract record carries status %r, not 'proposed'; a "
                            "proposal never records its own acceptance"
                            % proposal.get("status"))
        for key in OWNER_ATTRIBUTION_KEYS:
            if key in proposal:
                problems.append("the pinned contract record carries %r; a technical proposal "
                                "carries no owner attribution — an owner decision lives only in "
                                "the separate activation record" % key)
        if str(proposal.get("contract_version") or "") != str(contract.get("version") or ""):
            problems.append("the pinned contract record declares contract_version %r but the "
                            "plan declares %r" % (proposal.get("contract_version"),
                                                  contract.get("version")))
    if activation is not None:
        have = sorted(str(k) for k in activation)
        if have != sorted(ACTIVATION_KEYS):
            problems.append("the pinned activation record's key set is %s, not exactly %s; the "
                            "activation grammar is closed" % (have, sorted(ACTIVATION_KEYS)))
            return problems
        if activation.get("schema_type") != ACTIVATION_SCHEMA:
            problems.append("the pinned activation record is not a visual-contract activation "
                            "(schema %r)" % activation.get("schema_type"))
        activation_id = str(activation.get("activation_id") or "")
        if not ACTIVATION_ID_RX.fullmatch(activation_id):
            problems.append("the pinned activation record's activation_id %r is not a "
                            "constrained lowercase identifier; a blank or free-form id names "
                            "no decision" % activation.get("activation_id"))
        if str(activation.get("status") or "") != RATIFIED_STATUS:
            problems.append("the pinned activation record carries status %r; the one "
                            "unambiguous operable meaning is %r, and anything else — recorded, "
                            "proposed, drafted — activates nothing"
                            % (activation.get("status"), RATIFIED_STATUS))
        maker = str(activation.get("decision_maker") or "").strip()
        if not maker or _adg.non_human_author(maker):
            problems.append("the pinned activation record's decision_maker %r fails the "
                            "human-authorship gate; an activation is an owner's act, and this "
                            "screen is policy attribution, not identity authentication" % maker)
        source = str(activation.get("decision_source") or "")
        if source != OWNER_DECISION_SOURCE:
            problems.append("the pinned activation record's decision_source %r is not %r, the "
                            "explicit owner-decision source this repository records; a mission "
                            "directive, a board note, or an unnamed source ratifies nothing"
                            % (activation.get("decision_source"), OWNER_DECISION_SOURCE))
        activated_date = _parse_date(activation.get("activated_on"))
        if activated_date is None:
            problems.append("the pinned activation record's activated_on %r is not a real "
                            "YYYY-MM-DD date" % activation.get("activated_on"))
        elif proposed_date is not None and activated_date < proposed_date:
            problems.append("the pinned activation is dated %s, which would precede the bound "
                            "proposal's proposed_on %s; a decision cannot ratify a proposal "
                            "that did not yet exist"
                            % (activated_date.isoformat(), proposed_date.isoformat()))
        scope = activation.get("ratified_scope")
        if not isinstance(scope, dict) or \
                sorted(str(k) for k in scope) != sorted(SCOPE_KEYS):
            problems.append("the pinned activation record's ratified_scope must carry exactly "
                            "%s; a widened or missing scope is refused, never read generously"
                            % list(SCOPE_KEYS))
        else:
            if scope.get("activates") != SCOPE_ACTIVATES:
                problems.append("the pinned activation's ratified_scope activates %r; the one "
                                "admissible scope is exactly this visual-stimulus contract "
                                "(%r), nothing wider" % (scope.get("activates"),
                                                         SCOPE_ACTIVATES))
            if str(scope.get("contract_version") or "") != str(contract.get("version") or ""):
                problems.append("the pinned activation's ratified_scope names contract_version "
                                "%r, not the declared %r" % (scope.get("contract_version"),
                                                             contract.get("version")))
        grants = activation.get("grants_no_authority")
        if not isinstance(grants, dict) or \
                sorted(str(k) for k in grants) != sorted(NO_AUTHORITY_KEYS):
            problems.append("the pinned activation record's grants_no_authority must declare "
                            "exactly %s; an activation that omits a no-authority declaration "
                            "is refused rather than read as granting it"
                            % sorted(NO_AUTHORITY_KEYS))
        else:
            for key in NO_AUTHORITY_KEYS:
                if grants.get(key) is not False:
                    problems.append("the pinned activation record declares %s %r where only "
                                    "false is admissible; flipping a no-authority declaration "
                                    "true grants nothing and refuses the whole activation — "
                                    "epoch, selector, real-course, plan-approval, publication, "
                                    "release, and certification authority live elsewhere and "
                                    "stay human-reserved" % (key, grants.get(key)))
        activates = activation.get("activates_contract")
        if not isinstance(activates, dict) or \
                sorted(str(k) for k in activates) != sorted(ACTIVATES_KEYS):
            problems.append("the pinned activation record's activates_contract must carry "
                            "exactly %s" % list(ACTIVATES_KEYS))
        else:
            if str(activates.get("record") or "").replace("\\", "/") != \
                    contract_ref.replace("\\", "/"):
                problems.append("the pinned activation activates %r, not the pinned contract "
                                "record; an activation authorizes exactly one named contract"
                                % activates.get("record"))
            if str(activates.get("sha256") or "") != str(contract.get("contract_sha256") or ""):
                problems.append("the pinned activation authorizes contract digest %s..., not "
                                "this contract's pinned digest; an activation for another "
                                "digest activates nothing here"
                                % str(activates.get("sha256") or "")[:12])
    return problems


# =====================================================================================================
# THE CLOSED DEMAND GRAMMAR — directed named-display references, detected lexically, scoped locally
# =====================================================================================================
def _noun_patterns(noun):
    escaped = re.escape(noun)
    return (
        re.compile(r"\b(?:the|this|each)\s+%s\s+(?:below|above|shown|printed|pictured|here)\b"
                   % escaped),
        re.compile(r"\b%s\s+(?:below|above)\b" % escaped),
        re.compile(r"\b(?:read|reading|interpret|interpreting|using|off|from)\b[^.?!]{0,80}?"
                   r"\bthe\s+%s\b" % escaped),
        re.compile(r"\bthe\s+%s\b[^.?!]{0,80}?\b(?:tells|shows|showed|shown)\b" % escaped),
    )


_DEMAND_PATTERNS = {noun: _noun_patterns(noun) for noun in NOUN_TO_KIND}


def _normalize(text):
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def scoped_text_units(document):
    """Every student-visible prose string with its question scope, in reading order:
    (item_id, part_id, text). Directions and section headings carry no question scope
    (None, None). Code lines and mathematics are excluded."""
    units = []

    def block_units(block, item_id, part_id):
        if not isinstance(block, dict):
            return
        kind = block.get("kind")
        if kind == "text":
            if block.get("text") is not None:
                units.append((item_id, part_id, str(block["text"])))
            for run in block.get("runs") or []:
                if isinstance(run, dict) and "text" in run:
                    units.append((item_id, part_id, str(run["text"])))
        elif kind == "table":
            if block.get("caption"):
                units.append((item_id, part_id, str(block["caption"])))
            for col in block.get("columns") or []:
                units.append((item_id, part_id, str(col)))
            for row in block.get("rows") or []:
                for cell in row if isinstance(row, list) else []:
                    if cell is not None and not isinstance(cell, dict):
                        units.append((item_id, part_id, str(cell)))
        elif kind == "figure":
            if block.get("description"):
                units.append((item_id, part_id, str(block["description"])))
        elif kind == "callout":
            if block.get("title"):
                units.append((item_id, part_id, str(block["title"])))
            for inner in block.get("body") or []:
                block_units(inner, item_id, part_id)
        elif kind == "list":
            for entry in block.get("entries") or []:
                units.append((item_id, part_id, str(entry)))
        elif kind == "formulas":
            # the v0.5 formula table: its caption, each quantity's name, and any formula the
            # notes give in words; the notation itself is mathematics and is excluded
            if block.get("caption"):
                units.append((item_id, part_id, str(block["caption"])))
            for row in block.get("rows") or []:
                if isinstance(row, dict):
                    for key in ("name", "text"):
                        if row.get(key) is not None:
                            units.append((item_id, part_id, str(row[key])))

    if not isinstance(document, dict):
        return units
    for para in document.get("directions") or []:
        units.append((None, None, str(para)))
    for section in document.get("sections") or []:
        if not isinstance(section, dict):
            continue
        if section.get("heading"):
            units.append((None, None, str(section["heading"])))
        for item in section.get("items") or []:
            if not isinstance(item, dict):
                continue
            item_id = str(item.get("id") or "")
            for block in item.get("intro") or []:
                block_units(block, item_id, None)
            for part in item.get("parts") or []:
                if isinstance(part, dict):
                    part_id = str(part.get("id") or "")
                    for block in part.get("blocks") or []:
                        block_units(block, item_id, part_id)
    return units


def scoped_display_demands(document):
    """Directed named-display references with their question scope: a list of
    (kind, noun, snippet, item_id, part_id), deduplicated per (kind, item, part)."""
    demands = {}
    for item_id, part_id, unit in scoped_text_units(document):
        flat = _normalize(unit)
        if not flat:
            continue
        for noun, patterns in _DEMAND_PATTERNS.items():
            kind = NOUN_TO_KIND[noun]
            key = (kind, item_id, part_id)
            if key in demands:
                continue
            for pattern in patterns:
                hit = pattern.search(flat)
                if hit:
                    start = max(0, hit.start() - 40)
                    demands[key] = (noun, flat[start:hit.end() + 40])
                    break
    return [(kind, noun, snippet, item_id, part_id)
            for (kind, item_id, part_id), (noun, snippet) in sorted(
                demands.items(), key=lambda entry: (entry[0][0], str(entry[0][1]),
                                                    str(entry[0][2])))]


def figures_with_scope(document):
    """Every figure block with its question scope: (block, item_id, part_id), in reading
    order."""
    found = []
    if not isinstance(document, dict):
        return found
    for section in document.get("sections") or []:
        if not isinstance(section, dict):
            continue
        for item in section.get("items") or []:
            if not isinstance(item, dict):
                continue
            item_id = str(item.get("id") or "")
            for block in item.get("intro") or []:
                if isinstance(block, dict) and block.get("kind") == "figure":
                    found.append((block, item_id, None))
            for part in item.get("parts") or []:
                if isinstance(part, dict):
                    part_id = str(part.get("id") or "")
                    for block in part.get("blocks") or []:
                        if isinstance(block, dict) and block.get("kind") == "figure":
                            found.append((block, item_id, part_id))
    return found


# =====================================================================================================
# THE CLOSED STIMULUS-PLAN GRAMMAR — validated the same way on a draft plan and a program artifact
# =====================================================================================================
def visual_plan_problems(container, *, balance, declared_source_ids, what=""):
    """Everything structurally wrong with one container's visual declarations. Pure: record
    corroboration (the activation gate) is a separate, IO-bearing act at the kernel and package
    seams. The interplay rules are absolute: the three keys exist only under a declared
    contract; the contract pins both records by path and digest; a decorative stimulus refuses
    by name; an interpretation target under a none commitment refuses as a contradiction; a
    non-none commitment resolves to stimuli or ONE substantive waiver."""
    prefix = ("%s " % what) if what else ""
    problems = []
    contract = container.get(CONTRACT_KEY)
    stimuli = container.get(STIMULI_KEY)
    waiver = container.get(WAIVER_KEY)

    if contract is None:
        for key, value in ((STIMULI_KEY, stimuli), (WAIVER_KEY, waiver)):
            if value is not None:
                problems.append("%s%s is declared without a %s; the visual-stimulus successor "
                                "grammar is versioned and opt-in, never implied"
                                % (prefix, key, CONTRACT_KEY))
        return problems

    if not isinstance(contract, dict) or sorted(str(k) for k in contract) != sorted(CONTRACT_KEYS):
        problems.append("%s%s must carry exactly %s: the successor never activates by version "
                        "string alone — it binds its technical contract record AND a separate "
                        "owner activation record, each by safe path and SHA-256"
                        % (prefix, CONTRACT_KEY, sorted(CONTRACT_KEYS)))
        return problems
    if str(contract.get("version")) != CONTRACT_VERSION:
        problems.append("%s%s version %r is not %r; one successor version is proposed and its "
                        "revision is a new proposal"
                        % (prefix, CONTRACT_KEY, contract.get("version"), CONTRACT_VERSION))
        return problems
    for key in ("contract_record", "activation_record"):
        problems += ["%s%s %s" % (prefix, CONTRACT_KEY, p)
                     for p in record_path_problems(contract.get(key), key)]
    for key in ("contract_sha256", "activation_sha256"):
        if not SHA256_RX.fullmatch(str(contract.get(key) or "")):
            problems.append("%s%s %s is not a 64-hex digest; the authority pins are byte-bound"
                            % (prefix, CONTRACT_KEY, key))
    if str(contract.get("contract_record") or "").replace("\\", "/") == \
            str(contract.get("activation_record") or "").replace("\\", "/"):
        problems.append("%s%s pins the same file as contract and activation; the proposal and "
                        "the owner activation are separate records" % (prefix, CONTRACT_KEY))

    commitment = str((balance or {}).get("visual_reasoning") or "")
    seen_ids, seen_digests = set(), set()
    valid_stimuli = []
    if stimuli is not None:
        if not isinstance(stimuli, list) or not (1 <= len(stimuli) <= 8):
            problems.append("%s%s must be a list of 1..8 planned stimuli when present"
                            % (prefix, STIMULI_KEY))
            stimuli = []
        for n, entry in enumerate(stimuli, 1):
            label = "%splanned stimulus %d" % (prefix, n)
            if not isinstance(entry, dict):
                problems.append("%s is not a mapping" % label)
                continue
            have = set(str(k) for k in entry)
            want = set(STIMULUS_REQUIRED)
            allowed = want | set(STIMULUS_OPTIONAL)
            missing = sorted(want - have)
            unknown = sorted(have - allowed)
            if missing or unknown:
                problems.append("%s key set mismatch (missing %s, unknown %s); the stimulus "
                                "grammar is closed" % (label, missing, unknown))
                continue
            stimulus_id = str(entry.get("stimulus_id") or "")
            if not STIMULUS_ID_RX.fullmatch(stimulus_id):
                problems.append("%s stimulus_id %r is not an opaque vs-<number> identifier"
                                % (label, entry.get("stimulus_id")))
            elif stimulus_id in seen_ids:
                problems.append("%s repeats stimulus_id %r; each planned stimulus is one entry"
                                % (label, stimulus_id))
            seen_ids.add(stimulus_id)
            if entry.get("display_kind") not in DISPLAY_KINDS:
                problems.append("%s display_kind %r is not one of %s"
                                % (label, entry.get("display_kind"), list(DISPLAY_KINDS)))
            role = entry.get("role")
            if role == DECORATIVE_ROLE:
                problems.append("%s declares the decorative role; a decorative image cannot "
                                "satisfy a visual-reasoning commitment and the assessment "
                                "surface carries no decoration, so the role is refused by name"
                                % label)
            elif role not in STIMULUS_ROLES:
                problems.append("%s role %r is not one of %s"
                                % (label, role, list(STIMULUS_ROLES)))
            elif role == ROLE_INTERPRETATION and commitment == "none":
                problems.append("%s declares an interpretation target while the declared "
                                "visual-reasoning balance is none; a stimulus students must "
                                "read contradicts a balance that promises no visual reading, "
                                "so one of the two is wrong and the plan refuses" % label)
            relationship = entry.get("source_relationship")
            reused_from = entry.get("reused_from_source_id")
            if relationship not in SOURCE_RELATIONSHIPS:
                problems.append("%s source_relationship %r is not one of %s"
                                % (label, relationship, list(SOURCE_RELATIONSHIPS)))
            elif relationship == REL_REUSE:
                if not reused_from:
                    problems.append("%s declares direct teaching reuse but names no "
                                    "reused_from_source_id; direct reuse is explicit, never "
                                    "inferred" % label)
                elif str(reused_from) not in set(declared_source_ids or ()):
                    problems.append("%s reuses from %r, which the plan does not declare as a "
                                    "public source" % (label, reused_from))
            elif reused_from is not None:
                problems.append("%s is declared fresh but carries reused_from_source_id; a "
                                "fresh drawing names no teaching source" % label)
            description = entry.get("description")
            if not isinstance(description, str) or not (12 <= len(description.strip()) <= 300):
                problems.append("%s description must be text of 12..300 characters; the "
                                "description is part of what the human approves and it governs "
                                "the rendered figure byte-for-byte" % label)
            else:
                try:
                    adc.student_text(description, "%s description" % label, limit=300)
                except adc.AssessmentDraftError as exc:
                    problems.append(str(exc))
            fmt = entry.get("format")
            if fmt == "pdf":
                problems.append("%s format 'pdf' is not admitted: the safe renderer boundary is "
                                "locally bound PNG, JPEG, or admitted-subset SVG only, and raw "
                                "PDF remains unadmitted" % label)
            elif fmt not in STIMULUS_FORMATS:
                problems.append("%s format %r is not one of %s"
                                % (label, fmt, list(STIMULUS_FORMATS)))
            digest = str(entry.get("sha256") or "")
            if not SHA256_RX.fullmatch(digest):
                problems.append("%s sha256 is not a 64-hex digest; a stimulus is byte-bound"
                                % label)
            elif digest in seen_digests:
                problems.append("%s repeats the byte digest of another planned stimulus; one "
                                "stimulus, one asset" % label)
            seen_digests.add(digest)
            constraints = entry.get("print_constraints")
            if not isinstance(constraints, dict) or \
                    sorted(str(k) for k in constraints) != sorted(PRINT_KEYS):
                problems.append("%s print_constraints must carry exactly %s"
                                % (label, list(PRINT_KEYS)))
            else:
                width = constraints.get("width_fraction")
                if isinstance(width, bool) or not isinstance(width, (int, float)) or \
                        not (0.3 <= float(width) <= 1.0):
                    problems.append("%s print width_fraction %r is outside 0.3..1.0"
                                    % (label, width))
                if constraints.get("grayscale") not in GRAYSCALE_VALUES:
                    problems.append("%s print grayscale %r is not one of %s; the course-handout "
                                    "appearance is monochrome and the declaration carries that "
                                    "constraint" % (label, constraints.get("grayscale"),
                                                    list(GRAYSCALE_VALUES)))
            placement = entry.get("placement")
            if not isinstance(placement, dict):
                problems.append("%s placement must be a mapping naming the question the "
                                "stimulus belongs to; binding is question-local, never "
                                "assessment-global" % label)
            else:
                have_p = set(str(k) for k in placement)
                allowed_p = set(PLACEMENT_REQUIRED) | set(PLACEMENT_OPTIONAL)
                missing_p = sorted(set(PLACEMENT_REQUIRED) - have_p)
                unknown_p = sorted(have_p - allowed_p)
                if missing_p or unknown_p:
                    problems.append("%s placement key set mismatch (missing %s, unknown %s)"
                                    % (label, missing_p, unknown_p))
                else:
                    if not ITEM_ID_RX.fullmatch(str(placement.get("item") or "")):
                        problems.append("%s placement item %r is not an opaque item-<number> "
                                        "identifier" % (label, placement.get("item")))
                    if "part" in placement and \
                            not PART_ID_RX.fullmatch(str(placement.get("part") or "")):
                        problems.append("%s placement part %r is not an opaque part-<number> "
                                        "identifier" % (label, placement.get("part")))
            valid_stimuli.append(entry)

    if waiver is not None:
        if not isinstance(waiver, dict) or sorted(str(k) for k in waiver) != ["rationale"]:
            problems.append("%s%s must carry exactly rationale" % (prefix, WAIVER_KEY))
        elif not ap.substantive_rationale(waiver.get("rationale")):
            problems.append("%s%s carries no substantive rationale; a waiver states in specific "
                            "terms why this assessment's visual-reasoning commitment is served "
                            "without a stimulus, or it is not declared" % (prefix, WAIVER_KEY))
        if stimuli:
            problems.append("%sdeclares both planned stimuli and a %s; a waiver waives the "
                            "commitment stimuli would satisfy, so the two together are "
                            "contradictory" % (prefix, WAIVER_KEY))

    if commitment == "none":
        if waiver is not None:
            problems.append("%sdeclares a %s but its visual-reasoning commitment is none; there "
                            "is nothing to waive, and an idle waiver is a dishonest record"
                            % (prefix, WAIVER_KEY))
    elif commitment:
        if not valid_stimuli and waiver is None:
            problems.append("%sdeclares visual_reasoning %r but plans no visual stimulus and "
                            "carries no visible waiver; a non-none visual-reasoning commitment "
                            "resolves to an explicit stimulus plan or a substantive waiver, "
                            "never to nothing" % (prefix, commitment))
    return problems


# =====================================================================================================
# QUESTION-LOCAL RECONCILIATION — every approved field governs, in the approved question
# =====================================================================================================
def _placement_of(stimulus):
    placement = stimulus.get("placement") or {}
    part = placement.get("part")
    return (str(placement.get("item") or ""), str(part) if part is not None else None)


def content_reconciliation_problems(document, stimuli, what=""):
    """Planned stimuli against realized figures, question by question. Every approved field
    governs: stimulus id, digest, format, description, width, placement — and every directed
    named-display demand must resolve to exactly one correctly bound interpretation target in
    its own question scope."""
    prefix = ("%s " % what) if what else ""
    problems = []
    by_id = {}
    for entry in stimuli or []:
        if isinstance(entry, dict) and entry.get("stimulus_id"):
            by_id[str(entry["stimulus_id"])] = entry

    item_ids, part_ids = set(), set()
    for section in (document or {}).get("sections") or []:
        for item in (section or {}).get("items") or []:
            if isinstance(item, dict):
                item_ids.add(str(item.get("id") or ""))
                for part in item.get("parts") or []:
                    if isinstance(part, dict):
                        part_ids.add((str(item.get("id") or ""), str(part.get("id") or "")))

    realized = {}
    for block, item_id, part_id in figures_with_scope(document):
        stimulus_id = block.get("stimulus_id")
        where = "question %s%s" % (item_id.replace("item-", ""),
                                   "" if part_id is None else
                                   "(%s)" % part_id.replace("part-", ""))
        if not stimulus_id:
            problems.append("%sa figure in %s carries no stimulus_id; under the visual "
                            "contract every realized figure names the planned stimulus it "
                            "realizes" % (prefix, where))
            continue
        stimulus_id = str(stimulus_id)
        stimulus = by_id.get(stimulus_id)
        if stimulus is None:
            problems.append("%sa figure in %s names stimulus %r, which this plan does not "
                            "declare; an invented or unplanned stimulus refuses rather than "
                            "riding along" % (prefix, where, stimulus_id))
            continue
        if stimulus_id in realized:
            problems.append("%sstimulus %s is realized by more than one figure; a planned "
                            "stimulus is realized exactly once, never duplicated"
                            % (prefix, stimulus_id))
            continue
        realized[stimulus_id] = (block, item_id, part_id)
        if str(block.get("sha256") or "") != str(stimulus.get("sha256") or ""):
            problems.append("%sthe figure realizing stimulus %s does not hash to the approved "
                            "digest; the bytes the human approved are the bytes that render"
                            % (prefix, stimulus_id))
        if block.get("format") != stimulus.get("format"):
            problems.append("%sthe figure realizing stimulus %s declares format %r but the plan "
                            "approved %r" % (prefix, stimulus_id, block.get("format"),
                                             stimulus.get("format")))
        if str(block.get("description") or "") != str(stimulus.get("description") or ""):
            problems.append("%sthe figure realizing stimulus %s carries a different description "
                            "than the plan approved; the description is approved content, and "
                            "changing it takes a revised plan and a fresh approval"
                            % (prefix, stimulus_id))
        approved_width = ((stimulus.get("print_constraints") or {}).get("width_fraction"))
        effective_width = block.get("width_fraction", DEFAULT_WIDTH_FRACTION)
        try:
            drifted = abs(float(effective_width) - float(approved_width)) > 1e-9
        except (TypeError, ValueError):
            drifted = True
        if drifted:
            problems.append("%sthe figure realizing stimulus %s prints at width %r but the plan "
                            "approved %r; print constraints are approved, not advisory"
                            % (prefix, stimulus_id, effective_width, approved_width))
        planned_scope = _placement_of(stimulus)
        if (item_id, part_id) != planned_scope:
            problems.append("%sthe figure realizing stimulus %s sits in %s but the plan places "
                            "it in question %s%s; the right figure in the wrong question is a "
                            "different assessment and refuses"
                            % (prefix, stimulus_id, where,
                               planned_scope[0].replace("item-", ""),
                               "" if planned_scope[1] is None else
                               "(%s)" % planned_scope[1].replace("part-", "")))

    for stimulus_id, stimulus in by_id.items():
        if stimulus_id in realized:
            continue
        item_id, part_id = _placement_of(stimulus)
        if item_id not in item_ids or (part_id is not None and
                                       (item_id, part_id) not in part_ids):
            problems.append("%splanned stimulus %s is placed in a question the content does not "
                            "carry (%s%s); a placement names a real question or the plan is "
                            "revised" % (prefix, stimulus_id, item_id,
                                         "" if part_id is None else "/" + part_id))
        else:
            problems.append("%splanned stimulus %s (%s) is realized by no figure in its "
                            "question; a planned visual obligation is produced or the "
                            "production refuses, it never silently disappears"
                            % (prefix, stimulus_id, stimulus.get("display_kind")))

    for kind, noun, snippet, item_id, part_id in scoped_display_demands(document):
        if item_id is None:
            problems.append("%sthe directions or a heading directs students at a %s "
                            "(\"...%s...\"); a directed display reference belongs inside the "
                            "question that carries its stimulus, so it can be bound locally"
                            % (prefix, noun, snippet))
            continue
        same_kind = [entry for entry in by_id.values()
                     if str(entry.get("display_kind")) == kind]
        if part_id is not None:
            exact = [e for e in same_kind if _placement_of(e) == (item_id, part_id)]
            candidates = exact or [e for e in same_kind
                                   if _placement_of(e) == (item_id, None)]
        else:
            item_level = [e for e in same_kind if _placement_of(e) == (item_id, None)]
            candidates = item_level or [e for e in same_kind
                                        if _placement_of(e)[0] == item_id]
        if not candidates:
            problems.append("%sthe content of question %s directs students at a %s "
                            "(\"...%s...\") but no %s stimulus is bound in that question; a "
                            "same-kind display elsewhere in the assessment satisfies nothing "
                            "here" % (prefix, item_id.replace("item-", ""), noun, snippet, kind))
        elif len(candidates) > 1:
            problems.append("%sthe content of question %s directs students at a %s but %d "
                            "same-kind stimuli are bound in that scope; an ambiguous reference "
                            "refuses unless the binding disambiguates it"
                            % (prefix, item_id.replace("item-", ""), noun, len(candidates)))
        elif candidates[0].get("role") != ROLE_INTERPRETATION:
            problems.append("%sthe content of question %s directs students at a %s whose bound "
                            "stimulus is declared %r; a display students are told to read is an "
                            "interpretation target, and the plan must say so"
                            % (prefix, item_id.replace("item-", ""), noun,
                               candidates[0].get("role")))
    return problems


def legacy_content_problems(document, what=""):
    """Under a plan with NO visual contract, content may not carry successor vocabulary: a
    figure naming a stimulus_id would let evidence outrun the plan."""
    prefix = ("%s " % what) if what else ""
    problems = []
    for block, item_id, _part_id in figures_with_scope(document):
        if "stimulus_id" in block:
            problems.append("%sa figure in item %s carries a stimulus_id but the plan declares "
                            "no visual contract; evidence never outruns the plan"
                            % (prefix, item_id))
    return problems


def relationship_problems(stimuli, source_digests, what=""):
    """Fresh-vs-reuse declarations against the byte digests of the plan's own bound sources.
    Bounded deliberately to bytes the plan itself binds; the limit is documented, not hidden."""
    prefix = ("%s " % what) if what else ""
    problems = []
    all_digests = {}
    for source_id, digests in (source_digests or {}).items():
        for digest in digests or ():
            all_digests.setdefault(str(digest), set()).add(str(source_id))
    for entry in stimuli or []:
        if not isinstance(entry, dict):
            continue
        digest = str(entry.get("sha256") or "")
        relationship = entry.get("source_relationship")
        if relationship == REL_FRESH and digest in all_digests:
            problems.append("%sstimulus %s is declared fresh but is byte-identical to an asset "
                            "of bound source %s; direct teaching reuse is declared explicitly, "
                            "never inferred and never silent"
                            % (prefix, entry.get("stimulus_id"),
                               "/".join(sorted(all_digests[digest]))))
        elif relationship == REL_REUSE:
            named = str(entry.get("reused_from_source_id") or "")
            if digest not in (source_digests or {}).get(named, set()):
                problems.append("%sstimulus %s declares direct reuse from %r but its bytes match "
                                "no asset that source binds; a reuse claim is corroborated "
                                "against the named source's own bytes or it is refused"
                                % (prefix, entry.get("stimulus_id"), named))
    return problems


def pending_review_statement():
    """The honest, generated statement of the limits only a rendered human review can judge.
    Always pending on this path; no code here or anywhere else on this path may report one of
    these as passed."""
    return {name: "pending_human_review" for name in HUMAN_REVIEW_LIMITS}
