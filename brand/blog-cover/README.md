# Blog post covers

Every Levuche blog post cover is made here: the title on the left and, on the
right, one flat picture of what the post is about (a page with its prices, a
DM thread, a checklist, two options side by side, months of bills, fee
bubbles, price bars, steps, or a checkout lock), drawn from the post's own
words and numbers. No stock photos, no AI pictures, and never the plain
title-only share template (`brand/social/template/make.py`) for a post.

```bash
python3 -I brand/blog-cover/cover.py spec.json --out /tmp/<slug>-cover.png
python3 -I brand/blog-cover/cover_check.py /tmp/<slug>-cover.png   # prints "cover ok: kind=..., theme=..."
```

The spec fields and the nine picture kinds are in the docstring of
`cover.py`. `examples/` shows one of each (run `cover.py` with no spec to
remake them). It needs Pillow and uses `brand/fonts` and `brand/logo/png`.

- **Theme**: six (navy, forest, slate, plum, cream, mist). Leave it out and
  the script picks one from the slug, so neighbouring posts differ.
- **Every word and number** in the picture must also be in the post.
- **Fair to the other side**: in `versus`, a red cross means "downside".
  Use it only for a point the post itself calls a downside; another
  product's plain facts (its price, "free", what it includes) take
  `"mark": "dot"`. A grid wider than six columns shrinks its squares to fit.
- **Look at it** before uploading: title fits, nothing cut off or
  overlapping, the picture plainly matches the topic.
- **The marker**: `cover.py` writes a `levuche-cover` text field (kind and
  theme) into the PNG. `cover_check.py` reads a cover from a file or its
  public address and fails without it, so a cover made any other way can't
  pass a publish check.

The daily blog routine keeps a copy of these two scripts; change both
together.
