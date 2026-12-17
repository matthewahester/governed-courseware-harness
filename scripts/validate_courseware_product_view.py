#!/usr/bin/env python3
"""check:v3_courseware_product_view — the conformance proof of contract:courseware_product_view.

WHAT THIS IS. The Courseware Product View is a READ-ONLY PROJECTION of existing Curriculum Agent v3
records onto logical teaching products (a produced week-note page, a produced homework document, a
declared syllabus), their supported representations, and their relevant issues. The contract
(contracts/integration/courseware_product_view.yml) and the model document
(docs/courseware-product-view-model.md) own the rules; the fixtures under
examples/courseware_product_view/cases/ own the CONFORMANCE TRUTH; and this validator carries the
REFERENCE IMPLEMENTATION of the rules and proves that, for every case, the reference reproduces the
case's expected.yml exactly. A consumer (the Governed Courseware Studio's projection) is conformant
when it reproduces the same expected.yml from the same worlds; that consumer proves itself in its
own test suite against copies of these cases whose digests it pins.

WHAT IT PROVES, IN ORDER.
  1. FIXTURE INTEGRITY: every fixture file is LF-only (no CR byte anywhere), every case carries
     case.yml + expected.yml + a world, and the cases INDEX agrees with the directory.
  2. FIXTURE SHAPE: the headline case's Course Draft production receipt and render evidence validate
     against the authoritative runtime-records checker (check:course_draft_runtime_records), so the
     positive fixture is a genuine receipt SHAPE rather than an approximation of one. (The plan and
     approval fixtures carry the fields this projection reads; full plan/approval validation is the
     job of their own checkers and is deliberately not restated here.)
  3. CONFORMANCE: each world is materialized into an ephemeral scratch directory (outside this
     repository) from the ONE tracked base world plus the case's overlay (cases/<case_id>/overlay.yml
     names the base and lists the files the case removes, replaces and adds; the composition is
     refused unless the manifest agrees with the tracked files and the result hashes to the pinned
     digest), under the one portable-layout rule (__state__ -> _state, __site__ -> _site), and
     the reference projection over it equals expected.yml — products, representations, issues,
     locations, units, counts, scope — as ordered data.
  4. METADATA-ONLY READING, RECORDED: the reference reads through ONE audited reader. Every open is
     recorded; every opened path must be one of the contract's enumerated metadata files relative
     to a declared root; no file carrying a SENTINEL body is ever opened; the `outside/` tree the
     hostile manifest entry points at is never touched; and the reference contains NO directory
     enumeration construct (asserted by AST over the reference class).
  5. NO WRITES: the fixture tree and the materialized world hash identically before and after every
     projection.

WHAT IT DOES NOT PROVE. Nothing about any real course, any Studio build, or any acceptance. It runs
no production kernel, renders nothing, opens no private assessment body, and mints no runtime record.

Exit 0 on a clean run; non-zero with the findings on stderr otherwise. Bytecode is never written into
this repository (sys.dont_write_bytecode is set before any repository-local import).
"""
import ast
import functools
import hashlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402
import check_course_draft_runtime_records as rr_check  # noqa: E402

CONTRACT_ID = "contract:courseware_product_view"
CASES_DIR = os.path.join(ROOT, "examples", "courseware_product_view", "cases")

# --- the closed vocabularies ------------------------------------------------------------------------
PRODUCT_FAMILIES = ("lesson", "homework", "quiz_exam", "guided_worksheet", "project_brief", "exit_ticket",
                    "other_assessment", "syllabus", "declared_page")
ASSESSMENT_FAMILY_MAP = {"problem_set": "homework", "quiz_exam": "quiz_exam", "guided_worksheet": "guided_worksheet",
                         "analytic_project_brief": "project_brief", "exit_ticket": "exit_ticket"}
AVAILABILITIES = ("produced", "produced-source-only", "declared", "declared-missing", "held", "deferred",
                  "unsettled", "conflict")
REPRESENTATION_STATES = ("usable", "present", "absent", "not-established", "stale-or-uncertain", "unsettled")
VERIFICATIONS = ("inventory-and-stat", "stat-observed", "none")
METADATA_VERIFICATIONS = ("digest-verified", "parsed", "none")
# code -> (scope, relevance, severity)
ISSUE_CODES = {
    "product-view.reads-truncated": ("view", "scope", "warning"),
    "product-view.location-limit": ("view", "scope", "warning"),
    "location.unavailable": ("location", "actionable", "warning"),
    "location.refused-untrusted": ("location", "scope", "warning"),
    "location.unsupported": ("location", "actionable", "information"),
    "location.record-unreadable": ("location", "actionable", "error"),
    "location.record-version-unsupported": ("location", "actionable", "warning"),
    "location.course-draft-not-linkable": ("location", "actionable", "information"),
    "location.production-metadata-unsupported": ("location", "scope", "information"),
    "location.program-children-truncated": ("location", "scope", "warning"),
    "product.course-identity-conflict": ("product", "actionable", "warning"),
    "product.render-not-performed": ("product", "routine", "information"),
    "product.render-evidence-missing": ("product", "actionable", "warning"),
    "product.render-evidence-mismatch": ("product", "actionable", "warning"),
    "product.render-digest-invalid": ("product", "actionable", "warning"),
    "product.rendered-output-not-in-inventory": ("product", "actionable", "warning"),
    "product.rendered-output-missing": ("product", "actionable", "warning"),
    "product.source-missing": ("product", "actionable", "warning"),
    "product.lifecycle-unsettled": ("product", "actionable", "warning"),
    "product.preview-missing": ("product", "actionable", "warning"),
    "product.manifest-receipt-mismatch": ("product", "actionable", "error"),
    "product.manifest-entry-unsafe": ("product", "actionable", "error"),
    "product.duplicate-unit-page": ("product", "actionable", "warning"),
    "product.assessment-family-unrecognized": ("product", "routine", "information"),
    "product.unit-not-declared": ("product", "routine", "information"),
    "product.title-missing": ("product", "routine", "information"),
    "product.page-row-malformed": ("product", "actionable", "warning"),
}

# --- supported record identities, pinned exactly ----------------------------------------------------
COURSE_DRAFT_RECEIPT_SCHEMA = "course_draft_production_receipt"
COURSE_DRAFT_KERNEL = "0.2.0"
COURSE_DRAFT_RUNBOOK = "runbook:authoring:course_draft"
COURSE_DRAFT_EVIDENCE_SCHEMA = "course_draft_render_evidence"
COURSE_DRAFT_PLAN_SCHEMA = "course_draft_plan"
ASSESSMENT_RECEIPT_SCHEMA = "assessment_draft_production_receipt"
ASSESSMENT_KERNEL = "0.1.0"
ASSESSMENT_RUNBOOK = "runbook:assessment_production:assessment_draft"
ASSESSMENT_PREVIEW_NAME = "assessment.pdf"
PROGRAM_MANIFEST_SCHEMA = "assessment_program_manifest"
PROGRAM_MANIFEST_VERSION = "0.1.0"

# --- the ONLY metadata files the projection may open, relative to a declared root -------------------
COURSE_ROOT_METADATA = (
    "_quarto.yml",
    "_state/course_draft/approved_plan.yml",
    "_state/course_draft/production_receipt.yml",
    "_state/course_draft/local_render_evidence.yml",
)
LINKED_ROOT_METADATA = (
    "_state/assessment_draft/production_receipt.yml",
    "_state/assessment_program/program_manifest.yml",
    "_state/assessment_program/approved_program_plan.yml",
)
CHILD_RECEIPT_RX = re.compile(r"^assessments/[A-Za-z0-9][A-Za-z0-9._-]{0,79}/_state/assessment_draft/production_receipt\.yml$")
DRAFT_REF_RX = re.compile(r"^assessments/([A-Za-z0-9][A-Za-z0-9._-]{0,79})$")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")


def _digest_valid(value):
    """True only for a value in the supported record grammar: a str of EXACTLY 64 lowercase hex characters.

    MW-R2-02 (2026-09-12): the check is a FULL-string match. Python's `$` anchor also matches before a
    final newline, so `match()` accepted a 65-character value ending in LF that the Studio's JavaScript
    regex rejects; `fullmatch()` accepts only the 64 characters and nothing else. The value is never
    stripped, trimmed or normalized into a digest: an invalid value stays invalid.
    """
    return isinstance(value, str) and SHA_RX.fullmatch(value) is not None


UNIT_ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
DEST_RX = re.compile(r"^notes/[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.qmd$")

MAX_FILE_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 8 * 1024 * 1024
MAX_ROOTS = 8
MAX_PROGRAM_CHILDREN = 64
MAX_STAGED_PAGES = 500
MAX_DECLARED_PAGES = 200

STAGED_UNIT_PAGE_PREFIX = "notes/"


# =====================================================================================================
# Inert YAML: aliases and duplicate keys refuse; only plain data comes back.
# =====================================================================================================
class _InertLoader(yaml.SafeLoader):
    pass


def _no_alias(loader, node):
    raise yaml.YAMLError("aliases are not permitted in a governed record")


def _construct_mapping_unique(loader, node, deep=False):
    seen = set()
    for key_node, _v in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in seen:
            raise yaml.YAMLError("duplicate mapping key %r" % (key,))
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_InertLoader.add_constructor("tag:yaml.org,2002:map", lambda loader, node: _construct_mapping_unique(loader, node))


def load_inert_yaml(data: bytes):
    text = data.decode("utf-8")  # strict: a non-UTF-8 record raises and is reported
    loader = _InertLoader(text)
    try:
        if loader.check_node():
            node = loader.get_node()
            # refuse anchors/aliases anywhere in the document tree
            stack = [node]
            while stack:
                n = stack.pop()
                if getattr(n, "anchor", None):
                    raise yaml.YAMLError("anchors are not permitted in a governed record")
                if isinstance(n, yaml.MappingNode):
                    for k, v in n.value:
                        stack.extend([k, v])
                elif isinstance(n, yaml.SequenceNode):
                    stack.extend(n.value)
            return loader.construct_document(node)
        return None
    finally:
        loader.dispose()


# =====================================================================================================
# The audited reader: every stat and open is recorded; there is no enumeration.
# =====================================================================================================
class AuditedReader:
    def __init__(self):
        self.opened = []      # absolute paths opened for bytes
        self.stated = []      # absolute paths stat-ed
        self.bytes_read = 0
        self.truncated = False

    def stat_kind(self, path):
        self.stated.append(path)
        try:
            if os.path.islink(path):
                return "other"
            if os.path.isfile(path):
                return "file"
            if os.path.isdir(path):
                return "directory"
        except OSError:
            return "absent"
        return "absent"

    def read_bytes(self, path):
        """Bounded read of ONE metadata file; None when absent; raises OverflowError when a budget is hit."""
        kind = self.stat_kind(path)
        if kind != "file":
            return None
        size = os.path.getsize(path)
        if size > MAX_FILE_BYTES or self.bytes_read + size > MAX_TOTAL_BYTES:
            self.truncated = True
            raise OverflowError(path)
        self.opened.append(path)
        with io.open(path, "rb") as fh:
            data = fh.read()
        self.bytes_read += len(data)
        return data


# =====================================================================================================
# The reference projection.
# =====================================================================================================
def _norm_title(value):
    if not isinstance(value, str):
        return None
    collapsed = " ".join(value.split())
    return collapsed or None


def _rel(root, rel):
    return os.path.join(root, *rel.split("/"))


class ProductViewReference:
    """The reference implementation of contract:courseware_product_view over ONE course root and
    zero or more linked roots. Reads only the enumerated metadata files through the audited reader,
    stats only the representations those records name, and enumerates no directory."""

    def __init__(self, reader, course_root, linked_roots):
        self.reader = reader
        self.course_root = course_root
        self.linked_roots = list(linked_roots)   # [(root_id, absolute path)]
        self.products = []
        self.locations = []
        self.issues = {}     # (code, location) -> issue
        self.units = []
        self.course_title = None
        self.course_title_state = "unknown"

    # --- issues -----------------------------------------------------------------------------------
    def issue(self, code, location, product_key=None):
        scope, relevance, severity = ISSUE_CODES[code]
        key = (code, location)
        rec = self.issues.get(key)
        if rec is None:
            rec = {"code": code, "scope": scope, "relevance": relevance, "severity": severity, "products": [], "location": location}
            self.issues[key] = rec
        if product_key is not None and product_key not in rec["products"]:
            rec["products"].append(product_key)

    # --- records ----------------------------------------------------------------------------------
    def load_record(self, root, rel, location_id):
        """(status, value): status is 'absent' | 'ok' | 'unreadable'."""
        try:
            data = self.reader.read_bytes(_rel(root, rel))
        except OverflowError:
            self.issue("product-view.reads-truncated", "view")
            return "unreadable", None
        if data is None:
            return "absent", None
        try:
            value = load_inert_yaml(data)
        except (yaml.YAMLError, UnicodeDecodeError):
            self.issue("location.record-unreadable", location_id)
            return "unreadable", None
        if not isinstance(value, dict):
            self.issue("location.record-unreadable", location_id)
            return "unreadable", None
        return "ok", value

    # --- course root -----------------------------------------------------------------------------
    def project(self):
        if 1 + len(self.linked_roots) > MAX_ROOTS:
            self.issue("product-view.location-limit", "view")
            self.linked_roots = self.linked_roots[:MAX_ROOTS - 1]
        self.project_course_root()
        for root_id, path in self.linked_roots:
            self.project_linked_root(root_id, path)
        return self.normalized()

    def project_course_root(self):
        root = self.course_root
        loc = {"id": "course", "kind": "course-root", "recognized_as": "none", "status": "read", "product_count": 0}
        self.locations.append(loc)
        plan_status, plan = self.load_record(root, "_state/course_draft/approved_plan.yml", "course")
        quarto_status, quarto = self.load_record(root, "_quarto.yml", "course")
        plan_title = None
        if plan_status == "ok" and plan.get("schema_type") == COURSE_DRAFT_PLAN_SCHEMA:
            loc["recognized_as"] = "course-draft"
            course = plan.get("course") if isinstance(plan.get("course"), dict) else {}
            plan_title = _norm_title(course.get("title"))
        elif quarto_status == "ok":
            loc["recognized_as"] = "quarto"
        quarto_title = None
        if quarto_status == "ok":
            website = quarto.get("website") if isinstance(quarto.get("website"), dict) else {}
            quarto_title = _norm_title(website.get("title")) or _norm_title(quarto.get("title"))
        titles = {t for t in (plan_title, quarto_title) if t}
        if len(titles) == 1:
            self.course_title, self.course_title_state = titles.pop(), "known"
        elif len(titles) > 1:
            self.course_title_state = "conflict"

        produced_units = False
        if loc["recognized_as"] == "course-draft":
            # units from the plan (order = declaration order)
            for index, unit in enumerate(plan.get("units") or [] if isinstance(plan.get("units"), list) else []):
                if isinstance(unit, dict) and isinstance(unit.get("unit_id"), str) and UNIT_ID_RX.match(unit["unit_id"]):
                    if not any(u["unit_id"] == unit["unit_id"] for u in self.units):
                        self.units.append({"unit_id": unit["unit_id"], "title": _norm_title(unit.get("title")) or unit["unit_id"],
                                           "sequence": len(self.units) + 1, "source": "plan"})
            receipt_status, receipt = self.load_record(root, "_state/course_draft/production_receipt.yml", "course")
            if receipt_status == "ok":
                if (receipt.get("schema_type") != COURSE_DRAFT_RECEIPT_SCHEMA or str(receipt.get("kernel_version")) != COURSE_DRAFT_KERNEL
                        or receipt.get("runbook_ref") != COURSE_DRAFT_RUNBOOK):
                    self.issue("location.record-version-unsupported", "course")
                else:
                    produced_units = True
                    self.project_lessons(root, receipt)
        if not produced_units:
            if quarto_status == "ok":
                self.project_declared_pages(root, quarto)
            if loc["recognized_as"] in ("quarto", "none"):
                self.issue("location.production-metadata-unsupported", "course")
        if loc["recognized_as"] == "course-draft":
            # the declared syllabus (plan-declared; a declaration, never a production) — ordered after
            # every lesson or declared page, because it is course-level material
            syllabus = plan.get("syllabus") if isinstance(plan.get("syllabus"), dict) else {}
            self.project_syllabus(root, syllabus.get("path"))
        loc["product_count"] = sum(1 for p in self.products if p["location"] == "course")

    def project_lessons(self, root, receipt):
        rows = receipt.get("staged_pages")
        if not isinstance(rows, list):
            return
        render = receipt.get("render") if isinstance(receipt.get("render"), dict) else None
        render_performed = bool(render and render.get("performed") is True)
        evidence_files = None
        evidence_state = "none"   # none | ok | missing | digest-invalid | mismatch
        if render_performed:
            ev_status, evidence = self.load_record(root, "_state/course_draft/local_render_evidence.yml", "course")
            if ev_status != "ok" or evidence.get("schema_type") != COURSE_DRAFT_EVIDENCE_SCHEMA:
                evidence_state = "missing"
            elif not (_digest_valid(render.get("output_digest")) and _digest_valid(evidence.get("output_digest"))):
                # MW-R1-03: BOTH digests must be independently present and valid in the supported
                # record grammar (64 lowercase hex characters) BEFORE they are compared. A missing,
                # null, non-string, empty or malformed value on either side establishes nothing —
                # two absent values are not agreement — so the rendered page is not established.
                evidence_state = "digest-invalid"
            elif evidence["output_digest"] != render["output_digest"] or not isinstance(evidence.get("output_files"), list):
                evidence_state = "mismatch"
            else:
                evidence_state = "ok"
                evidence_files = {f for f in evidence["output_files"] if isinstance(f, str)}
        unsettled = self.reader.stat_kind(_rel(root, "_state/course_draft/render_transaction.yml")) == "file"
        seen_units = {}
        for index, row in enumerate(rows[:MAX_STAGED_PAGES]):
            if not isinstance(row, dict) or not isinstance(row.get("dest"), str) or not isinstance(row.get("unit_id"), str) \
                    or not DEST_RX.match(row["dest"]) or not UNIT_ID_RX.match(row["unit_id"]):
                self.issue("product.page-row-malformed", "course")
                continue
            unit_id = row["unit_id"]
            key = "lesson/%s" % unit_id
            if unit_id in seen_units:
                seen_units[unit_id]["availability"] = "conflict"
                seen_units[unit_id]["preferred_representation"] = None
                self.issue("product.duplicate-unit-page", "course", key)
                seen_units[unit_id]["issue_codes"].append("product.duplicate-unit-page")
                continue
            title = _norm_title(row.get("title"))
            title_source = "receipt"
            unit = next((u for u in self.units if u["unit_id"] == unit_id), None)
            if title is None:
                title = (unit or {}).get("title") or unit_id
                title_source = "plan" if unit else "declaration"
            if unit is None:
                self.units.append({"unit_id": unit_id, "title": unit_id, "sequence": None, "source": "receipt"})
                self.issue("product.unit-not-declared", "course", key)
            issues = []
            if unit is None:
                issues.append("product.unit-not-declared")
            # representations
            dest = row["dest"]
            html_rel = "_site/" + dest[:-len(".qmd")] + ".html"
            rendered = {"key": "rendered-page", "kind": "rendered-page", "media_type": "text/html", "relpath": html_rel,
                        "state": "not-established", "verification": "none"}
            if unsettled:
                rendered["state"] = "unsettled"
                issues.append("product.lifecycle-unsettled")
                self.issue("product.lifecycle-unsettled", "course", key)
            elif not render_performed:
                issues.append("product.render-not-performed")
                self.issue("product.render-not-performed", "course", key)
            elif evidence_state == "missing":
                issues.append("product.render-evidence-missing")
                self.issue("product.render-evidence-missing", "course", key)
            elif evidence_state == "digest-invalid":
                issues.append("product.render-digest-invalid")
                self.issue("product.render-digest-invalid", "course", key)
            elif evidence_state == "mismatch":
                rendered["state"] = "stale-or-uncertain"
                issues.append("product.render-evidence-mismatch")
                self.issue("product.render-evidence-mismatch", "course", key)
            elif html_rel[len("_site/"):] not in evidence_files:
                issues.append("product.rendered-output-not-in-inventory")
                self.issue("product.rendered-output-not-in-inventory", "course", key)
            else:
                kind = self.reader.stat_kind(_rel(root, html_rel))
                if kind == "file":
                    rendered["state"], rendered["verification"] = "usable", "inventory-and-stat"
                else:
                    rendered["state"] = "absent"
                    issues.append("product.rendered-output-missing")
                    self.issue("product.rendered-output-missing", "course", key)
            source = {"key": "source-page", "kind": "source-page", "media_type": "text/x-quarto", "relpath": dest,
                      "state": "absent", "verification": "none"}
            if self.reader.stat_kind(_rel(root, dest)) == "file":
                source["state"], source["verification"] = "present", "stat-observed"
            else:
                issues.append("product.source-missing")
                self.issue("product.source-missing", "course", key)
            if unsettled:
                availability, preferred = "unsettled", ("source-page" if source["state"] == "present" else None)
            elif rendered["state"] == "usable":
                availability, preferred = "produced", "rendered-page"
            elif source["state"] == "present":
                availability, preferred = "produced-source-only", "source-page"
            else:
                availability, preferred = "produced-source-only", None
            product = {"key": key, "family": "lesson", "title": title, "title_source": title_source, "location": "course",
                       "binding": {"kind": "kernel-recorded", "course_title_agreement": "not-applicable"},
                       "unit_id": unit_id, "sequence": (unit or {}).get("sequence"),
                       "availability": availability, "knowledge_source": "course-draft-receipt", "metadata_verification": "parsed",
                       "preferred_representation": preferred, "representations": [rendered, source], "issue_codes": issues}
            seen_units[unit_id] = product
            self.products.append(product)
        for p in seen_units.values():
            p["issue_codes"] = sorted(set(p["issue_codes"]))

    def project_syllabus(self, root, path):
        if not isinstance(path, str) or not path or ".." in path.split("/") or path.startswith("/") or ":" in path or "\\" in path:
            return
        key = "syllabus/%s" % path
        media = "text/markdown" if path.lower().endswith(".md") else "text/x-quarto" if path.lower().endswith(".qmd") else "application/octet-stream"
        present = self.reader.stat_kind(_rel(root, path)) == "file"
        rep = {"key": "source-document", "kind": "source-document", "media_type": media, "relpath": path,
               "state": "present" if present else "absent", "verification": "stat-observed" if present else "none"}
        issues = []
        if not present:
            issues.append("product.source-missing")
            self.issue("product.source-missing", "course", key)
        self.products.append({"key": key, "family": "syllabus", "title": path.split("/")[-1], "title_source": "declaration", "location": "course",
                              "binding": {"kind": "kernel-recorded", "course_title_agreement": "not-applicable"}, "unit_id": None, "sequence": None,
                              "availability": "declared" if present else "declared-missing", "knowledge_source": "course-draft-plan",
                              "metadata_verification": "parsed", "preferred_representation": "source-document" if present else None,
                              "representations": [rep], "issue_codes": issues})

    def project_declared_pages(self, root, quarto):
        """The declared-materials fallback: navbar/sidebar/book pages under notes/ or units/ (not an index)."""
        declared = []

        def collect(value, depth=0):
            if depth > 10 or len(declared) >= MAX_DECLARED_PAGES:
                return
            if isinstance(value, str):
                declared.append((value, None))
            elif isinstance(value, list):
                for item in value:
                    collect(item, depth + 1)
            elif isinstance(value, dict):
                href = value.get("href")
                text = value.get("text") if isinstance(value.get("text"), str) else value.get("section") if isinstance(value.get("section"), str) else None
                if isinstance(href, str):
                    declared.append((href, text))
                for k in ("contents", "menu", "left", "right", "center"):
                    if k in value:
                        collect(value[k], depth + 1)

        project = quarto.get("project") if isinstance(quarto.get("project"), dict) else {}
        for entry in project.get("render") or [] if isinstance(project.get("render"), list) else []:
            if isinstance(entry, str) and not any(ch in entry for ch in "*?[!"):
                declared.append((entry, None))
        website = quarto.get("website") if isinstance(quarto.get("website"), dict) else {}
        collect(website.get("navbar"))
        collect(website.get("sidebar"))
        book = quarto.get("book") if isinstance(quarto.get("book"), dict) else {}
        collect(book.get("chapters"))
        seen = {}
        for href, text in declared:
            if not re.match(r"^(notes|units)/[A-Za-z0-9][A-Za-z0-9._-]*\.(qmd|md)$", href) or re.match(r"^(notes|units)/index\.(qmd|md)$", href):
                continue
            if href in seen:
                if text and not seen[href]["title_text"]:
                    seen[href]["title_text"] = text
                continue
            seen[href] = {"title_text": text}
        sequence = 0
        for href, meta in seen.items():
            present = self.reader.stat_kind(_rel(root, href)) == "file"
            if not present:
                continue
            sequence += 1
            key = "declared/%s" % href
            media = "text/markdown" if href.lower().endswith(".md") else "text/x-quarto"
            self.products.append({"key": key, "family": "declared_page", "title": _norm_title(meta["title_text"]) or href.split("/")[-1],
                                  "title_source": "declaration", "location": "course",
                                  "binding": {"kind": "kernel-recorded", "course_title_agreement": "not-applicable"}, "unit_id": None,
                                  "sequence": sequence, "availability": "declared", "knowledge_source": "quarto-declaration",
                                  "metadata_verification": "parsed", "preferred_representation": "source-page",
                                  "representations": [{"key": "source-page", "kind": "source-page", "media_type": media, "relpath": href,
                                                       "state": "present", "verification": "stat-observed"}], "issue_codes": []})

    # --- linked roots ----------------------------------------------------------------------------
    def agreement(self, recorded_title):
        recorded = _norm_title(recorded_title)
        if recorded is None or self.course_title_state != "known":
            return "unknown"
        return "agrees" if recorded == self.course_title else "conflicts"

    def project_linked_root(self, root_id, root):
        loc = {"id": root_id, "kind": "linked", "recognized_as": "none", "status": "read", "product_count": 0}
        self.locations.append(loc)
        if self.reader.stat_kind(root) != "directory":
            loc["status"] = "unavailable"
            self.issue("location.unavailable", root_id)
            return
        m_status, manifest = self.load_record(root, "_state/assessment_program/program_manifest.yml", root_id)
        if m_status == "ok":
            loc["recognized_as"] = "assessment-program"
            if manifest.get("schema_type") != PROGRAM_MANIFEST_SCHEMA or str(manifest.get("manifest_version")) != PROGRAM_MANIFEST_VERSION:
                self.issue("location.record-version-unsupported", root_id)
            else:
                self.project_program(root_id, root, manifest)
            loc["product_count"] = sum(1 for p in self.products if p["location"] == root_id)
            return
        r_status, receipt = self.load_record(root, "_state/assessment_draft/production_receipt.yml", root_id)
        if r_status == "ok":
            loc["recognized_as"] = "assessment-draft"
            if receipt.get("schema_type") != ASSESSMENT_RECEIPT_SCHEMA or str(receipt.get("kernel_version")) != ASSESSMENT_KERNEL \
                    or receipt.get("runbook") != ASSESSMENT_RUNBOOK:
                self.issue("location.record-version-unsupported", root_id)
            else:
                self.assessment_product(root_id, root, "", receipt, key_id="%s/root" % root_id, knowledge="assessment-draft-receipt",
                                        metadata_verification="parsed")
            loc["product_count"] = sum(1 for p in self.products if p["location"] == root_id)
            return
        if m_status == "unreadable" or r_status == "unreadable":
            loc["status"] = "unsupported"
            return
        if self.reader.stat_kind(_rel(root, "_state/course_draft/approved_plan.yml")) == "file":
            loc["recognized_as"], loc["status"] = "course-draft", "unsupported"
            self.issue("location.course-draft-not-linkable", root_id)
            return
        loc["status"] = "unsupported"
        self.issue("location.unsupported", root_id)

    def assessment_product(self, root_id, root, relprefix, receipt, *, key_id, knowledge, metadata_verification, extra_issues=(),
                           title_override=None, title_source="receipt", week=None, availability_override=None):
        key = "assessment/%s" % key_id
        issues = list(extra_issues)
        family_raw = receipt.get("assessment_family")
        family = ASSESSMENT_FAMILY_MAP.get(family_raw) if isinstance(family_raw, str) else None
        if family is None:
            family = "other_assessment"
            issues.append("product.assessment-family-unrecognized")
            self.issue("product.assessment-family-unrecognized", root_id, key)
        title = title_override or _norm_title(receipt.get("assessment_title"))
        if title is None:
            title = key_id.split("/")[-1]
            title_source = "declaration"
            issues.append("product.title-missing")
            self.issue("product.title-missing", root_id, key)
        agreement = self.agreement(receipt.get("course_title"))
        if agreement == "conflicts":
            issues.append("product.course-identity-conflict")
            self.issue("product.course-identity-conflict", root_id, key)
        unsettled = (self.reader.stat_kind(_rel(root, relprefix + "_state/assessment_draft/staging_marker.yml")) == "file"
                     or self.reader.stat_kind(_rel(root, relprefix + "_state/assessment_draft/render_transaction.yml")) == "file")
        preview_ref = receipt.get("preview_ref")
        pdf = {"key": "pdf", "kind": "pdf", "media_type": "application/pdf", "relpath": relprefix + ASSESSMENT_PREVIEW_NAME,
               "state": "absent", "verification": "none"}
        if preview_ref == ASSESSMENT_PREVIEW_NAME and self.reader.stat_kind(_rel(root, relprefix + ASSESSMENT_PREVIEW_NAME)) == "file":
            pdf["state"], pdf["verification"] = "present", "stat-observed"
        else:
            issues.append("product.preview-missing")
            self.issue("product.preview-missing", root_id, key)
        if unsettled:
            pdf["state"], pdf["verification"] = "unsettled", "none"
            issues.append("product.lifecycle-unsettled")
            self.issue("product.lifecycle-unsettled", root_id, key)
            availability, preferred = "unsettled", None
        elif availability_override:
            availability, preferred = availability_override, ("pdf" if pdf["state"] == "present" else None)
        elif agreement == "conflicts":
            availability, preferred = "conflict", ("pdf" if pdf["state"] == "present" else None)
        elif pdf["state"] == "present":
            availability, preferred = "produced", "pdf"
        else:
            availability, preferred = "produced-source-only", None
        product = {"key": key, "family": family, "title": title, "title_source": title_source, "location": root_id,
                   "binding": {"kind": "operator-declared", "course_title_agreement": agreement}, "unit_id": None, "sequence": None,
                   "availability": availability, "knowledge_source": knowledge, "metadata_verification": metadata_verification,
                   "preferred_representation": preferred, "representations": [pdf], "issue_codes": sorted(set(issues))}
        if week is not None:
            product["program_week"] = week
        self.products.append(product)
        return product

    def project_program(self, root_id, root, manifest):
        p_status, plan = self.load_record(root, "_state/assessment_program/approved_program_plan.yml", root_id)
        plan_artifacts = {}
        plan_families = {}
        plan_course_title = None
        if p_status == "ok":
            course = plan.get("course") if isinstance(plan.get("course"), dict) else {}
            plan_course_title = course.get("title")
            for a in plan.get("artifacts") or [] if isinstance(plan.get("artifacts"), list) else []:
                if isinstance(a, dict) and isinstance(a.get("artifact_id"), str):
                    plan_artifacts[a["artifact_id"]] = a
            decl = plan.get("syllabus_declarations") if isinstance(plan.get("syllabus_declarations"), dict) else {}
            for f in decl.get("families") or [] if isinstance(decl.get("families"), list) else []:
                if isinstance(f, dict) and isinstance(f.get("family_key"), str):
                    plan_families[f["family_key"]] = f.get("document_family")

        def week_of(artifact_id):
            occ = (plan_artifacts.get(artifact_id) or {}).get("occurrence")
            if isinstance(occ, dict) and isinstance(occ.get("week"), int) and not isinstance(occ.get("week"), bool):
                return occ["week"]
            return None

        produced = manifest.get("produced") if isinstance(manifest.get("produced"), list) else []
        if len(produced) > MAX_PROGRAM_CHILDREN:
            self.issue("location.program-children-truncated", root_id)
            produced = produced[:MAX_PROGRAM_CHILDREN]
        for entry in produced:
            if not isinstance(entry, dict):
                continue
            artifact_id = entry.get("artifact_id") if isinstance(entry.get("artifact_id"), str) else None
            draft_ref = entry.get("draft_ref") if isinstance(entry.get("draft_ref"), str) else ""
            match = DRAFT_REF_RX.match(draft_ref)
            key_id = "%s/%s" % (root_id, artifact_id or "entry")
            if not artifact_id or not match or match.group(1) != artifact_id or match.group(1) in (".", ".."):
                key = "assessment/%s" % key_id
                planned = plan_artifacts.get(artifact_id or "") or {}
                self.issue("product.manifest-entry-unsafe", root_id, key)
                self.products.append({"key": key, "family": (ASSESSMENT_FAMILY_MAP.get(plan_families.get(entry.get("family_key"))) or "other_assessment"),
                                      "title": _norm_title(planned.get("title")) or (artifact_id or "entry"), "title_source": "plan" if planned.get("title") else "declaration",
                                      "location": root_id, "binding": {"kind": "operator-declared", "course_title_agreement": self.agreement(plan_course_title)},
                                      "unit_id": None, "sequence": None, "availability": "conflict", "knowledge_source": "assessment-program-manifest",
                                      "metadata_verification": "none", "preferred_representation": None, "representations": [],
                                      "issue_codes": ["product.manifest-entry-unsafe"]})
                continue
            child_rel = draft_ref + "/_state/assessment_draft/production_receipt.yml"
            assert CHILD_RECEIPT_RX.match(child_rel)
            try:
                data = self.reader.read_bytes(_rel(root, child_rel))
            except OverflowError:
                self.issue("product-view.reads-truncated", "view")
                data = None
            key = "assessment/%s" % key_id
            if data is None:
                self.issue("location.record-unreadable", root_id)
                continue
            try:
                receipt = load_inert_yaml(data)
            except (yaml.YAMLError, UnicodeDecodeError):
                self.issue("location.record-unreadable", root_id)
                continue
            if not isinstance(receipt, dict) or receipt.get("schema_type") != ASSESSMENT_RECEIPT_SCHEMA \
                    or str(receipt.get("kernel_version")) != ASSESSMENT_KERNEL or receipt.get("runbook") != ASSESSMENT_RUNBOOK:
                self.issue("location.record-version-unsupported", root_id)
                continue
            recorded = entry.get("receipt_sha256")
            verified = isinstance(recorded, str) and SHA_RX.match(recorded) and hashlib.sha256(data).hexdigest() == recorded
            extra = []
            override = None
            if not verified:
                extra.append("product.manifest-receipt-mismatch")
                self.issue("product.manifest-receipt-mismatch", root_id, key)
                override = "conflict"
            self.assessment_product(root_id, root, draft_ref + "/", receipt, key_id=key_id, knowledge="assessment-program-manifest",
                                    metadata_verification="digest-verified" if verified else "none", extra_issues=extra,
                                    week=week_of(artifact_id), availability_override=override)
        for status_key, availability in (("held", "held"), ("deferred", "deferred")):
            for entry in manifest.get(status_key) or [] if isinstance(manifest.get(status_key), list) else []:
                if not isinstance(entry, dict) or not isinstance(entry.get("artifact_id"), str):
                    continue
                artifact_id = entry["artifact_id"]
                planned = plan_artifacts.get(artifact_id) or {}
                family = ASSESSMENT_FAMILY_MAP.get(plan_families.get(planned.get("family_key"))) or "other_assessment"
                key = "assessment/%s/%s" % (root_id, artifact_id)
                product = {"key": key, "family": family, "title": _norm_title(planned.get("title")) or artifact_id,
                           "title_source": "plan" if planned.get("title") else "declaration", "location": root_id,
                           "binding": {"kind": "operator-declared", "course_title_agreement": self.agreement(plan_course_title)},
                           "unit_id": None, "sequence": None, "availability": availability, "knowledge_source": "assessment-program-manifest",
                           "metadata_verification": "parsed", "preferred_representation": None, "representations": [], "issue_codes": []}
                week = week_of(artifact_id)
                if week is not None:
                    product["program_week"] = week
                self.products.append(product)

    # --- output -----------------------------------------------------------------------------------
    def normalized(self):
        by = {}
        for p in self.products:
            by[p["availability"]] = by.get(p["availability"], 0) + 1
        issues = sorted(self.issues.values(), key=lambda i: (i["code"], i["location"]))
        for i in issues:
            i["products"] = sorted(i["products"])
        return {"contract": CONTRACT_ID, "units": self.units, "products": self.products, "locations": self.locations,
                "issues": issues, "counts": {"products": len(self.products), "by_availability": dict(sorted(by.items()))},
                "scope": {"complete": not self.reader.truncated}}


# =====================================================================================================
# Materialization (validator-owned; NOT part of the projection) and the proof harness.
#
# THE TRACKED LAYOUT (CURR-FIXTURE-DEDUPE-V01-001, 2026-09-15). The cases are tracked as ONE base world
# (the world/ of case course-no-links, whose overlay.yml says `base: null`) plus, per case, an
# overlay.yml that names the base and lists by world-relative path the files the case removes, replaces
# and adds (replaced and added files live under the case's own world/), and pins the tree digest of the
# materialized world. A case's world is base minus remove plus replace plus add, composed here into the
# scratch target with the ONE layout rule applied to directory names; the composition is refused unless
# overlay.yml agrees with the tracked files and the result hashes to the pin. The projection never sees
# the tracked layout: what it reads is byte-identical to the per-case worlds the cases carried before.
# =====================================================================================================
OVERLAY_FILE = "overlay.yml"
OVERLAY_KEYS = ("case_id", "base", "remove", "replace", "add", "materialized_sha256")
LAYOUT_RULE = {"__state__": "_state", "__site__": "_site"}
CASE_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


class FixtureLayoutError(ValueError):
    """The tracked base/overlay layout of a case cannot be composed into its recorded world."""


def _check_rel(rel, where):
    """A world-relative FILE path in TRACKED spelling: '/'-separated, no empty, '.' or '..' segment, no
    leading '/', no backslash, no drive colon, no glob, no trailing '/', no leading `world/`, and no
    `_state`/`_site` directory segment (tracked as `__state__`/`__site__`; the layout rule is applied
    at materialization, never before). No enumeration."""
    if not isinstance(rel, str) or not rel:
        raise FixtureLayoutError("%s: a path must be a non-empty string (got %r)" % (where, rel))
    if rel.startswith("/") or rel.endswith("/") or "\\" in rel or ":" in rel or any(ch in rel for ch in "*?["):
        raise FixtureLayoutError("%s: %r is not a plain world-relative file path" % (where, rel))
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise FixtureLayoutError("%s: %r has an empty, '.' or '..' segment" % (where, rel))
    if parts[0] == "world":
        raise FixtureLayoutError("%s: %r; paths are world-relative, drop the leading world/" % (where, rel))
    if any(p in ("_state", "_site") for p in parts[:-1]):
        raise FixtureLayoutError("%s: %r uses the materialized spelling; track it as __state__/__site__" % (where, rel))
    return rel


def load_overlay(case_dir):
    """The per-case manifest cases/<case_id>/overlay.yml: a mapping with exactly OVERLAY_KEYS; case_id
    equal to the directory name; base null (this case's world/ IS the complete base world) or the id of
    another case whose own manifest has base null (ONE base, no chains); remove/replace/add sorted,
    duplicate-free, pairwise disjoint lists in the path grammar, all empty when base is null; and a
    pin in the supported digest grammar. No enumeration."""
    case_id = os.path.basename(case_dir)
    path = os.path.join(case_dir, OVERLAY_FILE)
    if not os.path.isfile(path):
        raise FixtureLayoutError("%s: %s is missing" % (case_id, OVERLAY_FILE))
    try:
        with io.open(path, "rb") as fh:
            ov = load_inert_yaml(fh.read())
    except Exception as exc:  # noqa: BLE001 - reported as a layout finding
        raise FixtureLayoutError("%s: %s is unreadable (%s)" % (case_id, OVERLAY_FILE, exc))
    if not isinstance(ov, dict) or sorted(ov) != sorted(OVERLAY_KEYS):
        raise FixtureLayoutError("%s: %s must be a mapping with exactly the keys %s" % (case_id, OVERLAY_FILE, list(OVERLAY_KEYS)))
    if ov["case_id"] != case_id:
        raise FixtureLayoutError("%s: %s carries case_id %r (copied from another case?)" % (case_id, OVERLAY_FILE, ov["case_id"]))
    lists = {}
    for key in ("remove", "replace", "add"):
        val = ov[key]
        if not isinstance(val, list):
            raise FixtureLayoutError("%s: %s must be a list" % (case_id, key))
        for rel in val:
            _check_rel(rel, "%s: %s" % (case_id, key))
        if val != sorted(set(val)):
            raise FixtureLayoutError("%s: %s must be sorted and duplicate-free" % (case_id, key))
        lists[key] = set(val)
    if (lists["remove"] & lists["replace"]) or (lists["remove"] & lists["add"]) or (lists["replace"] & lists["add"]):
        raise FixtureLayoutError("%s: a path may appear in only one of remove, replace and add" % case_id)
    base = ov["base"]
    if base is None:
        if lists["remove"] or lists["replace"] or lists["add"]:
            raise FixtureLayoutError("%s: base is null, so remove, replace and add must all be empty" % case_id)
    else:
        if not isinstance(base, str) or not CASE_ID_RX.match(base) or base == case_id \
                or not os.path.isdir(os.path.join(CASES_DIR, base)):
            raise FixtureLayoutError("%s: base %r is not another case directory" % (case_id, base))
        try:
            with io.open(os.path.join(CASES_DIR, base, OVERLAY_FILE), "rb") as fh:
                base_ov = load_inert_yaml(fh.read())
        except Exception as exc:  # noqa: BLE001 - reported as a layout finding
            raise FixtureLayoutError("%s: the base %s's %s is unreadable (%s)" % (case_id, base, OVERLAY_FILE, exc))
        if not isinstance(base_ov, dict) or base_ov.get("base") is not None:
            raise FixtureLayoutError("%s: base %r is not itself the base (ONE base, no chains)" % (case_id, base))
    pin = ov["materialized_sha256"]
    if not _digest_valid(pin):
        raise FixtureLayoutError("%s: materialized_sha256 is not a 64-character lowercase hex digest" % case_id)
    return {"base": base, "remove": lists["remove"], "replace": lists["replace"], "add": lists["add"],
            "materialized_sha256": pin}


def fixture_file(case_id, rel):
    """The tracked file that stands at world-relative `rel` in the case's world: the case's own world/
    copy when its manifest replaces or adds it (or the case is the base), else the base's copy; a path
    the manifest removes is refused. No enumeration."""
    ov = load_overlay(os.path.join(CASES_DIR, case_id))
    _check_rel(rel, "%s: fixture path" % case_id)
    if rel in ov["remove"]:
        raise FixtureLayoutError("%s: %s is removed by %s" % (case_id, rel, OVERLAY_FILE))
    owner = case_id if (ov["base"] is None or rel in ov["replace"] or rel in ov["add"]) else ov["base"]
    return os.path.join(CASES_DIR, owner, "world", *rel.split("/"))


def materialize(case_dir, target):
    """Composes the case's world into target: the base case's tracked world/ minus `remove`, then this
    case's tracked world/ (exactly `replace` plus `add`) on top, the ONE layout rule applied to directory
    names. Every disagreement between overlay.yml and the tracked files is refused before the first
    write; a composition whose tree digest differs from the pin is refused after it. Returns the file
    count."""
    case_id = os.path.basename(case_dir)
    ov = load_overlay(case_dir)
    sources = {}
    if ov["base"] is not None:
        base_world = os.path.join(CASES_DIR, ov["base"], "world")
        for dirpath, dirnames, filenames in os.walk(base_world):
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                sources[_check_rel(os.path.relpath(p, base_world).replace(os.sep, "/"), "%s: base file" % case_id)] = p
    own = {}
    world = os.path.join(case_dir, "world")
    if os.path.isdir(world):  # a remove-only overlay tracks no world/ at all
        for dirpath, dirnames, filenames in os.walk(world):
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                own[_check_rel(os.path.relpath(p, world).replace(os.sep, "/"), "%s: world file" % case_id)] = p
    if ov["base"] is None:
        if not own:
            raise FixtureLayoutError("%s: the base case tracks no world/ files" % case_id)
        final = own
    else:
        for rel in sorted(ov["add"]):
            if rel in sources:
                raise FixtureLayoutError("%s: add %r names a base file (use replace)" % (case_id, rel))
        for rel in sorted(ov["replace"]):
            if rel not in sources:
                raise FixtureLayoutError("%s: replace %r names a file the base does not have (use add)" % (case_id, rel))
        for rel in sorted(ov["remove"]):
            if rel not in sources:
                raise FixtureLayoutError("%s: remove %r names a file the base does not have" % (case_id, rel))
            if rel in own:
                raise FixtureLayoutError("%s: remove %r contradicts the file tracked at world/%s" % (case_id, rel, rel))
        listed = ov["replace"] | ov["add"]
        if set(own) != listed:
            raise FixtureLayoutError("%s: world/ and %s disagree: unlisted %s, listed but missing %s"
                                     % (case_id, OVERLAY_FILE, sorted(set(own) - listed)[:5], sorted(listed - set(own))[:5]))
        for rel in sorted(ov["replace"]):
            with io.open(own[rel], "rb") as a, io.open(sources[rel], "rb") as b:
                if a.read() == b.read():
                    raise FixtureLayoutError("%s: replace %r is byte-identical to the base (drop the entry and the file)" % (case_id, rel))
        final = {rel: src for rel, src in sources.items() if rel not in ov["remove"]}
        final.update(own)
    os.makedirs(target, exist_ok=True)
    count = 0
    for rel in sorted(final):
        parts = rel.split("/")
        mapped = [LAYOUT_RULE.get(p, p) for p in parts[:-1]]
        out_dir = os.path.join(target, *mapped) if mapped else target
        os.makedirs(out_dir, exist_ok=True)
        with io.open(final[rel], "rb") as src, io.open(os.path.join(out_dir, parts[-1]), "wb") as dst:
            dst.write(src.read())
        count += 1
    digest = tree_digest(target)
    if digest != ov["materialized_sha256"]:
        raise FixtureLayoutError("%s: the materialized world digest %s differs from the pinned %s"
                                 % (case_id, digest, ov["materialized_sha256"]))
    return count


# one hex digest over the `<forward-slash relative path> <sha256>` lines of a tree in walk order: the
# digest the overlays pin as materialized_sha256
tree_digest = functools.partial(rt.tree_lines_hexdigest, sep=" ", posix_keys=True, walk_order=True)


def diff_lines(expected, actual, path="$"):
    out = []
    if isinstance(expected, dict) and isinstance(actual, dict):
        for k in sorted(set(expected) | set(actual)):
            if k not in expected:
                out.append("%s.%s: unexpected key (actual=%r)" % (path, k, actual[k]))
            elif k not in actual:
                out.append("%s.%s: missing (expected=%r)" % (path, k, expected[k]))
            else:
                out.extend(diff_lines(expected[k], actual[k], "%s.%s" % (path, k)))
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            out.append("%s: length %d expected, %d actual" % (path, len(expected), len(actual)))
        for i, (e, a) in enumerate(zip(expected, actual)):
            out.extend(diff_lines(e, a, "%s[%d]" % (path, i)))
    elif expected != actual:
        out.append("%s: expected %r, actual %r" % (path, expected, actual))
    return out


def allowed_opened_paths(course_root, linked):
    allowed = {os.path.normcase(_rel(course_root, rel)) for rel in COURSE_ROOT_METADATA}
    for _rid, root in linked:
        allowed.update(os.path.normcase(_rel(root, rel)) for rel in LINKED_ROOT_METADATA)
    return allowed


def path_is_allowed(path, course_root, linked, allowed):
    n = os.path.normcase(path)
    if n in allowed:
        return True
    for _rid, root in linked:
        prefix = os.path.normcase(root) + os.sep
        if n.startswith(prefix):
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if CHILD_RECEIPT_RX.match(rel):
                return True
    return False


def static_no_enumeration():
    """The reference class contains no directory-enumeration construct. The detector is proved
    non-vacuous against the validator's own materializer, which DOES enumerate."""
    with io.open(os.path.abspath(__file__), "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    forbidden = {"walk", "listdir", "scandir", "glob", "iglob", "rglob", "iterdir"}
    hits = {}
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            found = set()
            for sub in ast.walk(node):
                if isinstance(sub, ast.Attribute) and sub.attr in forbidden:
                    found.add(sub.attr)
                if isinstance(sub, ast.Name) and sub.id in forbidden:
                    found.add(sub.id)
            hits[node.name] = found
    problems = []
    if hits.get("ProductViewReference"):
        problems.append("ProductViewReference carries an enumeration construct: %s" % sorted(hits["ProductViewReference"]))
    if hits.get("AuditedReader"):
        problems.append("AuditedReader carries an enumeration construct: %s" % sorted(hits["AuditedReader"]))
    if not hits.get("materialize"):
        problems.append("the enumeration detector is vacuous: materialize() enumerates and was not detected")
    return problems


def main(argv=None):
    errors = []
    checks = 0

    def ok(label):
        nonlocal checks
        checks += 1
        print("  ok  %s" % label)

    def bad(label):
        errors.append(label)
        print("  ERR %s" % label)

    print("check:v3_courseware_product_view")
    # 0. static
    for p in static_no_enumeration():
        bad(p)
    if not errors:
        ok("static: the reference projection and its reader enumerate no directory (detector non-vacuous)")

    # 1. fixture integrity
    if not os.path.isdir(CASES_DIR):
        bad("cases directory missing: %s" % CASES_DIR)
        return finish(errors, checks)
    index_path = os.path.join(CASES_DIR, "INDEX.yml")
    with io.open(index_path, "rb") as fh:
        index = load_inert_yaml(fh.read())
    listed = [c["case_id"] for c in index.get("cases") or []]
    on_disk = sorted(d for d in os.listdir(CASES_DIR) if os.path.isdir(os.path.join(CASES_DIR, d)))
    if sorted(listed) != on_disk:
        bad("INDEX.yml lists %s but the directory holds %s" % (sorted(listed), on_disk))
    else:
        ok("fixture index agrees with the case directory (%d cases)" % len(on_disk))
    cr_hits = []
    for dirpath, _dn, fns in os.walk(os.path.join(ROOT, "examples", "courseware_product_view")):
        for fn in fns:
            with io.open(os.path.join(dirpath, fn), "rb") as fh:
                if b"\r" in fh.read():
                    cr_hits.append(os.path.relpath(os.path.join(dirpath, fn), ROOT))
    if cr_hits:
        bad("CR bytes in fixture files (the byte identity of manifest-bound receipts would drift): %s" % cr_hits[:5])
    else:
        ok("every fixture file is LF-only")
    before_fixture = tree_digest(CASES_DIR)

    # 2. fixture shape (headline case)
    headline = "course-two-units-produced"
    with io.open(fixture_file(headline, "course/__state__/course_draft/production_receipt.yml"), "rb") as fh:
        receipt = load_inert_yaml(fh.read())
    problems = rr_check.validate_receipt(receipt)
    if problems:
        bad("headline receipt fixture does not validate against check:course_draft_runtime_records: %s" % problems[:3])
    else:
        ok("headline receipt fixture validates against the authoritative runtime-records checker")
    with io.open(fixture_file(headline, "course/__state__/course_draft/local_render_evidence.yml"), "rb") as fh:
        evidence = load_inert_yaml(fh.read())
    problems = rr_check.validate_render_evidence(evidence)
    if problems:
        bad("headline render-evidence fixture does not validate: %s" % problems[:3])
    else:
        ok("headline render-evidence fixture validates against the authoritative checker")
    if str(rr_check.KERNEL_VERSION) != COURSE_DRAFT_KERNEL or rr_check.RUNBOOK_REF != COURSE_DRAFT_RUNBOOK or rr_check.RECEIPT_SCHEMA != COURSE_DRAFT_RECEIPT_SCHEMA:
        bad("the pinned Course Draft identity differs from the runtime-records checker's constants")
    else:
        ok("the pinned Course Draft kernel/runbook/schema identity equals the runtime-records checker's constants")
    # MW-R2-02: the newline-terminated digest cases must really carry, AFTER YAML parsing, a 65-character
    # string whose last character is LF (and the one-sided case a genuine 64-character digest on the
    # receipt side). Asserted on the parsed value so a serialization or fixture change cannot quietly
    # erase the counterexample; `_digest_valid` must refuse the 65-character value and accept the 64.
    newline_expect = {
        "lesson-digest-newline-both": {"production_receipt.yml": 65, "local_render_evidence.yml": 65},
        "lesson-digest-newline-one-side": {"production_receipt.yml": 64, "local_render_evidence.yml": 65},
    }
    for nl_case, files in sorted(newline_expect.items()):
        nl_problems = []
        for fname, expected_len in sorted(files.items()):
            try:
                with io.open(fixture_file(nl_case, "course/__state__/course_draft/" + fname), "rb") as fh:
                    record = load_inert_yaml(fh.read())
            except Exception as exc:  # noqa: BLE001 - reported as a finding
                nl_problems.append("%s: unreadable (%s)" % (fname, exc))
                continue
            value = (record.get("render") or {}).get("output_digest") if fname == "production_receipt.yml" else record.get("output_digest")
            if not isinstance(value, str) or len(value) != expected_len:
                nl_problems.append("%s: output_digest is not a %d-character string (got %r)" % (fname, expected_len, value))
                continue
            if value[:64] != "3" * 64:
                nl_problems.append("%s: the first 64 characters are not the expected digest" % fname)
            if expected_len == 65 and (value[-1] != "\n" or _digest_valid(value)):
                nl_problems.append("%s: the 65th character must be LF and the value must be refused as a digest" % fname)
            if expected_len == 64 and not _digest_valid(value):
                nl_problems.append("%s: the 64-character receipt digest must remain valid" % fname)
        if nl_problems:
            bad("%s: newline-digest fixture assertion failed: %s" % (nl_case, nl_problems[:3]))
        else:
            ok("%s: parsed output_digest values are %s; the 65-character value is refused, the 64-character one accepted" % (nl_case, ", ".join("%s=%d" % (k.split(".")[0], v) for k, v in sorted(files.items()))))

    # 3-5. conformance over every case, in an ephemeral world
    work = scratch.new_scratch_dir(prefix="courseware-product-view-")
    refused = []  # cases whose tracked layout could not be composed; they are never projected
    try:
        for case_id in on_disk:
            case_dir = os.path.join(CASES_DIR, case_id)
            with io.open(os.path.join(case_dir, "case.yml"), "rb") as fh:
                case = load_inert_yaml(fh.read())
            with io.open(os.path.join(case_dir, "expected.yml"), "rb") as fh:
                expected = load_inert_yaml(fh.read())
            target = os.path.join(work, case_id)
            try:
                materialize(case_dir, target)
            except FixtureLayoutError as exc:
                bad("fixture layout: %s" % exc)
                refused.append(case_id)
                continue
            world_before = tree_digest(target)
            course_root = os.path.join(target, *case["course_root"].split("/")[1:])
            linked = [(l["root_id"], os.path.join(target, *l["path"].split("/")[1:])) for l in case.get("linked_roots") or []]
            reader = AuditedReader()
            actual = ProductViewReference(reader, course_root, linked).project()
            actual_full = dict(actual)
            actual_full["case_id"] = case_id
            exp = dict(expected)
            deltas = diff_lines(exp, actual_full)
            if deltas:
                bad("%s: the reference projection differs from expected.yml:\n      " % case_id + "\n      ".join(deltas[:12]))
            else:
                ok("%s: projection == expected.yml (%d products, %d issues)" % (case_id, actual["counts"]["products"], len(actual["issues"])))
            # vocabulary discipline
            for p in actual["products"]:
                if p["family"] not in PRODUCT_FAMILIES or p["availability"] not in AVAILABILITIES or p["metadata_verification"] not in METADATA_VERIFICATIONS:
                    bad("%s: product %s outside the closed vocabularies" % (case_id, p["key"]))
                for r in p["representations"]:
                    if r["state"] not in REPRESENTATION_STATES or r["verification"] not in VERIFICATIONS:
                        bad("%s: representation %s/%s outside the closed vocabularies" % (case_id, p["key"], r["key"]))
                    if r["relpath"].startswith("/") or ".." in r["relpath"].split("/") or ":" in r["relpath"]:
                        bad("%s: representation %s/%s names a non-contained path" % (case_id, p["key"], r["key"]))
                for code in p["issue_codes"]:
                    if code not in ISSUE_CODES:
                        bad("%s: unknown issue code %s" % (case_id, code))
            # audit: opened files
            allowed = allowed_opened_paths(course_root, linked)
            for path in reader.opened:
                if not path_is_allowed(path, course_root, linked, allowed):
                    bad("%s: opened a file outside the enumerated metadata set: %s" % (case_id, os.path.relpath(path, target)))
                with io.open(path, "rb") as fh:
                    if b"SENTINEL" in fh.read():
                        bad("%s: opened a sentinel-bearing file: %s" % (case_id, os.path.relpath(path, target)))
            outside = os.path.join(target, "outside")
            touched_outside = [p for p in reader.opened + reader.stated if os.path.normcase(p).startswith(os.path.normcase(outside) + os.sep)]
            if touched_outside:
                bad("%s: the outside/ tree was touched: %s" % (case_id, touched_outside[:3]))
            for path in reader.stated:
                n = os.path.normcase(os.path.abspath(path))
                if not (n.startswith(os.path.normcase(course_root)) or any(n.startswith(os.path.normcase(r)) for _i, r in linked)):
                    bad("%s: stat outside every declared root: %s" % (case_id, path))
            world_after = tree_digest(target)
            if world_before != world_after:
                bad("%s: the materialized world changed during projection" % case_id)
        if refused:
            bad("audit: %d case(s) were never projected because their fixture layout was refused: %s" % (len(refused), refused[:5]))
        else:
            ok("audit: every open was an enumerated metadata file inside a declared root; no sentinel body, no outside/ path, no write")
    finally:
        scratch.discard(work)
    after_fixture = tree_digest(CASES_DIR)
    if before_fixture != after_fixture:
        bad("the fixture tree changed during validation")
    else:
        ok("the fixture tree is byte-identical before and after validation")
    return finish(errors, checks)


def finish(errors, checks):
    print("%d check(s) run, %d finding(s)" % (checks, len(errors)))
    if errors:
        for e in errors:
            sys.stderr.write("FINDING: %s\n" % e)
        return 1
    print("check:v3_courseware_product_view: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
