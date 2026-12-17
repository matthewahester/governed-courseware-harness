#!/usr/bin/env python3
"""Bounded object-level reader for MECHANICAL PDF-structure evidence (Assessment Draft successor).

WHAT THIS IS. A read-only reader over PDF bytes that reports what structure is actually present:
the mark-info flags, the structure tree and its roles, the declared language, the document title
and display-title posture, table header cells and their scope, figure alternative text, link
annotations and their URIs, formula and MathML presence, artifact marking, font embedding and
subsetting, and extracted text. It reports OBSERVATIONS from the rendered bytes. On request it
also reports each Formula element's own alternative text, in structure-tree order.

WHAT THIS IS NOT. It is not a PDF/UA validator, an accessibility checker, or a conformance tool
of any kind, and it never says a document is accessible. A structure tree is evidence that
structure exists; whether that structure is correct, useful, or usable to a person is a separate
human judgement this file cannot make and does not attempt.

FAIL CLOSED. Malformed, truncated, encrypted, or unreadable input raises PdfSemanticsError rather
than returning a partial reading that a caller could mistake for a clean one. Nothing here
repairs, rewrites, or normalizes a PDF.

Standard library only. No third-party dependency and no external process.
"""
from __future__ import annotations

import re
import zlib
from collections import Counter

# The PDF 2.0 role a LaTeX-namespace element maps to is read from the file's OWN role maps, never
# from a table baked in here: a document that maps its roles differently is reported as it is.
_NAME_TAIL = rb"(?![^\s/\[\]<>(){}%])"
_OBJ_RX = re.compile(rb"(?<![0-9])(\d{1,10})\s+(\d{1,5})\s+obj\b")
_SPACE_TO_UNICODE_RX = re.compile(rb"<([0-9A-Fa-f]{4})>\s*<0020>")

MAX_STRUCTURE_ELEMENTS = 20000


class PdfSemanticsError(RuntimeError):
    """The PDF could not be read well enough to report evidence about it."""


def _fail(message):
    raise PdfSemanticsError(message)


class _Pdf:
    """Indirect objects, including those inside object streams. Locating, not a full parser."""

    def __init__(self, data):
        if not isinstance(data, (bytes, bytearray)) or len(data) < 200:
            _fail("the PDF is empty or far too small to be a rendered document")
        if not bytes(data[:5]) == b"%PDF-":
            _fail("the file does not begin with a PDF header")
        self.data = bytes(data)
        self.objs = {}
        self._scan_plain()
        self._scan_object_streams()
        if not self.objs:
            _fail("no indirect objects could be located in the PDF")

    def _scan_plain(self):
        for m in _OBJ_RX.finditer(self.data):
            end = self.data.find(b"endobj", m.end())
            if end == -1:
                continue
            number = int(m.group(1))
            if number in self.objs:
                # An incremental update supersedes an earlier definition, and this reader
                # does not resolve the cross-reference chain that decides which one wins.
                # Reporting either copy would describe bytes no conforming consumer sees, so
                # the ambiguity is refused rather than silently resolved.
                _fail("object %d is defined more than once (an incremental update or a "
                      "malformed file); this reader refuses an ambiguous reading rather than "
                      "guessing which definition a consumer would resolve" % number)
            self.objs[number] = self.data[m.end():end]

    def _scan_object_streams(self):
        for body in [b for b in list(self.objs.values()) if b"/ObjStm" in b]:
            payload = self.stream_bytes(body)
            count = self._int(body, b"/N")
            first = self._int(body, b"/First")
            if payload is None or count is None or first is None:
                continue
            header = payload[:first].split()
            for i in range(count):
                try:
                    number = int(header[2 * i])
                    offset = int(header[2 * i + 1])
                except (IndexError, ValueError):
                    break
                end = len(payload)
                if i + 1 < count:
                    try:
                        end = first + int(header[2 * i + 3])
                    except (IndexError, ValueError):
                        pass
                self.objs.setdefault(number, payload[first + offset:end])

    @staticmethod
    def _int(body, key):
        m = re.search(re.escape(key) + rb"\s+(\d+)", body)
        return int(m.group(1)) if m else None

    def stream_bytes(self, body):
        m = re.search(rb"stream\r?\n", body)
        if not m:
            return None
        raw = body[m.end():]
        cut = raw.rfind(b"endstream")
        if cut != -1:
            raw = raw[:cut]
        if b"/FlateDecode" not in body:
            return raw
        for candidate in (raw.rstrip(b"\r\n"), raw):
            try:
                return zlib.decompressobj().decompress(candidate)
            except zlib.error:
                continue
        return None

    def resolve(self, token):
        m = re.fullmatch(rb"\s*(\d+)\s+\d+\s+R\s*", token or b"")
        return self.objs.get(int(m.group(1)), b"") if m else token

    def first_with(self, marker):
        for body in self.objs.values():
            if marker in body:
                return body
        return None


def dict_value(body, key):
    """The value of a WHOLE-name key in `body`.

    The whole-name guard matters: a plain search for `/S` also matches inside `/StructElem`, and
    a reader without it silently reports that no element has a role."""
    m = re.search(re.escape(key) + _NAME_TAIL, body or b"")
    if not m:
        return None
    i = m.end()
    while i < len(body) and body[i:i + 1] in b" \t\r\n":
        i += 1
    if body[i:i + 2] == b"<<":
        depth, j = 0, i
        while j < len(body) - 1:
            if body[j:j + 2] == b"<<":
                depth, j = depth + 1, j + 2
            elif body[j:j + 2] == b">>":
                depth, j = depth - 1, j + 2
                if depth == 0:
                    return body[i:j]
            else:
                j += 1
        return None
    if body[i:i + 1] in (b"[", b"("):
        opener = body[i:i + 1]
        closer = b"]" if opener == b"[" else b")"
        depth, j = 0, i
        while j < len(body):
            ch = body[j:j + 1]
            if ch == b"\\" and opener == b"(":
                j += 2
                continue
            if ch == opener:
                depth += 1
            elif ch == closer:
                depth -= 1
                if depth == 0:
                    return body[i:j + 1]
            j += 1
        return None
    m2 = re.match(rb"(\d+\s+\d+\s+R|/[^\s/\[\]<>(){}%]+|<[0-9A-Fa-f\s]*>|[-\d.]+|true|false|null)",
                  body[i:])
    return m2.group(1) if m2 else None


def pdf_text(token):
    """One PDF string token decoded to text, or None when it is not a string."""
    if not token:
        return None
    if token.startswith(b"<") and not token.startswith(b"<<"):
        try:
            token = bytes.fromhex(re.sub(rb"\s", b"", token[1:-1]).decode())
        except ValueError:
            return None
    elif token.startswith(b"("):
        escapes = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f",
                   b"(": b"(", b")": b")", b"\\": b"\\"}
        body, out, i = token[1:-1], bytearray(), 0
        while i < len(body):
            ch = body[i:i + 1]
            if ch != b"\\":
                out += ch
                i += 1
                continue
            nxt = body[i + 1:i + 2]
            if nxt in b"01234567":
                digits = b""
                j = i + 1
                while j < len(body) and len(digits) < 3 and body[j:j + 1] in b"01234567":
                    digits += body[j:j + 1]
                    j += 1
                # PDF octal escapes beyond ÿ are undefined; the low byte is taken rather
                # than raising out of the reader on a syntactically valid string
                out.append(int(digits, 8) & 0xFF)
                i = j
            else:
                out += escapes.get(nxt, nxt)
                i += 2
        token = bytes(out)
    else:
        return None
    if token[:2] == b"\xfe\xff":
        return token[2:].decode("utf-16-be", "replace")
    return token.decode("latin-1", "replace")


def _role_maps(pdf, root_body):
    """(classic role map, {namespace ref: role map}, {namespace ref: uri}) read from the file.

    The maps are kept PER NAMESPACE. Merging them is wrong: LaTeX's `book` namespace maps
    `section` to H2 while its `dflt` namespace maps the same name to H1, so a merged table
    misreports the heading level of every article."""
    classic = {}
    body = pdf.resolve(dict_value(root_body, b"/RoleMap") or b"") or b""
    for m in re.finditer(rb"/([^\s/\[\]<>(){}%]+)\s*/([^\s/\[\]<>(){}%]+)", body):
        classic.setdefault(m.group(1).decode("latin-1"), m.group(2).decode("latin-1"))
    per_ns, names = {}, {}
    array = pdf.resolve(dict_value(root_body, b"/Namespaces") or b"") or b""
    for m in re.finditer(rb"\d+\s+\d+\s+R", array):
        ref = m.group(0).decode("latin-1").strip()
        ns_body = pdf.resolve(m.group(0))
        names[ref] = pdf_text(dict_value(ns_body, b"/NS"))
        table = {}
        mapping = pdf.resolve(dict_value(ns_body, b"/RoleMapNS") or b"") or b""
        for entry in re.finditer(rb"/([^\s/\[\]<>(){}%]+)\s*\[\s*/([^\s/\[\]<>(){}%]+)", mapping):
            table[entry.group(1).decode("latin-1")] = entry.group(2).decode("latin-1")
        per_ns[ref] = table
    return classic, per_ns, names


def _class_scopes(pdf, root_body):
    """{class name: scope} from the ClassMap. Table scope is carried as a CLASS (`/C /TH-col`)
    rather than an inline attribute, so it has to be resolved to be reported at all."""
    scopes = {}
    body = pdf.resolve(dict_value(root_body, b"/ClassMap") or b"") or b""
    for m in re.finditer(rb"/([A-Za-z][\w-]*)\s*<<(.*?)>>", body, re.S):
        found = re.search(rb"/Scope\s*/(\w+)", m.group(2))
        if found:
            scopes[m.group(1).decode("latin-1")] = found.group(1).decode("latin-1")
    return scopes


def _walk(pdf, ref, depth, out, seen, classic, per_ns, scopes):
    body = pdf.resolve(ref)
    if not body:
        return
    if len(out) >= MAX_STRUCTURE_ELEMENTS:
        _fail("the structure tree exceeds %d elements; refusing to report a truncated reading"
              % MAX_STRUCTURE_ELEMENTS)
    key = bytes(ref or b"")
    if key in seen:
        return
    seen.add(key)
    role = dict_value(body, b"/S")
    if role:
        raw = role.decode("latin-1").lstrip("/")
        ns = dict_value(body, b"/NS")
        ns_key = bytes(ns).decode("latin-1").strip() if ns else ""
        mapped = per_ns.get(ns_key, {}).get(raw) or classic.get(raw)
        cls = (dict_value(body, b"/C") or b"").decode("latin-1").lstrip("/") or None
        attrs = pdf.resolve(dict_value(body, b"/A") or b"") or b""
        scope = (dict_value(attrs, b"/Scope") or b"").decode("latin-1").lstrip("/") or None
        out.append({
            "depth": depth,
            "role": raw,
            "standard_role": mapped or raw,
            "alt": pdf_text(dict_value(body, b"/Alt")),
            "actual_text": pdf_text(dict_value(body, b"/ActualText")),
            "scope": scope or (scopes.get(cls) if cls else None),
            "associated_file": b"/AF" in body,
        })
        depth += 1
    kids = dict_value(body, b"/K")
    if not kids:
        return
    if kids.startswith(b"["):
        for m in re.finditer(rb"\d+\s+\d+\s+R|<<.*?>>", kids[1:-1], re.S):
            _walk(pdf, m.group(0), depth, out, seen, classic, per_ns, scopes)
    else:
        _walk(pdf, kids, depth, out, seen, classic, per_ns, scopes)


def _fonts(pdf):
    """Every font the file declares, with whether a programme is embedded and subsetted."""
    fonts = []
    for body in pdf.objs.values():
        if not re.search(rb"/Type\s*/Font" + _NAME_TAIL, body):
            continue
        base = dict_value(body, b"/BaseFont")
        if not base:
            continue
        name = base.decode("latin-1").lstrip("/")
        descriptor = pdf.resolve(dict_value(body, b"/FontDescriptor") or b"") or b""
        embedded = bool(re.search(rb"/FontFile[23]?" + _NAME_TAIL, descriptor))
        if not embedded:
            # a composite font carries its programme on the descendant's descriptor
            for candidate in pdf.objs.values():
                if b"/FontDescriptor" in candidate and name.encode("latin-1") in candidate:
                    inner = pdf.resolve(dict_value(candidate, b"/FontDescriptor") or b"") or b""
                    if re.search(rb"/FontFile[23]?" + _NAME_TAIL, inner):
                        embedded = True
                        break
        fonts.append({"name": name,
                      # a subset carries the six-letter tag PDF reserves for exactly that
                      "subset": bool(re.fullmatch(r"[A-Z]{6}\+.+", name)),
                      "embedded": embedded})
    unique = {f["name"]: f for f in fonts}
    return [unique[k] for k in sorted(unique)]


def _real_space_evidence(pdf):
    """Whether real space characters are present in the content streams.

    A text extractor can INFER a word gap from positioning alone, so extraction succeeding is
    weak evidence. This looks for a glyph that the font's own ToUnicode map sends to U+0020 and
    then finds that glyph inside text-showing strings."""
    space_cids = set()
    for body in pdf.objs.values():
        if b"/ToUnicode" not in body:
            continue
        payload = pdf.stream_bytes(pdf.resolve(dict_value(body, b"/ToUnicode") or b"") or b"")
        if not payload:
            continue
        for m in _SPACE_TO_UNICODE_RX.finditer(payload):
            space_cids.add(m.group(1).decode("latin-1").upper())
    if not space_cids:
        return {"space_glyph_mapped": False, "strings_with_space_glyph": 0}
    hits = 0
    for body in pdf.objs.values():
        payload = pdf.stream_bytes(body)
        if not payload or (b"Tj" not in payload and b"TJ" not in payload):
            continue
        for m in re.finditer(rb"<([0-9A-Fa-f]+)>", payload):
            text = m.group(1).decode("latin-1").upper()
            if any(text[i:i + 4] in space_cids for i in range(0, len(text), 4)):
                hits += 1
    return {"space_glyph_mapped": True, "strings_with_space_glyph": hits}


def formula_alt_texts(elements):
    """Each Formula element's alternative text, in structure-tree order, one entry per element.

    POSITIONAL, and deliberately unfiltered. An element with no alternative contributes the empty
    string rather than being dropped, so the list length always equals the Formula count and
    position n always describes formula n. That is what lets a caller detect a missing, blank, or
    SWAPPED description by comparing this list to the sequence the source says it should be — a
    filtered list would renumber itself around exactly the defects worth catching.

    Whitespace-only is normalized to empty here, in the reader, so `formulas_with_alt` cannot be
    inflated by a description made of spaces."""
    out = []
    for element in elements:
        if element["standard_role"] != "Formula":
            continue
        alt = element["alt"]
        out.append(alt.strip() if isinstance(alt, str) else "")
    return out


def read_semantics(pdf_bytes, math_alt=False):
    """The complete mechanical structure observation for one rendered PDF.

    Returns a plain mapping of OBSERVATIONS. It asserts no conformance and certifies nothing.

    `math_alt` adds the two formula-alternative observations. It is OFF by default and must stay
    that way: every recorded observation from a renderer contract that predates those keys is
    compared field by field against a fresh reading, so emitting them unconditionally would
    invalidate every historical package by claiming it recorded something it never could."""
    pdf = _Pdf(pdf_bytes)
    # a classic `trailer << ... /Encrypt n 0 R >>` lives OUTSIDE every object body, so the
    # raw bytes are checked as well as the objects
    if (re.search(rb"/Encrypt" + _NAME_TAIL, pdf.data) is not None
            or pdf.first_with(b"/Encrypt") is not None):
        _fail("the PDF declares encryption; structure evidence is not read from an encrypted file")
    catalog = pdf.first_with(b"/Type /Catalog") or pdf.first_with(b"/Type/Catalog")
    if catalog is None:
        _fail("the PDF carries no document catalog")

    mark_info = pdf.resolve(dict_value(catalog, b"/MarkInfo") or b"") or b""
    root_ref = dict_value(catalog, b"/StructTreeRoot")
    root_body = pdf.resolve(root_ref or b"") or b""
    info = pdf.first_with(b"/Producer")

    observation = {
        "marked": bool(re.search(rb"/Marked\s+true", mark_info)),
        "struct_tree_root": bool(root_ref) and bool(root_body),
        "language": pdf_text(dict_value(catalog, b"/Lang")),
        "title": pdf_text(dict_value(info or b"", b"/Title")) if info else None,
        "display_doc_title": bool(re.search(
            rb"/DisplayDocTitle\s+true",
            pdf.resolve(dict_value(catalog, b"/ViewerPreferences") or b"") or b"")),
        "pdf_version": pdf.data[5:8].decode("latin-1", "replace"),
    }

    elements = []
    if observation["struct_tree_root"]:
        classic, per_ns, ns_names = _role_maps(pdf, root_body)
        scopes = _class_scopes(pdf, root_body)
        _walk(pdf, root_ref, 0, elements, set(), classic, per_ns, scopes)
        observation["namespaces"] = sorted(v for v in ns_names.values() if v)
    if not elements and observation["struct_tree_root"]:
        _fail("the PDF declares a structure tree root but no structure element could be read "
              "from it; a partial reading is refused")

    roles = Counter(e["standard_role"] for e in elements)
    figures = [e for e in elements if e["standard_role"] == "Figure"]
    headers = [e for e in elements if e["standard_role"] == "TH"]
    observation.update({
        "element_count": len(elements),
        "role_inventory": dict(sorted(roles.items())),
        "list_nesting_depth": _max_list_nesting(elements),
        "table_header_cells": len(headers),
        "table_header_cells_with_scope": sum(1 for e in headers if e["scope"]),
        "table_header_scopes": sorted({e["scope"] for e in headers if e["scope"]}),
        "figures": len(figures),
        "figures_with_alt": sum(1 for e in figures if e["alt"]),
        "figure_alt_texts": [e["alt"] for e in figures if e["alt"]],
        "formulas": roles.get("Formula", 0),
        "mathml_elements": sum(count for role, count in roles.items()
                               if role in _MATHML_ROLES),
        "links": roles.get("Link", 0),
        "reading_order_roles": [e["standard_role"] for e in elements[:40]],
    })
    if math_alt:
        alts = formula_alt_texts(elements)
        observation["formula_alt_texts"] = alts
        observation["formulas_with_alt"] = sum(1 for a in alts if a)
    observation["link_uris"] = sorted(_link_uris(pdf))
    observation["artifact_marks"] = _artifact_count(pdf)
    observation["fonts"] = _fonts(pdf)
    observation["fonts_all_embedded"] = all(f["embedded"] for f in observation["fonts"]) \
        if observation["fonts"] else False
    observation["fonts_all_subset"] = all(f["subset"] for f in observation["fonts"]) \
        if observation["fonts"] else False
    observation.update(_real_space_evidence(pdf))
    observation["conformance_claims"] = _conformance_claims(pdf)
    return observation


_MATHML_ROLES = frozenset((
    "math", "mi", "mn", "mo", "mrow", "mfrac", "msup", "msub", "msubsup", "mover", "munder",
    "munderover", "msqrt", "mroot", "mtable", "mtr", "mtd", "mtext", "mpadded", "mspace",
    "mstyle", "mfenced", "menclose"))


def _max_list_nesting(elements):
    """The deepest nesting of one list inside another, measured from the tree itself."""
    deepest, stack = 0, []
    for element in elements:
        while stack and element["depth"] <= stack[-1]:
            stack.pop()
        if element["standard_role"] == "L":
            stack.append(element["depth"])
            deepest = max(deepest, len(stack))
    return deepest


def _link_uris(pdf):
    """Every URI on a link annotation.

    `/URI` occurs TWICE in a URI action — once as the VALUE of `/S` and once as the real key —
    so only the occurrence whose value is a string is a URI."""
    uris = set()
    for body in pdf.objs.values():
        if not re.search(rb"/Subtype\s*/Link" + _NAME_TAIL, body):
            continue
        for m in re.finditer(rb"/URI\s*(\((?:[^\\()]|\\.)*\)|<[0-9A-Fa-f\s]*>)", body):
            text = pdf_text(m.group(1))
            if text:
                uris.add(text)
    return uris


def _artifact_count(pdf):
    total = 0
    for body in pdf.objs.values():
        payload = pdf.stream_bytes(body)
        if payload and (b"BDC" in payload or b"BMC" in payload):
            total += len(re.findall(rb"/Artifact\s*(?:<<|BMC|/)", payload))
    return total


def _conformance_claims(pdf):
    """Any PDF/UA or PDF/A conformance LEVEL asserted in the XMP.

    Namespace declarations (`xmlns:pdfuaid=...`) and PDF/A extension-schema descriptions are
    vocabulary that every pdfmanagement document carries; they are not claims. Only a `part`
    element or attribute asserts a conformance level, and this kernel emits none."""
    claims = []
    for body in pdf.objs.values():
        payload = pdf.stream_bytes(body)
        for blob in (body, payload):
            if not blob:
                continue
            for m in re.finditer(rb"<(pdfuaid|pdfaid):part>\s*([^<]{1,20})</", blob):
                claims.append("%s:part=%s" % (m.group(1).decode(), m.group(2).decode().strip()))
            for m in re.finditer(rb"(pdfuaid|pdfaid):part\s*=\s*\"([^\"]{1,20})\"", blob):
                claims.append("%s:part=%s" % (m.group(1).decode(), m.group(2).decode().strip()))
    return sorted(set(claims))
