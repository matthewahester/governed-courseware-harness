"""Hash-bound local figure assets: PNG and JPEG header parsing, and the closed SVG subset with its parser and its
TikZ and PDF emitters.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import re
import struct
import xml.etree.ElementTree as _ET
import zlib

from _gch.assessment_content.errors import NewlyRefusedSvgFeature
from _gch.assessment_content.common import _refuse
from _gch.assessment_content.text_terms import _PRE_AUDIT_FIX, TYPOGRAPHY_MAP, student_text
from _gch.assessment_content.semantic_renderer import _PRE_AUDIT_FIX_SVG_SUBSET, _earlier_svg_subset, tex_text


# =====================================================================================================
# HASH-BOUND LOCAL FIGURE ASSETS — png / jpeg / svg, owned by the session input root
# =====================================================================================================
# Raster figures are header-parsed and dimension-bounded. Vector figures arrive as SVG inside the
# closed subset and are translated by this kernel. NO caller-supplied PDF is admitted: see
# FIGURE_FORMATS for why a token screen was removed rather than extended.
FIGURE_MAX_BYTES = {"png": 4_000_000, "jpeg": 4_000_000, "svg": 500_000}


def _png_dimensions(data, what):
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        _refuse("%s is not a well-formed PNG file" % what)
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _jpeg_dimensions(data, what):
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        _refuse("%s is not a well-formed JPEG file" % what)
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if pos + 4 > len(data):
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            if pos + 9 > len(data):
                break
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    _refuse("%s carries no readable JPEG frame header" % what)


# --- the closed SVG-subset translator ----------------------------------------------------------------
# An SVG figure is admitted only when it stays inside a CLOSED subset: basic shapes, absolute paths,
# translate/scale transforms, and plain text — no scripts, styles, links, images, foreign objects,
# entities, or external references of any kind. The subset translates deterministically to a small
# single-page PDF drawn with the built-in Times-Roman base font, so no SVG byte ever reaches TeX.
_SVG_NS = "{http://www.w3.org/2000/svg}"
_SVG_ELEMENTS = ("svg", "g", "rect", "line", "circle", "ellipse", "polyline", "polygon",
                 "path", "text")
_SVG_COMMON_ATTRS = {"fill", "stroke", "stroke-width", "transform"}
_SVG_ATTRS = {
    "svg": {"width", "height", "viewBox", "xmlns", "version"},
    "g": _SVG_COMMON_ATTRS,
    "rect": _SVG_COMMON_ATTRS | {"x", "y", "width", "height"},
    "line": _SVG_COMMON_ATTRS | {"x1", "y1", "x2", "y2"},
    "circle": _SVG_COMMON_ATTRS | {"cx", "cy", "r"},
    "ellipse": _SVG_COMMON_ATTRS | {"cx", "cy", "rx", "ry"},
    "polyline": _SVG_COMMON_ATTRS | {"points"},
    "polygon": _SVG_COMMON_ATTRS | {"points"},
    "path": _SVG_COMMON_ATTRS | {"d"},
    "text": _SVG_COMMON_ATTRS | {"x", "y", "font-size", "text-anchor"},
}
_SVG_COLORS = {"black": (0, 0, 0), "white": (1, 1, 1), "none": None,
               "gray": (0.5, 0.5, 0.5), "lightgray": (0.83, 0.83, 0.83),
               "darkgray": (0.66, 0.66, 0.66)}
_SVG_RAW_FORBIDDEN = ("<!DOCTYPE", "<!ENTITY", "<script", "javascript:", "http://", "https://",
                      "xlink:", "data:", "<style", "<image", "<use", "<foreignObject", "url(")

# Times-Roman advance widths (thousandths of an em) for printable ASCII 32..126 — the base-14 metric
# table, embedded so text anchoring is deterministic without reading any font file.
_TIMES_WIDTHS = (
    250, 333, 408, 500, 500, 833, 778, 180, 333, 333, 500, 564, 250, 333, 250, 278,
    500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 278, 278, 564, 564, 564, 444,
    921, 722, 667, 667, 722, 611, 556, 722, 722, 333, 389, 722, 611, 889, 722, 722,
    556, 722, 667, 556, 611, 722, 722, 944, 722, 722, 611, 333, 278, 333, 469, 500,
    333, 444, 500, 444, 500, 444, 333, 500, 500, 278, 278, 500, 278, 778, 500, 500,
    500, 500, 333, 389, 278, 500, 500, 722, 500, 500, 444, 480, 200, 480, 541,
)


def _svg_color(value, what):
    text = str(value or "").strip()
    if text in _SVG_COLORS:
        return _SVG_COLORS[text]
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", text)
    if m:
        raw = m.group(1)
        rgb = tuple(int(raw[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
        if len({round(v, 3) for v in rgb}) != 1:
            _refuse("%s uses color %r; the course-handout standard is monochrome, so only gray "
                    "levels are admitted" % (what, text))
        return rgb
    _refuse("%s uses unsupported color %r; the SVG color vocabulary is closed" % (what, text))


def _svg_number(value, what, lo=-100000.0, hi=100000.0):
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        _refuse("%s carries non-numeric measurement %r" % (what, value))
    if not (lo <= number <= hi):
        _refuse("%s measurement %r is outside bounds" % (what, value))
    return number


# A path's commands and numbers. Every letter is its own token, so a command outside the drawn
# set is SEEN and refused rather than silently dropped (an arc used to vanish and leave its numbers
# to the previous command); a number may carry a sign, a leading or trailing decimal point, and an
# exponent with its own sign (1e+1, 2.5E-3), each read whole.
_SVG_PATH_TOKEN_RX = re.compile(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_SVG_PATH_COMMANDS = "MLHVCZmlhvcz"
# the tokenizer as it was before CURR-HARNESS-V1-AUDIT-FIX-001, read only inside
# pre_audit_fix_composition: it saw only the drawn commands, so any other letter was dropped, and
# it read an exponent only as e or e- (so 1e+1 was read as 1 and 1)
_PRE_AUDIT_FIX_PATH_TOKEN_RX = re.compile(r"[MLHVCZmlhvcz]|-?[\d.]+(?:e-?\d+)?")


def _svg_path_tokens(d, what):
    """The tokens of one path's `d`, refusing any command the translators cannot draw. Inside
    pre_audit_fix_composition, the earlier tokens, refusing nothing; inside
    pre_audit_fix_svg_subset (validation only), the current tokens, refusing nothing."""
    if _PRE_AUDIT_FIX.get():
        return _PRE_AUDIT_FIX_PATH_TOKEN_RX.findall(d)
    tokens = _SVG_PATH_TOKEN_RX.findall(d)
    if _PRE_AUDIT_FIX_SVG_SUBSET.get():
        return tokens
    for tok in tokens:
        if tok.isalpha() and tok not in _SVG_PATH_COMMANDS:
            raise NewlyRefusedSvgFeature(
                "%s <path> uses the path command %r, which this translator cannot draw; only "
                "M, L, H, V, C and Z (and their lowercase relative forms) are drawn, so an arc, "
                "a quadratic curve or a smooth-curve shorthand must be redrawn with those"
                % (what, tok))
    return tokens


def _parse_svg(data, what):
    """Parse + validate one SVG against the closed subset. Returns (width, height, elements)."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("%s is not UTF-8 text" % what)
    # the one URL every valid SVG must carry is its own namespace declaration; exactly that literal
    # is exempt from the raw external-reference scan, and nothing else is
    lowered = text.replace("http://www.w3.org/2000/svg", "").lower()
    for token in _SVG_RAW_FORBIDDEN:
        if token.lower() in lowered:
            _refuse("%s carries forbidden SVG content %r; scripts, styles, entities, links, and "
                    "external references are refused" % (what, token))
    try:
        root = _ET.fromstring(text)
    except _ET.ParseError as exc:
        _refuse("%s is not well-formed XML: %s" % (what, exc))
    if root.tag not in (_SVG_NS + "svg", "svg"):
        _refuse("%s root element is not <svg>" % what)

    def local(tag):
        return tag[len(_SVG_NS):] if tag.startswith(_SVG_NS) else tag

    for element in root.iter():
        if isinstance(element.tag, str) is False:
            _refuse("%s carries a non-element XML node; comments and processing instructions are "
                    "refused" % what)
        name = local(element.tag)
        if name not in _SVG_ELEMENTS:
            _refuse("%s uses SVG element <%s>; the element vocabulary is closed" % (what, name))
        allowed = _SVG_ATTRS[name]
        for attr in element.attrib:
            plain = attr.split("}")[-1]
            if plain not in allowed:
                _refuse("%s element <%s> uses attribute %r; the attribute vocabulary is closed"
                        % (what, name, plain))
        transform = element.attrib.get("transform", "")
        if transform and not re.fullmatch(
                r"\s*(?:translate\(\s*-?[\d.]+(?:[,\s]\s*-?[\d.]+)?\s*\)|"
                r"scale\(\s*-?[\d.]+(?:[,\s]\s*-?[\d.]+)?\s*\))"
                r"(?:\s+(?:translate\(\s*-?[\d.]+(?:[,\s]\s*-?[\d.]+)?\s*\)|"
                r"scale\(\s*-?[\d.]+(?:[,\s]\s*-?[\d.]+)?\s*\)))*\s*", transform):
            _refuse("%s uses unsupported transform %r; translate and scale are the closed forms"
                    % (what, transform))
        if name == "text":
            content = (element.text or "").strip()
            student_text(content, "%s text content" % what, limit=200)
            if list(element):
                _refuse("%s <text> carries child elements; tspan and nested markup are refused" % what)
        if name == "g" and not _earlier_svg_subset():
            # neither translator passes a group's paint down to its children (each child keeps
            # its own fill and stroke defaults), so paint set on a group would silently not appear
            painted = sorted(a for a in ("fill", "stroke", "stroke-width") if a in element.attrib)
            if painted:
                raise NewlyRefusedSvgFeature(
                    "%s sets %s on a <g> group, which this translator does not pass down to the "
                    "shapes inside it; set the paint on each shape instead"
                    % (what, " and ".join(painted)))
        if name == "path":
            _svg_path_tokens(element.attrib.get("d", ""), what)
    view = root.attrib.get("viewBox")
    if view:
        parts = view.replace(",", " ").split()
        if len(parts) != 4:
            _refuse("%s viewBox is malformed" % what)
        min_x, min_y, width, height = (_svg_number(p, "%s viewBox" % what) for p in parts)
        if (min_x != 0 or min_y != 0) and not _earlier_svg_subset():
            # both translators draw from the canvas's top-left corner at 0,0; an origin anywhere
            # else would shift every shape off the page rather than move the view
            raise NewlyRefusedSvgFeature(
                "%s viewBox starts at %s,%s; this translator draws only a viewBox that starts "
                "at 0,0, so move the drawing to start there" % (what, parts[0], parts[1]))
    else:
        width = _svg_number(re.sub(r"(px|pt)$", "", root.attrib.get("width", "")), "%s width" % what)
        height = _svg_number(re.sub(r"(px|pt)$", "", root.attrib.get("height", "")), "%s height" % what)
    if not (20 <= width <= 4000 and 20 <= height <= 4000):
        _refuse("%s canvas %sx%s is outside 20..4000 units" % (what, width, height))
    return width, height, root


def _text_width(text, size):
    return sum(_TIMES_WIDTHS[ord(ch) - 32] for ch in text) * size / 1000.0


class _SvgPdfEmitter:
    """Translate the validated SVG subset into one deterministic single-page PDF."""

    def __init__(self, width, height, what):
        self.w, self.h, self.what = width, height, what
        self.ops = ["1 w", "0 0 0 RG", "0 0 0 rg"]

    def _y(self, y):
        return self.h - y  # SVG y grows downward; PDF y grows upward

    def scale_op(self, sx, sy):
        """An SVG scale(sx, sy), which scales about the SVG origin (the TOP-left corner), as a PDF
        matrix. This emitter writes every point already flipped (y -> h - y), so the scale is
        conjugated by that flip: x -> sx*x and y -> sy*y + h*(1 - sy), which keeps the top edge
        fixed exactly as SVG does. Scaling about the PDF origin (the BOTTOM-left corner), as this
        emitter used to, moved every scaled shape by (sy - 1)*h. A scale(sx, 1) leaves the
        vertical unchanged, so its matrix is the historical one byte for byte. Inside
        pre_audit_fix_composition every scale is the historical matrix."""
        shift = self.h * (1.0 - sy)
        if shift == 0 or _PRE_AUDIT_FIX.get():
            return "%.3f 0 0 %.3f 0 0 cm" % (sx, sy)
        return "%.3f 0 0 %.3f 0 %.3f cm" % (sx, sy, shift)

    def _paint(self, element, closepath):
        fill = element.attrib.get("fill", "black")
        stroke = element.attrib.get("stroke", "none")
        fill_rgb = _svg_color(fill, self.what)
        stroke_rgb = _svg_color(stroke, self.what)
        width = _svg_number(element.attrib.get("stroke-width", "1"), self.what, 0.01, 50)
        if stroke_rgb is not None:
            self.ops.append("%.3f %.3f %.3f RG" % stroke_rgb)
            self.ops.append("%.3f w" % width)
        if fill_rgb is not None:
            self.ops.append("%.3f %.3f %.3f rg" % fill_rgb)
        if fill_rgb is not None and stroke_rgb is not None:
            self.ops.append("b" if closepath else "B")
        elif fill_rgb is not None:
            self.ops.append("f")
        elif stroke_rgb is not None:
            self.ops.append("s" if closepath else "S")
        else:
            self.ops.append("n")

    def emit(self, element, local):
        name = local(element.tag)
        transform = element.attrib.get("transform", "")
        pushed = False
        if transform.strip():
            self.ops.append("q")
            pushed = True
            for kind, args in re.findall(r"(translate|scale)\(([^)]*)\)", transform):
                nums = [float(v) for v in re.split(r"[\s,]+", args.strip()) if v]
                if kind == "translate":
                    tx = nums[0]
                    ty = nums[1] if len(nums) > 1 else 0.0
                    self.ops.append("1 0 0 1 %.3f %.3f cm" % (tx, -ty))
                else:
                    sx = nums[0]
                    sy = nums[1] if len(nums) > 1 else nums[0]
                    self.ops.append(self.scale_op(sx, sy))
        if name == "rect":
            x = _svg_number(element.attrib.get("x", "0"), self.what)
            y = _svg_number(element.attrib.get("y", "0"), self.what)
            w = _svg_number(element.attrib.get("width", "0"), self.what, 0)
            h = _svg_number(element.attrib.get("height", "0"), self.what, 0)
            self.ops.append("%.3f %.3f %.3f %.3f re" % (x, self._y(y) - h, w, h))
            self._paint(element, closepath=False)
        elif name == "line":
            x1 = _svg_number(element.attrib.get("x1", "0"), self.what)
            y1 = _svg_number(element.attrib.get("y1", "0"), self.what)
            x2 = _svg_number(element.attrib.get("x2", "0"), self.what)
            y2 = _svg_number(element.attrib.get("y2", "0"), self.what)
            stroke_rgb = _svg_color(element.attrib.get("stroke", "black"), self.what)
            width = _svg_number(element.attrib.get("stroke-width", "1"), self.what, 0.01, 50)
            if stroke_rgb is not None:
                self.ops.append("%.3f %.3f %.3f RG" % stroke_rgb)
                self.ops.append("%.3f w" % width)
                self.ops.append("%.3f %.3f m %.3f %.3f l S" % (x1, self._y(y1), x2, self._y(y2)))
        elif name in ("circle", "ellipse"):
            cx = _svg_number(element.attrib.get("cx", "0"), self.what)
            cy = _svg_number(element.attrib.get("cy", "0"), self.what)
            if name == "circle":
                rx = ry = _svg_number(element.attrib.get("r", "0"), self.what, 0)
            else:
                rx = _svg_number(element.attrib.get("rx", "0"), self.what, 0)
                ry = _svg_number(element.attrib.get("ry", "0"), self.what, 0)
            k = 0.5523
            cyp = self._y(cy)
            self.ops.append("%.3f %.3f m" % (cx + rx, cyp))
            for x0, y0, x1, y1, x2, y2 in (
                    (cx + rx, cyp + ry * k, cx + rx * k, cyp + ry, cx, cyp + ry),
                    (cx - rx * k, cyp + ry, cx - rx, cyp + ry * k, cx - rx, cyp),
                    (cx - rx, cyp - ry * k, cx - rx * k, cyp - ry, cx, cyp - ry),
                    (cx + rx * k, cyp - ry, cx + rx, cyp - ry * k, cx + rx, cyp)):
                self.ops.append("%.3f %.3f %.3f %.3f %.3f %.3f c" % (x0, y0, x1, y1, x2, y2))
            self._paint(element, closepath=True)
        elif name in ("polyline", "polygon"):
            points = re.split(r"[\s,]+", element.attrib.get("points", "").strip())
            numbers = [_svg_number(p, self.what) for p in points if p]
            if len(numbers) < 4 or len(numbers) % 2:
                _refuse("%s <%s> points are malformed" % (self.what, name))
            pairs = list(zip(numbers[::2], numbers[1::2]))
            self.ops.append("%.3f %.3f m" % (pairs[0][0], self._y(pairs[0][1])))
            for x, y in pairs[1:]:
                self.ops.append("%.3f %.3f l" % (x, self._y(y)))
            if name == "polygon":
                self.ops.append("h")
            self._paint(element, closepath=(name == "polygon"))
        elif name == "path":
            self._path(element)
        elif name == "text":
            x = _svg_number(element.attrib.get("x", "0"), self.what)
            y = _svg_number(element.attrib.get("y", "0"), self.what)
            size = _svg_number(element.attrib.get("font-size", "10"), self.what, 4, 40)
            anchor = element.attrib.get("text-anchor", "start")
            if anchor not in ("start", "middle", "end"):
                _refuse("%s text-anchor %r is unsupported" % (self.what, anchor))
            content = (element.text or "").strip()
            for src, dst in TYPOGRAPHY_MAP.items():
                content = content.replace(src, dst)
            shift = {"start": 0.0, "middle": 0.5, "end": 1.0}[anchor] * _text_width(content, size)
            fill_rgb = _svg_color(element.attrib.get("fill", "black"), self.what) or (0, 0, 0)
            escaped = content.replace("\\", "").replace("(", r"\(").replace(")", r"\)")
            self.ops.append("BT /F1 %.3f Tf %.3f %.3f %.3f rg %.3f %.3f Td (%s) Tj ET"
                            % (size, *fill_rgb, x - shift, self._y(y), escaped))
        if pushed:
            self.ops.append("Q")

    def _path(self, element):
        d = element.attrib.get("d", "").strip()
        tokens = _svg_path_tokens(d, self.what)
        if not tokens:
            _refuse("%s <path> d is empty" % self.what)
        pos = 0
        x = y = sx = sy = 0.0
        drawn = False

        def take_numbers(count):
            nonlocal pos
            if pos + count > len(tokens):
                _refuse("%s <path> d ends mid-command" % self.what)
            values = []
            for _ in range(count):
                values.append(_svg_number(tokens[pos], "%s <path>" % self.what))
                pos += 1
            return values

        command = None
        while pos < len(tokens):
            tok = tokens[pos]
            if re.fullmatch(r"[MLHVCZmlhvcz]", tok):
                command = tok
                pos += 1
                if command in "Zz":
                    self.ops.append("h")
                    x, y = sx, sy
                    continue
            if command is None:
                _refuse("%s <path> d does not start with a command" % self.what)
            rel = command.islower()
            op = command.upper()
            if op == "M":
                nx, ny = take_numbers(2)
                x, y = (x + nx, y + ny) if rel else (nx, ny)
                sx, sy = x, y
                self.ops.append("%.3f %.3f m" % (x, self._y(y)))
                command = "l" if rel else "L"
            elif op == "L":
                nx, ny = take_numbers(2)
                x, y = (x + nx, y + ny) if rel else (nx, ny)
                self.ops.append("%.3f %.3f l" % (x, self._y(y)))
                drawn = True
            elif op == "H":
                (nx,) = take_numbers(1)
                x = x + nx if rel else nx
                self.ops.append("%.3f %.3f l" % (x, self._y(y)))
                drawn = True
            elif op == "V":
                (ny,) = take_numbers(1)
                y = y + ny if rel else ny
                self.ops.append("%.3f %.3f l" % (x, self._y(y)))
                drawn = True
            elif op == "C":
                x1, y1, x2, y2, nx, ny = take_numbers(6)
                if rel:
                    x1, y1, x2, y2, nx, ny = x + x1, y + y1, x + x2, y + y2, x + nx, y + ny
                self.ops.append("%.3f %.3f %.3f %.3f %.3f %.3f c"
                                % (x1, self._y(y1), x2, self._y(y2), nx, self._y(ny)))
                x, y = nx, ny
                drawn = True
            else:
                _refuse("%s <path> uses unsupported command %r" % (self.what, command))
        if drawn or True:
            self._paint(element, closepath=False)


class _SvgTikzEmitter:
    """Translate the SAME validated SVG subset into a deterministic TikZ picture body.

    WHY THIS EXISTS. The PDF emitter above draws text with the base-14 `/Times-Roman` font and
    embeds no font programme, because it deliberately reads no font file (see `_TIMES_WIDTHS`).
    That is the direct cause of the unembedded-font finding: xdvipdfmx merges the figure's
    resources verbatim, so the unembedded reference survives into the assessment PDF.

    Under the semantic renderer the figure is instead drawn by the SAME LuaLaTeX run that sets
    the document, so its text is set in the DOCUMENT's own font and is embedded and subsetted by
    the engine like any other text. Nothing is outlined, no font is substituted, no external
    converter runs, and no shell escape is used.

    The legacy PDF emitter is untouched and keeps producing its exact historical bytes."""

    def __init__(self, width, height, what):
        self.w, self.h, self.what = width, height, what
        self.body = []

    @staticmethod
    def _gray(rgb):
        # the subset is monochrome-only (see _svg_color), so one channel is the whole colour
        return "black!%d" % int(round((1.0 - rgb[0]) * 100))

    def _style(self, element, default_fill="black", default_stroke="none"):
        fill = _svg_color(element.attrib.get("fill", default_fill), self.what)
        stroke = _svg_color(element.attrib.get("stroke", default_stroke), self.what)
        width = _svg_number(element.attrib.get("stroke-width", "1"), self.what, 0.01, 50)
        parts = []
        if fill is not None:
            parts.append("fill=%s" % self._gray(fill))
        if stroke is not None:
            parts.append("draw=%s" % self._gray(stroke))
            parts.append("line width=%.3fpt" % width)
        return "[%s]" % ",".join(parts) if parts else "[draw=none,fill=none]"

    def emit(self, element, local):
        name = local(element.tag)
        transform = element.attrib.get("transform", "")
        scoped = bool(transform.strip())
        if scoped:
            self.body.append(r"\begin{scope}%s" % self._transform(transform))
        if name == "rect":
            x = _svg_number(element.attrib.get("x", "0"), self.what)
            y = _svg_number(element.attrib.get("y", "0"), self.what)
            w = _svg_number(element.attrib.get("width", "0"), self.what, 0)
            h = _svg_number(element.attrib.get("height", "0"), self.what, 0)
            self.body.append(r"\path%s (%.3f,%.3f) rectangle (%.3f,%.3f);"
                             % (self._style(element), x, y, x + w, y + h))
        elif name == "line":
            x1 = _svg_number(element.attrib.get("x1", "0"), self.what)
            y1 = _svg_number(element.attrib.get("y1", "0"), self.what)
            x2 = _svg_number(element.attrib.get("x2", "0"), self.what)
            y2 = _svg_number(element.attrib.get("y2", "0"), self.what)
            self.body.append(r"\path%s (%.3f,%.3f) -- (%.3f,%.3f);"
                             % (self._style(element, default_fill="none",
                                            default_stroke="black"), x1, y1, x2, y2))
        elif name in ("circle", "ellipse"):
            cx = _svg_number(element.attrib.get("cx", "0"), self.what)
            cy = _svg_number(element.attrib.get("cy", "0"), self.what)
            if name == "circle":
                rx = ry = _svg_number(element.attrib.get("r", "0"), self.what, 0)
            else:
                rx = _svg_number(element.attrib.get("rx", "0"), self.what, 0)
                ry = _svg_number(element.attrib.get("ry", "0"), self.what, 0)
            self.body.append(r"\path%s (%.3f,%.3f) ellipse (%.3f and %.3f);"
                             % (self._style(element), cx, cy, rx, ry))
        elif name in ("polyline", "polygon"):
            points = re.split(r"[\s,]+", element.attrib.get("points", "").strip())
            numbers = [_svg_number(p, self.what) for p in points if p]
            if len(numbers) < 4 or len(numbers) % 2:
                _refuse("%s <%s> points are malformed" % (self.what, name))
            pairs = list(zip(numbers[::2], numbers[1::2]))
            path = " -- ".join("(%.3f,%.3f)" % (x, y) for x, y in pairs)
            if name == "polygon":
                path += " -- cycle"
            self.body.append(r"\path%s %s;" % (self._style(element), path))
        elif name == "path":
            self.body.append(r"\path%s %s;" % (self._style(element), self._path(element)))
        elif name == "text":
            x = _svg_number(element.attrib.get("x", "0"), self.what)
            y = _svg_number(element.attrib.get("y", "0"), self.what)
            size = _svg_number(element.attrib.get("font-size", "10"), self.what, 4, 40)
            anchor = element.attrib.get("text-anchor", "start")
            if anchor not in ("start", "middle", "end"):
                _refuse("%s text-anchor %r is unsupported" % (self.what, anchor))
            content = student_text((element.text or "").strip(), "%s text content" % self.what,
                                   limit=200)
            place = {"start": "base west", "middle": "base", "end": "base east"}[anchor]
            self.body.append(r"\node[anchor=%s,inner sep=0pt,text=%s,"
                             r"font=\fontsize{%.3f}{%.3f}\selectfont] at (%.3f,%.3f) {%s};"
                             % (place,
                                self._gray(_svg_color(element.attrib.get("fill", "black"),
                                                      self.what) or (0, 0, 0)),
                                size, size * 1.2, x, y, tex_text(content)))
        if scoped:
            self.body.append(r"\end{scope}")

    def _transform(self, transform):
        parts = []
        for kind, args in re.findall(r"(translate|scale)\(([^)]*)\)", transform):
            nums = [float(v) for v in re.split(r"[\s,]+", args.strip()) if v]
            if kind == "translate":
                parts.append("shift={(%.3f,%.3f)}" % (nums[0], nums[1] if len(nums) > 1 else 0.0))
            else:
                sx = nums[0]
                sy = nums[1] if len(nums) > 1 else nums[0]
                parts.append("xscale=%.3f,yscale=%.3f" % (sx, sy))
        return "[%s]" % ",".join(parts) if parts else ""

    def _path(self, element):
        d = element.attrib.get("d", "").strip()
        tokens = _svg_path_tokens(d, self.what)
        if not tokens:
            _refuse("%s <path> d is empty" % self.what)
        pos = 0
        x = y = sx = sy = 0.0
        out = []

        def take(count):
            nonlocal pos
            if pos + count > len(tokens):
                _refuse("%s <path> d ends mid-command" % self.what)
            values = []
            for _ in range(count):
                values.append(_svg_number(tokens[pos], "%s <path>" % self.what))
                pos += 1
            return values

        command = None
        while pos < len(tokens):
            tok = tokens[pos]
            if re.fullmatch(r"[MLHVCZmlhvcz]", tok):
                command = tok
                pos += 1
                if command in "Zz":
                    out.append("-- cycle")
                    x, y = sx, sy
                    continue
            if command is None:
                _refuse("%s <path> d does not start with a command" % self.what)
            rel = command.islower()
            op = command.upper()
            if op == "M":
                nx, ny = take(2)
                x, y = (x + nx, y + ny) if rel else (nx, ny)
                sx, sy = x, y
                out.append("(%.3f,%.3f)" % (x, y))
                command = "l" if rel else "L"
            elif op == "L":
                nx, ny = take(2)
                x, y = (x + nx, y + ny) if rel else (nx, ny)
                out.append("-- (%.3f,%.3f)" % (x, y))
            elif op == "H":
                (nx,) = take(1)
                x = x + nx if rel else nx
                out.append("-- (%.3f,%.3f)" % (x, y))
            elif op == "V":
                (ny,) = take(1)
                y = y + ny if rel else ny
                out.append("-- (%.3f,%.3f)" % (x, y))
            elif op == "C":
                x1, y1, x2, y2, nx, ny = take(6)
                if rel:
                    x1, y1, x2, y2, nx, ny = x + x1, y + y1, x + x2, y + y2, x + nx, y + ny
                out.append(".. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f)"
                           % (x1, y1, x2, y2, nx, ny))
                x, y = nx, ny
            else:
                _refuse("%s <path> uses unsupported command %r" % (self.what, command))
        return " ".join(out)


def svg_to_tikz_bytes(data, what):
    """Deterministically translate one validated SVG-subset figure into a TikZ picture fragment.

    Returns UTF-8 bytes staged beside the draft as `figures/fig-NNN.tex` and `\\input` by the
    composed document. The SVG's own y axis grows downward, which the picture reproduces with
    `y=-1pt` rather than by rewriting every coordinate."""
    width, height, root = _parse_svg(data, what)

    def local(tag):
        return tag[len(_SVG_NS):] if tag.startswith(_SVG_NS) else tag

    emitter = _SvgTikzEmitter(width, height, what)

    def walk(element):
        name = local(element.tag)
        if name in ("g", "svg"):
            transform = element.attrib.get("transform", "")
            scoped = bool(transform.strip())
            if scoped:
                emitter.body.append(r"\begin{scope}%s" % emitter._transform(transform))
            for child in element:
                walk(child)
            if scoped:
                emitter.body.append(r"\end{scope}")
        else:
            emitter.emit(element, local)

    walk(root)
    lines = [r"% kernel-generated from one validated SVG-subset figure; do not hand-edit",
             r"\begin{tikzpicture}[x=1pt,y=-1pt,line join=miter]",
             r"\useasboundingbox (0,0) rectangle (%.3f,%.3f);" % (width, height)]
    lines.extend(emitter.body)
    lines.append(r"\end{tikzpicture}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def svg_to_pdf_bytes(data, what):
    """Deterministically translate one validated SVG-subset figure into single-page PDF bytes."""
    width, height, root = _parse_svg(data, what)

    def local(tag):
        return tag[len(_SVG_NS):] if tag.startswith(_SVG_NS) else tag

    emitter = _SvgPdfEmitter(width, height, what)

    def walk(element):
        name = local(element.tag)
        if name == "g":
            transform = element.attrib.get("transform", "")
            if transform.strip():
                emitter.ops.append("q")
                for kind, args in re.findall(r"(translate|scale)\(([^)]*)\)", transform):
                    nums = [float(v) for v in re.split(r"[\s,]+", args.strip()) if v]
                    if kind == "translate":
                        emitter.ops.append("1 0 0 1 %.3f %.3f cm"
                                           % (nums[0], -(nums[1] if len(nums) > 1 else 0.0)))
                    else:
                        sx = nums[0]
                        sy = nums[1] if len(nums) > 1 else nums[0]
                        emitter.ops.append(emitter.scale_op(sx, sy))
            for child in element:
                walk(child)
            if transform.strip():
                emitter.ops.append("Q")
        elif name == "svg":
            for child in element:
                walk(child)
        else:
            emitter.emit(element, local)

    walk(root)
    stream = ("\n".join(emitter.ops)).encode("ascii")
    stream = zlib.compress(stream, 9)
    objects = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.3f %.3f] /Contents 4 0 R "
                    "/Resources << /Font << /F1 5 0 R >> >> >>" % (width, height)).encode("ascii"))
    objects.append(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(stream) + stream
                   + b"\nendstream")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += ("%d 0 obj\n" % n).encode("ascii") + body + b"\nendobj\n"
    xref_at = len(out)
    out += ("xref\n0 %d\n" % (len(objects) + 1)).encode("ascii")
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += ("%010d 00000 n \n" % offset).encode("ascii")
    out += ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
            % (len(objects) + 1, xref_at)).encode("ascii")
    return bytes(out)
