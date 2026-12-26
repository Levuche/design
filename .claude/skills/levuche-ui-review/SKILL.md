---
name: levuche-ui-review
description: The UI and UX review every change people see must pass before its pull request is opened and again after merge - the automatic layout check (e2e/layout.ts in app and website), screenshots at 320 to 1440 px in light and dark, content stress for words that come from Buildbase, and the checklist for layout, controls, colour and words. Use before opening or merging any pull request that changes a page, screen, component, style or Buildbase content in app, website or ui, and when the owner reports a page that looks broken.
---

# UI review: look before it ships

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Every change people see gets two checks: the automatic layout check, which
finds breaks a machine can measure, and your own eyes on screenshots, for
what it can't. Do both before you open the pull request, and put the
screenshots in the thread. "Tests pass" is not "it looks right".

Why (8 Dec 2026): levuche.com/pricing shipped with words running out of its
cards, a column squeezed to a word a line and a button label wider than its
button. Every test was green: the sideways-scroll test passed because the
page itself still fitted, and the e2e drew pricing from a seed with one card
while production had two.

## 1. Run the layout check

`e2e/layout.ts` (the same file in app and website; keep them alike) reads the
page as drawn and fails on:

| Kind           | What it means                                                          |
| -------------- | ---------------------------------------------------------------------- |
| `page-scroll`  | the page scrolls sideways                                              |
| `off-screen`   | a card, button or field runs past the side of the screen               |
| `text-escapes` | words drawn outside the card, button or box around them                |
| `text-cut`     | words cut off by a box that hides overflow (ellipsis and clamp are OK) |
| `squeezed`     | a column so narrow its words stack one or two to a line                |
| `text-overlap` | text drawn over other text                                             |

`e2e/layout.spec.ts` runs it at 320, 390, 768, 1024, 1280 and 1440 px in
light, and 390 and 1280 in dark:

- **website**: every page in the sitemap (top level, and two of each deeper
  kind), so a new page is checked without adding it; and pricing with its
  Buildbase wording made longer (`stress`).
- **app**: sign-in and help; every tab of a creator's live page, the page as
  a visitor gets it from the sites Worker; the staff screens. A new screen
  goes into the list in `layout.spec.ts` in the same pull request.

Run it: `npx playwright test e2e/layout.spec.ts --project=desktop` after the
repo's e2e build (`testing` has the cloud-session config). A failure names
each problem with a CSS path and the words, and saves a full-page screenshot
with each problem ringed in red in the test's results folder: open it.

It checks twice, 400 ms apart, and reports only what both runs saw, so a
screen swapping a loading state for its content doesn't fail it.

Options for `expectCleanLayout(page, testInfo, name, options)`:

- `stress: [selectors]`: inside these parts, every text gets longer
  (doubled, plus a long unbroken address) before the check. Use it on
  anything whose words come from Buildbase or a creator: offers, FAQs,
  names, titles. Only those parts: our own fixed labels are checked as
  they are.
- `ignore: [selectors]`, or `data-layout-ignore="<why>"` on the element:
  for a part drawn on purpose past its box (a marquee) or a picture of a
  page. A known break in another repo goes in the spec's `KNOWN` list with
  its open issue, never a break in the repo's own pages. Inert parts
  (`inert`, the small example pages) are left out already.

Never loosen the check to get green (`testing`). Fix the layout, or if the
check is wrong, fix the check in both repos and say why in the pull request.

## 2. Look at it yourself

The check doesn't see ugly, only broken. For each page or screen the change
touches, take screenshots at 390 and 1440 px in light and dark, and at 320
and 1024 px in light (1024 is where a two-column layout is narrowest). Use
Playwright with `deviceScaleFactor: 1` for your own look, 2 for the ones you
post. Open each picture and go through the list below. In a cloud session
Chromium is at `/opt/pw-browsers/chromium`.

For words that come from Buildbase (pricing, FAQs, blog, docs, legal), also
look with the longest real wording and with an extra long name, and check
the seed in the repo (`content/buildbase/*.json` in website) matches what
production has. A seed that is behind production means the tests draw a
different page from the one people see.

### Layout

- Nothing past its card, button or the screen; nothing cut or overlapping.
- No column narrower than about 10 words of its text; a table on a phone
  scrolls inside its box rather than squeezing (give it a `min-w-*`).
- Cards side by side line up: same tops, buttons on one line at the bottom.
- Button labels stay inside the button on 320 px. A label built from
  content (`Get ${offer.name}`) must wrap (`whitespace-normal`, `max-w-full`).
- Long unbroken words (addresses, emails, links) wrap: `wrap-anywhere` or
  `break-words` on their box.
- A sticky header covers nothing you need, and a jump to `#anchor` lands
  below it.
- Empty, one item, many items and loading states all look intended.

### Controls

- 44 px tap targets on touch with room between them; one main action a
  screen. On the compact app (redesign) a mouse gets 32 px controls (28 in
  tables, 24 for icon buttons in rows), and the `h-app-control*` tokens grow
  them to 44 on touch: check that at 390 px with a touch device.
- Focus ring visible on every control with the keyboard; hover, pressed and
  disabled states look different.

### Colour and type

- Tokens only (`levuche-design-system`); dark mode reads as well as light,
  including borders and pictures with transparent edges.
- Text at least WCAG AA contrast (axe checks this in e2e); amber only as
  `levuche-brand` allows.

### Compact app screens (redesign)

For a screen moved to the compact app (`levuche-design-system`, "The
compact app"):

- Inter for text, Sora only on the page title and dialog or panel titles;
  nothing under 12 px; one `text-app-display` title a screen.
- Content stays within 1200 px and forms within 560 px; the side menu, rail
  and phone tab bar match the shell at 1440, 1024 and 390 px.
- Status shows as a chip with a word, never colour alone.
- Hover only where `hover: hover`; selecting an item doesn't change its
  weight or size, so nothing around it moves.
- Nothing a creator can theme changed: no `@levuche/ui` block, `--site-*`
  value or creator preview in the diff. A creator's page shown inside an
  app screen keeps its own size and look.
- Wording, rules and numbers are the same as before; a changed word is its
  own issue.
- Post before and after pictures of the same screen and state.

### Words

- `levuche-words`: no hard words; one name for one thing.
- `levuche-brand`: sentence case, plain and short, curly apostrophes, no
  jargon, errors say what happened and the fix.
- Nothing left from a stand-in: no "[Answer from …]", lorem ipsum or
  made-up prices on a page people can reach.

## 3. Show it, then check it live

- Put the screenshots in the thread (phone and desktop, light and dark) and
  in the pull request under How to check it, with the layout check's
  result.
- After merge, look at the same pages on dev, and after release on
  production (`levuche-live-check`). Production can be behind dev: a fix
  isn't live until the release to `main` is.

## Pitfalls

- **A list item as a flex row** splits its words and a link into separate
  columns, each squeezed (pricing, Dec 2026). Use a padded block with the
  icon placed absolutely.
- **A grid with no columns set** sizes its one column to the widest child's
  content, so a wide child pushes everything past a 320 px screen (example
  pages, Dec 2026). Give it `grid-cols-1` (`minmax(0,1fr)`).
- **`whitespace-nowrap` buttons** (the default in website's
  `components/ui/button.tsx`) overflow when the label comes from content or
  is long.
- **Nested grids**: two cards inside the 5/12 column of a page grid are
  about 190 px each at 1024 px. Check 1024, not just phone and wide.
- **"No sideways scroll" isn't "fits"**: the page clips its overflow, so
  text can run off a card or off the screen while the page still fits.

## When you learn something

A new kind of break the check missed: add it to `e2e/layout.ts` in both app
and website in the same pull request, and a line here under Pitfalls (see
`levuche-skills`).
