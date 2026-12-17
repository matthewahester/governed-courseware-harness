#!/usr/bin/env python3
"""curriculum-agent-v3 - a standard-library reader of a Word (.docx) file's text, for the syllabus start.

Mission CURR-STUDIO-SYLLABUS-START-V01-001 (2026-10-25), under Matt Hester's decisions CF5 (a syllabus in PDF, Word,
TeX, Markdown or plain text is converted to text on the instructor's machine, the converter and its output recorded)
and S1 (the conversion happens in v3, in one reviewed place). The Studio Authoring Bridge's `prepare_syllabus`
operation calls this module for a `.docx` file; nothing else does.

WHAT IT READS. One Office Open XML word-processing package, given as bytes. It opens the package as a ZIP archive,
finds the main document part (the target of the package relationship of type .../officeDocument in `_rels/.rels`, or
`word/document.xml` when the package declares none), and reads that one part. Headers, footers, footnotes, endnotes,
comments, text boxes, embedded objects, images, macros and every other part are NOT read.

WHAT IT RETURNS. The part's text, by these fixed rules, in document order:
  - each paragraph (w:p) of the body is one line;
  - each table row (w:tr) is one line, its cells (w:tc) joined by " | ", each cell's own paragraphs joined by one
    space (a nested table's rows are flattened into its cell the same way);
  - a content control's content (w:sdt / w:sdtContent) is read as if it stood in its place;
  - inside a paragraph, text runs are read through hyperlinks, insertions, smart tags, simple fields, custom XML and
    content controls; w:t gives its text, w:tab a tab, w:br and w:cr a line feed, and w:noBreakHyphen a hyphen;
  - deleted text (w:del, w:delText, w:moveFrom), field instructions (w:instrText), soft hyphens, symbol-font
    characters (w:sym), drawings, pictures and embedded objects (w:drawing, w:pict, w:object) give nothing;
  - lines are joined by a line feed, and a text with any line ends with one.
No other normalization is applied: whitespace, case, punctuation and every character stay as the part states them.

WHAT IT REFUSES, each by a fixed reason code and never with content from the file (completed by the mission's
addendum 01, 2026-10-26, under Matt Hester's decision A2):
  - `not_a_package`: bytes that are not a ZIP package, and ANY archive or decompression error while reading any part,
    `_rels/.rels` included: a damaged header, a CRC mismatch, a corrupt or truncated deflate, bzip2, LZMA or
    Zstandard stream, an encrypted member, or a compression method the standard library does not read;
  - `too_many_entries`: more than MAX_ENTRIES members;
  - `no_document_part`: no main document part, or a main part that is not a w:document with a w:body;
  - `part_too_large`: a part larger than MAX_PART_BYTES once decompressed;
  - `doctype_present`: a document type or an entity declaration in any part, WHATEVER ITS ENCODING. A byte check
    refuses one written in UTF-8 first. Then expat's own document-type and entity-declaration handlers refuse one in
    any encoding expat decodes, at the declaration's start; the parse stops there, so no declared entity is ever
    expanded. A part in an encoding expat cannot decode is not XML to it, and refuses `not_xml`;
  - `nesting_too_deep`: elements nested more than MAX_NESTING_DEPTH deep, counted in the same expat pass before any
    tree is built, so the reader's own recursion (about one call per element level) stays far inside Python's limit;
  - `not_xml`: a part that is not well-formed XML, or that declares an encoding the parser cannot read.
It raises nothing but DocxTextError: whatever the archive library or the XML parser raises on a file's bytes becomes
one of these reasons, so a caller never meets a generic failure.

ITS VERSION stays 0.1.0 under addendum 01's rule that it moves only if the text of some file it accepts changes:
every file that both forms of the reader accept gives the same text. The addendum only refuses, by a reason, files
the first form raised on or read: an archive error outside the main part, nesting past the bound, a declaration in a
part written in UTF-16 (a part whose bytes the byte check cannot see), and an encoding the parser cannot read.

It writes nothing, starts no process, opens no network connection and imports only the standard library.
"""
from __future__ import annotations

import io
import posixpath
import xml.etree.ElementTree as ET
import xml.parsers.expat as expat
import zipfile

READER_NAME = "v3 docx reader"
READER_VERSION = "0.1.0"

MAX_PACKAGE_BYTES = 16 * 1024 * 1024
MAX_ENTRIES = 4096
MAX_PART_BYTES = 16 * 1024 * 1024
# Elements nested deeper than this refuse `nesting_too_deep` (addendum 01). The reader's recursion grows by about one
# call per element level, so 256 keeps it far inside Python's default recursion limit of 1,000, and it is far beyond
# a real document's nesting (a table inside a table cell adds three levels).
MAX_NESTING_DEPTH = 256
DEFAULT_DOCUMENT_PART = "word/document.xml"
OFFICE_DOCUMENT_TYPE_SUFFIX = "/officeDocument"
REASONS = ("not_a_package", "too_many_entries", "no_document_part", "part_too_large", "doctype_present", "not_xml",
           "nesting_too_deep")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
# Elements a paragraph's runs are read THROUGH, in document order.
RUN_CONTAINERS = frozenset(W + name for name in ("hyperlink", "ins", "smartTag", "fldSimple", "customXml", "moveTo",
                                                  "dir", "bdo"))
# Elements that give NOTHING, and are not descended into.
SKIPPED = frozenset(W + name for name in ("del", "moveFrom", "pPr", "rPr", "delText", "instrText", "softHyphen", "sym",
                                          "drawing", "pict", "object", "fldChar", "commentReference",
                                          "footnoteReference", "endnoteReference"))


class DocxTextError(ValueError):
    """A refusal with a fixed reason code from REASONS. Its message carries no content from the file."""

    def __init__(self, reason):
        if reason not in REASONS:                                  # pragma: no cover - internal guard
            raise AssertionError("reason %r is outside the closed vocabulary" % (reason,))
        super().__init__(reason)
        self.reason = reason


def _open_package(data):
    """The ZIP archive, or `not_a_package`: whatever the archive library raises on these bytes is the archive's."""
    try:
        return zipfile.ZipFile(io.BytesIO(bytes(data)))
    except Exception:                                          # noqa: BLE001 - every failure here is the archive's
        raise DocxTextError("not_a_package")


def _member_bytes(package, info):
    """One member's bytes, or a refusal. WHATEVER the archive library raises while it opens, decompresses or checks
    the member is an archive or decompression error and refuses `not_a_package` (addendum 01, A2): for example
    zipfile.BadZipFile (a damaged header, a CRC mismatch), zlib.error (a corrupt deflate stream), OSError (bzip2),
    lzma.LZMAError and compression.zstd.ZstdError (LZMA and Zstandard), EOFError (a truncated stream), RuntimeError
    (an encrypted member) and NotImplementedError (a compression method zipfile does not read)."""
    if info.file_size > MAX_PART_BYTES:
        raise DocxTextError("part_too_large")
    try:
        with package.open(info) as handle:
            raw = handle.read(MAX_PART_BYTES + 1)
    except Exception:                                          # noqa: BLE001 - every failure here is the archive's
        raise DocxTextError("not_a_package")
    if len(raw) > MAX_PART_BYTES:
        raise DocxTextError("part_too_large")
    return raw


def _refuse_declaration(*_arguments):
    raise DocxTextError("doctype_present")


def _screen_part(raw):
    """A part's XML, screened before any tree is built (addendum 01, A2). A byte check refuses a document type or an
    entity declaration written in UTF-8. Then ONE expat pass: expat's own document-type and entity-declaration
    handlers refuse `doctype_present` at the declaration's start, whatever the part's encoding, and the parse stops
    there, so no declared entity is ever expanded; a depth count refuses `nesting_too_deep` past MAX_NESTING_DEPTH
    before the reader recurses. Anything else the parser raises (its own errors, or a LookupError or ValueError for
    an encoding it cannot read) refuses `not_xml`."""
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise DocxTextError("doctype_present")
    parser = expat.ParserCreate()
    depth = [0]

    def start(_name, _attributes):
        depth[0] += 1
        if depth[0] > MAX_NESTING_DEPTH:
            raise DocxTextError("nesting_too_deep")

    def end(_name):
        depth[0] -= 1

    parser.StartDoctypeDeclHandler = _refuse_declaration
    parser.EntityDeclHandler = _refuse_declaration
    parser.UnparsedEntityDeclHandler = _refuse_declaration
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    try:
        parser.Parse(raw, True)
    except DocxTextError:
        raise
    except Exception:                                          # noqa: BLE001 - every failure here is the part's
        raise DocxTextError("not_xml")


def _parse_part(raw):
    """A part's element tree, once _screen_part has passed it; `not_xml` when the namespace-aware parse fails."""
    _screen_part(raw)
    try:
        return ET.fromstring(raw)
    except Exception:                                          # noqa: BLE001 - every failure here is the part's
        raise DocxTextError("not_xml")


def _document_part_name(package):
    """The main document part's name: the officeDocument relationship's target, else word/document.xml."""
    try:
        info = package.getinfo("_rels/.rels")
    except KeyError:
        return DEFAULT_DOCUMENT_PART
    root = _parse_part(_member_bytes(package, info))
    for rel in root.iter(REL + "Relationship"):
        if str(rel.get("Type") or "").endswith(OFFICE_DOCUMENT_TYPE_SUFFIX) and rel.get("TargetMode") != "External":
            target = str(rel.get("Target") or "").replace("\\", "/").lstrip("/")
            normalized = posixpath.normpath(target) if target else ""
            if normalized and not normalized.startswith("../") and normalized != "..":
                return normalized
    return DEFAULT_DOCUMENT_PART


def _read_part(package, name):
    try:
        info = package.getinfo(name)
    except KeyError:
        raise DocxTextError("no_document_part")
    return _member_bytes(package, info)


def _run_text(run, out):
    for child in run:
        tag = child.tag
        if tag in SKIPPED:
            continue
        if tag == W + "t":
            out.append(child.text or "")
        elif tag == W + "tab":
            out.append("\t")
        elif tag in (W + "br", W + "cr"):
            out.append("\n")
        elif tag == W + "noBreakHyphen":
            out.append("-")


def _inline_text(node, out):
    """The text of a paragraph's content, read through the run containers in document order."""
    for child in node:
        tag = child.tag
        if tag in SKIPPED:
            continue
        if tag == W + "r":
            _run_text(child, out)
        elif tag in RUN_CONTAINERS:
            _inline_text(child, out)
        elif tag == W + "sdt":
            for content in child.findall(W + "sdtContent"):
                _inline_text(content, out)


def _paragraph_text(paragraph):
    out = []
    _inline_text(paragraph, out)
    return "".join(out)


def _cell_text(cell):
    parts = []
    for line in _block_lines(cell):
        parts.append(line)
    return " ".join(parts)


def _block_lines(container):
    """The lines of a body, a cell or a content control's content, in document order."""
    lines = []
    for child in container:
        tag = child.tag
        if tag == W + "p":
            lines.append(_paragraph_text(child))
        elif tag == W + "tbl":
            for row in child.findall(W + "tr"):
                lines.append(" | ".join(_cell_text(cell) for cell in row.findall(W + "tc")))
        elif tag == W + "sdt":
            for content in child.findall(W + "sdtContent"):
                lines.extend(_block_lines(content))
        elif tag in (W + "customXml", W + "ins", W + "moveTo"):
            lines.extend(_block_lines(child))
    return lines


def docx_text(data):
    """The text of one .docx package's main document part, by the module's fixed rules, or DocxTextError and never any
    other exception."""
    if not isinstance(data, (bytes, bytearray)) or len(data) > MAX_PACKAGE_BYTES:
        raise DocxTextError("part_too_large" if isinstance(data, (bytes, bytearray)) else "not_a_package")
    package = _open_package(data)
    with package:
        if len(package.infolist()) > MAX_ENTRIES:
            raise DocxTextError("too_many_entries")
        raw = _read_part(package, _document_part_name(package))
    root = _parse_part(raw)
    body = root.find(W + "body")
    if root.tag != W + "document" or body is None:
        raise DocxTextError("no_document_part")
    lines = _block_lines(body)
    return "".join(line + "\n" for line in lines)
