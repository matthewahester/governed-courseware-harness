"""The semantic-renderer successor block: its closed keys and domains, semantic_renderer and its errors, the
immutable payload, digest and seed, the typeface map and the presentation vocabularies, the wording keys,
text-width estimation, the pre-audit-fix composition switches, and the TeX text escapes.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import contextvars
import hashlib
import re

from _gch.assessment_content.common import _refuse, _SHA256_RX
from _gch.assessment_content.text_terms import _PRE_AUDIT_FIX


# =====================================================================================================
# THE SEMANTIC-RENDERER SUCCESSOR BLOCK — dormant, additive, and selected only by profile DATA
# =====================================================================================================
# An assessment_pdf_style profile MAY carry one `semantic_renderer` block. Its ABSENCE is the
# historical XeLaTeX path, exactly and byte-for-byte: every profile that predates this block keeps
# its recorded behavior forever, because nothing here is consulted unless the block is present.
#
# Renderer choice follows this VALIDATED DATA and never a profile id. No code in this kernel
# compares a profile name to decide how to render; a profile that carries a valid block renders
# tagged, and one that does not renders legacy, whatever either is called.
SEMANTIC_RENDERER_KEYS = ("engine", "contract_version", "document_language", "math_setup",
                          "toolchain")
# `math_alt` is the ONE optional key, and it is optional only in the sense that the 0.1.0 contract
# predates it. Which contract versions require it is decided below, not by its mere presence, so a
# 0.2.0 block that simply omits it REFUSES rather than quietly rendering the 0.1.0 way.
SEMANTIC_RENDERER_OPTIONAL_KEYS = ("math_alt",)
SEMANTIC_ENGINES = ("lualatex_tagged",)
SEMANTIC_MATH_SETUPS = ("mathml_se",)
# The closed contract set. Deliberately CLOSED rather than "any semantic version": an unrecognized
# contract must refuse, because the alternative is that some future or mistyped version silently
# inherits the weaker 0.1.0 observation floor that carries no formula-alternative obligation.
SEMANTIC_CONTRACT_VERSIONS = ("0.1.0", "0.2.0")
# The contracts that REQUIRE per-formula text alternatives. 0.1.0 is historical and must never
# acquire the obligation retroactively; 0.2.0 cannot opt out of it.
SEMANTIC_MATH_ALT_CONTRACTS = ("0.2.0",)
# How a 0.2.0 renderer obtains each Formula's text alternative. One value: the transcription is
# derived from the assessment's own validated notation during composition. There is deliberately
# no value meaning "from a lookup table", "from a model", or "from the TeX source".
SEMANTIC_MATH_ALTS = ("source_transcription",)
# The closed language set. One value today; a successor widens it explicitly rather than by
# admitting free text, because the declared language reaches the PDF catalog.
SEMANTIC_DOCUMENT_LANGUAGES = ("en-US",)
SEMANTIC_TOOLCHAIN_KEYS = ("identity", "executables", "inventory", "packages")
# Executables carry an explicit CLOSED ROLE. The earlier grammar identified the engine as "the
# first entry of the binaries list", which let a reordered or extended list silently change which
# programme was run; a role is unambiguous and order-free.
SEMANTIC_EXECUTABLE_ROLES = ("engine", "resolver")
_TOOLCHAIN_EXECUTABLE_KEYS = ("role", "relative_path", "sha256")
# A bound package additionally records the name the RESOLVER is asked for, so a run can prove that
# the file the engine will actually load is the contained file whose digest is bound — not merely
# that a file with that digest exists somewhere under the root.
_TOOLCHAIN_PACKAGE_KEYS = ("kpse_name", "relative_path", "sha256")
_TOOLCHAIN_INVENTORY_KEYS = ("relative_path", "sha256")
# The engine's own random stream decides the structure-tree namespace URI (tagpdf builds
# \c__tag_role_userNS_id_str from \int_rand:n). expl3's documented \sys_gset_rand_seed:n pins that
# stream, and the seed must sit in [0, 2^28-1] per interface3 §10.6.
SEMANTIC_SEED_MODULUS = 268435456


def semantic_renderer(style):
    """The validated `semantic_renderer` block for one style record, or None for the legacy path.

    `style` is the WHOLE profile record, not its handout_params: the block is profile-level
    because it describes how the document is rendered, not how the handout looks."""
    if not isinstance(style, dict):
        return None
    block = style.get("semantic_renderer")
    return block if isinstance(block, dict) else None


def semantic_renderer_errors(block):
    """Everything wrong with one semantic_renderer block. Empty list = usable.

    Absent (None) is not an error anywhere: it is the legacy path. This validates only a block
    that is actually present, and the grammar is closed in both directions."""
    errs = []
    if not isinstance(block, dict):
        return ["semantic_renderer is not a mapping"]
    have, want = set(block), set(SEMANTIC_RENDERER_KEYS)
    if (want - have) or (have - want - set(SEMANTIC_RENDERER_OPTIONAL_KEYS)):
        return ["semantic_renderer key set mismatch (missing %s, unknown %s); the grammar is "
                "closed" % (sorted(want - have),
                            sorted(have - want - set(SEMANTIC_RENDERER_OPTIONAL_KEYS)))]
    if block["engine"] not in SEMANTIC_ENGINES:
        errs.append("semantic_renderer engine %r is not one of %s"
                    % (block["engine"], list(SEMANTIC_ENGINES)))
    if block["math_setup"] not in SEMANTIC_MATH_SETUPS:
        errs.append("semantic_renderer math_setup %r is not one of %s"
                    % (block["math_setup"], list(SEMANTIC_MATH_SETUPS)))
    if block["document_language"] not in SEMANTIC_DOCUMENT_LANGUAGES:
        errs.append("semantic_renderer document_language %r is not one of %s; the declared "
                    "language reaches the PDF catalog, so the set is closed"
                    % (block["document_language"], list(SEMANTIC_DOCUMENT_LANGUAGES)))
    if not isinstance(block["contract_version"], str) or \
            not re.fullmatch(r"\d+\.\d+\.\d+", block["contract_version"]):
        errs.append("semantic_renderer contract_version %r is not a semantic version"
                    % (block["contract_version"],))
    elif block["contract_version"] not in SEMANTIC_CONTRACT_VERSIONS:
        errs.append("semantic_renderer contract_version %r is not one of the recognized "
                    "contracts %s; an unrecognized contract refuses rather than inheriting the "
                    "observation floor of an older one"
                    % (block["contract_version"], list(SEMANTIC_CONTRACT_VERSIONS)))
    else:
        # --- the contract decides the math-alternative obligation, in BOTH directions -----------
        # Present-but-historical and absent-but-required are equally wrong. Neither direction has
        # a fallback: a malformed 0.2.0 block is refused, never quietly served the 0.1.0 floor.
        requires_alt = block["contract_version"] in SEMANTIC_MATH_ALT_CONTRACTS
        declared = "math_alt" in block
        if requires_alt and not declared:
            errs.append("semantic_renderer contract %s requires math_alt; a contract that "
                        "promises per-formula text alternatives cannot omit how it obtains them"
                        % block["contract_version"])
        elif declared and not requires_alt:
            errs.append("semantic_renderer contract %s declares math_alt, but that contract "
                        "carries no formula-alternative obligation; the historical contract is "
                        "not retroactively widened" % block["contract_version"])
        if declared and block["math_alt"] not in SEMANTIC_MATH_ALTS:
            errs.append("semantic_renderer math_alt %r is not one of %s"
                        % (block["math_alt"], list(SEMANTIC_MATH_ALTS)))
    toolchain = block["toolchain"]
    if not isinstance(toolchain, dict):
        return errs + ["semantic_renderer toolchain is not a mapping"]
    have, want = set(toolchain), set(SEMANTIC_TOOLCHAIN_KEYS)
    if have != want:
        return errs + ["semantic_renderer toolchain key set mismatch (missing %s, unknown %s)"
                       % (sorted(want - have), sorted(have - want))]
    if not isinstance(toolchain["identity"], str) or not toolchain["identity"].strip():
        errs.append("semantic_renderer toolchain identity is empty; the profile names the "
                    "toolchain it was measured against")
    def _relative_path_errors(rel, what):
        if not isinstance(rel, str) or not rel.strip():
            return ["%s relative_path is empty" % what]
        if rel.startswith("/") or rel.startswith("\\") or re.match(r"^[A-Za-z]:", rel) \
                or ".." in rel.replace("\\", "/").split("/"):
            return ["%s relative_path %r is not a plain relative path; the ABSOLUTE root is "
                    "supplied at run time and is never plan identity" % (what, rel)]
        return []

    # --- executables: exactly one of each closed role, identified by role and never by position --
    executables = toolchain["executables"]
    if not isinstance(executables, list) or not executables:
        errs.append("semantic_renderer toolchain executables must be a non-empty list")
    else:
        seen_roles = []
        for n, member in enumerate(executables, 1):
            what = "semantic_renderer toolchain executable %d" % n
            if not isinstance(member, dict) or set(member) != set(_TOOLCHAIN_EXECUTABLE_KEYS):
                errs.append("%s key set mismatch; expected exactly %s"
                            % (what, list(_TOOLCHAIN_EXECUTABLE_KEYS)))
                continue
            role = member["role"]
            if role not in SEMANTIC_EXECUTABLE_ROLES:
                errs.append("%s role %r is not one of %s"
                            % (what, role, list(SEMANTIC_EXECUTABLE_ROLES)))
            else:
                seen_roles.append(role)
            errs += _relative_path_errors(member["relative_path"], what)
            if not isinstance(member["sha256"], str) or not _SHA256_RX.fullmatch(member["sha256"]):
                errs.append("%s sha256 is not a 64-hex digest" % what)
        for role in SEMANTIC_EXECUTABLE_ROLES:
            count = seen_roles.count(role)
            if count != 1:
                errs.append("semantic_renderer toolchain declares the %r executable %d time(s); "
                            "exactly one is required, because the role decides which programme "
                            "runs and an ambiguous role would leave that to list order"
                            % (role, count))

    # --- inventory: the installed-tree record, verified before anything is compiled -------------
    inventory = toolchain["inventory"]
    if not isinstance(inventory, dict) or set(inventory) != set(_TOOLCHAIN_INVENTORY_KEYS):
        errs.append("semantic_renderer toolchain inventory key set mismatch; expected exactly %s"
                    % list(_TOOLCHAIN_INVENTORY_KEYS))
    else:
        errs += _relative_path_errors(inventory["relative_path"],
                                      "semantic_renderer toolchain inventory")
        if not isinstance(inventory["sha256"], str) \
                or not _SHA256_RX.fullmatch(inventory["sha256"]):
            errs.append("semantic_renderer toolchain inventory sha256 is not a 64-hex digest")

    # --- packages: each names what the RESOLVER is asked for, so resolution can be proved -------
    packages = toolchain["packages"]
    if not isinstance(packages, list) or not packages:
        errs.append("semantic_renderer toolchain packages must be a non-empty list")
    else:
        names = []
        for n, member in enumerate(packages, 1):
            what = "semantic_renderer toolchain package %d" % n
            if not isinstance(member, dict) or set(member) != set(_TOOLCHAIN_PACKAGE_KEYS):
                errs.append("%s key set mismatch; expected exactly %s"
                            % (what, list(_TOOLCHAIN_PACKAGE_KEYS)))
                continue
            kpse_name = member["kpse_name"]
            if not isinstance(kpse_name, str) \
                    or not re.fullmatch(r"[A-Za-z0-9._-]+", kpse_name or ""):
                errs.append("%s kpse_name %r is not a plain resolver file name"
                            % (what, kpse_name))
            else:
                names.append(kpse_name)
            errs += _relative_path_errors(member["relative_path"], what)
            if not isinstance(member["sha256"], str) or not _SHA256_RX.fullmatch(member["sha256"]):
                errs.append("%s sha256 is not a 64-hex digest" % what)
        duplicated = sorted({n for n in names if names.count(n) > 1})
        if duplicated:
            errs.append("semantic_renderer toolchain names %s more than once; each resolver name "
                        "resolves to exactly one bound file" % duplicated)
    return errs


def semantic_math_alt(block):
    """Whether THIS validated renderer block emits and owes per-formula text alternatives.

    Read from the block's own validated data — the contract and the declared mechanism — and
    never from a profile id, a file path, an assessment number, or anything in the content. A
    block that has not been validated is not consulted: callers validate first and refuse, so
    this can be a plain question about a block already known to be usable."""
    if not isinstance(block, dict):
        return False
    return block.get("contract_version") in SEMANTIC_MATH_ALT_CONTRACTS \
        and block.get("math_alt") in SEMANTIC_MATH_ALTS


# The fields of a semantic evidence record that the production receipt binds by digest.
# `run_local` is deliberately ABSENT: it is the one part of the record that a legitimate
# relocation of a byte-identical toolchain changes, and where a tree sits on a disk is not a
# property of the approved assessment. It lives here, in the module both the kernel and the
# package checker already import, so there is ONE definition of the bound portion.
SEMANTIC_IMMUTABLE_KEYS = ("schema_type", "pdf_ref", "pdf_sha256", "renderer", "engine",
                           "toolchain_identity", "declared_document_language", "observation",
                           "source_order", "limitations", "human_reserved")


def semantic_immutable_payload(record):
    """The immutable portion of one semantic evidence record, in a stable key order."""
    if not isinstance(record, dict):
        _refuse("the semantic evidence record is not a mapping")
    missing = [key for key in SEMANTIC_IMMUTABLE_KEYS if key not in record]
    if missing:
        _refuse("the semantic evidence record is missing %s" % ", ".join(missing))
    return {key: record[key] for key in SEMANTIC_IMMUTABLE_KEYS}


def semantic_immutable_digest(record):
    """SHA-256 over the canonical dump of the immutable portion.

    Digesting THIS rather than the whole file is what lets a byte-identical toolchain move to a
    different absolute path without invalidating a governed rerender, while any change to what
    the render actually IS still breaks the binding."""
    import yaml as _yaml
    payload = _yaml.safe_dump(semantic_immutable_payload(record), sort_keys=False,
                              allow_unicode=False, width=100)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def semantic_seed(plan_digest):
    """The deterministic engine random seed for one plan, in expl3's recommended range.

    DERIVED, NOT FIXED. The structure-tree namespace URI is built from the engine's random
    stream, so an unseeded run produces a different URI — and therefore different PDF bytes —
    every time. Seeding from the approved plan's own digest makes the URI a deterministic
    function of the governed inputs: the same plan always recomposes to the same bytes, while
    two different assessments still get different namespaces, which is what a document
    namespace is for. interface3 §10.6 recommends a seed in [0, 2^28-1]."""
    digest = str(plan_digest or "")
    if not _SHA256_RX.fullmatch(digest):
        _refuse("a deterministic render seed needs the plan's 64-hex digest; %r is not one"
                % (digest,))
    return int(digest[:16], 16) % SEMANTIC_SEED_MODULUS


# The one Times mapping this kernel supports. The profile REQUESTS a typeface by closed key; the
# kernel owns the actual system-font name handed to fontspec. A machine without the font refuses in
# a controlled way — nothing is installed and no fallback is silently substituted.
TYPEFACE_MAP = {"times_new_roman": "Times New Roman"}

TITLE_TREATMENTS = ("centered_large",)
NAME_DATE_RULES = ("full_width",)
QUESTION_NUMBERINGS = ("arabic_period",)
FOOTER_PAGE_NUMBERS = ("centered",)
TABLE_RULE_STYLES = ("booktabs",)
CODE_PRESENTATIONS = ("plain_indent",)
CALLOUT_PRESENTATIONS = ("outline_box",)
LIST_MARKERS = ("bullet", "dash")
DIRECTIONS_PLACEMENTS = ("after_title", "none")
# keep_together sets every item as one unbreakable box; flow lets TeX break anywhere. The third
# policy (2026-09-12, CURR-INTRO-STATS-MATERIALS-POLISH-V01-001) breaks only BETWEEN units. Inside
# an item's stem, a new unit opens at every paragraph except a closing prompt that a working area
# follows; every non-text block stays with the paragraph before it. So a display never leaves the
# prose that introduces it, a closing question never leaves its stem or its working area, and a
# page may break only before a paragraph. In a stem that opens with a display, the leading
# displays form the first unit beside the question number. Every part is one unit: its prompt,
# displays, and working area share a page or move together; when the stem is bare prose (no
# display at all), its first part is glued to it, so a one-line stem never sits at the foot of a
# page with all its parts overleaf, while a stem that carries a display keeps the display beside
# its prose and lets the parts start a new page. It is a NEW value, selected only by an anatomy
# record that names it; the two historical policies and every record pinning them are unchanged.
ITEM_BREAK_POLICIES = ("keep_together", "flow", "keep_parts_together")
RESPONSE_SPACE_POLICIES = ("per_item", "per_part", "declared_only")

# WHERE the student writes, kept deliberately separate from the physical medium (response.medium).
# A handout can be printed on paper and still expect its work elsewhere; conflating the two is the
# defect this vocabulary exists to close. Never inferred from a title string.
RESPONSE_LOCATIONS = ("on_handout", "separate_paper")

# How the title block is set. v0.1 records carry no title_layout and therefore keep `single_line`
# forever, which is what makes an already-approved v0.1 draft recompose byte-for-byte.
# `compact_inline` (2026-09-12, CURR-INTRO-STATS-MATERIALS-POLISH-V01-002) is the compact header:
# ONE bold title line with the course label and term set at its right (or, when the two will not
# share a line, on the line below), the Name and Date line close beneath it, and the directions
# heading run in bold at the head of the first directions paragraph instead of on a line of its
# own, with the vertical spacing between those pieces tightened. The type sizes of the title, the
# name line, the directions, and every item are unchanged; only the header's arrangement is.
TITLE_LAYOUTS = ("single_line", "stacked_with_term", "compact_inline")

# What a table does when its natural width exceeds the text width. `none` is the historical
# behavior: every column at its natural width, so a wide table runs into the right margin (and the
# compile log records an overfull box the layout check does not refuse). `wrap_columns` keeps the
# table inside the text width: the columns' natural widths are estimated from the font's own
# advance widths during composition, a table that fits composes byte-for-byte as under `none`, and
# a table that does not has its widest columns set as paragraph columns of the widths the text
# width leaves, so their cells wrap; the rendered table's right edge is then CHECKED against the
# margin from the layout marks, so an estimate that fell short refuses rather than passing.
TABLE_OVERFLOWS = ("none", "wrap_columns")

QUESTION_PARAGRAPH_INDENTS = ("first_only", "all")
# The `wording` parameter's closed grammar: two groups of whole-number limits and three word lists.
# Budgets WARN; caps REFUSE. The definitions they are measured by are in the WORDING MEASURES
# section below.
WORDING_KEYS = ("budgets", "caps", "task_verbs", "watch_phrases", "arithmetic_patterns")
WORDING_BUDGET_KEYS = ("setup_paragraph_words", "part_words", "sentence_words",
                       "part_task_verbs")
WORDING_CAP_KEYS = ("setup_words", "part_words")
# The OPTIONAL v0.6 additions (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001). Each absent key leaves
# its rule exactly as v0.5 measures it. `part_tasks` stands IN PLACE of `part_task_verbs` (a budget
# carries exactly one of the two): it counts tasks (a task verb opening a clause, or a question)
# rather than task verbs alone. `quote_words` budgets each quotation and leaves quotations out of
# the part budget. The cap `part_tasks` needs the budget `part_tasks`.
WORDING_OPTIONAL_KEYS = ("watch_glosses", "arithmetic_patterns_warn")
WORDING_BUDGET_CORE_KEYS = ("setup_paragraph_words", "part_words", "sentence_words")
WORDING_TASK_BUDGET_KEYS = ("part_task_verbs", "part_tasks")
WORDING_OPTIONAL_BUDGET_KEYS = ("quote_words",)
WORDING_OPTIONAL_CAP_KEYS = ("part_tasks",)
WORDING_GLOSS_KEYS = ("gloss", "standard_terms")
# `arithmetic_patterns_warn`: "always" (v0.5's rule, the default) or "unless_formula_printed".
ARITHMETIC_PATTERN_SCOPES = ("always", "unless_formula_printed")

# Advance widths of the printable-ASCII glyphs of the one typeface this kernel maps
# (TYPEFACE_MAP), in thousandths of an em, in code-point order from U+0020 to U+007E. These are
# the Times-Roman metrics that Times New Roman was drawn to match, so a cell's natural width is
# `sum(widths) * fontsize / 1000` up to kerning and ligatures, which only ever make the set text
# narrower. The estimate therefore errs toward wrapping a table that would just have fit, never
# toward leaving one in the margin, and the rendered check above closes the residual.
_TIMES_ASCII_WIDTHS = (
    250, 333, 408, 500, 500, 833, 778, 180, 333, 333, 500, 564, 250, 333, 250, 278,  # space..'/'
    500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 278, 278, 564, 564, 564, 444,  # '0'..'?'
    921, 722, 667, 667, 722, 611, 556, 722, 722, 333, 389, 722, 611, 889, 722, 722,  # '@'..'O'
    556, 722, 667, 556, 611, 722, 722, 944, 722, 722, 611, 333, 278, 333, 469, 500,  # 'P'..'_'
    333, 444, 500, 444, 500, 444, 333, 500, 500, 278, 278, 500, 278, 778, 500, 500,  # '`'..'o'
    500, 500, 333, 389, 278, 500, 500, 722, 500, 500, 444, 480, 200, 480, 541,       # 'p'..'~'
)
# LaTeX's default 	abcolsep, the padding on each side of every column, in TeX points.
_TABCOLSEP_PT = 6.0
# US Letter, the one paper size the composed document declares, in TeX points.
_PAPER_WIDTH_PT = 8.5 * 72.27


def estimate_text_width_pt(text, fontsize_pt):
    """The natural width of one run of student text in the mapped typeface, in TeX points, from
    the advance widths above. Characters outside printable ASCII (which the student-text gate
    refuses before composition anyway) count as an em, the widest plausible glyph."""
    total = 0
    for ch in str(text):
        code = ord(ch)
        total += _TIMES_ASCII_WIDTHS[code - 32] if 32 <= code <= 126 else 1000
    return total * float(fontsize_pt) / 1000.0


def text_width_pt(style):
    """The width of the text column the composed document sets, from its own geometry."""
    return _PAPER_WIDTH_PT - 2.0 * float(style["margin_in"]) * 72.27


def wrapped_column_widths_pt(natural_pt, available_pt):
    """Column widths for a table whose natural widths exceed the available width, or None when
    they fit. Columns that fit their fair share of the available width keep their natural width;
    the rest share what remains in proportion to their natural widths, so the widest columns wrap
    the most and no narrow column is squeezed. Deterministic and order-preserving."""
    if sum(natural_pt) <= available_pt:
        return None
    widths = list(natural_pt)
    fixed = set()
    while True:
        remaining = available_pt - sum(widths[i] for i in fixed)
        open_columns = [i for i in range(len(widths)) if i not in fixed]
        if not open_columns:
            # every column fits its fair share, which only floating-point rounding of a total
            # just over the available width can produce: nothing is left to share out
            break
        fair = remaining / len(open_columns)
        keep = [i for i in open_columns if natural_pt[i] <= fair]
        if not keep:
            break
        fixed.update(keep)
    open_columns = [i for i in range(len(widths)) if i not in fixed]
    remaining = available_pt - sum(widths[i] for i in fixed)
    total_open = sum(natural_pt[i] for i in open_columns)
    for i in open_columns:
        widths[i] = remaining * natural_pt[i] / total_open
    return [round(w, 2) for w in widths]


class pre_audit_fix_composition:
    """`with pre_audit_fix_composition():` composes as the kernel did before
    CURR-HARNESS-V1-AUDIT-FIX-001 for the duration of the block, then restores what was in force.
    `pre_audit_fix_composition(False)` changes nothing, so a caller that has decided either way
    enters the scope it decided on."""

    def __init__(self, active=True):
        self.active = bool(active)
        self._token = None

    def __enter__(self):
        if self.active:
            self._token = _PRE_AUDIT_FIX.set(True)
        return self.active

    def __exit__(self, *exc_info):
        if self._token is not None:
            _PRE_AUDIT_FIX.reset(self._token)
            self._token = None
        return False


def pre_audit_fix_composition_active():
    """True inside a pre_audit_fix_composition scope."""
    return _PRE_AUDIT_FIX.get()


# THE COMPOSITION BEFORE THE QUOTE PAIRING, kept for READING only (CURR-HARNESS-V1-FINAL-POLISH-001). That change
# made typeset text pair its straight double quotes (pair_straight_quotes, below). A draft frozen before it holds
# every straight quote as it was, and it must stay verifiable. Inside `with pre_quote_pairing_composition():` no
# quote is paired and nothing else differs. pre_audit_fix_composition() implies it: a draft frozen before the audit
# fix was frozen before the pairing too. As with that scope, only a READER enters it (a rerender, the package check,
# a recovery), only after the current composition has failed to reproduce the frozen bytes, and it accepts the
# result only when that reproduces them exactly; a new production, revision, or plan never enters it.
_PRE_QUOTE_PAIRING = contextvars.ContextVar("assessment_draft_pre_quote_pairing_composition", default=False)


class pre_quote_pairing_composition:
    """`with pre_quote_pairing_composition():` composes as the kernel did before the straight quotes were paired
    (CURR-HARNESS-V1-FINAL-POLISH-001) for the duration of the block, then restores what was in force."""

    def __init__(self):
        self._token = None

    def __enter__(self):
        self._token = _PRE_QUOTE_PAIRING.set(True)
        return True

    def __exit__(self, *exc_info):
        _PRE_QUOTE_PAIRING.reset(self._token)
        return False


def pre_quote_pairing_composition_active():
    """True inside a pre_quote_pairing_composition scope, or inside pre_audit_fix_composition, which implies it."""
    return _PRE_QUOTE_PAIRING.get() or _PRE_AUDIT_FIX.get()


# THE EARLIER COMPOSITIONS A READER TRIES, newest first, each named as `earlier_composition` takes it. True names
# the pre-audit-fix composition, as the readers' `earlier` flag always has; "pre_quote_pairing" the one before the
# straight quotes were paired. A reader tries the current composition first and then these in order, and accepts the
# first that reproduces the frozen bytes exactly.
EARLIER_COMPOSITIONS = ("pre_quote_pairing", True)


class earlier_composition:
    """`with earlier_composition(earlier):` enters the scope a reader's `earlier` names: False (or None) changes
    nothing, "pre_quote_pairing" is pre_quote_pairing_composition(), True is pre_audit_fix_composition()."""

    def __init__(self, earlier):
        if earlier is None or earlier is False:
            self._scope = pre_audit_fix_composition(False)
        elif earlier is True:
            self._scope = pre_audit_fix_composition()
        elif earlier == "pre_quote_pairing":
            self._scope = pre_quote_pairing_composition()
        else:
            raise ValueError("no earlier composition is named %r" % (earlier,))
        self.earlier = earlier

    def __enter__(self):
        self._scope.__enter__()
        return self.earlier

    def __exit__(self, *exc_info):
        return self._scope.__exit__(*exc_info)


# The SVG subset alone, for VALIDATING a figure: inside `with pre_audit_fix_svg_subset():` an SVG is
# admitted exactly when it was admitted before CURR-HARNESS-V1-AUDIT-FIX-001 (the three refusals
# that mission added are not made), and nothing else changes - no composition, no translation, no
# mathematics. draft-produce enters it only to measure a world that one of those refusals stopped,
# and then still refuses unless the run recovers a production recorded before the change.
_PRE_AUDIT_FIX_SVG_SUBSET = contextvars.ContextVar("assessment_draft_pre_audit_fix_svg_subset",
                                                   default=False)


class pre_audit_fix_svg_subset:
    """`with pre_audit_fix_svg_subset():` validates SVG figures against the earlier subset for the
    duration of the block, then restores what was in force."""

    def __init__(self):
        self._token = None

    def __enter__(self):
        self._token = _PRE_AUDIT_FIX_SVG_SUBSET.set(True)
        return True

    def __exit__(self, *exc_info):
        _PRE_AUDIT_FIX_SVG_SUBSET.reset(self._token)
        return False


def _earlier_svg_subset():
    """True where the SVG subset is the one admitted before CURR-HARNESS-V1-AUDIT-FIX-001."""
    return _PRE_AUDIT_FIX.get() or _PRE_AUDIT_FIX_SVG_SUBSET.get()


def keeps_natural_width(width, natural):
    """Whether a column wrapped_column_widths_pt returned kept its natural width. The returned
    widths are rounded to 0.01pt, so a kept column is compared with its natural width ROUNDED THE
    SAME WAY: compared unrounded (27.32 against 27.324) a kept column read as narrowed and was set
    as a narrow paragraph column instead of at its natural width (CURR-HARNESS-V1-AUDIT-FIX-001).
    Inside pre_audit_fix_composition the comparison is the earlier, unrounded one."""
    if _PRE_AUDIT_FIX.get():
        return width == natural
    return width == round(natural, 2)

# Vertical spacing (cm) the anatomy's item_spacing level resolves to. The mapping is kernel-owned
# and closed so "spacing" can never become an open numeric channel on a profile.
ITEM_SPACING_CM = {"compact": 0.5, "standard": 0.9, "generous": 1.4}

# The TeX packages the composed document uses — and therefore the exact set probed under the
# no-install posture before any compile is attempted. graphicx is present because figures are
# hash-bound local images; nothing here enables shell escape or external inclusion.
REQUIRED_TEX_PACKAGES = ("fontspec", "geometry", "fancyhdr", "setspace", "amsmath",
                         "amssymb", "enumitem", "booktabs", "graphicx")

# Any TeX control sequence in caller text is refused outright — rendering directives are refused,
# never escaped, so there is no escaping bug to exploit.
RAW_DIRECTIVE_RX = re.compile(r"\\[A-Za-z@]")

# TeX escaping for already-screened student text. student_text refuses backslash outright, so no
# student string reaches here carrying one; the backslash mapping is kept as DEFENSE IN DEPTH (it
# runs first, so its replacement braces are never re-escaped) for any internal caller. XeLaTeX's
# Unicode text encoding renders < and > fine. The '$' student_text admits only as currency is
# printed as a literal dollar sign (\$), never read as a switch into mathematics; a text that
# carried one was refused before this mapping existed, so no earlier composition changes.
_TEX_ESCAPES = (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                ("^", r"\textasciicircum{}"), ("$", r"\$"))
_BACKSLASH_SENTINEL = "\x00BACKSLASH\x00"


# STRAIGHT DOUBLE QUOTES IN TYPESET TEXT (CURR-HARNESS-V1-FINAL-POLISH-001). TeX prints a straight " as a closing
# quotation mark, so "pooled" came out with two closing marks. Typeset text now pairs each straight " without
# keeping any state: one at the start of the text, or after whitespace, an opening bracket or a dash, becomes TeX's
# opening quotes (``) when a character that is not whitespace follows it; every other one becomes the closing
# quotes (''), so an inch mark (5' 10") keeps its closing mark. A run of a text block's runs is paired with what
# stands beside it on the page (`preceded_by`, `followed_by`: the neighbouring run's edge character, any mark that is
# not whitespace for a formula, "" for the edge of the block), so a quotation split around a formula pairs as it
# reads. Curly quotation marks were already mapped to the same two marks (TYPOGRAPHY_MAP); apostrophes are left
# alone; the wording measures read the source and do not change. Alternative text and the PDF title are not
# typeset - tagpdf and hyperref read the value as characters - so they keep the straight quote (pair_quotes=False).
# Inside pre_quote_pairing_composition() and pre_audit_fix_composition() no quote is paired.
_QUOTE_OPENERS = "([{-"


def pair_straight_quotes(text, preceded_by="", followed_by=""):
    """`text` with every straight double quote written as `` or '' by the stateless rule above."""
    if '"' not in text:
        return text
    out = []
    last = len(text) - 1
    for i, ch in enumerate(text):
        if ch != '"':
            out.append(ch)
            continue
        before = text[i - 1] if i else preceded_by
        after = text[i + 1] if i < last else followed_by
        opens = (before == "" or before.isspace() or before in _QUOTE_OPENERS) \
            and not (after == "" or after.isspace())
        out.append("``" if opens else "''")
    return "".join(out)


def tex_text(value, pair_quotes=True, preceded_by="", followed_by=""):
    # straight quotes are paired FIRST (the marks written, ` and ', are no TeX specials), unless the caller's text
    # is not typeset or a reader composes as the kernel did before the pairing
    if pair_quotes and not pre_quote_pairing_composition_active():
        value = pair_straight_quotes(value, preceded_by, followed_by)
    # backslash is routed through a sentinel FIRST so its replacement's braces are not re-escaped by
    # the brace maps below, then restored LAST — the only order that escapes all specials correctly
    out = value.replace("\\", _BACKSLASH_SENTINEL)
    for src, dst in _TEX_ESCAPES:
        out = out.replace(src, dst)
    return out.replace(_BACKSLASH_SENTINEL, r"\textbackslash{}")


def tex_alt_text(value):
    """Student text for a \\tagstructbegin ALT KEY (CURR-HARNESS-V1-AUDIT-FIX-001).

    tagpdf does not typeset that value: it expands it once and converts it to a string, so the
    escape '\\$' would be read aloud as a backslash and a dollar sign. A currency '$' is therefore
    passed through raw (a math-shift token is inert inside a key value that is only detokenized),
    and everything else is escaped exactly as tex_text escapes it. A straight double quote stays
    straight: the value is not typeset, so `` would be read as two grave accents
    (CURR-HARNESS-V1-FINAL-POLISH-001). A text without '$' composes byte-identically to
    tex_text(value, pair_quotes=False), so no earlier composition changes. Not for
    \\includegraphics's alt key, which purifies its value instead (see _Composer._alt_text)."""
    return "$".join(tex_text(part, pair_quotes=False) for part in str(value).split("$"))
