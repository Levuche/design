---
name: levuche-design-sense
description: How to make a creator page that looks like the creator's own and is remembered, not a generic stack of buttons - pick a direction, then rules for hierarchy, type, colour, spacing rhythm, composition, motion and pictures, an anti-generic checklist, and how to test a page as levuche.page draws it. Use before designing or restyling a creator page, writing an example page or starter, choosing a theme or look, writing design guidance for AI agents, or reviewing a page for taste.
---

# Levuche design sense: pages people remember

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

A page passes `check_design` and the layout check and can still look like
every other page. This skill is the part those checks can't read: taste.
Every rule names a setting that exists today, so a session, an agent or a
person can act on it. Tokens and components are in `levuche-design-system`;
words are in `levuche-brand`; the screenshot review is `levuche-ui-review`.

Five tested directions, each with its page data, are in
`brand/page-directions/` (README there). Start from one of them.

## 1. Pick a direction before a colour

A page needs one idea a visitor could describe in five words ("a magazine
cover for an illustrator"). Pick it first, from what the creator does and
what the visitor must do. Everything below serves it.

| Direction   | For                                     | The one move                             |
| ----------- | --------------------------------------- | ---------------------------------------- |
| Cover story | illustrators, writers, photographers    | a huge capital name and one big picture  |
| Bento hub   | creators with many places to send you   | a dense tile grid, one tall picture tile |
| Drop night  | a release, a launch, a sale with a date | one neon accent, a countdown, a strip    |
| Shopfront   | salons, cafes, studios, coaches         | hours and "Open now", booking first      |
| Build log   | developers and makers                   | the terminal look, numbers, now and next |

Not every page needs a new direction, but every page needs a decision. The
starting look with new words is not a decision. `check_design` says
`starting-look` whenever no `look` is set, even for a page with all its
own colours and fonts (app#1237); until that's fixed, a page styled by
hand can leave that one low finding, or set the nearest `look` and
override it.

## 2. Hierarchy: one loud thing per screen

- One hero per phone screen: the name, a picture or one offer. If two
  things shout, make one quieter (smaller `size`, `tone: 'plain'`).
- The photo is 136 px (`avatarSize`). 76 px, the starting size, reads as a
  favicon (`profile-small`).
- On `creator-header`: `nameSize: 'xl'` with `nameWeight: 'black'` for a
  short name in a sans; a serif heading font may have no black weight, so
  look at it. Use
  `nameCase: 'upper'` only for names up to about 14 letters; longer ones
  wrap into a wall.
- Set one to three words of the tagline apart with `highlight`. A whole
  sentence set apart is no longer apart. The words must match the text
  exactly, capitals included ("Slow, strong", not "slow, strong").
- The visitor's main action comes in the first screen, as a section with
  the accent fill (`tone: 'accent'`), or a `membership-card` with
  `featured: true`. Only one per page.

## 3. Type: two fonts, chosen on purpose

- At most two fonts: one for the name and headings (`headingFont`), one
  for everything read (`font`). Three is `too-many-fonts`. `displayFont`
  is not the heading font: it only sets the words set apart (and the
  photo's initials with `initialsFont: 'display'`); set it to the heading
  font so the set-apart words match the name.
- Pairs that work: a serif or fashion display over a book serif (cover
  story); a heavy or condensed display over a plain sans (drop night,
  bento); code over code (build log); a book serif heading over a plain
  sans (shopfront).
- Fonts are the visitor's device fonts unless the creator uploads one
  (C11). A condensed or fashion stack falls back to a plain sans or serif
  on devices without it. Look at it on a phone and a computer, and where
  the look depends on the font, upload it.
- Nothing under 12 px. Words round the photo (`wordRing`) stay at 10 px or
  more (`small-text`).
- Lines of reading text stay near 68 characters: use `frame: 'column'` or
  keep text in one tile, never across a wide desktop row.

## 4. Colour: from the creator, with one accent

- Take the main colour from the creator's photo or recent posts: it
  becomes `accent` and `link`. Tint `bg`, `surface` and `surface2` toward
  it so the page and cards belong to the same family.
- Roughly 60 / 30 / 10: page (`bg`), cards (`surface`), accent. The accent
  is for the one action, the set-apart words and one band at most.
- `band` and `onBand` make a strip that breaks the rhythm (a text strip, a
  quote). One or two per page.
- Dark pages: never pure black; lift `surface` one step above `bg` so cards
  show, and pick an accent that glows (lime, amber, violet).
- Every pair passes `contrastIssues` as written. Button words on the accent
  need 4.5:1 (`onAccent`): an orange accent with white words failed at
  3.99:1 in testing until the orange went darker.
- Platform cards (`social-card`) bring their platform's red or pink. On a
  page with a strong accent, use `social-icons` or one platform card, not
  four.

- "Open now": `presence` on `creator-header` with `source: 'hours'` and
  the opening `hours`, drawn as a pill on the photo. On a card it can sit
  over the title on a phone; keep it on the header.
- Social links show the platform's icon only for the platform's own
  address (`https://www.instagram.com/...`); any other address shows a
  globe.

## 5. Spacing rhythm: vary the beat

- No more than two sections in a row with the same tone and size. Break a
  run of cards with a `plain` heading, a `band` strip or a full picture.
- Group what belongs together (`section-heading` above its sections) and
  leave the default space between groups. Don't add `spacer` sections to
  push things apart; change the tone instead.
- On a tile page (`rows: 'even'`), text-only tiles stay small (one cell).
  A big tile with three words looks empty: give it a picture
  (`look: 'preview'`) or the accent fill (`tileStyle: 'filled'`).

## 6. Composition: frame and grid

- `column` is one centred column: right for stories, releases and
  anything read top to bottom.
- `beside` puts the profile next to the page on a computer and is the only
  frame where a tile grid (`layouts`) is drawn. A grid page in `column`
  draws as one long stack.
- Arrange each screen on its own (`desktop`, `tablet`, `phone`). On a
  phone, put the two best tiles side by side right under the profile.
- One tall or wide picture tile per screen gives the grid a focal point;
  all-square grids look like a spreadsheet.
- Item layouts: `masonry` for pictures of mixed shapes, `carousel` with
  `peek` when there are more than three, `grid` for things to compare.

## 7. Motion: one moving thing per screen

- Pick one: the page background drift, a `text-strip`, a word ring or an
  `attention` effect. Two moving things fight.
- Drifts at `slowest` or `slower`; `attention` on one card with two plays.
- Entrance `rise` or `fade`, `itemEntrance: 'one-by-one'` for galleries.
- Motion stops for visitors who ask for less (`prefers-reduced-motion`);
  never make meaning depend on it.
- Live pages run no script. A `countdown` shows its date, not a ticking
  clock, so give it a title that reads with a date ("Out on").

## 8. Pictures

- One picture style per page (all photos, or all illustrations, one
  treatment). Mixed styles look borrowed.
- Keep ratios consistent within a group; use `portrait` for a hero on a
  phone and `wide` only on a computer row.
- Every picture that says something has `alt` that says what it shows,
  never a file name (`alt-not-description`); decorative ones are
  `decorative`.
- A `map-card` without its map shows a large plain block. Give it a
  picture, make it a small `form: 'tile'`, or turn the map on.
- Upload pictures at least twice as wide as they are drawn. The check
  does this only for the profile photo (`picture-small`); look at the
  rest yourself.

## 9. Reject the page if

- It could belong to anyone: swap the name and nothing else changes.
- It's a stack of same-tone buttons from top to bottom.
- The first phone screen has no picture, no accent and no action.
- More than one thing moves on a screen, or more than two fonts show.
- The accent is on five things, so nothing stands out.
- A text-only tile or card is larger than what it says.
- Any `check_design` finding of high or medium is left.
- It hasn't been looked at as drawn, on a phone and a computer.

## 10. Testing a page as it is drawn

Settings alone don't show taste. Test the page as levuche.page draws it:

1. Write it as data: `design` (as `readDesign` reads it), `frame`,
   `blocks` (`type`, `props`) and, for tiles, `layouts` per screen with
   `i` set to each block's id.
2. In an app checkout on current `dev` (`npm ci` done), bundle a small
   script with the app's `esbuild` (`--alias:@=./src`, `--jsx=automatic`,
   `.css` and `.svg` as text) that draws it with `CreatorPage`,
   `pageBlocks(blocks, undefined, { forVisitors: true })` and
   `designTheme(readDesign(design))`, inside the stylesheet that
   `node sites/build-css.mjs` builds (as `sites/src/render.tsx` does).
3. For every block, `readyProps` must leave nothing `missing`, the type
   must be in `OFFERED_BLOCKS`, `contrastIssues` must be empty and
   `checkDesign` must have no high or medium finding.
4. Open it in a browser at 390 and 1440 px: no sideways scroll, no words
   broken mid-word, no broken pictures, no serious axe finding. Then look
   at the screenshots against section 9.

`brand/page-directions/` holds five pages that pass all of this.

## Pitfalls

- An app checkout on an old `@levuche/ui` draws old things (pause buttons
  were removed in 0.29.0). `git checkout origin/dev && npm ci` first.
- `corners` takes `square`, `soft` or `round`; anything else is dropped
  without a word.
- `message-card` needs `name`; `github-profile` needs the profile the app
  fetches, so a page made from data alone leaves it out.
- A word ring that ends with its own separator shows two in a row
  (`ring-double-separator`).
- The example pages on levuche.com are drawn small inside a device frame,
  so their buttons measure 30 px there. Measure tap targets on the page
  itself, not on the example.
