# Levuche HTML emails (Buildbase, Unlayer)

Every email Buildbase sends for Levuche, as branded HTML plus the matching
Unlayer design, so each template opens block by block in the Buildbase
template editor (Messaging > Templates) and sends exactly the HTML here.

| Path                 | What                                                                |
| -------------------- | ------------------------------------------------------------------- |
| `content/<id>.md`    | the words: a header (`id`, `category`, `hero`, `subject`), Markdown |
| `build.py`           | turns `content/` into `out/` (the rules are at its top)             |
| `out/<id>.html`      | the HTML Buildbase sends (built, not committed)                     |
| `out/<id>.design.json` | the same email as Unlayer blocks (`html.design`)                  |
| `out/index.html`     | every email side by side, to look at in a browser                   |
| `assets.local.json`  | the picture URLs (not committed; shape in `assets.example.json`)    |
| `heroes/`            | the eight wordless hero pictures: `make.py` (SVG), `render.js` (JPG) |

One file per Buildbase template id (84: every seeded system template).
`<id>` is the Buildbase `templateId`, the same in production and dev.

## The look

Navy header (`#24257A`) with the on-dark logo, linked to levuche.com; a
1200x400 hero picture for the kind of email (security, welcome, orders,
bookings, billing, team, messages, earnings); a 6 px amber rule; a white
card with the title (Sora 700, 28 px), body text (16/26, `#3A3B5C`); at most
one navy button, later links as "Text →"; a light footer with levuche.com,
Help, Privacy, Terms and the ownership line. Codes sit in an amber-soft box,
"Label: value" lists in a details panel, numbered lists as steps.

Light only (`color-scheme: light`), table layout, inline styles, 600 px
wide with a phone breakpoint at 620 px, no web fonts (Sora falls back to
Helvetica Neue and Arial), no tracking pixels, no words in pictures.

## Pictures

Hosted as public Buildbase assets in the production organization, named
`email-logo-on-dark.png` and `email-hero-<name>.jpg` (Content > Assets).
They are plain storage URLs, so the same HTML works in dev and production.
Their URLs name the organization, and this repo is public, so `build.py`
reads them from `assets.local.json`, which is not committed: make it from
`assets.example.json` with the URLs Content > Assets shows.

To change a picture: edit `heroes/make.py`, run it and `render.js`, upload
the JPG as a public asset (Content > Assets, or `POST /api/assets/uploads`
through the Buildbase MCP), and put its file name in `assets.local.json`.

## Changing an email

1. Edit `content/<id>.md` (or `build.py` for the shared layout).
2. `python3 brand/email/html/build.py`, then open `out/index.html`.
   The build fails if a merge tag in the content is missing from the HTML.
3. Put it in Buildbase **dev** first: `PATCH /api/emails/templates/<_id>/convert-type`
   with `{ "type": "html", "html": { "html": <out/<id>.html>, "design": <out/<id>.design.json> } }`
   (or `PATCH .../html` once the template is HTML). Sign-in templates
   (category `auth`) need the "Sign-in emails" switch for AI agents, or go
   in as a proposal (`PUT .../proposal`) that a person applies.
4. Send a test in dev and read it in Messaging > Inbox.
5. Move it to production with Settings > Changes (Promote), so both match.
