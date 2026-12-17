"""The second edition's calm layout (0.2.0): its stylesheet, word wrapping, and the causal diagram's
geometry, routing check and label placement.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import _weekly_teaching_guide_format as tfmt

from _gch.guide.common import _refuse


# ---------------------------------------------------------------------------------------------------
# THE SECOND EDITION'S CALM LAYOUT (0.2.0) — a composition of its own beside the first edition's
# ---------------------------------------------------------------------------------------------------

def _css_string(text):
    """A CSS string literal's contents: one line, with its quote and backslash escaped."""
    return " ".join(str(text or "").split()).replace("\\", "\\\\").replace('"', '\\"')


def _teaching_stylesheet_v2(print_profile, header_left, header_right):
    """The calm layout's print stylesheet, built ENTIRELY from the pinned print profile's tokens: one
    column at the first format's body size; the week map as one table on the first page; a running
    header on every page after the first and "Page X of Y" on every page, from the renderer's own page
    margins (no script); full borders on the board and the worked example only, light rules
    elsewhere; a worked example, an extra problem, and an objective's opening kept whole; and width
    guards so no line can push past the margin. Fixed table layout is used ONLY for the two fixed-schema
    tables with explicit column widths (the week map and the extra-problem chooser); an author's data
    and step tables keep the automatic layout, so a narrow number column cannot take space from a wide
    text column."""
    layout = tfmt.calm_layout_of(print_profile)
    if layout is None:
        _refuse("the teaching format's second edition composes only under a print profile that "
                "declares the calm layout — the two halves of the second edition are a pair")
    page = print_profile.get("page") or {}
    pal = print_profile.get("palette") or {}
    neutrals = pal.get("neutrals") or {}
    accent = (pal.get("accent") or {}).get("value") or ""
    ty = print_profile.get("typography") or {}
    missing = [k for k in ("paper", "stone_50", "stone_100", "stone_200", "stone_300", "stone_700",
                           "stone_900", "muted", "rule_strong", "wash") if not neutrals.get(k)]
    if missing or not accent:
        _refuse("the pinned print profile does not carry the closed palette this composer emits "
                "(missing %s)" % (missing + ([] if accent else ["accent"])))
    need = ("body_pt", "visual_label_pt", "visual_value_pt", "visual_title_pt", "visual_lead_pt",
            "chrome_pt", "footer_pt", "caption_pt", "heading_h1_pt", "heading_h2_pt",
            "heading_h3_pt")
    absent = [k for k in need if not isinstance(ty.get(k), (int, float))]
    if absent:
        _refuse("the pinned print profile does not carry the typography tokens this composer emits "
                "(missing %s)" % absent)
    return """
:root{
  --paper:%(paper)s; --s50:%(s50)s; --s100:%(s100)s; --s200:%(s200)s; --s300:%(s300)s;
  --s700:%(s700)s; --s900:%(s900)s; --muted:%(muted)s; --accent:%(accent)s;
  --rule-strong:%(rule_strong)s; --wash:%(wash)s;
}
*{box-sizing:border-box}
@page{size:%(size)s; margin:%(mv).2fin %(mh).2fin;
  @top-left{content:"%(hleft)s";font-family:system-ui,"Segoe UI",Arial,sans-serif;
    font-size:%(chrome).2fpt;color:%(muted)s;vertical-align:bottom;padding-bottom:.1in}
  @top-right{content:"%(hright)s";font-family:system-ui,"Segoe UI",Arial,sans-serif;
    font-size:%(chrome).2fpt;color:%(muted)s;vertical-align:bottom;padding-bottom:.1in}
  @bottom-right{content:"Page " counter(page) " of " counter(pages);
    font-family:system-ui,"Segoe UI",Arial,sans-serif;font-size:%(chrome).2fpt;color:%(muted)s;
    vertical-align:top;padding-top:.1in}
}
@page :first{@top-left{content:none} @top-right{content:none}}
html,body{background:var(--paper)}
body{margin:0;padding:0;color:var(--s700);
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  font-size:%(body).2fpt;line-height:%(lh).2f}
/* WIDTH GUARDS: nothing is wider than the column, prose breaks a long word rather than escape the
   margin, and a grid's children may shrink below their content */
section,div,figure,table{max-width:100%%}
p,li,h1,h2,h3,figcaption,.board{overflow-wrap:anywhere}
.pair > div{min-width:0}
h1,h2,h3{color:var(--s900);font-weight:600;line-height:1.22;break-after:avoid;page-break-after:avoid}
h1{font-size:%(h1).2fpt;margin:0 0 .04in}
h2{font-size:%(h2).2fpt;margin:.13in 0 .045in}
h3{font-size:%(h3).2fpt;margin:.08in 0 .035in}
p{margin:0 0 .055in}
ul{list-style:none;margin:0 0 .06in;padding-left:.17in}
ul > li{position:relative}
ul > li::before{content:"-";position:absolute;left:-.13in;color:var(--muted)}
ol{margin:0 0 .06in;padding-left:.25in}
li{margin-bottom:.025in}
strong,b{color:var(--s900);font-weight:600}
.pgid{display:flex;justify-content:space-between;gap:.2in;align-items:baseline;
  font-size:%(chrome).2fpt;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);
  border-bottom:1px solid var(--s200);padding-bottom:.03in;margin-bottom:.08in}
.pgid > span{min-width:0}
.pgid.kick{justify-content:flex-end}
.pgid .r{color:var(--accent);font-weight:700}
.sub{margin:0 0 .06in;color:var(--muted)}
.review{margin:.02in 0 .1in;padding:.04in .1in;border-left:3px solid var(--accent);
  background:var(--s50);font-weight:600;color:var(--s900)}
.lead{color:var(--muted);margin:0 0 .05in}
/* THE WEEK MAP: one fixed-schema table with explicit column widths, on the first page */
.wmap h2{margin-top:.04in}
table.wmt{width:100%%;table-layout:fixed;border-collapse:collapse;margin:.02in 0 .08in}
table.wmt col.c-n{width:5%%} table.wmt col.c-o{width:31%%} table.wmt col.c-w{width:31%%}
table.wmt col.c-q{width:17%%} table.wmt col.c-s{width:16%%}
table.wmt th,table.wmt td{text-align:left;vertical-align:top;padding:.03in .05in;
  border-bottom:1px solid var(--s200);overflow-wrap:anywhere}
table.wmt thead th{color:var(--s900);font-weight:600;border-bottom:1pt solid var(--rule-strong)}
table.wmt td.n{font-weight:700;color:var(--s900)}
table.wmt .wm-l{color:var(--muted)}
table.wmt tr{break-inside:avoid;page-break-inside:avoid}
/* AN AUTHOR'S DATA AND STEP TABLES: automatic layout, full width, cells wrap at word boundaries */
table.dt{width:100%%;max-width:100%%;table-layout:auto;border-collapse:collapse;margin:.03in 0 .07in}
table.dt th,table.dt td{text-align:left;vertical-align:top;padding:.025in .06in;
  border-bottom:1px solid var(--s200);white-space:normal;overflow-wrap:break-word}
table.dt thead th{color:var(--s900);font-weight:600;border-bottom:1pt solid var(--rule-strong)}
tr{break-inside:avoid;page-break-inside:avoid}
/* THE OBJECTIVES: each opens on its heading and what students leave with, kept together */
.obj{margin-top:.24in;padding-top:.08in;border-top:1.5pt solid var(--s300)}
.obj-head{break-inside:avoid;page-break-inside:avoid}
.obj-head > h1{margin:0 0 .06in}
.take,.warm{margin:0 0 .08in;padding:.01in 0 .01in .12in;border-left:2px solid var(--s300)}
.take h2,.warm h2{margin-top:.02in}
.blk{margin:0 0 .08in}
.keep{break-inside:avoid;page-break-inside:avoid}
/* FULL BORDERS: the board and the worked example only */
.board{margin:.03in 0 .09in;padding:.05in .1in;border:1px solid var(--s300);background:var(--s50);
  color:var(--s900);break-inside:avoid;page-break-inside:avoid}
.board p{margin:0 0 .03in;color:var(--s900)}
.board p:last-child{margin-bottom:0}
.ex{margin:.07in 0 .11in;padding:.06in .12in .03in;border:1px solid var(--s300);%(ex_break)s}
.ex-open,.ex .end{break-inside:avoid;page-break-inside:avoid}
.ex .step{break-inside:avoid;page-break-inside:avoid}
.ex-lead{break-after:avoid;page-break-after:avoid}
.ex h3{margin:0}
.ex .set{margin:0 0 .05in;color:var(--muted)}
.ex .wb{margin:.02in 0 .07in;padding:.04in .09in;background:var(--s50);color:var(--s900)}
.ex .wb p{margin:0 0 .03in}
.ex .wb p:last-child{margin-bottom:0}
.step{margin:0 0 .05in}
.ex .end{margin:.05in 0 .03in;padding-top:.04in;border-top:1px solid var(--s200)}
.ex .end p{margin:0 0 .035in}
.ask{margin:.02in 0 .07in;padding:.01in 0 .01in .1in;border-left:2px solid var(--accent)}
.ask-l{margin:0 0 .02in;font-weight:700;color:var(--s900)}
.ask-q{margin:0 0 .01in;color:var(--s900)}
.ask-a{margin:0 0 .04in}
.ask-a:last-child{margin-bottom:0}
/* CONFUSIONS AND THE QUICK CHECK, side by side with a divider */
.pair{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:.06in 0 .08in;
  break-inside:avoid;page-break-inside:avoid}
.pair > div{padding:0 .14in 0 0}
.pair > div + div{border-left:1px solid var(--s300);padding:0 0 0 .14in}
.pair h2{margin-top:.02in}
.qc .board{margin-bottom:.05in}
.stop{margin:.06in 0 .09in;padding:.03in 0 0;border-top:1px dashed var(--s300);color:var(--s900);
  break-before:avoid;page-break-before:avoid}
.stop b{color:var(--accent)}
/* THE EXTRA PROBLEMS: a new page; a fixed-schema chooser; each problem kept whole */
.xp{break-before:page;page-break-before:always}
.app-note{margin:0 0 .09in;padding:.01in 0 .01in .1in;border-left:2px solid var(--s300)}
table.ch{width:100%%;table-layout:fixed;border-collapse:collapse;margin:.02in 0 .12in}
table.ch col.c-id{width:7%%} table.ch col.c-set{width:41%%} table.ch col.c-task{width:15%%}
table.ch col.c-lvl{width:13%%} table.ch col.c-obj{width:24%%}
table.ch th,table.ch td{text-align:left;vertical-align:top;padding:.025in .05in;
  border-bottom:1px solid var(--s200);overflow-wrap:anywhere}
table.ch thead th{color:var(--s900);font-weight:600;border-bottom:1pt solid var(--rule-strong)}
.prob{margin:0 0 .12in;padding-top:.06in;border-top:1px solid var(--s300);
  break-inside:avoid;page-break-inside:avoid}
.prob h3{margin:0 0 .02in}
.meta{margin:0 0 .04in;color:var(--muted)}
.prompt{margin:.02in 0 .06in;padding:.03in .1in;border-left:2px solid var(--s300);background:var(--s50)}
.prompt p{margin:0 0 .035in}
.prompt p:last-child{margin-bottom:0}
.parts{margin:.0in 0 .06in;padding-left:.0in}
.parts li::before{content:none}
.parts li{margin-bottom:.03in}
.data{margin:0 0 .06in;color:var(--muted)}
.sol p{margin:0 0 .04in}
.sol .parts{margin-bottom:.04in}
/* THE PRINT-NATIVE PRIMITIVES: every label real text at a governed size */
figure{margin:.06in 0;padding:0;break-inside:avoid;page-break-inside:avoid}
figcaption{margin-top:.03in;padding-left:.06in;border-left:2px solid var(--s200);
  font-size:%(caption).2fpt;color:var(--muted)}
svg.cd{display:block;width:100%%;height:auto}
svg.cd text{font-family:system-ui,"Segoe UI",Arial,sans-serif}
.cd-key{color:var(--muted)}
.arc{display:grid;align-items:stretch;gap:.06in}
.arc > div{min-width:0}
.arc-card{border:1px solid var(--s300);padding:.05in .07in;background:var(--paper)}
.arc-day{display:block;font-size:%(vlabel).2fpt;font-weight:700;letter-spacing:.09em;
  text-transform:uppercase;color:var(--accent)}
.arc-role{display:block;font-size:%(vlabel).2fpt;font-weight:700;color:var(--s900);margin-top:.01in}
.arc-q{margin:.03in 0;font-size:%(vlead).2fpt;color:var(--s900)}
.arc-sub{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.arc-sep{align-self:center;font-size:%(vtitle).2fpt;color:var(--accent);font-weight:700;line-height:1}
.arc-strip{margin-top:.06in;border:1px solid var(--s300);padding:.04in .07in;
  font-size:%(vvalue).2fpt;color:var(--s900);text-align:center}
table.anat{width:100%%;border-collapse:collapse;font-size:%(vvalue).2fpt}
table.anat th,table.anat td{border:1px solid var(--s300);padding:.02in .05in;white-space:normal;
  overflow-wrap:break-word}
table.anat thead th{background:var(--wash);font-weight:600;font-size:%(vlabel).2fpt}
table.anat tr.casemark td,table.anat tr.casemark th{border-top:1.5pt solid var(--accent);
  border-bottom:1.5pt solid var(--accent)}
table.anat td.valmark{box-shadow:inset 0 0 0 1.5pt var(--accent);font-weight:700}
.tagcol{font-size:%(vlabel).2fpt;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);
  font-weight:700}
table.anat:not(:has(tr.casemark)) thead th:last-child,
table.anat:not(:has(tr.casemark)) td.tagcol{display:none}
.anat-key{margin:.04in 0 0;padding:0;list-style:none;font-size:%(vlabel).2fpt;color:var(--s900)}
.anat-key li{margin:0 0 .015in}
.anat-key li::before{content:none}
.anat-key b{color:var(--accent);font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  margin-right:.3em}
.vgrid{display:grid;grid-template-columns:1fr 1fr;gap:.06in}
.vgrid > div{min-width:0}
.vcard{border:1px solid var(--s300);padding:.05in .065in;background:var(--paper)}
.vfam{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--muted);font-weight:700}
.vtype{display:block;font-size:%(vtitle).2fpt;font-weight:700;color:var(--s900);margin:.005in 0 .015in}
.vcue{margin:0 0 .015in;font-size:%(vvalue).2fpt;color:var(--s900)}
.vex{margin:0;font-size:%(vvalue).2fpt;color:var(--muted)}
.spread{border:1px solid var(--s300);padding:.05in .07in .04in;background:var(--paper)}
.sp-head{display:flex;justify-content:space-between;gap:.5rem;font-size:%(vvalue).2fpt;
  margin-bottom:.015in}
.sp-head > span{min-width:0}
.sp-name{font-weight:700;color:var(--s900)}
.sp-stat{color:var(--muted)}
.sp-track{position:relative;height:.38in;border-bottom:1px solid var(--s300)}
.sp-dot{position:absolute;width:.08in;height:.08in;margin-left:-.04in;border-radius:50%%;
  background:var(--s900)}
.sp-mean{position:absolute;top:0;bottom:0;width:0;border-left:1.5pt dashed var(--accent)}
.sp-meanlbl{position:absolute;top:0;font-size:%(vlabel).2fpt;font-weight:700;color:var(--accent);
  white-space:nowrap;transform:translateX(.05in)}
.sp-axis{position:relative;height:.2in;font-size:%(vlabel).2fpt;color:var(--muted)}
.sp-tick{position:absolute;transform:translateX(-50%%)}
.sp-tick.t-first{transform:none}
.sp-tick.t-last{transform:translateX(-100%%)}
.sp-vals{margin:.03in 0 0;font-size:%(vvalue).2fpt;color:var(--s900)}
.ladder{display:grid;gap:.04in}
.rung{border:1px solid var(--s300);border-left:2.5pt solid var(--accent);padding:.04in .065in;
  background:var(--paper)}
.rung-n{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--accent);font-weight:700}
.rung-t{margin:.006in 0 .015in;font-size:%(vlead).2fpt;color:var(--s900)}
.rung-note{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.rung-arrow{text-align:center;font-size:%(vtitle).2fpt;color:var(--accent);line-height:.6;
  margin:-.01in 0}
/* THE OPTIONAL TRAILING NOTES SHEET, in place of the notes boxes */
.notes-sheet{break-before:page;page-break-before:always}
.notes-sheet .lbl{display:block;font-size:%(chrome).2fpt;letter-spacing:.09em;text-transform:uppercase;
  color:var(--s900);font-weight:700;margin-bottom:.06in}
.rule{height:.3in;border-bottom:1px solid var(--s300)}
.foot{margin-top:.14in;padding-top:.06in;border-top:1px solid var(--s200);
  font-size:%(footer).2fpt;color:var(--muted);break-inside:avoid;page-break-inside:avoid;
  break-before:avoid;page-break-before:avoid}
""" % {
        "paper": neutrals.get("paper"),
        "s50": neutrals.get("stone_50"),
        "s100": neutrals.get("stone_100"),
        "s200": neutrals.get("stone_200"),
        "s300": neutrals.get("stone_300"),
        "s700": neutrals.get("stone_700"),
        "s900": neutrals.get("stone_900"),
        "muted": neutrals.get("muted"),
        "rule_strong": neutrals.get("rule_strong"),
        "wash": neutrals.get("wash"),
        "accent": accent,
        "size": page.get("size", "letter"),
        "mv": float(page.get("margin_vertical_in", 0.6)),
        "mh": float(page.get("margin_horizontal_in", 0.62)),
        # (2026-12-09) a worked example may continue on the next page between two of its steps, its
        # opening kept with its first step and each step kept whole; otherwise it is kept whole
        "ex_break": ("-webkit-box-decoration-break:clone;box-decoration-break:clone"
                     if layout.get("examples_break_between_steps") is True
                     else "break-inside:avoid;page-break-inside:avoid"),
        "hleft": _css_string(header_left),
        "hright": _css_string(header_right),
        "body": float(ty.get("body_pt")),
        "lh": float(layout.get("body_line_height")),
        "chrome": float(ty.get("chrome_pt")),
        "footer": float(ty.get("footer_pt")),
        "caption": float(ty.get("caption_pt")),
        "vlabel": float(ty.get("visual_label_pt")),
        "vvalue": float(ty.get("visual_value_pt")),
        "vtitle": float(ty.get("visual_title_pt")),
        "vlead": float(ty.get("visual_lead_pt")),
        "h1": float(ty.get("heading_h1_pt")),
        "h2": float(ty.get("heading_h2_pt")),
        "h3": float(ty.get("heading_h3_pt")),
    }


def _wrap_words(text, width):
    """Greedy word wrap to at most `width` characters a line (a longer word stands alone)."""
    lines, line = [], ""
    for word in str(text or "").split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word) if line else word
    if line:
        lines.append(line)
    return lines or [""]


# the causal diagram's drawing, in SVG user units (one unit is one CSS pixel at full column width)
_CD_WIDTH = 680.0
_CD_GAP = 46.0
_CD_VGAP = 16.0
_CD_PAD = 7.0
_CD_LANE = 10.0      # the spacing of the lanes a column-skipping arrow runs along, above or below
_CD_SPREAD = 14.0    # the spacing of two arrows that leave or enter one side of one box
_CD_CHANNEL = 5.0    # the spacing of two arrows that run up or down one gap between columns
_CD_HEAD_LEN = 8.0      # an arrowhead's length along its arrow, in diagram units
_CD_HEAD_HALF = 3.8     # and half its width


def _causal_layout(payload, font, line_h, gap=_CD_GAP, lane_step=_CD_LANE):
    """THE CAUSAL DIAGRAM'S GEOMETRY (0.2.0; routing 2026-12-09). Boxes stand in columns by the longest
    path from a box no arrow enters, a column's boxes stacked and centred. An arrow between adjacent
    columns is one straight segment across the gap between them. An arrow that skips a column runs
    ORTHOGONALLY along a lane above or below every box: it leaves its source by the top or bottom
    when no box of the source's column stands in the way, otherwise by the source's side into the gap
    beside it, and enters its target the same way. The lane side is the one with fewer such detours
    (above on a tie). So no arrow is drawn through a box: before the 2026-12-09 routing, an arrow from
    the lower of two stacked first-column boxes arced up through the box above it, and read as an
    arrow from that box (Week 6 proof B, page 15). Returns None for a cycle, else {"width",
    "height", "box_w", "box_h", "boxes": {id: (x, y, w, h)}, "wrapped": {id: [lines]}, "routes":
    [(edge, [(x, y), ...], (mid_x, mid_y))]}, the routes in the arrows' recorded order.

    `gap` (the space between two columns) and `lane_step` (the spacing of the lanes a column-skipping arrow runs
    along) default to the revision 1 constants, which reproduce the revision 1 geometry exactly; composer
    revision 2 widens them where an arrow's label needs the room (`_causal_label_room`)."""
    layers = tfmt.causal_layers(payload)
    if layers is None:
        return None
    nodes = [n for n in (payload.get("nodes") or []) if isinstance(n, dict)]
    edges = [e for e in (payload.get("edges") or []) if isinstance(e, dict)]
    n_layers = max(layers.values()) + 1
    box_w = (_CD_WIDTH - (n_layers - 1) * gap) / n_layers
    chars = max(8, int((box_w - 2 * _CD_PAD) / (font * 0.56)))
    wrapped = {n["node_id"]: _wrap_words(n.get("label"), chars) for n in nodes}
    box_h = max(len(v) for v in wrapped.values()) * line_h + 2 * _CD_PAD
    columns = {}
    for n in nodes:
        columns.setdefault(layers[n["node_id"]], []).append(n["node_id"])
    tallest = max(len(v) for v in columns.values())
    stack_h = tallest * box_h + (tallest - 1) * _CD_VGAP

    def blocked(nid, side):
        col = columns[layers[nid]]
        return col.index(nid) > 0 if side == "up" else col.index(nid) < len(col) - 1

    skips = [e for e in edges if layers[e["to"]] - layers[e["from"]] > 1]
    side_of = {}
    for e in skips:
        detours = {s: int(blocked(e["from"], s)) + int(blocked(e["to"], s)) for s in ("up", "down")}
        side_of[id(e)] = "up" if detours["up"] <= detours["down"] else "down"
    lane_of = {}
    for s in ("up", "down"):
        mine = [e for e in skips if side_of[id(e)] == s]
        # the shorter arrows take the lanes nearer the boxes, so nested arrows never cross
        mine.sort(key=lambda e: (layers[e["to"]] - layers[e["from"]], skips.index(e)))
        for i, e in enumerate(mine):
            lane_of[id(e)] = i
    n_up = sum(1 for e in skips if side_of[id(e)] == "up")
    n_down = len(skips) - n_up
    top = (10.0 + lane_step * n_up) if n_up else 4.0
    pos = {}
    for col, ids in columns.items():
        own = len(ids) * box_h + (len(ids) - 1) * _CD_VGAP
        y0 = top + (stack_h - own) / 2.0
        for i, nid in enumerate(ids):
            pos[nid] = (col * (box_w + gap), y0 + i * (box_h + _CD_VGAP))
    bottom = top + stack_h
    height = bottom + ((10.0 + lane_step * n_down) if n_down else 6.0)
    # where each column-skipping arrow meets each box, spread along that box's side
    ends = {}
    for e in skips:
        s = side_of[id(e)]
        for nid in (e["from"], e["to"]):
            if not blocked(nid, s):
                ends.setdefault((nid, s), []).append(id(e))
    channels = {}

    def spread(nid, s, e):
        group = ends[(nid, s)]
        return (group.index(id(e)) - (len(group) - 1) / 2.0) * _CD_SPREAD

    def channel(key):
        channels[key] = channels.get(key, -1) + 1
        return channels[key] * _CD_CHANNEL

    routes = []
    for e in edges:
        (ax, ay), (bx, by) = pos[e["from"]], pos[e["to"]]
        if id(e) not in side_of:
            pts = [(ax + box_w, ay + box_h / 2.0), (bx, by + box_h / 2.0)]
            routes.append((e, pts, ((pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0)))
            continue
        s = side_of[id(e)]
        lane = (top - 8.0 - lane_step * lane_of[id(e)]) if s == "up" else \
            (bottom + 8.0 + lane_step * lane_of[id(e)])
        if not blocked(e["from"], s):
            sx = ax + box_w / 2.0 + spread(e["from"], s, e)
            pts = [(sx, ay if s == "up" else ay + box_h), (sx, lane)]
        else:
            cx = ax + box_w + 8.0 + channel(("right", layers[e["from"]]))
            pts = [(ax + box_w, ay + box_h / 2.0), (cx, ay + box_h / 2.0), (cx, lane)]
        if not blocked(e["to"], s):
            tx = bx + box_w / 2.0 + spread(e["to"], s, e)
            pts += [(tx, lane), (tx, by if s == "up" else by + box_h)]
        else:
            cx = bx - 8.0 - channel(("left", layers[e["to"]]))
            pts += [(cx, lane), (cx, by + box_h / 2.0), (bx, by + box_h / 2.0)]
        lane_pts = [p for p in pts if abs(p[1] - lane) < 1e-6]
        routes.append((e, pts, ((lane_pts[0][0] + lane_pts[-1][0]) / 2.0, lane)))
    return {"width": _CD_WIDTH, "height": height, "box_w": box_w, "box_h": box_h,
            "boxes": {nid: (x, y, box_w, box_h) for nid, (x, y) in pos.items()},
            "wrapped": wrapped, "routes": routes}


def _segment_enters(seg, rect):
    """True when the segment (x1, y1, x2, y2) passes through the rectangle's interior (x0, y0, x1, y1)
    for any length (Liang-Barsky clipping); touching an edge from outside is not entering."""
    x1, y1, x2, y2 = seg
    rx0, ry0, rx1, ry1 = rect
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - rx0), (dx, rx1 - x1), (-dy, y1 - ry0), (dy, ry1 - y1)):
        if p == 0:
            if q <= 0:
                return False
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 >= t1:
            return False
    return t1 - t0 > 1e-9


def _causal_collisions(layout):
    """THE ROUTING CHECK: every arrow's path against every box, its own two boxes included (a box's
    edge, where an arrow leaves or arrives, is not its interior). Returns sorted problem lines; the
    composer refuses a diagram with any. Under composer revision 2 every placed arrow label is held to
    the same rule: no label is drawn over a box (a revision 1 layout places no label)."""
    found = set()
    for e, pts, _mid in layout["routes"]:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            for nid, (bx, by, bw, bh) in layout["boxes"].items():
                if _segment_enters((x1, y1, x2, y2), (bx + 0.5, by + 0.5, bx + bw - 0.5, by + bh - 0.5)):
                    found.add("the arrow %s → %s is drawn through the box %r"
                              % (e.get("from"), e.get("to"), nid))
    for e, _lines, (lx0, ly0, lx1, ly1), _centre in layout.get("labels") or []:
        for nid, (bx, by, bw, bh) in layout["boxes"].items():
            if lx0 < bx + bw - 0.5 and lx1 > bx + 0.5 and ly0 < by + bh - 0.5 and ly1 > by + 0.5:
                found.add("the label of the arrow %s → %s is drawn over the box %r"
                          % (e.get("from"), e.get("to"), nid))
    return sorted(found)


# composer revision 2: an arrow's label, set a little smaller than a box's, beside its arrow
_CD_LABEL_SCALE = 0.85   # the label's type size, as a share of a box label's
_CD_LABEL_PAD = 2.0      # the clear margin held around a label's text, in diagram units
_CD_LABEL_LIFT = 4.5     # how far a label's clear area stands off its arrow (an arrowhead's half width, and more)
_CD_MIN_BOX = 72.0       # the narrowest a box becomes when a gap widens for a label
# composer revision 3 (CURR-HARNESS-V1-FINAL-POLISH-001): the '?' badge the kernel draws at the midpoint of the arrow
# in question is a circle of radius _CD_BADGE_SCALE x a box label's size, with a stroke 1 unit wide
_CD_BADGE_SCALE = 0.75


def _label_char_w(label_font):
    return label_font * 0.56


def _causal_label_room(payload, label_font):
    """(composer revision 2) The column gap and lane spacing the arrows' labels need. A label on an arrow
    between ADJACENT columns is set in the gap above its arrow, so the gap widens to hold the whole label on
    one line, or, when that would make a box narrower than _CD_MIN_BOX, its longest word, the label then
    wrapped between words (a word still too long is broken, `_label_lines`). A label on an arrow that skips a column is one line beside its lane, so
    when any such arrow carries one, the lanes stand one label line further apart. With no label, both are
    the revision 1 constants."""
    layers = tfmt.causal_layers(payload) or {}
    n_layers = (max(layers.values()) + 1) if layers else 1
    char_w = _label_char_w(label_font)
    gap, lane_step = _CD_GAP, _CD_LANE
    cap = _CD_GAP if n_layers < 2 else max(_CD_GAP, (_CD_WIDTH - n_layers * _CD_MIN_BOX) / (n_layers - 1))
    for e in (payload.get("edges") or []):
        if not isinstance(e, dict):
            continue
        words = " ".join(str(e.get("label") or "").split()).split()
        if not words:
            continue
        if layers.get(e.get("to"), 0) - layers.get(e.get("from"), 0) == 1:
            # the whole label on one line when the cap allows it, else its longest word
            whole = len(" ".join(words)) * char_w + 2 * _CD_LABEL_PAD + 2 * _CD_HEAD_LEN
            word = max(len(w) for w in words) * char_w + 2 * _CD_LABEL_PAD + 2 * _CD_HEAD_LEN
            gap = max(gap, whole if whole <= cap else min(cap, word))
        else:
            lane_step = _CD_LANE + label_font * 1.2 + _CD_LABEL_LIFT
    return gap, lane_step


def _label_lines(text, max_chars):
    """A straight arrow's label wrapped between words to `max_chars` a line; a single word longer than that
    is broken with a hyphen (the label is still printed whole, never cut short)."""
    max_chars = max(2, int(max_chars))
    pieces = []
    for word in text.split():
        while len(word) > max_chars:
            pieces.append(word[:max_chars - 1] + "-")
            word = word[max_chars - 1:]
        pieces.append(word)
    return _wrap_words(" ".join(pieces), max_chars)


def _place_causal_labels(geo, label_font, font, composer_revision=2):
    """(composer revision 2) Place every arrow's label and return the layout with `labels`: [(edge, [lines],
    (x0, y0, x1, y1) of its clear area, (centre_x, centre_y))]. A label on an arrow between adjacent columns
    is wrapped to the gap and set ABOVE its arrow's midpoint, clear of the line (a sloping arrow lifts it by
    its slope). A label on a column-skipping arrow is one line on the outer side of its lane (above a lane
    over the boxes, below a lane under them), beside the '?' when the arrow is the one in question. No label
    covers its own arrow. A label that would leave the drawing moves the whole drawing down or makes it
    taller; `_causal_collisions` then holds every label clear of every box.

    Composer revision 3 (CURR-HARNESS-V1-FINAL-POLISH-001) also holds the label of the arrow in question,
    between adjacent columns, clear of the '?' badge at that arrow's midpoint: its clear area's lower edge
    stands at least the badge's radius, half its stroke and _CD_LABEL_PAD above the midpoint. At revision 2 a
    flat or gently sloping arrow's label covered the top of the badge. The badge does not move; every other
    label, and every label at revision 2, is placed exactly as before."""
    char_w = _label_char_w(label_font)
    line_h = label_font * 1.2
    xs = sorted({round(b[0], 6) for b in geo["boxes"].values()})
    gap = (xs[1] - xs[0] - geo["box_w"]) if len(xs) > 1 else _CD_GAP
    labels = []
    for e, pts, (mx, my) in geo["routes"]:
        text = " ".join(str(e.get("label") or "").split())
        if not text:
            continue
        if len(pts) == 2:
            room = gap - 2 * _CD_LABEL_PAD - 2.0
            lines = _label_lines(text, room / char_w)
            w = max(len(ln) for ln in lines) * char_w + 2 * _CD_LABEL_PAD
            h = len(lines) * line_h
            (x1, y1), (x2, y2) = pts
            slope = abs((y2 - y1) / (x2 - x1)) if x2 != x1 else 0.0
            cx = mx
            cy = my - slope * w / 2.0 - _CD_LABEL_LIFT - h / 2.0
            if composer_revision >= 3 and e.get("in_question") is True:
                badge = font * _CD_BADGE_SCALE + 0.5 + _CD_LABEL_PAD
                if slope * w / 2.0 + _CD_LABEL_LIFT < badge:
                    cy = my - badge - h / 2.0
        else:
            lines = [text]
            w = len(text) * char_w + 2 * _CD_LABEL_PAD
            h = line_h
            above = pts[1][1] < pts[0][1]
            cy = (my - _CD_LABEL_LIFT - h / 2.0) if above else (my + _CD_LABEL_LIFT + h / 2.0)
            cx = mx
            if e.get("in_question") is True:
                beside = font * 0.75 + 3.0 + w / 2.0
                right, left = mx + beside, mx - beside
                cx = right if right + w / 2.0 <= geo["width"] - 1.0 or left - w / 2.0 < 1.0 else left
            cx = min(max(cx, w / 2.0 + 1.0), geo["width"] - w / 2.0 - 1.0)
        labels.append((e, lines, (cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0), (cx, cy)))
    geo = dict(geo, labels=labels)
    low = min([r[1] for _e, _l, r, _c in labels] + [1.0])
    if low < 1.0:
        dy = 1.0 - low
        geo["boxes"] = {nid: (x, y + dy, w, h) for nid, (x, y, w, h) in geo["boxes"].items()}
        geo["routes"] = [(e, [(x, y + dy) for x, y in pts], (mx, my + dy))
                         for e, pts, (mx, my) in geo["routes"]]
        geo["labels"] = [(e, lines, (x0, y0 + dy, x1, y1 + dy), (cx, cy + dy))
                         for e, lines, (x0, y0, x1, y1), (cx, cy) in labels]
        geo["height"] = geo["height"] + dy
    high = max([r[3] for _e, _l, r, _c in geo["labels"]] + [0.0])
    if high > geo["height"] - 1.0:
        geo["height"] = high + 1.0
    return geo


def _week_map_number_head(label, composer_revision):
    """The week map's first column heading. Revision 1 cut the section label to three letters, so the default
    "Objective" printed "Obj" and "Goal" printed "Goa"; revision 2 keeps the default's "Obj" exactly and prints
    any other label whole, never cut inside a word (the Markdown and the accessible text carry the label whole
    in both revisions)."""
    label = str(label)
    if composer_revision == 1:
        return label[:3]
    return "Obj" if label == "Objective" else label
