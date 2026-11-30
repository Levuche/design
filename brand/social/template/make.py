"""
The Levuche share image template: a 1200x630 picture for a page or a blog
post, with the logo, a short label, the title, one line about it and the
site's address, in dark (navy, the default) or light.

    python3 brand/social/template/make.py --title "How to price your first pack" \
        --eyebrow Blog --description "Three ways creators set a price." \
        --theme dark --out post.png

Run with no arguments to remake the two examples in brand/social/. It needs
Pillow (pip install pillow) and uses the Sora files in brand/fonts/. The
layout matches levuche.com's scripts/share-images/make.py, which makes the
website's images; change both together.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
FONTS = ROOT / "brand" / "fonts"
LOGOS = ROOT / "brand" / "logo" / "png"
SOCIAL = ROOT / "brand" / "social"

WIDTH, HEIGHT = 1200, 630
LEFT = 90
# Token values (tokens/levuche-tokens.css): brand, accent and text colours.
THEMES = {
    "dark": {
        "background": (36, 37, 122),  # --lv-brand #24257A
        "logo": "levuche-logo-on-dark-640w.png",
        "eyebrow": (255, 182, 39),  # --lv-accent #FFB627, 7.4:1 on navy
        "eyebrow_pill": None,
        "title": (255, 255, 255),  # --lv-on-brand
        "body": (201, 203, 242),  # dark --lv-text-2 #C9CBF2
    },
    "light": {
        "background": (255, 255, 255),  # --lv-bg
        "logo": "levuche-logo-640w.png",
        # Never amber text on white: the label sits on an amber pill, in navy.
        "eyebrow": (36, 37, 122),  # --lv-on-accent
        "eyebrow_pill": (255, 182, 39),  # --lv-accent
        "title": (20, 21, 74),  # --lv-text #14154A
        "body": (58, 59, 92),  # --lv-text-2 #3A3B5C
    },
}


def font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"Sora-{weight}.ttf"), size)


def wrap(draw, text: str, face, width: int) -> list[str]:
    lines: list[str] = []
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=face) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit_title(draw, text: str):
    """The largest title size, from 76 down to 52 px, that fits in two lines."""
    for size in range(76, 50, -4):
        face = font(700, size)
        lines = wrap(draw, text, face, WIDTH - 2 * LEFT)
        if len(lines) <= 2:
            return face, lines, size
    return face, lines[:2], size


def make(title: str, eyebrow: str, description: str, theme: str, domain: str, out: Path) -> None:
    t = THEMES[theme]
    image = Image.new("RGB", (WIDTH, HEIGHT), t["background"])
    draw = ImageDraw.Draw(image)

    logo = Image.open(LOGOS / t["logo"]).convert("RGBA")
    logo = logo.resize((300, round(logo.height * 300 / logo.width)), Image.LANCZOS)
    image.paste(logo, (LEFT + 4, 70), logo)

    y = 196
    label = font(600, 26)
    text = eyebrow.upper()
    if t["eyebrow_pill"]:
        width = draw.textlength(text, font=label)
        draw.rounded_rectangle((LEFT, y - 8, LEFT + width + 32, y + 40), radius=24, fill=t["eyebrow_pill"])
        draw.text((LEFT + 16, y), text, font=label, fill=t["eyebrow"])
    else:
        draw.text((LEFT, y), text, font=label, fill=t["eyebrow"])
    y += 56

    face, lines, size = fit_title(draw, title)
    for line in lines:
        draw.text((LEFT, y), line, font=face, fill=t["title"])
        y += round(size * 1.18)

    y += 14
    body = font(400, 30)
    for line in wrap(draw, description, body, WIDTH - 2 * LEFT)[:2]:
        draw.text((LEFT, y), line, font=body, fill=t["body"])
        y += 42

    draw.text((LEFT, 556), domain, font=font(600, 28), fill=t["body"])
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--title")
    parser.add_argument("--eyebrow", default="Blog")
    parser.add_argument("--description", default="")
    parser.add_argument("--theme", choices=THEMES, default="dark")
    parser.add_argument("--domain", default="levuche.com")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.title and args.out:
        make(args.title, args.eyebrow, args.description, args.theme, args.domain, args.out)
    else:
        for theme in THEMES:
            make(
                "How to price your first pack",
                "Blog",
                "Three ways creators set a price, and when each one works.",
                theme,
                "levuche.com",
                SOCIAL / f"levuche-share-template-{theme}.png",
            )
        print("Wrote the two examples to brand/social/")
