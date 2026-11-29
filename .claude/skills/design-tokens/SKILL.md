---
name: design-tokens
description: Working in the Levuche/design repo - the token file and its version line, the canvas boards (.dc.html) and how they load tokens, brand assets (logos, favicons, social images, fonts, guide), the rollout checklist, the shared skills and the sync script, and the PR checklist. Use before changing a token, a board, a logo or brand file, or a shared skill in this repo.
---

# The design repo

Default branch `main`, no `dev`, no CI. Work on `type/short-name`
(feature, fix, chore, docs) and PR into `main`; the PR checklist is the only
gate. Brand rules: `levuche-brand`. Token values and the consumer flow:
`levuche-design-system`.

## What's here

| Path                                                     | What                                                  |
| -------------------------------------------------------- | ----------------------------------------------------- |
| `tokens/levuche-tokens.css`                              | the only token file (v1.1 in its first-line comment)  |
| `canvas/*.dc.html`, `canvas.json`                        | 34 boards exported from the hosted design canvas      |
| `brand/logo/`, `favicon/`, `social/`, `fonts/`, `guide/` | brand assets                                          |
| `brand/rollout-checklist.md`                             | launch, SEO, ownership and email checklist            |
| `.claude/skills/`                                        | shared skills (canonical) and `shared.txt`            |
| `scripts/sync-skills.sh`                                 | copies shared skills to sibling repos, or checks them |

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

## Brand files

Keep SVG metadata; never recolour or retype the logo (`TRADEMARKS.md`).
New favicon or social sizes go next to the existing ones with the same
naming. Assets may not be reused outside Jagodana's products (`LICENSE`).

## Shared skills

- Canonical copies live here. Edit, then from this repo with the others
  cloned beside it: `scripts/sync-skills.sh` copies them into
  `../app`, `../website`, `../ui`, `../kit`; `--check` lists differences;
  `--pull <repo>` copies a repo's changed shared skills back here.
- Add a new shared skill's name to `.claude/skills/shared.txt` and the
  index in `levuche-skills`.

## Known drift

The brand guide, Brand board title and `brand/README.md` still say v1.0;
footer wording on boards differs from the rollout checklist; Brand board
"Title 22" vs Atoms H2 24 / H3 19. Fix in a PR when touching those files,
or note it.

## When you learn something

Add it here in the same PR (see `levuche-skills`).
