"""Build every Levuche email as Buildbase HTML plus an Unlayer design.

    python3 brand/email/html/build.py

Reads `content/<template id>.md` (a small header, then Markdown) and writes,
for each template, `out/<id>.html` (what sends) and `out/<id>.design.json`
(the same email as native Unlayer blocks, so it opens block by block in the
Buildbase template editor). `out/index.html` shows them all side by side.

The Markdown this reads is deliberately small:

    ## Heading            first line: the email's title
    ## {{code}}           a heading that is only a merge tag: the code box
    > text                a quoted panel
    - Label: value        a details panel (rows of label and value)
    - text / 1. text      a list (numbered lists show as steps)
    [Text](url)           alone on a line: the button (the first one), then
                          a plain link for any later one (one button at most)
    *text*                alone: a small grey note
    **bold**, *italic*, [link](url) inside a paragraph

Pictures are hosted as public Buildbase assets (see README.md).
"""

import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent

# Brand tokens (tokens/levuche-tokens.css, light).
C = {
    "navy": "#24257A", "navy2": "#33358F", "amber": "#FFB627",
    "soft": "#FFF4DC", "onSoft": "#6B4A00", "bg": "#F6F7FD", "surface2": "#EEF0FB",
    "card": "#FFFFFF", "border": "#DDE0F3", "text": "#14154A",
    "text2": "#3A3B5C", "text3": "#5B5D7E", "link": "#24257A",
}
FONT = "Sora, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Where the pictures live. The real URLs name the Buildbase organization, and
# this repo is public, so they stay in `assets.local.json` (not committed; see
# README "Pictures"). `assets.example.json` shows its shape.
_ASSETS = json.loads((HERE / "assets.local.json").read_text())
ASSET = _ASSETS["base"]
LOGO = {"url": ASSET + _ASSETS["logo"], "w": 140, "h": 37}
HEROES = _ASSETS["heroes"]
SITE = "https://levuche.com"
FOOTER_LINKS = [("levuche.com", SITE), ("Help", SITE + "/contact"),
                ("Privacy", SITE + "/privacy"), ("Terms", SITE + "/terms")]
OWNER = ("Jagodana LLC", "https://jagodana.com")

PX = 40  # side padding of the white card

# ---------------------------------------------------------------- Markdown


def inline(text: str) -> str:
    """Escape, then **bold**, *italic* and [links](url). Merge tags stay."""
    out = html.escape(text, quote=False)
    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                 lambda m: f'<a href="{m.group(2)}" style="color:{C["link"]};'
                 f'font-weight:600;text-decoration:underline;">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="color:{C["text"]};font-weight:700;">\1</strong>', out)
    out = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", out)
    return out


def parse(md: str):
    """Markdown -> (title, [blocks]). A block is (kind, data)."""
    blocks, title = [], None
    chunks = [c.strip("\n") for c in re.split(r"\n\s*\n", md.strip()) if c.strip()]
    buttons = 0
    for i, chunk in enumerate(chunks):
        lines = chunk.split("\n")
        first = lines[0]
        if i == 0 and first.startswith("## "):
            title = first[3:].strip()
            continue
        if re.fullmatch(r"##\s*\{\{[\w.-]+\}\}", first) and len(lines) == 1:
            blocks.append(("code", first[2:].strip()))
        elif all(l.startswith("> ") or l == ">" for l in lines):
            blocks.append(("quote", " ".join(l[2:] for l in lines)))
        elif all(re.match(r"^- ", l) for l in lines):
            items = [l[2:] for l in lines]
            if all(re.match(r"^[A-Z][\w ]{0,20}: ", it) for it in items):
                blocks.append(("details", [it.split(": ", 1) for it in items]))
            else:
                blocks.append(("list", items))
        elif all(re.match(r"^\d+\. ", l) for l in lines):
            blocks.append(("steps", [re.sub(r"^\d+\. ", "", l) for l in lines]))
        elif re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", chunk):
            m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", chunk)
            kind = "button" if buttons == 0 else "link"
            buttons += 1
            blocks.append((kind, (m.group(1), m.group(2))))
        elif re.fullmatch(r"\*[^*].*[^*]\*", chunk):
            blocks.append(("note", chunk[1:-1]))
        else:
            blocks.append(("p", " ".join(lines)))
    return title, blocks


def read_content(path: Path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta = dict(l.split(": ", 1) for l in m.group(1).split("\n"))
    title, blocks = parse(m.group(2))
    return meta, title, blocks


def preheader(blocks) -> str:
    """First plain sentence, never a code or a link (it shows on lock screens)."""
    for kind, data in blocks:
        if kind == "p" and "{{code}}" not in data and "{{link}}" not in data:
            plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", data).replace("**", "").replace("*", "")
            return plain if len(plain) <= 120 else plain[:117].rsplit(" ", 1)[0] + "…"
    return ""

# ---------------------------------------------------------------- snippets
# Each block is one snippet of HTML, used both in the sent HTML and inside the
# Unlayer design, so the editor shows exactly what sends.


def p_style(size=16, lh=26, color=None, weight=400):
    return (f"margin:0;font-family:{FONT};font-size:{size}px;line-height:{lh}px;"
            f"font-weight:{weight};color:{color or C['text2']};")


def snip_title(title):
    return (f'<h1 style="margin:0;font-family:{FONT};font-size:28px;line-height:36px;'
            f'font-weight:700;letter-spacing:-0.02em;color:{C["text"]};">{inline(title)}</h1>')


def snip_p(text):
    return f'<p style="{p_style()}">{inline(text)}</p>'


def snip_note(text):
    return f'<p style="{p_style(13, 20, C["text3"])}">{inline(text)}</p>'


def snip_link(label, href):
    return (f'<p style="{p_style(15, 22)}"><a href="{href}" style="color:{C["link"]};'
            f'font-weight:600;text-decoration:none;">{inline(label)} &rarr;</a></p>')


def snip_code(tag):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            f'<tr><td align="center" style="background:{C["soft"]};border:1px solid {C["amber"]};'
            f'border-radius:16px;padding:22px 16px;">'
            f'<p style="margin:0 0 6px;font-family:{FONT};font-size:12px;line-height:16px;'
            f'font-weight:600;letter-spacing:0.08em;text-transform:uppercase;color:{C["onSoft"]};">Your code</p>'
            f'<p style="margin:0;font-family:{MONO};font-size:34px;line-height:42px;font-weight:700;'
            f'letter-spacing:8px;color:{C["text"]};">{tag}</p></td></tr></table>')


def snip_quote(text):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            f'<tr><td style="background:{C["bg"]};border-left:4px solid {C["amber"]};'
            f'border-radius:4px 12px 12px 4px;padding:16px 20px;">'
            f'<p style="{p_style(16, 25, C["text"])}">{inline(text)}</p></td></tr></table>')


def snip_details(rows):
    cells = []
    for n, (label, value) in enumerate(rows):
        top = "" if n == 0 else f"border-top:1px solid {C['border']};"
        cells.append(
            f'<tr><td style="{top}padding:12px 18px;width:34%;vertical-align:top;">'
            f'<p style="{p_style(13, 20, C["text3"], 600)}">{inline(label)}</p></td>'
            f'<td style="{top}padding:12px 18px 12px 0;vertical-align:top;">'
            f'<p style="{p_style(15, 20, C["text"])}">{inline(value)}</p></td></tr>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background:{C["bg"]};border:1px solid {C["border"]};border-radius:14px;">'
            + "".join(cells) + "</table>")


def snip_list(items):
    rows = "".join(
        f'<tr><td style="width:18px;padding:0 0 10px;vertical-align:top;">'
        f'<span style="display:inline-block;width:8px;height:8px;margin-top:9px;border-radius:4px;'
        f'background:{C["amber"]};"></span></td>'
        f'<td style="padding:0 0 10px;"><p style="{p_style()}">{inline(it)}</p></td></tr>'
        for it in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows}</table>'


def snip_steps(items):
    rows = "".join(
        f'<tr><td style="width:40px;padding:0 0 12px;vertical-align:top;">'
        f'<span style="display:inline-block;width:28px;height:28px;line-height:28px;text-align:center;'
        f'border-radius:14px;background:{C["navy"]};color:#FFFFFF;font-family:{FONT};font-size:13px;'
        f'font-weight:700;">{n}</span></td>'
        f'<td style="padding:2px 0 12px;vertical-align:top;"><p style="{p_style(16, 24, C["text"], 600)}">'
        f'{inline(it)}</p></td></tr>'
        for n, it in enumerate(items, 1))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows}</table>'


def snip_button(label, href):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td bgcolor="{C["navy"]}" style="background:{C["navy"]};border-radius:12px;">'
            f'<a href="{href}" target="_blank" style="display:inline-block;padding:15px 28px;'
            f'font-family:{FONT};font-size:16px;line-height:20px;font-weight:600;color:#FFFFFF;'
            f'text-decoration:none;border-radius:12px;">{inline(label)}</a></td></tr></table>')


SNIP = {"p": snip_p, "note": snip_note, "code": snip_code, "quote": snip_quote,
        "details": snip_details, "list": snip_list, "steps": snip_steps}


def footer_html():
    links = " &nbsp;&middot;&nbsp; ".join(
        f'<a href="{u}" style="color:{C["text3"]};text-decoration:underline;">{t}</a>'
        for t, u in FOOTER_LINKS)
    return (f'<p style="{p_style(13, 20, C["text3"])}">{links}</p>'
            f'<p style="margin:10px 0 0;font-family:{FONT};font-size:12px;line-height:18px;color:{C["text3"]};">'
            f'&copy; 2026 <a href="{OWNER[1]}" style="color:{C["text3"]};text-decoration:underline;">{OWNER[0]}</a>. '
            f'Levuche is a product managed by {OWNER[0]}.</p>')

# ---------------------------------------------------------------- the email


def body_items(title, blocks):
    """[(kind, snippet, padding)] in order, title first."""
    items = [("title", snip_title(title), f"40px {PX}px 16px")]
    for kind, data in blocks:
        if kind == "button":
            items.append(("button", data, f"8px {PX}px 24px"))
        elif kind == "link":
            items.append(("text", snip_link(*data), f"0px {PX}px 20px"))
        elif kind in ("code", "quote", "details"):
            items.append(("html", SNIP[kind](data), f"4px {PX}px 24px"))
        elif kind in ("list", "steps"):
            items.append(("html", SNIP[kind](data), f"0px {PX}px 10px"))
        else:
            items.append(("text", SNIP[kind](data), f"0px {PX}px 18px"))
    items.append(("spacer", "", f"0px {PX}px 20px"))
    return items


def email_html(meta, title, blocks):
    hero = ASSET + HEROES[meta["hero"]]
    rows = []
    for kind, snip, pad in body_items(title, blocks):
        if kind == "spacer":
            rows.append('<tr><td style="height:20px;font-size:0;line-height:0;">&nbsp;</td></tr>')
            continue
        if kind == "button":
            snip = snip_button(*snip)
        rows.append(f'<tr><td class="lv-px" style="padding:{pad};">{snip}</td></tr>')
    pre = html.escape(preheader(blocks), quote=False)
    return f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>{html.escape(meta['subject'], quote=False)}</title>
<style>
body{{margin:0;padding:0;-webkit-text-size-adjust:100%;}}
a[x-apple-data-detectors]{{color:inherit!important;text-decoration:none!important;}}
@media only screen and (max-width:620px){{
  .lv-wrap{{padding:16px 8px!important;}}
  .lv-px{{padding-left:24px!important;padding-right:24px!important;}}
  .lv-head{{padding:22px 24px!important;}}
  h1{{font-size:24px!important;line-height:31px!important;}}
}}
</style>
</head>
<body style="margin:0;padding:0;background:{C['bg']};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;mso-hide:all;">{pre}&#8199;&#847;&#8199;&#847;&#8199;&#847;&#8199;&#847;&#8199;&#847;&#8199;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{C['bg']};">
<tr><td align="center" class="lv-wrap" style="padding:32px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;">
<tr><td class="lv-head" bgcolor="{C['navy']}" style="background:{C['navy']};border-radius:20px 20px 0 0;padding:26px {PX}px;">
<a href="{SITE}" target="_blank" style="text-decoration:none;"><img src="{LOGO['url']}" width="{LOGO['w']}" height="{LOGO['h']}" alt="Levuche" style="display:block;border:0;width:{LOGO['w']}px;height:auto;"></a>
</td></tr>
<tr><td bgcolor="{C['navy']}" style="background:{C['navy']};font-size:0;line-height:0;"><img src="{hero}" width="600" alt="" style="display:block;border:0;width:100%;max-width:600px;height:auto;"></td></tr>
<tr><td bgcolor="{C['amber']}" style="background:{C['amber']};height:6px;font-size:0;line-height:0;">&nbsp;</td></tr>
<tr><td bgcolor="{C['card']}" style="background:{C['card']};border-radius:0 0 20px 20px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
{chr(10).join(rows)}
</table>
</td></tr>
<tr><td align="center" class="lv-px" style="padding:28px {PX}px 8px;text-align:center;">{footer_html()}</td></tr>
</table>
</td></tr>
</table>
</body>
</html>
"""

# ---------------------------------------------------------------- Unlayer


class Ids:
    def __init__(self):
        self.n = {}

    def __call__(self, kind):
        self.n[kind] = self.n.get(kind, 0) + 1
        return self.n[kind]


def _meta(kind, n):
    return {"htmlID": f"u_{kind}_{n}", "htmlClassNames": f"u_{kind}"}


EDITABLE = {}  # Unlayer defaults every block to selectable, draggable and so on
LINKSTYLE = {"inherit": False, "linkColor": C["link"], "linkHoverColor": C["navy2"],
             "linkUnderline": True, "linkHoverUnderline": True}


def u_text(ids, snippet, pad):
    n = ids("content_text")
    return {"id": f"text_{n}", "type": "text", "values": {
        "containerPadding": pad, "anchor": "", "fontSize": "16px", "textAlign": "left",
        "lineHeight": "160%",
        "_meta": _meta("content_text", n), **EDITABLE, "text": snippet}}


def u_html(ids, snippet, pad):
    n = ids("content_html")
    return {"id": f"html_{n}", "type": "html", "values": {
        "html": snippet, "containerPadding": pad,
        "_meta": _meta("content_html", n), **EDITABLE}}


def u_button(ids, label, href, pad):
    n = ids("content_button")
    return {"id": f"button_{n}", "type": "button", "values": {
        "containerPadding": pad, "anchor": "",
        "href": {"name": "web", "values": {"href": href, "target": "_blank"}},
        "buttonColors": {"color": "#FFFFFF", "backgroundColor": C["navy"],
                         "hoverColor": "#FFFFFF", "hoverBackgroundColor": C["navy2"]},
        "size": {"autoWidth": True, "width": "100%"}, "fontSize": "16px",
        "fontFamily": {"label": "Sora", "value": FONT},
        "lineHeight": "120%", "textAlign": "left", "padding": "15px 28px", "border": {},
        "borderRadius": "12px", "displayCondition": None,
        "_meta": _meta("content_button", n), **EDITABLE,
        "text": f'<span style="font-weight:600;line-height:20px;">{inline(label)}</span>'}}


def u_image(ids, url, w, h, alt, pad, href=None, auto=False):
    n = ids("content_image")
    action = ({"name": "web", "values": {"href": href, "target": "_blank"}} if href
              else {"name": "web", "values": {"href": "", "target": "_blank"}})
    return {"id": f"image_{n}", "type": "image", "values": {
        "containerPadding": pad, "anchor": "",
        "src": {"url": url, "width": w, "height": h, "autoWidth": auto, "maxWidth": "100%"},
        "textAlign": "left" if href else "center", "altText": alt, "action": action,
        "displayCondition": None, "_meta": _meta("content_image", n), **EDITABLE}}


def u_divider(ids):
    n = ids("content_divider")
    return {"id": f"divider_{n}", "type": "divider", "values": {
        "width": "100%", "border": {"borderTopWidth": "6px", "borderTopStyle": "solid",
                                    "borderTopColor": C["amber"]},
        "textAlign": "center", "containerPadding": "0px", "anchor": "",
        "displayCondition": None, "_meta": _meta("content_divider", n), **EDITABLE}}


def u_row(ids, contents, bg="", radius="0px", padding="0px"):
    r, c = ids("row"), ids("column")
    return {"id": f"row_{r}", "cells": [1], "columns": [{
        "id": f"column_{c}", "contents": contents, "values": {
            "backgroundColor": bg, "padding": "0px", "border": {}, "borderRadius": radius,
            "_meta": _meta("column", c)}}],
        "values": {"displayCondition": None, "columns": False, "backgroundColor": "",
                   "columnsBackgroundColor": bg,
                   "backgroundImage": {"url": "", "fullWidth": True, "repeat": "no-repeat",
                                       "size": "custom", "position": "center"},
                   "padding": padding, "anchor": "", "hideDesktop": False,
                   "_meta": _meta("row", r), **EDITABLE}}


def email_design(meta, title, blocks):
    ids = Ids()
    rows = [
        u_row(ids, [u_image(ids, LOGO["url"], LOGO["w"], LOGO["h"], "Levuche",
                            f"26px {PX}px", href=SITE)], bg=C["navy"], radius="20px 20px 0px 0px",
              padding="32px 0px 0px"),
        u_row(ids, [u_image(ids, ASSET + HEROES[meta["hero"]], 1200, 400, "", "0px", auto=True),
                    u_divider(ids)], bg=C["navy"]),
    ]
    body = []
    for kind, snip, pad in body_items(title, blocks):
        if kind == "button":
            body.append(u_button(ids, *snip, pad))
        elif kind == "html":
            body.append(u_html(ids, snip, pad))
        elif kind == "spacer":
            body.append(u_text(ids, '<p style="margin:0;font-size:0;line-height:0;">&nbsp;</p>', pad))
        else:
            body.append(u_text(ids, snip, pad))
    rows.append(u_row(ids, body, bg=C["card"], radius="0px 0px 20px 20px"))
    foot = u_text(ids, footer_html(), f"28px {PX}px 40px")
    foot["values"]["textAlign"] = "center"
    rows.append(u_row(ids, [foot]))
    counters = {f"u_{k}": v for k, v in ids.n.items()}
    return {"counters": counters, "schemaVersion": 16, "body": {
        "id": f"body_{meta['id']}", "rows": rows, "headers": [], "footers": [],
        "values": {"contentWidth": "600px", "contentAlign": "center",
                   "fontFamily": {"label": "Sora", "value": FONT},
                   "textColor": C["text2"], "backgroundColor": C["bg"],
                   "preheaderText": preheader(blocks),
                   "linkStyle": {"body": True, "linkColor": C["link"],
                                 "linkHoverColor": C["navy2"], "linkUnderline": True,
                                 "linkHoverUnderline": True},
                   "backgroundImage": {"url": "", "fullWidth": True, "repeat": "no-repeat",
                                       "size": "custom", "position": "center"},
                   "_meta": {"htmlID": "u_body", "htmlClassNames": "u_body"}}}}

# ---------------------------------------------------------------- main


def merge_tags(text):
    return set(re.findall(r"\{\{\s*([\w.-]+)\s*\}\}", text))


def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    built = []
    for path in sorted((HERE / "content").glob("*.md")):
        meta, title, blocks = read_content(path)
        page = email_html(meta, title, blocks)
        design = email_design(meta, title, blocks)
        # Every merge tag the content uses must reach the sent HTML.
        missing = merge_tags(path.read_text().split("---", 2)[2]) - merge_tags(page)
        assert not missing, f"{meta['id']}: lost {missing}"
        assert len(page) < 102_000, f"{meta['id']}: over Gmail's 102 KB clip"
        (out / f"{meta['id']}.html").write_text(page)
        (out / f"{meta['id']}.design.json").write_text(json.dumps(design, indent=1, ensure_ascii=False))
        built.append(meta)
    (out / "manifest.json").write_text(json.dumps(
        [{k: m[k] for k in ("id", "category", "hero", "subject")} for m in built], indent=1, ensure_ascii=False))
    cards = "".join(
        f'<figure style="margin:0"><figcaption style="font:600 14px Sora,Arial;margin:0 0 8px;color:#14154A">'
        f'{m["id"]} <span style="font-weight:400;color:#5B5D7E">&middot; {html.escape(m["subject"])}</span></figcaption>'
        f'<iframe src="{m["id"]}.html" loading="lazy" style="width:640px;height:1100px;border:1px solid #DDE0F3;border-radius:12px;background:#fff"></iframe></figure>'
        for m in built)
    (out / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Levuche emails</title>'
        '<body style="margin:0;padding:32px;background:#E9EBF7;display:flex;flex-wrap:wrap;gap:32px">' + cards)
    print(f"built {len(built)} emails into {out}")


if __name__ == "__main__":
    main()
