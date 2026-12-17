"""Site materialization helpers: course identity, the external destinations the profile and the plan allow,
active sections, the footer, the resources route, the render allow-list, the landing page's metadata and
front matter, the public source listing and the notes index.

Moved verbatim from scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name defined
here back, so callers keep reaching it there.
"""
from __future__ import annotations

import io
import os
import re
import yaml

import _authoring_runtime as art
import authoring_draft_grant as _adg
import check_course_draft_bundle as bundle_check
import check_course_draft_public_separation as sep_check

from _gch.course_draft.common import file_digest, _refuse, IDENTITY_ALT_MIN, IDENTITY_ALT_MAX
from _gch.course_draft.plan_inputs import _shell_field_problem
from _gch.course_draft.student_wording import _worded_source_status


# =====================================================================================================
# SITE MATERIALIZATION — the pinned presentation deterministically shapes the emitted bytes
# =====================================================================================================


# --- COURSE IDENTITY (contract:presentation_identity) ---------------------------------------------------
# The course-specific half of the appearance: the navigation mark, the responsive landing banner, their
# alt text, the footer attribution, and the human-facing style-reference label. Assets are
# REPOSITORY-OWNED and hash-pinned; nothing here reaches outside this repository at run time.
IDENTITY_ROUTE = "assets/identity/"
IDENTITY_SUFFIXES = (".png", ".webp", ".jpg", ".svg")
MAX_IDENTITY_BYTES = 8 * 1024 * 1024


def _identity_url_problem(value, what):
    """One reason this identity URL may not be interpolated as a markdown link target, or None."""
    url = " ".join(str(value or "").split())
    if not url:
        return None
    if not url.lower().startswith("https://"):
        return "%s %r is not https" % (what, url)
    if re.search(r"[()<>\[\] ]", url):
        return ("%s %r carries a space, bracket, or parenthesis, which would break the markdown link "
                "target it is interpolated into" % (what, url))
    return None


def _identity_alt(value, what, problems):
    text = " ".join(str(value or "").split())
    if not text:
        problems.append("%s declares no alt text — identity artwork a screen reader cannot describe is "
                        "refused" % what)
    elif len(text) < IDENTITY_ALT_MIN or len(text) > IDENTITY_ALT_MAX:
        problems.append("%s alt text is %d characters; the admitted range is %d..%d"
                        % (what, len(text), IDENTITY_ALT_MIN, IDENTITY_ALT_MAX))
    else:
        hit = art.PRIVATE_VALUE_RX.search(text)
        if hit:
            problems.append("%s alt text carries forbidden private/graded content %r"
                            % (what, hit.group(0)))
        for kind, matched in sep_check.scan_text(text):
            problems.append("%s alt text carries %s: %r" % (what, kind, matched))
        problem = _shell_field_problem(text, "%s alt text" % what)
        if problem:
            problems.append(problem)
    return text


def _identity_asset(entry, what, base, problems):
    """Resolve, path-check, size-check, and hash-verify ONE repository-owned identity asset."""
    rel = str((entry or {}).get("path") or "").replace("\\", "/")
    if not rel or os.path.isabs(rel) or (len(rel) > 1 and rel[1] == ":") \
            or ".." in [p for p in rel.split("/") if p]:
        problems.append("%s names no safe repository-relative asset path (%r)" % (what, rel))
        return None
    path = os.path.abspath(os.path.join(base, *rel.split("/")))
    try:
        inside = os.path.commonpath([os.path.realpath(path), os.path.realpath(base)]) \
            == os.path.realpath(base)
    except ValueError:
        inside = False
    if not inside:
        problems.append("%s asset path escapes this repository: %s" % (what, rel))
        return None
    for anc in _adg._ancestors(path):
        if os.path.exists(anc) and _adg._link_like(anc):
            problems.append("%s asset reaches through a symlink or junction at %s" % (what, anc))
            return None
    if not os.path.isfile(path):
        problems.append("%s asset does not exist: %s" % (what, rel))
        return None
    size = os.path.getsize(path)
    if not size or size > MAX_IDENTITY_BYTES:
        problems.append("%s asset is empty or exceeds the bounded identity asset size (%d bytes)"
                        % (what, size))
        return None
    actual = file_digest(path)
    if actual != str((entry or {}).get("sha256") or ""):
        problems.append("%s asset %s hashes to %s… and the identity pins %s… — a drifted asset refuses "
                        "rather than staging silently different bytes"
                        % (what, rel, actual[:12], str((entry or {}).get("sha256") or "")[:12]))
        return None
    staged_as = str((entry or {}).get("staged_as") or "").replace("\\", "/")
    dest_problems = []
    if bundle_check.unsafe_destination(staged_as, "%s staged_as" % what, dest_problems):
        problems.extend(dest_problems)
        return None
    if not staged_as.startswith(IDENTITY_ROUTE) or staged_as.count("/") != IDENTITY_ROUTE.count("/"):
        problems.append("%s stages at %r, which is outside the identity asset route %r this kernel owns"
                        % (what, staged_as, IDENTITY_ROUTE))
        return None
    name = staged_as.rsplit("/", 1)[-1]
    if not re.match(r"^[a-z0-9][a-z0-9._-]{0,95}$", name) or not name.lower().endswith(IDENTITY_SUFFIXES):
        problems.append("%s stages as %r, which is outside the bounded identity name/suffix vocabulary"
                        % (what, name))
        return None
    if staged_as.lower().endswith(".svg"):
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            svg = fh.read()
        unsafe = bundle_check.UNSAFE_SVG_RX.search(svg.replace(bundle_check.SVG_XMLNS, ""))
        if unsafe:
            problems.append("%s carries active or external SVG content %r — a matching hash cannot "
                            "launder active content" % (what, unsafe.group(0).strip()))
            return None
    return {"path": path, "rel": rel, "staged_as": staged_as, "sha256": actual, "bytes": size}


def _presentation_urls(pres):
    """External destinations the SHELL profile itself declares (currently the builder attribution)."""
    builder = ((pres.get("footer") or {}).get("builder_link") or {})
    url = str(builder.get("url") or "").strip()
    return [url] if url else []


def _active_sections(pres, families, where):
    out = []
    for entry in ((pres.get(where) or {}).get("sections") or []):
        conditional = entry.get("conditional_on_family")
        if conditional and str(conditional) not in families:
            continue
        out.append(entry)
    return out


def _footer_value(resolved_plan, pres, identity):
    """The emitted page-footer: a THREE-PART mapping when the profile declares one, the single string
    otherwise. With no identity the holder and the family link are dropped rather than invented."""
    footer = pres.get("footer") or {}
    if str(footer.get("style") or "") != "three_part":
        return str(footer.get("text") or "")
    calendar = ((resolved_plan.get("syllabus_facts") or {}).get("calendar") or {})
    year = str(calendar.get("start_date") or "")[:4] or str(calendar.get("end_date") or "")[:4]
    course_title = str((resolved_plan.get("course") or {}).get("title") or "")
    holder = str((identity or {}).get("copyright_holder") or "").strip()
    if holder:
        left = str(footer.get("left_template") or "").format(year=year, holder=holder,
                                                             course=course_title)
    else:
        left = str(footer.get("left_template_no_identity") or "").format(year=year,
                                                                         course=course_title)
    builder = footer.get("builder_link") or {}
    right = str(footer.get("right_template") or "").format(
        builder_label=str(builder.get("label") or "Quarto"),
        builder_url=str(builder.get("url") or ""))
    parts = {"left": left, "right": right}
    if str(footer.get("center_source") or "") == "identity_family_home":
        home = (identity or {}).get("family_home") or {}
        label = " ".join(str(home.get("label") or "").split())
        url = str(home.get("url") or "").strip()
        if label and url:
            parts["center"] = "[%s](%s)" % (label, url)
    return {k: parts[k] for k in ("left", "center", "right") if parts.get(k)}


def _resources_route(pres):
    """Where the compiler-owned resources overview lives, as the PROFILE declares it.

    A profile that names no route keeps the root-level `resources.qmd` that 0.2.0 and 0.3.0 stage, so
    a historical plan re-resolves and re-stages the same bytes it always did. 0.4.0 names
    `resources/index.qmd`, which puts every public family in a directory of its own.

    The route is CHECKED, not trusted: like the stylesheet's `staged_as`, it is joined onto the
    approved target root and written, so it may never be absolute, drive-qualified, or traversing, and
    it may only ever name a .qmd page.
    """
    route = str(((pres.get("resources_page") or {}).get("route") or "")).strip()
    if not route:
        return "resources.qmd"
    if bundle_check.unsafe_destination(route, "the site presentation's resources route", []):
        _refuse("the site presentation stages its resources overview at %r, which is absolute, "
                "drive-qualified, or traversing — the staged path is joined onto the approved target "
                "root and written, so it may never point outside it" % route)
    if not route.endswith(".qmd"):
        _refuse("the site presentation stages its resources overview as %r, which is not a .qmd page"
                % route)
    return route


def _render_glob(route):
    """The allow-list entry covering ONE public route: a directory glob, or the single file itself.

    Never a bare recursive `*.qmd` — that matches nested paths in Quarto and would let any future file
    dropped anywhere in the staged tree render into the public site.
    """
    parent = route.rsplit("/", 1)[0] if "/" in route else ""
    return ("%s/*.qmd" % parent) if parent else route


def _config_urls(resolved_plan, pres, identity):
    """The closed set of external destinations the emitted configuration may carry: the plan's approved
    sources, the shell profile's own builder attribution, and the selected identity's declared links."""
    urls = [str((s or {}).get("url") or "") for s in
            ((resolved_plan.get("source_posture") or {}).get("open_sources") or [])
            if str((s or {}).get("url") or "").strip()]
    urls += _presentation_urls(pres)
    urls += list((identity or {}).get("_urls") or [])
    public_site = resolved_plan.get("public_site") or {}
    if str(public_site.get("url") or "").strip():
        urls.append(str(public_site["url"]).strip())
    return [u for u in urls if u]


# --- the ONE compiler-owned metadata block: the landing page's own layout ------------------------------
# The live course-family landing is a full-width banner page with no contents rail, which Quarto expresses
# as per-page metadata. Course Draft pages otherwise carry NO front matter at all, and authored bundle
# pages still may not: this block is composed by the kernel, for index.qmd only, from the approved plan and
# the selected presentation, over a CLOSED key vocabulary. Nothing a bundle, a model, or a caller supplies
# can reach it, and the shell grammar admits a landing front matter only when it is byte-identical to what
# the kernel itself composed for that page.
LANDING_METADATA_KEYS = ("pagetitle", "description", "toc", "page-layout")
LANDING_PAGE_LAYOUTS = ("full", "article")
MAX_LANDING_DESCRIPTION = 400


def _landing_metadata(resolved_plan, pres):
    """The composed landing metadata mapping, or None when the presentation declares none."""
    declared = ((pres.get("landing") or {}).get("metadata") or {})
    if not declared or not declared.get("enabled"):
        return None
    course = resolved_plan.get("course") or {}
    block = {}
    if declared.get("pagetitle_from_course_title", True):
        block["pagetitle"] = " ".join(str(course.get("title") or "").split())
    source = str(declared.get("description_source") or "course_intent")
    if source == "public_site_then_intent":
        text = " ".join(str((resolved_plan.get("public_site") or {}).get("description") or "").split()) \
            or " ".join(str(resolved_plan.get("course_intent") or "").split())
    elif source in ("course_intent", "audience", "constraints"):
        text = " ".join(str(resolved_plan.get(source) or "").split())
    else:
        _refuse("the site presentation names landing description_source %r, which the plan has no "
                "field for" % source)
    if text:
        block["description"] = text[:MAX_LANDING_DESCRIPTION]
    if "toc" in declared:
        block["toc"] = bool(declared.get("toc"))
    layout = str(declared.get("page_layout") or "").strip()
    if layout:
        block["page-layout"] = layout
    problems = _landing_metadata_problems(block)
    if problems:
        _refuse("the composed landing metadata is outside the admitted vocabulary:\n  - "
                + "\n  - ".join(problems))
    return block


def _landing_metadata_problems(block):
    """Every reason a landing metadata mapping may not be emitted. Empty list = admitted."""
    problems = []
    if not isinstance(block, dict) or not block:
        return ["the landing metadata is not a non-empty mapping"]
    for key in sorted(block):
        if key not in LANDING_METADATA_KEYS:
            problems.append("%r is not one of the admitted landing metadata keys %s"
                            % (key, list(LANDING_METADATA_KEYS)))
    for key in ("pagetitle", "description"):
        if key in block:
            value = block[key]
            if not isinstance(value, str) or not value.strip():
                problems.append("%s is not a non-empty string" % key)
                continue
            if len(value) > MAX_LANDING_DESCRIPTION:
                problems.append("%s exceeds %d characters" % (key, MAX_LANDING_DESCRIPTION))
            problem = _shell_field_problem(value, "landing metadata %s" % key)
            if problem:
                problems.append(problem)
            if '"' in value or value.lstrip().startswith(("&", "*", "!", "|", ">", "%", "@", "`")):
                problems.append("landing metadata %s carries a quote or opens with a YAML indicator "
                                "character" % key)
    if "toc" in block and not isinstance(block["toc"], bool):
        problems.append("toc is %r, not a boolean" % (block["toc"],))
    if "page-layout" in block and str(block["page-layout"]) not in LANDING_PAGE_LAYOUTS:
        problems.append("page-layout %r is not one of %s"
                        % (block["page-layout"], list(LANDING_PAGE_LAYOUTS)))
    return problems


def _landing_front_matter(block):
    """The exact bytes of the composed landing front matter, or "" when there is none."""
    if not block:
        return ""
    body = yaml.safe_dump(block, sort_keys=False, allow_unicode=True, width=10 ** 6,
                          default_flow_style=False)
    if "\n---" in body or body.lstrip().startswith("---"):
        _refuse("the composed landing metadata would emit a nested document marker")
    return "---\n%s---\n\n" % body


def _hero_width(identity, slot):
    entry = identity.get(slot) or {}
    return int(entry.get("width_px") or 0) or (800 if slot == "hero_responsive" else 1400)


def _public_source_lines(posture, wording=None):
    """Student-visible source listing from the STRUCTURED source posture: a usable link when one is
    recorded, and an honest qualification when availability or licence is not yet verified — never a
    stronger claim than the record carries. Under a presentation with student wording, access and licence
    are stated separately, each in that presentation's words."""
    lines = []
    for source in posture.get("open_sources") or []:
        title = str(source.get("title") or "").strip()
        author = str(source.get("author_or_org") or "").strip()
        role = str(source.get("role") or "").strip().replace("_", " ")
        url = str(source.get("url") or "").strip()
        access = str(source.get("access_status") or "")
        license_block = source.get("license") or {}
        verified = (access == "open_verified"
                    and str(license_block.get("status") or "") == "verified")
        head = "[%s](%s)" % (title, url) if url else title
        if author:
            head += " (%s)" % author
        if wording:
            lines.append("- %s — %s. %s." % (head, role or "supporting source",
                                             _worded_source_status(source, wording)))
            continue
        if verified:
            tail = "openly available, %s" % license_block.get("label")
        elif access == "local_only":
            tail = "provided locally with the course"
        else:
            tail = "availability and licence not yet confirmed"
        lines.append("- %s — %s. %s." % (head, role or "supporting source", tail))
    return lines or ["- none recorded"]


def _notes_index(resolved_plan):
    lines = ["# Unit notes", "", "The units below are the teaching spine of the course:", ""]
    for unit in resolved_plan.get("units") or []:
        lines.append("- [%s](%s.qmd)" % (unit.get("title"), unit.get("unit_id")))
    return "\n".join(lines) + "\n"
