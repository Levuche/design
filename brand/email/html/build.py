"""Build every Levuche email as Buildbase HTML plus an Unlayer design.

    python3 brand/email/html/build.py

Reads `content/<template id>.md` (a small header, then Markdown) and writes,
for each template, `out/<id>.html` (what sends), `out/<id>.txt` (its plain
text, from the same words) and `out/<id>.design.json` (the same email as native
Unlayer blocks, so it opens block by block in the Buildbase template editor).
`out/index.html` shows them all side by side.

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
    [if x]...[end]        there only when the field x is set and not empty.
                          Around whole lines it takes the paragraph, row or
                          button with it; inside a sentence only its words.
                          One may stand in another, no deeper, and there is
                          no else. Of buttons in blocks one shows at a time

Optional in the header: `preview` (the line an inbox shows after the subject;
without it the first paragraph), `footer` (one of FOOTERS; without it the
site's links) and `typed` (the fields that hold a person's own words, which
get a <bdi> of their own).

Pictures are hosted as public Buildbase assets (see README.md).
"""

import html
import itertools
import json
import os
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
_ASSETS = json.loads(
    Path(os.environ.get("EMAIL_ASSETS", HERE / "assets.local.json")).read_text())
ASSET = _ASSETS["base"]
LOGO = {"url": ASSET + _ASSETS["logo"], "w": 140, "h": 37}
HEROES = _ASSETS["heroes"]
SITE = "https://levuche.com"
FOOTER_LINKS = [("levuche.com", SITE), ("Help", SITE + "/contact"),
                ("Privacy", SITE + "/privacy"), ("Terms", SITE + "/terms")]
OWNER = ("Jagodana LLC", "https://jagodana.com")

# Who an email is for decides what stands under it: one line each. An email
# about an order or a sale has no other links, so nothing in it reads as an ad.
_SELLER = "You get this because you own or help run {{siteName}} on Levuche."
FOOTERS = {
    "buyer": ["Sold by {{sellerName}}[if sellerLegalName] ({{sellerLegalName}})[end]",
              "[if sellerAddress]{{sellerAddress}}[end]",
              "{{sellerName}} sells this through Levuche, which hosts the site. How buying works: "
              f"[levuche.com/buying-from-a-creator]({SITE}/buying-from-a-creator)"],
    # An email nobody can turn off, and one a person can.
    "seller": [_SELLER],
    "seller-choice": [_SELLER + "[if canChoose] Choose which emails you get: "
                      "Store, under Emails you get.[end]"],
    # What a teammate did to the page: everyone on its team may get it, and
    # each person chooses for themselves.
    "team-choice": ["You get this because you're on the team of {{workspaceName}} on Levuche. "
                    "To choose which emails you get, open Account from the menu under your "
                    "name, then Notifications."],
    # One about the page's money or its selling account, which nobody can turn
    # off: it goes to the owner and the admins.
    "team-owners": ["You get this because you own or help run {{workspaceName}} on Levuche."],
}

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


MARK = re.compile(r"\[if ([\w.-]+)\]|\[end\]")
_block = itertools.count()  # tells two blocks on the same field apart


def check_marks(text: str):
    """Every [if x] has its [end], and none is deeper than one in another."""
    depth = 0
    for m in MARK.finditer(text):
        depth += 1 if m.group(1) else -1
        if depth < 0:
            raise ValueError("an [end] with no [if]")
        if depth > 2:
            raise ValueError(f"{m.group()} is deeper than one block in another")
    if depth:
        raise ValueError("an [if] with no [end]")
    odd = re.search(r"\[(?:#?if|/if|else|each|end)\b[^\]]*\](?!\()", MARK.sub("", text))
    if odd:
        raise ValueError(f"{odd.group()} is no mark this file knows")


def tags(text: str) -> str:
    """[if x]...[end] as Buildbase reads it: {{#if x}}...{{/if}}."""
    return MARK.sub(lambda m: "{{#if %s}}" % m.group(1) if m.group(1) else "{{/if}}", text)


def marked_lines(text: str, ifs=()):
    """[(line, ifs)]: each line with the blocks that hold the whole of it."""
    out = []
    while text:
        whole, depth = None, 0
        for m in MARK.finditer(text) if re.match(r"\[if ", text) else ():
            depth += 1 if m.group(1) else -1
            if not depth:
                whole = re.match(r"[ \t]*(?:\n|$)", text[m.end():]) and m
                break
        if whole:
            opened = MARK.match(text)
            out += marked_lines(text[opened.end():whole.start()],
                                ifs + ((opened.group(1), next(_block)),))
            text = text[whole.end():].partition("\n")[2]
        else:
            line, _, text = text.partition("\n")
            out.append((tags(line), ifs))
    return out


def chunks_of(md: str):
    """[[(line, ifs)]]: the lines that make one element. A blank line ends it,
    and so does a block, except among the rows of one list."""
    chunks, last = [], None
    for line, ifs in marked_lines(md.strip()):
        kind = line[:2] if line[:2] in ("- ", "> ") else ""
        if not line.strip():
            last = None
            continue
        if last and (kind == last[0] == "- "
                     or (ifs == last[1] and (not ifs or kind == last[0]))):
            chunks[-1].append((line, ifs))
        else:
            chunks.append([(line, ifs)])
        last = (kind, ifs)
    return chunks


def shared(all_ifs):
    """The blocks that hold every one of these."""
    return tuple(a[0] for a in itertools.takewhile(lambda a: len(set(a)) == 1, zip(*all_ifs)))


def in_blocks(parts):
    """[(ifs, text)] -> [text], each block's tags at its first and last text."""
    out, on = [], ()
    for ifs, text in [*parts, ((), "")]:
        same = len(shared([on, ifs]))
        if out:
            out[-1] += "{{/if}}" * (len(on) - same)
        out.append("".join("{{#if %s}}" % name for name, _ in ifs[same:]) + text)
        on = ifs
    return out[:-1]


def parse(md: str):
    """Markdown -> ([title], [block]). A title is (text, ifs), a block is
    (kind, data, ifs): `ifs` are the [if x] around it, the outer one first."""
    check_marks(md)
    blocks, titles = [], []
    buttons = 0
    for i, chunk in enumerate(chunks_of(md)):
        lines = [line for line, _ in chunk]
        ifs = shared([row for _, row in chunk])
        text = "\n".join(lines)
        first = lines[0]
        if first.startswith("## ") and (i == 0 or (ifs and i == len(titles))):
            titles.append((first[3:].strip(), ifs))
            continue
        if re.fullmatch(r"##\s*\{\{[\w.-]+\}\}", first) and len(lines) == 1:
            blocks.append(("code", first[2:].strip(), ifs))
        elif all(l.startswith("> ") or l == ">" for l in lines):
            blocks.append(("quote", " ".join(l[2:] for l in lines), ifs))
        elif all(re.match(r"^- ", l) for l in lines):
            items = [l[2:] for l in lines]
            if all(re.match(r"^[A-Z][^.:]{0,40}: ", it) for it in items):
                blocks.append(("details", [(*it.split(": ", 1), row[len(ifs):])
                                           for it, (_, row) in zip(items, chunk)], ifs))
            elif any(row != ifs for _, row in chunk):
                raise ValueError("only rows of \"Label: value\" can be in a block one by one")
            else:
                blocks.append(("list", items, ifs))
        elif all(re.match(r"^\d+\. ", l) for l in lines):
            blocks.append(("steps", [re.sub(r"^\d+\. ", "", l) for l in lines], ifs))
        elif m := re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", text):
            kind = "button" if buttons == 0 else "link"
            # One in a block may not be there, so it uses up no place.
            buttons += not ifs
            blocks.append((kind, (m.group(1), m.group(2)), ifs))
        elif re.fullmatch(r"\*[^*].*[^*]\*", text):
            blocks.append(("note", text[1:-1], ifs))
        else:
            blocks.append(("p", " ".join(lines), ifs))
    return titles, blocks


def read_content(path: Path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta = dict(l.split(": ", 1) for l in m.group(1).split("\n"))
    try:
        for key in ("subject", "preview"):
            if key in meta:
                check_marks(meta[key])
                meta[key] = tags(meta[key])
        titles, blocks = parse(m.group(2))
    except ValueError as wrong:
        raise SystemExit(f"{path.name}: {wrong}")
    return meta, titles, blocks


def preheader(meta, blocks) -> str:
    """The header's `preview`, or the first plain sentence, never a code or a
    link (it shows on lock screens)."""
    if "preview" in meta:
        return meta["preview"]
    for kind, data, ifs in blocks:
        if kind == "p" and not ifs and "{{code}}" not in data and "{{link}}" not in data:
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


def snip_p(text, lines=False):
    """`lines`: the sender's own line breaks stay, for a field that holds a
    short list (a day's changes, a week's numbers), one to a line."""
    keep = "white-space:pre-line;" if lines else ""
    return f'<p style="{p_style()}{keep}">{inline(text)}</p>'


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
    # The line between two rows is the lower one's, but a row that may be
    # missing brings its own when nothing sure stands above it.
    sure = next((n for n, row in enumerate(rows) if not row[2]), 0)
    for n, (label, value, ifs) in enumerate(rows):
        top = "" if n == 0 else f"border-top:1px solid {C['border']};"
        if n <= sure:
            top = f"border-bottom:1px solid {C['border']};" if n < sure else ""
        cells.append((ifs,
            f'<tr><td style="{top}padding:12px 18px;width:34%;vertical-align:top;">'
            f'<p style="{p_style(13, 20, C["text3"], 600)}">{inline(label)}</p></td>'
            f'<td style="{top}padding:12px 18px 12px 0;vertical-align:top;">'
            f'<p style="{p_style(15, 20, C["text"])}">{inline(value)}</p></td></tr>'))
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background:{C["bg"]};border:1px solid {C["border"]};border-radius:14px;">'
            + "".join(in_blocks(cells)) + "</table>")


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


def grey_link(label, href):
    return f'<a href="{href}" style="color:{C["text3"]};text-decoration:underline;">{label}</a>'


def typed_apart(snippet, meta):
    """A person's own words in <bdi>, so a name in another script keeps to itself."""
    for field in filter(None, re.split(r",\s*", meta.get("typed", ""))):
        snippet = snippet.replace("{{%s}}" % field, "<bdi>{{%s}}</bdi>" % field)
    return snippet


def keeps_lines(meta, text) -> bool:
    """A paragraph that prints a field named in the header's `lines`."""
    return any("{{%s}}" % field in text
               for field in filter(None, re.split(r",\s*", meta.get("lines", ""))))


def footer_lines(meta):
    """[(line, ifs)] of the email's own footer, or None for the site's links."""
    if "footer" not in meta:
        return None
    return marked_lines("\n".join(FOOTERS[meta["footer"]]))


def footer_html(meta):
    lines = footer_lines(meta)
    if lines is None:
        links = " &nbsp;&middot;&nbsp; ".join(grey_link(t, u) for t, u in FOOTER_LINKS)
        top = f'<p style="{p_style(13, 20, C["text3"])}">{links}</p>'
    else:
        top = typed_apart("".join(in_blocks(
            [(ifs, f'<p style="{p_style(13, 20, C["text3"])}">'
              + re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: grey_link(*m.groups()),
                       html.escape(line, quote=False)) + "</p>")
             for line, ifs in lines])), meta)
    return (top +
            f'<p style="margin:10px 0 0;font-family:{FONT};font-size:12px;line-height:18px;color:{C["text3"]};">'
            f'&copy; 2026 {grey_link(*OWNER)}. '
            f'Levuche is a product managed by {OWNER[0]}.</p>')

# ---------------------------------------------------------------- the email


def body_items(meta, titles, blocks):
    """[(kind, snippet, padding, ifs)] in order, title first."""
    items = [("title", snip_title(title), f"40px {PX}px 16px", ifs) for title, ifs in titles]
    for kind, data, ifs in blocks:
        if kind == "button":
            items.append(("button", data, f"8px {PX}px 24px", ifs))
        elif kind == "link":
            items.append(("text", snip_link(*data), f"0px {PX}px 20px", ifs))
        elif kind in ("code", "quote", "details"):
            items.append(("html", SNIP[kind](data), f"4px {PX}px 24px", ifs))
        elif kind in ("list", "steps"):
            items.append(("html", SNIP[kind](data), f"0px {PX}px 10px", ifs))
        elif kind == "p" and keeps_lines(meta, data):
            items.append(("text", snip_p(data, lines=True), f"0px {PX}px 18px", ifs))
        else:
            items.append(("text", SNIP[kind](data), f"0px {PX}px 18px", ifs))
    items.append(("spacer", "", f"0px {PX}px 20px", ()))
    return [(kind, snip if kind == "button" else typed_apart(snip, meta), pad, ifs)
            for kind, snip, pad, ifs in items]


def email_html(meta, titles, blocks):
    hero = ASSET + HEROES[meta["hero"]]
    rows = []
    for kind, snip, pad, ifs in body_items(meta, titles, blocks):
        if kind == "spacer":
            rows.append((ifs, '<tr><td style="height:20px;font-size:0;line-height:0;">&nbsp;</td></tr>'))
            continue
        if kind == "button":
            snip = snip_button(*snip)
        rows.append((ifs, f'<tr><td class="lv-px" style="padding:{pad};">{snip}</td></tr>'))
    pre = html.escape(preheader(meta, blocks), quote=False)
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
{chr(10).join(in_blocks(rows))}
</table>
</td></tr>
<tr><td align="center" class="lv-px" style="padding:28px {PX}px 8px;text-align:center;">{footer_html(meta)}</td></tr>
</table>
</td></tr>
</table>
</body>
</html>
"""

# ---------------------------------------------------------------- plain text


def plain(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: m.group(2) if m.group(2).endswith("//" + m.group(1))
                  else f"{m.group(1)}: {m.group(2)}", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"\1", text)


def text_details(rows) -> str:
    """One "Label: value" a line. A row that may be missing takes its line
    break with it: the one before it, or the one after it at the top."""
    sure = next((n for n, row in enumerate(rows) if not row[2]), 0)
    return "".join(in_blocks(
        [(ifs, ("\n" if n > sure else "") + plain(f"{label}: {value}") + ("\n" if n < sure else ""))
         for n, (label, value, ifs) in enumerate(rows)]))


TEXT = {
    "code": lambda data: data,
    "quote": lambda data: "> " + plain(data),
    "details": text_details,
    "list": lambda data: "\n".join("- " + plain(it) for it in data),
    "steps": lambda data: "\n".join(f"{n}. {plain(it)}" for n, it in enumerate(data, 1)),
    "button": lambda data: f"{plain(data[0])}:\n{data[1]}",
    "link": lambda data: f"{plain(data[0])}:\n{data[1]}",
}


def email_text(meta, titles, blocks) -> str:
    """The plain-text part. Each element brings the blank line above it, so
    one that isn't there leaves no gap."""
    parts = [(ifs, plain(title)) for title, ifs in titles]
    parts += [(ifs, "\n\n" + TEXT.get(kind, plain)(data)) for kind, data, ifs in blocks]
    parts.append(((), "\n\n-- \n"))
    lines = footer_lines(meta)
    if lines is None:
        lines = [(t if u.endswith("//" + t) else f"{t}: {u}", ()) for t, u in FOOTER_LINKS]
    parts += [(ifs, ("\n" if n else "") + plain(line)) for n, (line, ifs) in enumerate(lines)]
    parts.append(((), f"\n© 2026 {OWNER[0]}. Levuche is a product managed by {OWNER[0]}.\n"))
    return "".join(in_blocks(parts))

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


def email_design(meta, titles, blocks):
    ids = Ids()
    rows = [
        u_row(ids, [u_image(ids, LOGO["url"], LOGO["w"], LOGO["h"], "Levuche",
                            f"26px {PX}px", href=SITE)], bg=C["navy"], radius="20px 20px 0px 0px",
              padding="32px 0px 0px"),
        u_row(ids, [u_image(ids, ASSET + HEROES[meta["hero"]], 1200, 400, "", "0px", auto=True),
                    u_divider(ids)], bg=C["navy"]),
    ]
    body = []
    for kind, snip, pad, ifs in body_items(meta, titles, blocks):
        if kind == "button":
            body.append(u_button(ids, *snip, pad))
        elif kind == "html":
            body.append(u_html(ids, snip, pad))
        elif kind == "spacer":
            body.append(u_text(ids, '<p style="margin:0;font-size:0;line-height:0;">&nbsp;</p>', pad))
        else:
            body.append(u_text(ids, snip, pad))
        if ifs:
            names = [name for name, _ in ifs]
            body[-1]["values"]["displayCondition"] = {
                "type": "Only when set", "label": " and ".join(names), "description": "",
                "before": "".join("{{#if %s}}" % name for name in names),
                "after": "{{/if}}" * len(names)}
    rows.append(u_row(ids, body, bg=C["card"], radius="0px 0px 20px 20px"))
    foot = u_text(ids, footer_html(meta), f"28px {PX}px 40px")
    foot["values"]["textAlign"] = "center"
    rows.append(u_row(ids, [foot]))
    counters = {f"u_{k}": v for k, v in ids.n.items()}
    return {"counters": counters, "schemaVersion": 16, "body": {
        "id": f"body_{meta['id']}", "rows": rows, "headers": [], "footers": [],
        "values": {"contentWidth": "600px", "contentAlign": "center",
                   "fontFamily": {"label": "Sora", "value": FONT},
                   "textColor": C["text2"], "backgroundColor": C["bg"],
                   "preheaderText": preheader(meta, blocks),
                   "linkStyle": {"body": True, "linkColor": C["link"],
                                 "linkHoverColor": C["navy2"], "linkUnderline": True,
                                 "linkHoverUnderline": True},
                   "backgroundImage": {"url": "", "fullWidth": True, "repeat": "no-repeat",
                                       "size": "custom", "position": "center"},
                   "_meta": {"htmlID": "u_body", "htmlClassNames": "u_body"}}}}

# ---------------------------------------------------------------- main


def merge_tags(text):
    """The fields a text prints, and as "#if x" those that a block asks for."""
    return set(re.findall(r"\{\{\s*((?:#if )?[\w.-]+)\s*\}\}", text))


def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    built = []
    for path in sorted((HERE / "content").glob("*.md")):
        meta, titles, blocks = read_content(path)
        page = email_html(meta, titles, blocks)
        text = email_text(meta, titles, blocks)
        design = email_design(meta, titles, blocks)
        # Every field and block the content uses must reach what is sent.
        for sent in (page, text):
            missing = merge_tags(tags(path.read_text().split("---", 2)[2])) - merge_tags(sent)
            assert not missing, f"{meta['id']}: lost {missing}"
            assert sent.count("{{#if ") == sent.count("{{/if}}"), f"{meta['id']}: a block is open"
        assert len(page) < 102_000, f"{meta['id']}: over Gmail's 102 KB clip"
        (out / f"{meta['id']}.html").write_text(page)
        (out / f"{meta['id']}.txt").write_text(text)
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
