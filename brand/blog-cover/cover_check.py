"""Check that a post's cover was made by brand/blog-cover/cover.py: a 1200x630
PNG carrying the "levuche-cover" marker (the picture kind and theme). A cover
from the plain title-only template, a stock photo or an AI picture has no
marker and fails.

    python3 -I brand/blog-cover/cover_check.py <cover file or https address>

Prints "cover ok: kind=..., theme=..." and exits 0, or prints why it failed
and exits 1. Read the cover's address from the post in Buildbase (the
assetFile's public bucket url). Needs Pillow.
"""

import io
import sys
import urllib.request

from PIL import Image

KINDS = {"phone", "chat", "checklist", "versus", "grid", "bubbles", "bars", "steps", "lock"}


def load(where):
    if where.startswith("https://"):
        req = urllib.request.Request(where, headers={"User-Agent": "levuche-cover-check"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return Image.open(io.BytesIO(r.read()))
    return Image.open(where)


def main(where):
    try:
        img = load(where)
    except Exception as e:  # noqa: BLE001 - any read failure fails the check
        return f"cover FAIL: can't read it ({e})"
    if img.format != "PNG":
        return f"cover FAIL: {img.format}, not a PNG from cover.py"
    if img.size != (1200, 630):
        return f"cover FAIL: {img.size[0]}x{img.size[1]}, not 1200x630"
    mark = img.info.get("levuche-cover", "")
    fields = dict(p.split("=", 1) for p in mark.split(";") if "=" in p)
    if fields.get("kind") not in KINDS:
        return "cover FAIL: no levuche-cover marker, so it was not made with brand/blog-cover/cover.py (the plain title template is not allowed)"
    return None, f"cover ok: kind={fields['kind']}, theme={fields.get('theme', '?')}"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    res = main(sys.argv[1])
    if isinstance(res, str):
        print(res)
        sys.exit(1)
    print(res[1])
