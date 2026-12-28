---
name: levuche-brand
description: The Levuche brand - name and wordmark rules, logo files and how to use them, colours and the amber rule, Sora, voice and copy style, placeholders, ownership lines, favicons, share images, page titles, emails. Use before writing any copy people see or an email, placing a logo, naming the product, adding a favicon or share image, or reviewing a screen for brand.
---

# Levuche brand

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

The source of truth is the `Levuche/design` repo: `brand/` (logos, guide,
favicons, social images, fonts, rollout checklist), `tokens/levuche-tokens.css`
and the boards in `canvas/`. Tokens and components are in
`levuche-design-system`.

## Name

- The wordmark is always lowercase: `levuche`. In a sentence write
  **Levuche** (capital L). Never retype the wordmark in another font or in
  capitals; use the SVG.
- Trademarks are unregistered: use **™, never ®** (Levuche™, levuche.com™,
  levuche.page™).
- Never "Levu Che" (the Buildbase org name once showed that on the hosted
  sign-in page; it's a console setting, website issue #21).
- Never name another product, company or site as the source of an idea, in
  copy, issues, PRs, commits or code.
- Buildbase and Stripe belong to their owners. Don't put "Buildbase" in
  anything a creator or visitor reads unless it's a legal or sub-processor
  page; a screen that opens Buildbase's own UI is labelled for what it does
  ("Billing and receipts"), not who runs it.
- Ownership lines (from `brand/rollout-checklist.md`): footer
  "© 2026 Jagodana LLC. Levuche is a product managed by Jagodana LLC." with
  Jagodana LLC linked to jagodana.com. The boards still say "Levuche is a
  Jagodana product."; the checklist wording wins.

## Logo (`brand/logo/`)

| Use                           | File                                                        |
| ----------------------------- | ----------------------------------------------------------- |
| Icon (navy square, amber bag) | `svg/levuche-icon.svg`, `png/levuche-icon-{64..1024}.png`   |
| Full logo on light            | `svg/levuche-logo.svg`, `png/levuche-logo-{320..2560}w.png` |
| Full logo on dark             | `svg/levuche-logo-on-dark.svg`                              |
| Wordmark only                 | `svg/levuche-wordmark.svg`, `-white.svg`                    |
| Glyph without the square      | `svg/levuche-glyph-{navy,white,black}.svg`                  |

- Clear space: at least 1/4 of the icon's height on every side.
- Minimum: icon 24 px (16 px only as a favicon), full logo 120 px wide.
- Navy logo on light backgrounds, on-dark logo on dark ones. Never the navy
  logo on navy, dark or busy photos.
- Don't recolour, stretch, rotate, outline, shadow, or add words inside the
  lockup. Keep the SVGs' embedded metadata; don't hand-edit them.
- Inline logos carry `role="img" aria-label="Levuche"`.
- Every header and simple page in the app, on levuche.page's own screens
  (not live, free address) and on levuche.com shows the **icon beside the
  wordmark**, never the word alone (owner, 9 Dec 2026). The word is text in
  Sora (`text-logo text-lv-brand dark:text-lv-text`), the icon the brand
  file's paths with its square kept navy in dark mode. One component per
  repo: app `src/components/levuche-logo.tsx` (`LevucheLogo`,
  `LevucheLogoMark`, `logoClasses`; also used by the sites Worker, so it is
  an `@source` in `sites/src/site.css`), website `src/components/logo.tsx`.
  The signed-in app header passes `compact`: under 360 px only the icon
  shows (the word stays for screen readers), so nothing overlaps at 320.

## Colour (the short version)

Navy `#24257A` is the brand, amber `#FFB627` the accent. Light mode: navy
actions on white. Dark mode: **actions flip to amber** on `#0D0E26`.
**Never white text on amber** (1.75:1). Text on amber is navy. Use tokens,
never these hex values in code (see `levuche-design-system`).

## Type

Sora only for Levuche's own UI: 700 headings, 600 labels, 400 body. Stack
`Sora, 'Helvetica Neue', Arial, sans-serif`; code `ui-monospace, monospace`.
Apps load Sora with `next/font` as `--font-sora` (website keeps local TTFs in
`src/fonts/`). Creator sites may pick their own font (Sora, Fraunces, Inter).
Figures in tables and prices use `tabular-nums`.

## Voice and copy

- Sentence case everywhere: headings, buttons, menu items, titles.
- Plain, short, second person, concrete: "Your link in bio, now a shop.",
  "Live in three steps", "Changes save as you go."
- Errors: what happened, that nothing is lost, and the fix. "Your message
  didn't send. Your text is still here."
- Confirms name the consequence: "Make version 11 live? Version 12 stays in
  history; you can switch back."
- Empty states explain and give one action.
- Curly apostrophes and quotes (’ “ ”) in UI strings; tests match them.
  British spelling in docs and code comments (colour, licence, centre).
  Contractions are fine.
- No jargon in UI: "Sign in", "Get started", "Dashboard", "Publish". The hard
  words, what to write instead and the CI check are in `levuche-words`.
- Technical detail goes to logs, not to the creator.
- Levuche is live, not in beta (owner, 2026-11-30). No "beta", "early
  access", waitlist or "we approve creators" copy, forms, screens or terms
  for Levuche itself, on any board or site. Sign-up goes straight in; the
  signed-out action is "Get started". A creator's own waitlist form (Inbox
  tab) is a creator feature and stays.

## Selling words (glossary)

Creators sell from their pages, and Levuche sells its own section packs.
Keep the two apart in every string a creator or buyer reads. The boards
that fix these words are StartSellingFlow, SaleCardFlow, BuyerPreviewFlow,
SellingPublishFlow and PackLockFlow (dashboard and editor pages) and
BuyerJourneyFlow (creator site page); the app keeps them in one module,
`src/lib/selling-copy.ts`, which must match the boards word for word.
The selling rules themselves are in `levuche-selling`.

| Say                      | For                                                            | Not                                                     |
| ------------------------ | -------------------------------------------------------------- | ------------------------------------------------------- |
| Store                    | the place in a page's menu for products, orders and payouts     | "Selling" as a place; the code and its addresses keep it |
| product                  | what a creator sells on their page (a download first)          | "pack" or "item" in creator or buyer text               |
| section pack             | what Levuche sells: Growth, Media, Feeds, Developer, per page  | "pack" for a creator's product                          |
| Sold by [creator]        | every buyer screen (`/buy`, order page, receipt)               | anything that reads as Levuche selling it               |
| Seller terms             | the one selling agreement per page, with 18+ and Levuche Terms | "contract", "application"                               |
| Put on sale              | the recorded press on each sale card                           | "submit", "request"                                     |
| Levuche fee              | Levuche's part of a sale, shown as `[FEE]%` on boards          | "platform fee", a number written in copy                |
| Stripe's card fee, about | Stripe's part, always an estimate                              | "card fee" alone (reads as a second charge)             |
| You get about            | what the creator keeps                                         | a promised payout date ("Stripe sets when you're paid") |

- Banned in selling copy: beta, approval, waitlist, Buildbase, Stripe
  Connect, merchant of record, platform fee, and "pack" for a creator's
  product. The one exemption is Stripe's agreement sentence under the
  Seller-terms box, quoted as Stripe gives it.
- Buyer words never name Stripe, a review or a reason; a state says what
  is true ("Not taking orders right now") and gives a way back.
- Code keeps `featured-pack` for the block; the creator reads "Featured
  product".
- Fee and price numbers are the owner's and live in Buildbase. Boards,
  issues, PRs and these skills show them only as placeholders: `$[PRICE]`,
  `[FEE]%`, `$[FEE]`, `$[CARD FEE]`, `$[YOU GET]`, `$[NEW PRICE]`. Never
  write a proposed fee or pack price in a public repo.
- Known drift: older creator-site boards (SitePagesFlow, Molecules, the
  Pack boards) still call creator products "packs" ("Origins reel pack",
  "See the packs"). The glossary wins; fix them when you touch them.

## Placeholders, never real data

Prices, fees, legal text, contacts, keys, dates and order numbers in
designs and seed content are placeholders in `[BRACKETS]`: `$[PRICE]`,
`[DATE]`, `[SECURITY CONTACT]`. The sample creator is "Desi Origins"
(`desiorigins.levuche.page`). Never put a real person's name, email, order
or key in a board, seed file, test or screenshot; the repos are public.

## Web identity

- Page title pattern `Page name | Levuche` (layout template `%s | Levuche`).
- Theme colour `#24257A`; manifest name "Levuche".
- Favicons and head snippet: `brand/favicon/` (`head-snippet.html`,
  `site.webmanifest`). Share image 1200×630: `brand/social/levuche-og-1200x630.png`;
  the website makes one per page with `scripts/share-images/make.py`.
  The template behind both (layout, sizes, dark and light) is the Share
  image board and `brand/social/template/make.py`, which makes one from a
  title. Dark (navy) is the default; light puts the label on an amber pill,
  never amber text on white. Change the two scripts' layout together.
- Blog post covers are not share images: each one shows the post's topic
  (a page with prices, a DM thread, a checklist, two options, bills, fees,
  steps, a checkout lock), made with `brand/blog-cover/cover.py` from the
  post's own words and numbers, and checked with `cover_check.py`. Never the
  plain title-only template, a stock photo or an AI picture for a post cover
  (owner, 21 Dec 2026: related to the topic, beautiful, not AI-looking).
- Canonicals point at `https://levuche.com/...`; creator pages at their own
  `levuche.page` address. Nothing points at dev, previews or Buildbase.
- Public addresses are `@levuche.com` role addresses; never a person's.

## Emails

- The words of every email Buildbase sends for Levuche live in
  `brand/email/` (one Markdown file per template: sign-in code, welcome,
  receipt, launch) and are drawn on the Emails board. Change the file and
  the board together, then paste into Buildbase (Messaging > Templates).
- Buildbase sends an unknown or empty merge tag as an empty string, silently.
  Name each `[BRACKETED]` spot with the tag the template editor lists, and
  send yourself a test.
- No code in a subject line, no link and code in one email, one button at
  most, the ownership footer on every email, and `{{unsubscribe}}` plus the
  postal address on campaign mail.
- Every Buildbase system template (84) is branded HTML with an Unlayer
  design, built from `brand/email/html/` (`content/<id>.md` -> `build.py` ->
  `out/<id>.html` + `.design.json`). Change the content file and rebuild;
  never hand-edit `out/`. Apply to dev first, test, then promote to
  production (Settings > Changes) so both stay the same. Details and API
  calls: `brand/email/html/README.md`.
- A sentence, row or button that isn't always there goes in `[if x]...[end]`
  in the content file, never built on a field that may be empty: `build.py`
  makes it `{{#if x}}...{{/if}}`. The header may name a `preview` line, a
  `footer` (buyer, seller, seller-choice, team-choice) and the `typed` fields. The build also writes the
  plain text (`out/<id>.txt`); save it with the HTML, so both say the same.
  Run `python3 brand/email/html/test_build.py` after a change.
- `order-receipt` gets the seller's legal name inside `sellerName` ("Shop
  (Legal name)"), never as `sellerLegalName`; the refund emails get the two
  apart. `sellerAddress` is empty for an order that kept none.
- Email pictures (logo, eight hero pictures) are public Buildbase assets in
  the production org; plain storage URLs, so the same HTML works in dev.
  levuche.com itself is not reachable from cloud sessions, so it can't be
  checked from there.
- Sign-in emails (category `auth`, 18 templates) can only be changed by an
  agent when "Sign-in emails" is on under Security > AI agents; otherwise
  save a proposal (`PUT .../proposal`) for a person to apply. Test sends
  (a workflow hot-run) and promoting dev to production need the connector's
  `console:destructive` scope.
- Changing a template to HTML leaves its old `markdown` and `text` fields as
  they were; the HTML is what sends.

## Pitfalls

- The brand guide and Brand board say tokens v1.0; the token file is v1.2.
  Trust the token file.
- `--lv-brand` stays navy in dark mode: don't use it for text or buttons on
  a dark background, use `--lv-primary`.
- Don't redesign Buildbase's own screens (sign-in, account, billing); link to
  them.

## When you learn something

If you fix, find or decide something about the brand that another agent
could trip on, add it here in the same PR (see `levuche-skills`).
