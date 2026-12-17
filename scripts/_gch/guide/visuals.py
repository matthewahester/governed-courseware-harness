"""A visual's lookup and its plain-Markdown form, shared by the document record and the teaching format.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import _weekly_teaching_guide_format as tfmt


def _visuals_at(doc, scope, role_id):
    out = []
    for v in (doc.get("visuals") or []):
        if not isinstance(v, dict):
            continue
        placement = v.get("placement") or {}
        if str(placement.get("scope")) == str(scope) and \
                str(placement.get("role_id")) == str(role_id):
            out.append(v)
    return out


def _visual_markdown(visual):
    """One print-native primitive as plain Markdown: every label is real text, every distinction
    is carried by a word, and nothing depends on an image, a font, or a colour."""
    out = []
    primitive = visual.get("primitive")
    payload = visual.get("payload") or {}
    if primitive == "ordered_card_flow":
        for i, card in enumerate(payload.get("cards") or []):
            arrow = "" if i == 0 else "-> "
            bits = [b for b in (card.get("subtitle"), card.get("question"), card.get("note")) if b]
            out.append("- %s**%s** - %s" % (arrow, card.get("title"), " " + " ".join(bits)))
        if payload.get("strip"):
            out.append("")
            out.append("*%s*" % payload.get("strip"))
    elif primitive == "semantic_table":
        header = [str(h) for h in (payload.get("header") or [])]
        tags = {t.get("row_index"): t.get("tag") for t in (payload.get("row_tags") or [])}
        marks = {(m.get("row"), m.get("col")): m.get("mark_label")
                 for m in (payload.get("cell_marks") or [])}
        out.append("| " + " | ".join(header + [""]) + " |")
        out.append("|" + "|".join(["---"] * (len(header) + 1)) + "|")
        for r, row in enumerate(payload.get("rows") or []):
            cells = []
            for c, cell in enumerate(row):
                text = str(cell)
                if (r, c) in marks:
                    text = "**%s** (%s)" % (text, marks[(r, c)])
                cells.append(text)
            cells.append(str(tags.get(r) or ""))
            out.append("| " + " | ".join(cells) + " |")
        for line in (payload.get("legend") or []):
            out.append("")
            out.append("- %s" % line)
    elif primitive == "card_grid":
        for card in (payload.get("cards") or []):
            bits = [b for b in (card.get("line1"), card.get("line2")) if b]
            out.append("- **%s** - %s. %s" % (card.get("title"), card.get("eyebrow"),
                                              " ".join(bits)))
    elif primitive == "comparison_plot":
        marker = payload.get("marker") or {}
        for track in (payload.get("tracks") or []):
            values = ", ".join(str(v) for v in (track.get("values") or []))
            note = (" - %s" % track.get("note")) if track.get("note") else ""
            out.append("- **%s**: %s%s" % (track.get("name"), values, note))
        if marker.get("label"):
            out.append("- Reference: %s" % marker.get("label"))
    elif primitive == "reasoning_ladder":
        for rung in (payload.get("rungs") or []):
            note = (" %s" % rung.get("note")) if rung.get("note") else ""
            out.append("- **%s** %s%s" % (rung.get("step_label"), rung.get("text"), note))
    elif primitive == tfmt.CAUSAL_DIAGRAM:
        # (0.2.0) the causal diagram's arrows, written out in words: its whole Markdown rendering
        for line in tfmt.causal_arrow_lines(payload):
            out.append("- %s" % line)
    out.append("")
    out.append("*%s*" % str(visual.get("description") or ""))
    out.append("")
    return out
