"""Draw a blog post's cover: the title on the left and, on the right, one
flat picture of what the post is about, drawn from the post's own content.
No stock photos, no AI pictures: shapes, the brand fonts and a few words.

    python3 -I brand/blog-cover/cover.py spec.json --out /tmp/<slug>-cover.png

--fonts and --logo default to brand/fonts and brand/logo/png in this repo.
Run with no spec to remake the examples in brand/blog-cover/examples/.

Spec fields (JSON):

  "title"        the post title, short form (fits in three lines)
  "eyebrow"      the lane: "Guides", "Compare" or "Explainers"
  "line"         optional, one short line under the title (from In short)
  "theme"        optional: navy, forest, slate, plum, cream, mist
                 (default: picked from the slug, so posts next to each
                 other on the blog page differ)
  "slug"         the post slug (picks the theme when none is given)
  "art"          the picture: {"kind": ..., fields below}

Picture kinds. Pick the one that shows the post's main point; every word or
number in it must also be in the post.

  phone      a page on a phone: "name", "items": [["Preset pack", "$12"], ...],
             "button": "Buy now"            (selling pages, prices, link in bio)
  chat       a DM thread: "messages": [["in", "how much?"], ["out", "..."]]
                                             (DMs, followers, questions)
  checklist  a clipboard: "items": ["Price", "Buy button", ...], "done": 4
                                             (checklists, what a page needs)
  versus     two cards: "left": {"name": "...", "points": ["..."], "good": false},
             "right": {...}, optional "badge": "or"   (one thing or another)
             Each card may set "mark": "check", "cross" or "dot". A cross
             says a point is a downside, so use it only for one the post
             itself calls a downside; another product's plain facts (its
             price, "free", what it includes) take "dot".
  grid       many small squares against one: "count": 36, "columns": 6,
             "caption": "36 monthly payments", "badge": "$9", "badge_line": "once"
                                             (subscriptions against paying once)
  bubbles    circles sized by value: "values": [95, 91, 90, 88], "highlight": 0,
             "caption": "How much of each sale you keep"   (fees, shares)
  bars       "values": [29, 19, 9], "labels": ["A", "B", "C"], "highlight": 2,
             "unit": "$"                     (three to five prices)
  steps      "steps": ["Add a product", "Set a price", "Share the link"]
                                             (how-to guides)
  lock       a checkout card with a lock: "lines": ["Card checkout", ...],
             "tag": "Secure"                 (safety, payments, trust)

The picture is 1200x630 PNG, drawn at twice the size and scaled down so the
edges are smooth. Needs Pillow.
"""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

S = 2  # drawn at twice the size, scaled down at the end
W, H = 1200, 630
LEFT = 84
TEXT_W = 560  # title column width
ART = (690, 70, 1140, 560)  # the picture's box

AMBER = (255, 182, 39)
WHITE = (255, 255, 255)

# Each theme: background, a softer panel, the title, body text, the label
# colour, and the picture's main and second colours. Dark themes use the
# white logo, light ones the navy logo.
THEMES = {
    "navy": dict(bg=(36, 37, 122), panel=(52, 54, 148), title=WHITE, body=(201, 203, 242),
                 label=AMBER, main=AMBER, second=(129, 132, 222), ink=(20, 21, 74), dark=True),
    "forest": dict(bg=(21, 51, 48), panel=(31, 70, 66), title=WHITE, body=(190, 214, 206),
                   label=AMBER, main=AMBER, second=(77, 143, 128), ink=(16, 38, 36), dark=True),
    "slate": dict(bg=(33, 52, 89), panel=(45, 69, 115), title=WHITE, body=(196, 208, 232),
                  label=(255, 166, 102), main=(255, 152, 84), second=(250, 207, 170), ink=(24, 37, 64), dark=True),
    "plum": dict(bg=(64, 31, 82), panel=(84, 45, 106), title=WHITE, body=(222, 202, 236),
                 label=AMBER, main=AMBER, second=(186, 140, 222), ink=(45, 20, 60), dark=True),
    "cream": dict(bg=(250, 246, 236), panel=(240, 232, 214), title=(20, 21, 74), body=(70, 66, 92),
                  label=(36, 37, 122), main=(36, 37, 122), second=AMBER, ink=(20, 21, 74), dark=False),
    "mist": dict(bg=(238, 239, 252), panel=(224, 226, 248), title=(20, 21, 74), body=(58, 59, 92),
                 label=(36, 37, 122), main=(36, 37, 122), second=(255, 182, 39), ink=(20, 21, 74), dark=False),
}
ORDER = ["navy", "forest", "slate", "cream", "plum", "mist"]

FONTS = Path(".")


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Sora-{weight}.ttf"), size * S)


def s(*v):
    return tuple(round(x * S) for x in v)


def wrap(draw, text, face, width):
    lines, line = [], ""
    for word in str(text).split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=face) <= width * S or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines or [""]


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def text_c(draw, xy, text, face, fill):
    """Text centred on a point."""
    w = draw.textlength(text, font=face)
    box = face.getbbox(text)
    draw.text((xy[0] * S - w / 2, xy[1] * S - (box[1] + box[3]) / 2), text, font=face, fill=fill)


def fit(draw, text, face_weight, size, width):
    """Shrink a label until it fits on one line."""
    while size > 12:
        face = font(face_weight, size)
        if draw.textlength(text, font=face) <= width * S:
            return face
        size -= 1
    return font(face_weight, 12)


def shadow(img, box, radius, t):
    """A soft drop shadow under a card."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle(s(x0 + 6, y0 + 14, x1 + 6, y1 + 14), radius=radius * S, fill=(0, 0, 0, 70 if t["dark"] else 30))
    from PIL import ImageFilter

    layer = layer.filter(ImageFilter.GaussianBlur(14 * S))
    img.alpha_composite(layer)


def card(img, box, radius, fill, t, outline=None):
    shadow(img, box, radius, t)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(s(*box), radius=radius * S, fill=fill, outline=outline, width=2 * S if outline else 0)
    return d


def check(d, cx, cy, r, fill, mark=WHITE):
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=fill)
    d.line(s(cx - r * 0.45, cy, cx - r * 0.1, cy + r * 0.38, cx + r * 0.5, cy - r * 0.35), fill=mark, width=max(2, round(r * 0.28)) * S, joint="curve")


def cross(d, cx, cy, r, fill, mark=WHITE):
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=fill)
    k = r * 0.38
    d.line(s(cx - k, cy - k, cx + k, cy + k), fill=mark, width=max(2, round(r * 0.26)) * S)
    d.line(s(cx - k, cy + k, cx + k, cy - k), fill=mark, width=max(2, round(r * 0.26)) * S)


# ---------------------------------------------------------------- pictures


def art_phone(img, a, t):
    x0, y0, x1, y1 = ART
    cx = (x0 + x1) / 2
    pw, ph = 250, 470
    px0, py0 = cx - pw / 2 + 30, y0 + 10
    d = card(img, (px0, py0, px0 + pw, py0 + ph), 38, t["ink"], t)
    d.rounded_rectangle(s(px0 + 12, py0 + 12, px0 + pw - 12, py0 + ph - 12), radius=28 * S, fill=WHITE)
    d.rounded_rectangle(s(cx + 30 - 36, py0 + 22, cx + 30 + 36, py0 + 34), radius=6 * S, fill=t["ink"])
    # avatar and name
    ax = px0 + pw / 2
    d.ellipse(s(ax - 30, py0 + 58, ax + 30, py0 + 118), fill=t["second"] if not t["dark"] else t["main"])
    text_c(d, (ax, py0 + 140), a.get("name", ""), fit(d, a.get("name", ""), 700, 20, pw - 50), (20, 21, 74))
    y = py0 + 172
    for name, price in a.get("items", [])[:3]:
        d.rounded_rectangle(s(px0 + 26, y, px0 + pw - 26, y + 56), radius=12 * S, fill=(244, 245, 252), outline=(227, 229, 243), width=2 * S)
        d.rounded_rectangle(s(px0 + 36, y + 10, px0 + 72, y + 46), radius=8 * S, fill=mix(t["main"], WHITE, 0.55))
        d.text(s(px0 + 82, y + 17), name, font=fit(d, name, 600, 16, pw - 180), fill=(20, 21, 74))
        pf = font(700, 17)
        d.text((s(px0 + pw - 34, 0)[0] - d.textlength(price, font=pf), s(0, y + 17)[1]), price, font=pf, fill=(36, 37, 122))
        y += 68
    btn = a.get("button", "Buy now")
    d.rounded_rectangle(s(px0 + 26, py0 + ph - 84, px0 + pw - 26, py0 + ph - 34), radius=25 * S, fill=AMBER)
    text_c(d, (px0 + pw / 2, py0 + ph - 59), btn, font(700, 19), (20, 21, 74))
    # a price tag floating beside the phone
    tag = a.get("tag")
    if tag:
        tx, ty = px0 - 112, py0 + 236
        d = card(img, (tx, ty, tx + 150, ty + 70), 16, t["main"], t)
        text_c(d, (tx + 75, ty + 35), tag, fit(d, tag, 700, 26, 130), t["ink"] if t["main"] == AMBER or t["main"][0] > 200 else WHITE)


def art_chat(img, a, t):
    x0, y0, x1, y1 = ART
    msgs = a.get("messages", [])[:5]
    y = y0 + 30
    for side, words in msgs:
        face = font(600, 22)
        lines = wrap(ImageDraw.Draw(img), words, face, 250)
        bw = max(ImageDraw.Draw(img).textlength(l, font=face) for l in lines) / S + 44
        bh = 26 * len(lines) + 30
        if side == "in":
            bx0 = x0 + 10
            fill, ink = (WHITE if t["dark"] else (255, 255, 255)), (20, 21, 74)
        else:
            bx0 = x1 - 10 - bw
            fill, ink = t["main"], (t["ink"] if t["main"] == AMBER or sum(t["main"]) > 500 else WHITE)
        d = card(img, (bx0, y, bx0 + bw, y + bh), 22, fill, t)
        ly = y + 15
        for l in lines:
            d.text(s(bx0 + 22, ly), l, font=face, fill=ink)
            ly += 26
        y += bh + 22
    badge = a.get("badge")
    if badge:
        d = ImageDraw.Draw(img)
        bx, by = x0 + 30, y1 - 50
        d.ellipse(s(bx - 26, by - 26, bx + 26, by + 26), fill=t["second"])
        text_c(d, (bx, by), badge, font(700, 22), t["ink"] if not t["dark"] else WHITE)


def art_checklist(img, a, t):
    x0, y0, x1, y1 = ART
    items = a.get("items", [])[:6]
    done = a.get("done", len(items))
    cw = 330
    cx0 = (x0 + x1) / 2 - cw / 2 + 20
    ch = 120 + 58 * len(items)
    cy0 = y0 + (y1 - y0 - ch) / 2 + 10
    d = card(img, (cx0, cy0, cx0 + cw, cy0 + ch), 22, (253, 252, 248), t)
    d.rounded_rectangle(s(cx0 + cw / 2 - 60, cy0 - 18, cx0 + cw / 2 + 60, cy0 + 22), radius=12 * S, fill=t["ink"])
    y = cy0 + 62
    for i, item in enumerate(items):
        if i < done:
            check(d, cx0 + 50, y + 16, 16, (36, 160, 110))
            col = (20, 21, 74)
        else:
            d.ellipse(s(cx0 + 34, y, cx0 + 66, y + 32), outline=(190, 192, 214), width=3 * S)
            col = (91, 93, 126)
        d.text(s(cx0 + 82, y + 3), item, font=fit(d, item, 600, 21, cw - 110), fill=col)
        y += 58


def art_versus(img, a, t):
    x0, y0, x1, y1 = ART
    gap = 26
    cw = (x1 - x0 - gap) / 2
    for i, key in enumerate(["left", "right"]):
        c = a.get(key, {})
        good = c.get("good", key == "right")
        bx0 = x0 + i * (cw + gap)
        by0 = y0 + (40 if good else 70)
        bh = 400 if good else 360
        fill = WHITE if good else mix(t["panel"], WHITE, 0.0 if t["dark"] else 0.4)
        ink = (20, 21, 74) if good or not t["dark"] else t["body"]
        d = card(img, (bx0, by0, bx0 + cw, by0 + bh), 22, fill, t, outline=AMBER if good else None)
        name = c.get("name", "")
        nl = wrap(d, name, font(700, 23), cw - 40)[:2]
        ny = by0 + 28
        for l in nl:
            d.text(s(bx0 + 22, ny), l, font=font(700, 23), fill=ink)
            ny += 30
        y = ny + 22
        for p in c.get("points", [])[:4]:
            mark = c.get("mark", "check" if good else "cross")
            if mark == "dot":  # a plain fact, neither a plus nor a minus
                d.ellipse(s(bx0 + 30, y + 7, bx0 + 42, y + 19), fill=t["second"] if not good else (120, 122, 170))
            else:
                (check if mark == "check" else cross)(d, bx0 + 36, y + 13, 13, (36, 160, 110) if mark == "check" else (200, 90, 90))
            pl = wrap(d, p, font(400, 18), cw - 80)[:2]
            for l in pl:
                d.text(s(bx0 + 58, y + 1), l, font=font(400, 18), fill=ink)
                y += 24
            y += 22
    badge = a.get("badge", "or")
    d = ImageDraw.Draw(img)
    mx = x0 + cw + gap / 2
    d.ellipse(s(mx - 30, y0 + 210, mx + 30, y0 + 270), fill=AMBER)
    text_c(d, (mx, y0 + 240), badge, font(700, 22), (20, 21, 74))


def art_grid(img, a, t):
    x0, y0, x1, y1 = ART
    n = int(a.get("count", 36))
    cols = int(a.get("columns", 6))
    rows = -(-n // cols)
    gap = 12
    badge_room = 110 if a.get("badge") else 0
    # shrink the squares so a wide grid and its badge stay inside the box
    cell = min(40, (x1 - x0 - 20 - badge_room - (cols - 1) * gap) / cols)
    gw = cols * cell + (cols - 1) * gap
    gx0 = x0 + 10
    gy0 = y0 + (y1 - y0 - (rows * (cell + gap))) / 2 - 10
    d = ImageDraw.Draw(img)
    for k in range(n):
        r, c = divmod(k, cols)
        shade = 0.25 + 0.5 * (((k * 7) % 5) / 4)
        col = mix(t["panel"], t["second"], 0.25 + shade * 0.55)
        d.rounded_rectangle(s(gx0 + c * (cell + gap), gy0 + r * (cell + gap), gx0 + c * (cell + gap) + cell, gy0 + r * (cell + gap) + cell), radius=6 * S, fill=col)
    cap = a.get("caption")
    if cap:
        d.text(s(gx0, gy0 + rows * (cell + gap) + 12), cap, font=font(600, 18), fill=t["body"])
    badge = a.get("badge")
    if badge:
        bx0 = gx0 + gw - 40
        by0 = gy0 + rows * (cell + gap) / 2 - 80
        d = card(img, (bx0, by0, bx0 + 150, by0 + 150), 22, AMBER, t)
        text_c(d, (bx0 + 75, by0 + 64), badge, fit(d, badge, 700, 52, 130), (20, 21, 74))
        bl = a.get("badge_line", "")
        if bl:
            text_c(d, (bx0 + 75, by0 + 112), bl, font(600, 20), (20, 21, 74))


def art_bubbles(img, a, t):
    x0, y0, x1, y1 = ART
    vals = [float(v) for v in a.get("values", [])][:7]
    hi = a.get("highlight", 0)
    top = max(vals) if vals else 1
    lo = min(vals) if vals else 0
    span = (top - lo) or 1
    rs = [44 + 46 * (v - lo) / span for v in vals]
    overlap = 22
    total = sum(2 * r for r in rs) - overlap * (len(rs) - 1)
    scale = min(1.15, (x1 - x0 + 30) / total)
    x = x0 - 10 + max(0, ((x1 - x0 + 30) - total * scale) / 2)
    cy = (y0 + y1) / 2 - 10
    d = ImageDraw.Draw(img)
    n = max(len(rs) - 1, 1)
    for i, r in enumerate(rs):
        r *= scale
        col = t["main"] if i == hi else mix(t["second"], t["panel"], 0.15 + 0.55 * i / n)
        d.ellipse(s(x, cy - r, x + 2 * r, cy + r), fill=col, outline=mix(col, t["bg"], 0.35), width=5 * S)
        if i == hi and a.get("labels"):
            text_c(d, (x + r, cy), a["labels"][i], fit(d, a["labels"][i], 700, 30, 2 * r - 20), t["ink"])
        x += 2 * r - overlap * scale
    cap = a.get("caption")
    if cap:
        d.text(s(x0 + 10, cy + 120), cap, font=font(600, 19), fill=t["body"])


def art_bars(img, a, t):
    x0, y0, x1, y1 = ART
    vals = [float(v) for v in a.get("values", [])][:5]
    labels = a.get("labels", [""] * len(vals))
    hi = a.get("highlight", len(vals) - 1)
    unit = a.get("unit", "")
    top = max(vals) if vals else 1
    n = len(vals)
    bw = min(90, (x1 - x0 - 30 * (n - 1)) / max(n, 1))
    base = y1 - 70
    x = x0 + ((x1 - x0) - (n * bw + (n - 1) * 30)) / 2
    for i, v in enumerate(vals):
        h = 40 + 300 * v / top
        col = AMBER if i == hi else mix(t["panel"], t["second"], 0.5)
        d = card(img, (x, base - h, x + bw, base), 14, col, t) if i == hi else ImageDraw.Draw(img)
        if i != hi:
            d.rounded_rectangle(s(x, base - h, x + bw, base), radius=14 * S, fill=col)
        num = f"{unit}{v:,.0f}" if float(v).is_integer() else f"{unit}{v:,.2f}"
        text_c(d, (x + bw / 2, base - h - 24), num, font(700, 22), t["title"])
        text_c(d, (x + bw / 2, base + 26), labels[i], fit(d, labels[i], 600, 17, bw + 24), t["body"])
        x += bw + 30


def art_steps(img, a, t):
    x0, y0, x1, y1 = ART
    steps = a.get("steps", [])[:4]
    n = len(steps)
    gap = (y1 - y0 - 40) / max(n, 1)
    d = ImageDraw.Draw(img)
    cx = x0 + 60
    d.line(s(cx, y0 + 40 + 36, cx, y0 + 40 + gap * (n - 1) + 36), fill=mix(t["panel"], t["second"], 0.5), width=6 * S)
    for i, st in enumerate(steps):
        y = y0 + 40 + gap * i
        d = card(img, (cx + 50, y + 4, x1 - 10, y + 68), 18, WHITE if t["dark"] else WHITE, t)
        d.ellipse(s(cx - 34, y + 2, cx + 34, y + 70), fill=AMBER if i == n - 1 else t["main"] if not t["dark"] else mix(t["panel"], WHITE, 0.15), outline=AMBER, width=3 * S)
        text_c(d, (cx, y + 36), str(i + 1), font(700, 28), (20, 21, 74) if i == n - 1 or not t["dark"] and t["main"] == AMBER else WHITE)
        d.text(s(cx + 72, y + 22), st, font=fit(d, st, 600, 21, x1 - cx - 100), fill=(20, 21, 74))


def art_lock(img, a, t):
    x0, y0, x1, y1 = ART
    lines = a.get("lines", [])[:4]
    cw, ch = 360, 60 + 64 * len(lines)
    cx0 = (x0 + x1) / 2 - cw / 2 + 20
    cy0 = y0 + 160
    d = card(img, (cx0, cy0, cx0 + cw, cy0 + ch), 24, WHITE, t)
    y = cy0 + 40
    for i, line in enumerate(lines):
        d.rounded_rectangle(s(cx0 + 30, y, cx0 + cw - 30, y + 48), radius=10 * S, fill=(244, 245, 252), outline=(227, 229, 243), width=2 * S)
        d.text(s(cx0 + 46, y + 12), line, font=fit(d, line, 600, 19, cw - 100), fill=(20, 21, 74))
        y += 64
    # lock above the card
    lx, ly = cx0 + cw / 2, cy0 - 66
    d = ImageDraw.Draw(img)
    d.arc(s(lx - 46, ly - 120, lx + 46, ly - 20), 180, 360, fill=t["second"] if t["dark"] else t["main"], width=16 * S)
    d.line(s(lx - 46, ly - 70, lx - 46, ly - 40), fill=t["second"] if t["dark"] else t["main"], width=16 * S)
    d.line(s(lx + 46, ly - 70, lx + 46, ly - 40), fill=t["second"] if t["dark"] else t["main"], width=16 * S)
    d = card(img, (lx - 78, ly - 50, lx + 78, ly + 60), 20, AMBER, t)
    d.ellipse(s(lx - 12, ly - 12, lx + 12, ly + 12), fill=(20, 21, 74))
    d.rectangle(s(lx - 5, ly, lx + 5, ly + 30), fill=(20, 21, 74))
    tag = a.get("tag")
    if tag:
        tx, ty = cx0 + cw - 70, cy0 + ch - 30
        d = card(img, (tx, ty, tx + 140, ty + 52), 26, (36, 160, 110), t)
        text_c(d, (tx + 70, ty + 26), tag, fit(d, tag, 700, 20, 120), WHITE)


ARTS = {
    "phone": art_phone, "chat": art_chat, "checklist": art_checklist, "versus": art_versus,
    "grid": art_grid, "bubbles": art_bubbles, "bars": art_bars, "steps": art_steps, "lock": art_lock,
}


# ---------------------------------------------------------------- the cover


def make(spec, logos, out):
    theme = spec.get("theme")
    if theme not in THEMES:
        h = int(hashlib.sha1(spec.get("slug", spec["title"]).encode()).hexdigest(), 16)
        theme = ORDER[h % len(ORDER)]
    t = THEMES[theme]
    img = Image.new("RGBA", s(W, H), t["bg"] + (255,))
    d = ImageDraw.Draw(img)

    # a soft round shape behind the picture, for depth
    d.ellipse(s(ART[0] - 40, ART[1] - 30, ART[2] + 120, ART[3] + 110), fill=t["panel"])

    art = spec.get("art") or {}
    if art.get("kind") not in ARTS:
        raise SystemExit(f"art.kind must be one of {', '.join(ARTS)}")
    ARTS[art["kind"]](img, art, t)
    d = ImageDraw.Draw(img)

    # logo
    if logos:
        name = "levuche-logo-on-dark-640w.png" if t["dark"] else "levuche-logo-640w.png"
        p = Path(logos) / name
        if p.exists():
            logo = Image.open(p).convert("RGBA")
            lw = 200 * S
            logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
            img.alpha_composite(logo, s(LEFT, 64))

    y = 150
    label = f"LEVUCHE BLOG \u00b7 {spec.get('eyebrow', 'Blog').upper()}"
    d.text(s(LEFT, y), label, font=font(600, 19), fill=t["label"])
    y += 46

    for size in range(64, 40, -2):
        face = font(700, size)
        lines = wrap(d, spec["title"], face, TEXT_W)
        if len(lines) <= 3:
            break
    for line in lines[:3]:
        d.text(s(LEFT, y), line, font=face, fill=t["title"])
        y += round(size * 1.16)

    if spec.get("line"):
        y += 16
        lf = font(400, 23)
        ll = wrap(d, spec["line"], lf, TEXT_W)
        if len(ll) > 1 and len(ll[-1].split()) == 1:  # no single word left alone
            lf = font(400, 21)
            ll = wrap(d, spec["line"], lf, TEXT_W + 30)
        for l in ll[:2]:
            d.text(s(LEFT, y), l, font=lf, fill=t["body"])
            y += 32

    d.text(s(LEFT, 552), "levuche.com/blog", font=font(600, 20), fill=t["body"])

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    # The marker cover_check.py looks for: a cover without it was not made here.
    info = PngImagePlugin.PngInfo()
    info.add_text("levuche-cover", f"kind={art['kind']};theme={theme}")
    img.save(out, optimize=True, pnginfo=info)
    return theme


EXAMPLES = {
    "chat": {"title": "Stop answering 'how much?' in your DMs", "eyebrow": "Guides", "slug": "x1", "theme": "navy",
             "line": "Show your prices where followers can see them.",
             "art": {"kind": "chat", "messages": [["in", "how much?"], ["in", "price pls?"], ["out", "Prices are on my page, link in bio"]]}},
    "phone": {"title": "How to sell presets from your link in bio", "eyebrow": "Guides", "slug": "x2", "theme": "cream",
              "line": "One page, a price and a buy button.",
              "art": {"kind": "phone", "name": "Maya Studio", "items": [["Warm film pack", "$12"], ["Travel presets", "$9"], ["Full bundle", "$18"]], "button": "Buy now", "tag": "$12"}},
    "checklist": {"title": "Sales page checklist", "eyebrow": "Guides", "slug": "x3", "theme": "mist",
                  "line": "What your page needs before you share the link.",
                  "art": {"kind": "checklist", "items": ["A clear price", "One buy button", "What they get", "A refund line", "Your photo"], "done": 4}},
    "versus": {"title": "Taking payments with a form, or a checkout page?", "eyebrow": "Compare", "slug": "x4", "theme": "slate",
               "line": "A form can't take money at all.",
               "art": {"kind": "versus", "left": {"name": "A form", "points": ["Separate payment link", "Check every order by hand"], "good": False},
                       "right": {"name": "Checkout page", "points": ["Takes the card", "Sends the file"], "good": True}}},
    "grid": {"title": "Three years of monthly bills", "eyebrow": "Compare", "slug": "x5", "theme": "forest",
             "line": "A monthly plan against paying once.",
             "art": {"kind": "grid", "count": 36, "columns": 6, "caption": "36 monthly payments", "badge": "$9", "badge_line": "once"}},
    "lock": {"title": "Is it safe to sell online from your own page?", "eyebrow": "Explainers", "slug": "x6", "theme": "forest",
             "line": "Four risks stay with you. Each has a fix.",
             "art": {"kind": "lock", "lines": ["Disputes", "Shared files", "Payments outside checkout", "Weak password"], "tag": "Each has a fix"}},
    "bubbles": {"title": "How much of each sale you keep", "eyebrow": "Explainers", "slug": "x7", "theme": "slate",
                "line": "Seven ways to sell, side by side.",
                "art": {"kind": "bubbles", "values": [95, 91, 90, 88, 85, 80, 70], "highlight": 0, "labels": ["95%"], "caption": "How much of each sale you keep"}},
    "bars": {"title": "What a link in bio tool costs", "eyebrow": "Explainers", "slug": "x8", "theme": "plum",
             "line": "Two monthly plans against paying once.",
             "art": {"kind": "bars", "values": [29, 19, 9], "labels": ["Plan A", "Plan B", "Once"], "highlight": 2, "unit": "$"}},
    "steps": {"title": "How to pre-sell a digital product", "eyebrow": "Guides", "slug": "x9", "theme": "navy",
              "line": "Test an idea with a $9 page before you make it.",
              "art": {"kind": "steps", "steps": ["Write the promise", "Set a pre-sale price", "Share the link"]}},
}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    brand = Path(__file__).resolve().parents[1]
    ap.add_argument("spec", type=Path, nargs="?")
    ap.add_argument("--fonts", type=Path, default=brand / "fonts")
    ap.add_argument("--logo", type=Path, default=brand / "logo" / "png",
                    help="folder with levuche-logo-640w.png and levuche-logo-on-dark-640w.png")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    FONTS = args.fonts
    if args.spec and args.out:
        used = make(json.loads(args.spec.read_text()), args.logo, args.out)
        print(f"{args.out} ({used})")
    else:
        here = Path(__file__).resolve().parent / "examples"
        for name, spec in EXAMPLES.items():
            make(spec, args.logo, here / f"{name}.png")
        print(f"Wrote {len(EXAMPLES)} examples to {here}")
