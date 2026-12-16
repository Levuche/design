---
name: design-tokens
description: Working in the Levuche/design repo - the token file and its version line, the canvas boards (.dc.html) and how they load tokens, brand assets (logos, favicons, social images, fonts, guide), the rollout checklist, where the shared skills live, and the PR checklist. Use before changing a token, a board, a logo or brand file, or a shared skill in this repo.
---

# The design repo

Default branch `main`, no `dev`, no CI. Work on `type/short-name`
(feature, fix, chore, docs) and PR into `main`; the PR checklist is the only
gate. Brand rules: `levuche-brand`. Token values and the consumer flow:
`levuche-design-system`.

## What's here

| Path                                                     | What                                                  |
| -------------------------------------------------------- | ----------------------------------------------------- |
| `tokens/levuche-tokens.css`                              | the only token file (v1.2 in its first-line comment)  |
| `canvas/*.dc.html`, `canvas.json`                        | boards: most exported from the canvas, some by hand   |
| `brand/logo/`, `favicon/`, `social/`, `fonts/`, `guide/` | brand assets                                          |
| `brand/rollout-checklist.md`                             | launch, SEO, ownership and email checklist            |
| `.claude/skills/`                                        | the shared skills (the only copy) and `design-tokens` |

## Changing a token

1. Edit `tokens/levuche-tokens.css` and bump the version line.
2. Update README's version mention and any board text that lists token
   names. Boards load their stylesheet from a canvas blob id
   (`/_blob/<id>`), so a hand edit doesn't reach them until the canvas
   re-exports (which changes every board's link and README's quoted id).
   Until then a new token is undefined on the boards; show it with a hex
   swatch. Say which you did in the PR. `canvas.json` repeats each board's
   title, so change it with the board.
3. List the matching change for kit (`--lv-*`) or ui (`--site-*`) in the PR
   and make it there (`levuche-design-system`).
4. Checklist: new version line, light and dark, WCAG 2.2 AA contrast, no
   secrets or personal data, screenshots light/dark phone/desktop.

## Boards

- Not standalone pages: they need the canvas's `support.js` and the blob
  stylesheet. To view locally, inline the token CSS.
- Atomic boards render light and dark via `data-lv`. Source pages: `Main`,
  `Dashboard`, `Inbox`, `Editor`, `SiteHome`, `Pack`; device boards import
  them side by side.
- Sticky notes mark what's Buildbase's and what's ours (dashboard: overview,
  inbox, short links, handle and domain are ours; account, members,
  billing are Buildbase's).
- The colours board is the Brand board (`Brand.dc.html`, page
  "0 · Tokens"); its swatches are hex. Elsewhere use only variables in
  markup; hex only in inline logos.
- Copy on boards is placeholder (`[BRACKETS]`, sample creator Desi Origins).
- A board written by hand (not exported) follows an exported one's shape:
  the `<x-dc>` wrapper, `<sc-for list="{{modes}}">` with `data-lv="{{m.id}}"`
  for light and dark, the `data-props` preview size equal to the root
  `width`/`height`, and an entry in `canvas.json` (`boards`, `order`, a note
  if it needs one) placed below the page's lowest board. To see one
  without the canvas, write a preview beside it: the token file inlined in
  a `<style>`, the `sc-for` body repeated once per mode with
  `data-lv="light"`/`"dark"`, then screenshot it and run axe with the
  cloud session's Chromium (`require('playwright')`, axe-core from npm in
  `/tmp`). Measure each frame's `scrollHeight` against its height so
  nothing is cut. Long boards are easiest from a small generator script
  kept outside the repo. Say in the PR it was checked on a preview, not
  the canvas.
- `canvas.json` has a duplicate `s-cookie` key, so a JSON load and dump
  drops one and rewrites the file: add entries as text.
- Tokens newer than the canvas blob (v1.2's `--lv-focus`) are undefined on
  boards; write `var(--lv-focus, var(--lv-primary))`, same colours.
- v2.0 (the app redesign) gave `--lv-surface` and `--lv-canvas` new
  meanings: v1's `surface` (`#F6F7FD`) is now `canvas`, and `surface` is
  white in light. Boards still load the v1 blob, so they look as before.
  Before the canvas re-exports with v2.0, change each board's
  `var(--lv-surface)` to `var(--lv-canvas)` and its `var(--lv-canvas)`
  backdrop to a hex swatch, or those boards change colour. Tokens new in
  v2.0 are undefined on boards until then; give them a fallback.
- v2.1 adds the app's compact scale (type, controls, corners, layout,
  shadows, motion and layers) as `--lv-app-*`, `--lv-shadow-*`,
  `--lv-duration-*`, `--lv-ease-*` and `--lv-z-*`, the same values as
  kit's `app.css`. App boards use these sizes: Inter 14/20 for running
  text, Sora for page (28) and dialog or section titles (18), 32 px
  controls (44 on touch). Creator boards keep `--site-*` and their own
  sizes.
- Selling boards (design#38): StartSellingFlow, SellingPublishFlow,
  PackLockFlow (dashboard), SaleCardFlow, BuyerPreviewFlow (editor),
  BuyerJourneyFlow (creator site). Fee and price figures on them are
  placeholders only (`$[PRICE]`, `[FEE]%`, `$[YOU GET]`; see the glossary in
  `levuche-brand`); proposed numbers never go in this public repo. Stripe's
  own screens are a grey dashed frame, never redrawn. The owner's sale-card
  pick (A or B) is recorded in SaleCardFlow's note and the `s-salecard`
  canvas note, with no names.
- StatsFlow (design#51) is drawn from the shipped Stats tab and Home card
  (app#461), not ahead of it: where they differ, the code wins and the
  board is fixed. Chart and stat-tile rules: `levuche-design-system`.
- The header wordmark is `--lv-brand` in light and `--lv-text` in dark
  (`levuche-brand`). Inline styles can't switch on mode, so give it a
  `class="lv-wordmark"` and the `[data-lv="dark"] .lv-wordmark` rule in
  the board's `<helmet>` style, as every board with a wordmark does since
  the dark-wordmark fix. A new board copies both.
- A scaled-down preview of a real-width frame (See what buyers see) is a
  fixed-size box holding the frame with `transform: scale()`, marked
  `inert` and `aria-hidden`, so its fields and headings stay out of the
  page's own.

## Brand files

Keep SVG metadata; never recolour or retype the logo (`TRADEMARKS.md`).
New favicon or social sizes go next to the existing ones with the same
naming. Assets are under PolyForm Noncommercial 1.0.0 (`LICENSE.md`): any commercial reuse outside Jagodana's products needs a commercial licence.

## Shared skills

- The shared skills live only here; the other repos keep just their own
  and point here from `CLAUDE.md` (see `levuche-skills`).
- A new shared skill goes in the index in `levuche-skills` and in the list
  in each repo's `CLAUDE.md`.

## Known drift

The brand guide, Brand board title and `brand/README.md` still say v1.0;
footer wording on boards differs from the rollout checklist; Brand board
"Title 22" vs Atoms H2 24 / H3 19. Fix in a PR when touching those files,
or note it.

## When you learn something

Add it here in the same PR (see `levuche-skills`).
