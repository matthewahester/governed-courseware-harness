"""The self-contained HTML the PDF is printed from: escaping, the print stylesheet built from the pinned print
profile's tokens, and one print-native visual as HTML.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

from _gch.guide.common import _refuse


# ---------------------------------------------------------------------------------------------------
# the self-contained HTML: the ONE composed presentation the PDF is printed from
# ---------------------------------------------------------------------------------------------------

def _esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _print_stylesheet(print_profile):
    """The print stylesheet, built ENTIRELY from the PINNED PRINT PROFILE's own tokens: page
    geometry, the closed palette, and the four declared typography categories. Every
    information-bearing size and every colour in the emitted CSS derives from a token here — there
    are no undeclared constants, so mutating a token materially changes the output or refuses. No
    external font, image, script, stylesheet, or network reference is emitted."""
    page = print_profile.get("page") or {}
    pal = print_profile.get("palette") or {}
    neutrals = pal.get("neutrals") or {}
    accent = (pal.get("accent") or {}).get("value") or ""
    ty = print_profile.get("typography") or {}
    missing = [k for k in ("paper", "stone_50", "stone_100", "stone_200", "stone_300", "stone_700",
                           "stone_900", "muted", "rule_strong", "wash") if not neutrals.get(k)]
    if missing or not accent:
        _refuse("the pinned print profile does not carry the closed palette this composer emits "
                "(missing %s) — every colour in the output comes from the profile"
                % (missing + ([] if accent else ["accent"])))
    need = ("body_pt", "visual_label_pt", "visual_value_pt", "visual_title_pt", "visual_lead_pt",
            "chrome_pt", "footer_pt", "caption_pt", "heading_h1_pt", "heading_h2_pt",
            "heading_h3_pt")
    absent = [k for k in need if not isinstance(ty.get(k), (int, float))]
    if absent:
        _refuse("the pinned print profile does not carry the typography tokens this composer emits "
                "(missing %s) — a size that is not declared does not exist in the output" % absent)
    return """
:root{
  --paper:%(paper)s; --s50:%(s50)s; --s100:%(s100)s; --s200:%(s200)s; --s300:%(s300)s;
  --s700:%(s700)s; --s900:%(s900)s; --muted:%(muted)s; --accent:%(accent)s;
  --rule-strong:%(rule_strong)s; --wash:%(wash)s;
}
*{box-sizing:border-box}
@page{size:%(size)s; margin:%(mv).2fin %(mh).2fin;}
html,body{background:var(--paper)}
body{margin:0;padding:0;color:var(--s700);
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  font-size:%(body).2fpt;line-height:1.22}
h1,h2,h3,h4{color:var(--s900);font-weight:600;line-height:1.2;break-after:avoid;page-break-after:avoid}
h1{font-size:%(h1).2fpt;margin:0 0 .03in}
h2{font-size:%(h2).2fpt;margin:.07in 0 .04in}
h3{font-size:%(h3).2fpt;margin:.07in 0 .03in}
p{margin:0 0 .045in}
/* List markers are drawn as ordinary text this document's own faces carry: a default marker glyph
   resolves through a fallback face that the subset does not embed, and prints as a stray mark. */
ul{list-style:none;margin:0 0 .045in;padding-left:.16in}
ol{margin:0 0 .045in;padding-left:.2in}
ul > li{position:relative}
ul > li::before{content:"-";position:absolute;left:-.12in;color:var(--muted)}
li{margin-bottom:.014in}
strong{color:var(--s900);font-weight:600}
/* Page breaks are declared BEFORE each section after the first, never after the last: a
   break-after on the final core section plus a break-before on the appendix would claim an empty
   sheet between them, and an unexpectedly blank page is a layout failure. */
.pg + .pg{break-before:page;page-break-before:always}
.pgid{display:flex;justify-content:space-between;gap:1rem;align-items:baseline;
  font-size:%(chrome).2fpt;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);
  border-bottom:1px solid var(--s200);padding-bottom:.02in;margin-bottom:.06in}
.pgid .r{color:var(--accent);font-weight:700}
.sub{margin:0 0 .05in;font-size:%(body).2fpt;color:var(--muted)}
.status{margin:0 0 .08in;padding:.04in .08in;background:var(--paper);
  border:1px solid var(--s300);border-left:3px solid var(--accent)}
.status b{display:block;font-size:%(chrome).2fpt;letter-spacing:.09em;text-transform:uppercase;
  color:var(--accent);margin-bottom:.01in}
.status p{margin:0}
.cols{column-count:2;column-gap:.26in}
.cols > *{break-inside:avoid;page-break-inside:avoid}
.blk{margin:0 0 .05in}
.cue,.openq{font-size:%(footer).2fpt;color:var(--muted);font-style:italic;margin:.02in 0 .05in}
.notes{margin:.04in 0 0;padding:.035in .07in .04in;border:1px solid var(--s300)}
.notes .lbl{display:block;font-size:%(chrome).2fpt;letter-spacing:.09em;text-transform:uppercase;
  color:var(--s900);font-weight:700;margin-bottom:.03in}
.rule{height:.12in;border-bottom:1px solid var(--s300)}
figure{margin:.06in 0;padding:0;break-inside:avoid;page-break-inside:avoid}
figcaption{margin-top:.03in;padding-left:.05in;border-left:2px solid var(--s200);
  font-size:%(caption).2fpt;color:var(--muted)}
table{width:100%%;border-collapse:collapse;font-size:%(body).2fpt}
th,td{text-align:left;vertical-align:top;padding:.022in .05in;border-bottom:1px solid var(--s300)}
thead th{background:var(--paper);color:var(--s900);font-weight:600;
  border-bottom:1pt solid var(--rule-strong)}
/* --- print-native primitives: every label is real text at a governed size --- */
.arc{display:grid;align-items:stretch;gap:.05in}
.arc-card{border:1px solid var(--s300);padding:.045in .06in;background:var(--paper)}
.arc-day{display:block;font-size:%(vlabel).2fpt;font-weight:700;letter-spacing:.09em;
  text-transform:uppercase;color:var(--accent)}
.arc-role{display:block;font-size:%(vlabel).2fpt;font-weight:700;color:var(--s900);margin-top:.01in}
.arc-q{margin:.02in 0;font-size:%(vlead).2fpt;color:var(--s900)}
.arc-sub{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.arc-sep{align-self:center;font-size:%(vtitle).2fpt;color:var(--accent);font-weight:700;line-height:1}
.arc-strip{margin-top:.05in;border:1px solid var(--s300);padding:.035in .06in;
  font-size:%(vvalue).2fpt;color:var(--s900);text-align:center}
table.anat{width:auto;font-size:%(vvalue).2fpt}
table.anat th,table.anat td{border:1px solid var(--s300);padding:.014in .035in;white-space:nowrap}
table.anat thead th{background:var(--wash);font-weight:600;font-size:%(vlabel).2fpt}
table.anat tr.casemark td,table.anat tr.casemark th{border-top:1.5pt solid var(--accent);
  border-bottom:1.5pt solid var(--accent)}
table.anat td.valmark{box-shadow:inset 0 0 0 1.5pt var(--accent);font-weight:700}
.tagcol{font-size:%(vlabel).2fpt;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);
  font-weight:700;white-space:nowrap}
.anat-key{margin:.03in 0 0;padding:0;list-style:none;font-size:%(vlabel).2fpt;color:var(--s900)}
.anat-key li{margin:0 0 .01in}
.anat-key b{color:var(--accent);font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  margin-right:.3em}
.vgrid{display:grid;grid-template-columns:1fr 1fr;gap:.05in}
.vcard{border:1px solid var(--s300);padding:.04in .055in;background:var(--paper)}
.vfam{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--muted);font-weight:700}
.vtype{display:block;font-size:%(vtitle).2fpt;font-weight:700;color:var(--s900);margin:.004in 0 .01in}
.vcue{margin:0 0 .012in;font-size:%(vvalue).2fpt;color:var(--s900)}
.vex{margin:0;font-size:%(vvalue).2fpt;color:var(--muted)}
.spread{border:1px solid var(--s300);padding:.04in .06in .03in;background:var(--paper)}
.sp-head{display:flex;justify-content:space-between;gap:.5rem;font-size:%(vvalue).2fpt;
  margin-bottom:.01in}
.sp-name{font-weight:700;color:var(--s900)}
.sp-stat{color:var(--muted)}
.sp-track{position:relative;height:.34in;border-bottom:1px solid var(--s300)}
.sp-dot{position:absolute;width:.07in;height:.07in;margin-left:-.035in;border-radius:50%%;
  background:var(--s900)}
.sp-mean{position:absolute;top:0;bottom:0;width:0;border-left:1.5pt dashed var(--accent)}
.sp-meanlbl{position:absolute;top:0;font-size:%(vlabel).2fpt;font-weight:700;color:var(--accent);
  white-space:nowrap;transform:translateX(.05in)}
.sp-axis{position:relative;height:.17in;font-size:%(vlabel).2fpt;color:var(--muted)}
.sp-tick{position:absolute;transform:translateX(-50%%)}
.sp-tick.t-first{transform:none}
.sp-tick.t-last{transform:translateX(-100%%)}
.sp-vals{margin:.02in 0 0;font-size:%(vvalue).2fpt;color:var(--s900)}
.ladder{display:grid;gap:.03in}
.rung{border:1px solid var(--s300);border-left:2.5pt solid var(--accent);padding:.035in .055in;
  background:var(--paper)}
.rung-n{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--accent);font-weight:700}
.rung-t{margin:.005in 0 .012in;font-size:%(vlead).2fpt;color:var(--s900)}
.rung-note{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.rung-arrow{text-align:center;font-size:%(vtitle).2fpt;color:var(--accent);line-height:.6;
  margin:-.01in 0}
/* --- appendix (a .pg section: it inherits the one break-before rule above) --- */
.app-note{margin:0 0 .08in;padding:.04in .08in;border:1px solid var(--s300);
  font-size:%(body).2fpt}
/* Problem prose is PROSE: prompts, answer cues, wrong turns, and follow-ups print at the prose
   size, never at chrome size. Only the field-label eyebrows above them are chrome. */
.probs{column-count:2;column-gap:.26in;font-size:%(body).2fpt}
.prob{break-inside:avoid;page-break-inside:avoid;margin:0 0 .07in;padding:.05in .065in;
  border:1px solid var(--s300);background:var(--paper)}
.prob h3{margin:0 0 .03in;padding-bottom:.02in;border-bottom:1px solid var(--s200);
  font-size:%(h3).2fpt}
.pid{display:inline-block;min-width:1.6em;margin-right:.35em;padding:0 .25em;
  border:1px solid var(--s300);color:var(--accent);font-size:%(chrome).2fpt;font-weight:700;
  text-align:center}
.f{margin:0 0 .035in}
.f:last-child{margin-bottom:0}
.fl{display:block;font-size:%(chrome).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--muted);font-weight:700}
.foot{margin-top:.12in;padding-top:.06in;border-top:1px solid var(--s200);
  font-size:%(footer).2fpt;color:var(--muted);break-inside:avoid;page-break-inside:avoid}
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
        "mv": float(page.get("margin_vertical_in", 0.45)),
        "mh": float(page.get("margin_horizontal_in", 0.5)),
        "body": float(ty.get("body_pt")),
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


def _visual_html(visual):
    """One print-native primitive as self-contained HTML. Every meaning-bearing label is ordinary
    selectable text sized in points; every distinction is carried by a word or a rule."""
    primitive = visual.get("primitive")
    payload = visual.get("payload") or {}
    out = ['<figure>']
    if primitive == "ordered_card_flow":
        cards = payload.get("cards") or []
        # The grid is generated from the ACTUAL card count (cards and separators alternating), so
        # every cardinality the contract admits is laid out rather than only the ones a fixed rule
        # happened to cover.
        tracks = " auto ".join(["1fr"] * len(cards)) if cards else "1fr"
        out.append('<div class="arc" style="grid-template-columns:%s">' % tracks)
        for i, card in enumerate(cards):
            if i:
                out.append('<div class="arc-sep">&#8594;</div>')
            out.append('<div class="arc-card">')
            out.append('<span class="arc-day">%s</span>' % _esc(card.get("title")))
            if card.get("subtitle"):
                out.append('<span class="arc-role">%s</span>' % _esc(card.get("subtitle")))
            if card.get("question"):
                out.append('<p class="arc-q">%s</p>' % _esc(card.get("question")))
            if card.get("note"):
                out.append('<p class="arc-sub">%s</p>' % _esc(card.get("note")))
            out.append('</div>')
        out.append('</div>')
        if payload.get("strip"):
            out.append('<div class="arc-strip">%s</div>' % _esc(payload.get("strip")))
    elif primitive == "semantic_table":
        header = payload.get("header") or []
        rows = payload.get("rows") or []
        tags = {t.get("row_index"): t.get("tag") for t in (payload.get("row_tags") or [])}
        marks = {(m.get("row"), m.get("col")): m.get("mark_label")
                 for m in (payload.get("cell_marks") or [])}
        out.append('<table class="anat"><thead><tr>')
        for h in header:
            out.append("<th>%s</th>" % _esc(h))
        out.append("<th></th></tr></thead><tbody>")
        for r, row in enumerate(rows):
            out.append('<tr class="casemark">' if r in tags else "<tr>")
            for c, cell in enumerate(row):
                cls = ' class="valmark"' if (r, c) in marks else ""
                out.append("<td%s>%s</td>" % (cls, _esc(cell)))
            out.append('<td class="tagcol">%s</td>' % _esc(tags.get(r) or ""))
            out.append("</tr>")
        out.append("</tbody></table>")
        if payload.get("legend"):
            out.append('<ul class="anat-key">')
            for line in payload.get("legend"):
                text = str(line)
                head, sep, rest = text.partition(" - ")
                if sep:
                    out.append("<li><b>%s</b> %s</li>" % (_esc(head), _esc(rest)))
                else:
                    out.append("<li>%s</li>" % _esc(text))
            out.append("</ul>")
    elif primitive == "card_grid":
        out.append('<div class="vgrid">')
        for card in (payload.get("cards") or []):
            out.append('<div class="vcard">')
            out.append('<span class="vfam">%s</span>' % _esc(card.get("eyebrow")))
            out.append('<span class="vtype">%s</span>' % _esc(card.get("title")))
            if card.get("line1"):
                out.append('<p class="vcue">%s</p>' % _esc(card.get("line1")))
            if card.get("line2"):
                out.append('<p class="vex">%s</p>' % _esc(card.get("line2")))
            out.append('</div>')
        out.append('</div>')
    elif primitive == "comparison_plot":
        axis = payload.get("axis") or {}
        lo, hi = float(axis.get("min", 0)), float(axis.get("max", 1))
        span = (hi - lo) or 1.0
        marker = payload.get("marker") or {}
        out.append('<div class="spread">')
        for track in (payload.get("tracks") or []):
            out.append('<div class="sp-row">')
            out.append('<div class="sp-head"><span class="sp-name">%s</span>'
                       '<span class="sp-stat">%s</span></div>'
                       % (_esc(track.get("name")), _esc(track.get("note") or "")))
            out.append('<div class="sp-track">')
            if marker.get("label"):
                pct = (float(marker.get("value", lo)) - lo) / span * 100.0
                out.append('<span class="sp-mean" style="left:%.2f%%"></span>' % pct)
                out.append('<span class="sp-meanlbl" style="left:%.2f%%">%s</span>'
                           % (pct, _esc(marker.get("label"))))
            for v in (track.get("values") or []):
                pct = (float(v) - lo) / span * 100.0
                out.append('<span class="sp-dot" style="left:%.2f%%;top:.13in"></span>' % pct)
            out.append('</div>')
            out.append('<p class="sp-vals"><b>Values:</b> %s</p>'
                       % _esc(", ".join(str(v) for v in (track.get("values") or []))))
            out.append('</div>')
        ticks = axis.get("ticks") or []
        out.append('<div class="sp-axis">')
        for i, t in enumerate(ticks):
            cls = "sp-tick t-first" if i == 0 else (
                "sp-tick t-last" if i == len(ticks) - 1 else "sp-tick")
            pct = (float(t) - lo) / span * 100.0
            out.append('<span class="%s" style="left:%.2f%%">%s</span>' % (cls, pct, _esc(t)))
        out.append('</div></div>')
    elif primitive == "reasoning_ladder":
        out.append('<div class="ladder">')
        rungs = payload.get("rungs") or []
        for i, rung in enumerate(rungs):
            if i:
                out.append('<div class="rung-arrow">&#8595;</div>')
            out.append('<div class="rung">')
            out.append('<span class="rung-n">%s</span>' % _esc(rung.get("step_label")))
            out.append('<p class="rung-t">%s</p>' % _esc(rung.get("text")))
            if rung.get("note"):
                out.append('<p class="rung-note">%s</p>' % _esc(rung.get("note")))
            out.append('</div>')
        out.append('</div>')
    out.append('<figcaption>%s</figcaption>' % _esc(visual.get("description")))
    out.append('</figure>')
    return out
