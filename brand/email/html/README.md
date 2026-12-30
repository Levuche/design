# Levuche HTML emails (Buildbase, Unlayer)

Every email Buildbase sends for Levuche, as branded HTML plus the matching
Unlayer design, so each template opens block by block in the Buildbase
template editor (Messaging > Templates) and sends exactly the HTML here.

| Path                 | What                                                                |
| -------------------- | ------------------------------------------------------------------- |
| `content/<id>.md`    | the words: a header (`id`, `category`, `hero`, `subject`, and if needed `preview`, `footer`, `typed`), Markdown |
| `build.py`           | turns `content/` into `out/` (the rules are at its top)             |
| `test_build.py`      | tests, and every form of the emails about sales with made-up values |
| `out/<id>.html`      | the HTML Buildbase sends (built, not committed)                     |
| `out/<id>.txt`       | the plain-text part, from the same words                            |
| `out/<id>.design.json` | the same email as Unlayer blocks (`html.design`)                  |
| `out/index.html`     | every email side by side, to look at in a browser                   |
| `assets.local.json`  | the picture URLs (not committed; shape in `assets.example.json`)    |
| `heroes/`            | the eight wordless hero pictures: `make.py` (SVG), `render.js` (JPG) |

One file per Buildbase template id: every seeded system template (84), and six
about sales that Buildbase doesn't have yet: `order-refunded`,
`order-partly-refunded`, `buying-refund-failed`, `selling-sale`,
`selling-refund-failed`, `selling-dispute-opened`.
Eighteen more are the app's own notices to a page's team
(`custom-notification-<slug>`, one for each name under Notifications > Custom):
the app sends the words as `title`, `message` and `url`, so each is the same
email with its own button. Eight are what a teammate did to the page
(`page_published` and the like). Ten are sent by the app's server to the people
it chooses: `page_edited`, `form_answer`, `payout_sent`, `payout_failed`,
`seller_ready`, `seller_needs_info`, `domain_ending`, `weekly_report`,
`monthly_report` and `milestone`. A day's changes, an hour's form answers, a
week or a month come as one email whose `message` holds its lines, one to a
line (header `lines`, below). The server decides which lines a person gets:
money lines go only in the copy for the owner and the admins, never by a block
in the template.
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

## Words that aren't always there

An empty field prints nothing, so a sentence built on one leaves a gap. Put
the whole sentence, row or button in a block:

```
[if canReply]Questions? Reply to this email.[end]
- Order: {{orderNumber}}
[if taxPart]- Of that, tax: {{taxPart}}[end]
```

`build.py` writes it as Buildbase reads it, `{{#if taxPart}}...{{/if}}`, in the
HTML, the text and the Unlayer design. The block is there when the field is set
and not empty. A block around whole lines takes the paragraph, row or button
with it; inside a sentence it takes only its words. One block may stand in
another, no deeper, and there is no else: for two forms the sender sets one of
two fields (`taken` or `inquiry` in `selling-dispute-opened`). The build stops
at a block that isn't closed or stands too deep.

Three optional lines in the header:

- `preview`: what an inbox shows after the subject. Without it, the first
  paragraph.
- `footer`: `buyer` (who sold it, for an email about an order), `seller`,
  `seller-choice` for one a person can turn off, `team-choice` for a notice
  to a page's team, which each person can turn off, or `team-owners` for one
  to the owner and the admins that nobody can turn off (a payout that failed,
  a selling account that needs something). Without it, the site's links.
- `lines`: the fields whose own line breaks stay in the HTML, such as
  `message` when the sender puts a short list in it, one to a line. Outlook
  on Windows runs them together; the text part always has them.
- `typed`: the fields that hold words a person typed, such as names, which get
  a `<bdi>` of their own.

What each form needs from its sender stands in `test_build.py` (`EXAMPLES`).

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
   The build fails if a merge tag in the content is missing from the HTML or
   the text. Then `python3 brand/email/html/test_build.py`, and add a new
   template with blocks to its `EXAMPLES`.
3. Put it in Buildbase **dev** first: `PATCH /api/emails/templates/<_id>/convert-type`
   with `{ "type": "html", "html": { "html": <out/<id>.html>, "design": <out/<id>.design.json> } }`
   (or `PATCH .../html` with `{ "subject", "html": { "html", "design" } }` once
   the template is HTML: `convert-type` refuses a template that already is,
   and one made with a custom notification is; there `"design": {}` has
   Buildbase wrap the HTML in one block itself, and the field can't be
   left out). Save `out/<id>.txt` with
   `PATCH .../text`, which wants `title`, `description` and `subject` too. Sign-in templates
   (category `auth`) need the "Sign-in emails" switch for AI agents, or go
   in as a proposal (`PUT .../proposal`) that a person applies.
4. Send a test in dev and read it in Messaging > Inbox.
5. Move it to production with Settings > Changes (Promote), so both match.
