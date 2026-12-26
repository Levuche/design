---
name: levuche-design-system
description: Levuche's design tokens and components - the two token families (--lv-* product, --site-* creator pages), every colour value light and dark, type, spacing, radii, focus, motion, control sizes, the app's sizing presets, kit and ui presets, buttons, inputs, badges, icons, accessibility rules, and how a token change travels from design to kit/ui to the apps. Use before styling any screen, adding a colour, size or component, building dashboard, editor or settings layout (tabs, sheets, settings rows, one main action), or changing a token.
---

# Levuche design system

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

## Where things live

| What                              | Where                                                                      |
| --------------------------------- | -------------------------------------------------------------------------- |
| Token source (v2.0)               | `design/tokens/levuche-tokens.css` (version in line 1)                     |
| Type, spacing, radius, components | `design/canvas/Brand.dc.html`, `Atoms.dc.html` (boards)                    |
| Content length limits             | `design/canvas/Templates.dc.html`                                          |
| Product theme for apps (`--lv-*`) | `kit/src/theme.css` → `@levuche/kit/theme.css`                             |
| Creator page tokens (`--site-*`)  | `ui/src/tokens.css` → `@levuche/ui/tokens.css`                             |
| App sizing presets                | `app/src/app/globals.css` `@theme`                                         |
| Website components (shadcn)       | `website/src/components/ui/`, gallery at `/ui`                             |
| App buttons, icon buttons, icons  | `app/src/lib/button.ts`, `src/components/icon-button.tsx`, `app-icons.tsx` |

## The compact app (redesign, from Dec 2026)

The app redesign (Levuche/app#837, design#82) moves Levuche's own app
screens to a compact scale. Screens move step by step on `feature/redesign`;
until one has moved, the older look below still describes it. Creator pages,
`@levuche/ui` blocks, themes, looks, presets and `--site-*` never change with
app work: where an app screen shows a creator's page, only the frame around
it changes.

- **Type:** Inter (`font-app`) for everything people read or click, Sora
  (`font-app-display`) only for page titles (`text-app-display` 28/34 700)
  and dialog or panel titles (`text-app-title` 18/26 600). Then
  `text-app-heading` 15/22 600, `text-app-body` 14/20 (15 on touch),
  `text-app-body-strong`, `text-app-label` 13/18 500, `text-app-small`
  12/16, `text-app-metric` 24/30 600. Nothing under 12 px.
- **Size:** controls `h-app-control` 32, `-sm` 28 (tables, filters), `-xs`
  24 (icon buttons in rows), `-lg` 40 (main action in dialogs and empty
  states); every one is 44 on touch. Corners `rounded-app-xs/sm/md/lg/xl`
  4, 6, 8, 12, 16. Lines are 1 px (`border-lv-line`, fields
  `border-lv-line-strong`). Shadows only on things that float
  (`shadow-app-xs/md/lg`).
- **Shell:** a 232 px side menu (`w-app-sidebar`, a 56 px rail from 768 to
  1023), a 52 px top bar, content up to 1200 px (`max-w-app-content`) with
  24 px padding (`p-4 md:p-6`), forms up to 560 px (`max-w-app-form`), the
  editor's settings panel 320 px (`w-app-panel`). Below 768 px a five item
  tab bar (Home, Edit, Stats, Answers, More).
- **Components:** use the app's own set in `src/components/app-ui` (Button,
  TextField, Checkbox, Radio, Switch, SegmentedControl, Tabs, Card, Metric,
  ListRow, StatusChip, FilterChip, CountBadge, Banner, EmptyState, Skeleton,
  Spinner, Progress, IconButton, Tooltip, Menu, Dialog, toasts, ScreenState,
  SaveStatus, OfflineBanner, and for dates Calendar, DateField,
  DateRangeField, TimeField, DateTimeField) and the shared data table.
  Status chips always carry a word; only Live has a dot. Dates read
  "7 Dec 2026", weeks start on Monday, times are 24 hour, and a day and
  time always names its time zone (app#993).
- **Motion:** 120, 180 and 240 ms on `ease-app-out`; sheets on
  `ease-app-drawer`; hover only inside `@media (hover: hover)`; selected
  items change background, never weight; no layout shift.
- **Buildbase draws** sign in, the account menu's screens, the page list
  dropdown, payment and receipts, members and invitations, affiliates and
  connected agents, and the seller screens. Levuche draws only the row or
  button that opens them.
- **Words and rules stay.** Redesign work keeps the app's existing wording,
  rules and numbers (fees, commission, limits). Where a board differs, keep
  dev's version; changes to words or rules are their own, later issues
  (owner's rule, 11 Dec 2026).

## Two token families, never mixed

- `--lv-*` is Levuche's own product: levuche.com, the app, the editor
  chrome. Dark mode is `[data-lv='dark']` on `<html>` (next-themes
  `attribute="data-lv"`), Tailwind `dark:` follows it.
- `--site-*` is a creator's page (levuche.page, previews in the app). Set by
  `<CreatorTheme>` as `[data-site='light'|'dark']`; every creator overrides
  the colours.
- The one allowed nesting: the editor (`--lv-*`) shows a `data-site`
  preview. `BlockFrame` (editor chrome inside the preview) uses `--lv-*`.
- In code use the Tailwind names (`bg-lv-surface`, `text-lv-text-2`,
  `border-lv-line`, `bg-site-surface`), never hex.

## `--lv-*` colours (light / dark)

Tokens v2.0 (the app redesign, Dec 2026). New screens use these names; the
redesign's boards call them without the `--lv-` prefix (`--canvas`,
`--surface`, `--line`).

| Token                                    | Light                             | Dark                              | Use                                          |
| ---------------------------------------- | --------------------------------- | --------------------------------- | -------------------------------------------- |
| `canvas`                                 | `#F6F7FD`                         | `#0D0E26`                         | page background behind cards                 |
| `surface` / `surface-2` / `surface-3`    | `#FFFFFF` / `#EEF0FB` / `#E3E5F8` | `#14153A` / `#1C1E4A` / `#25275A` | cards and panels, hover, pressed or selected |
| `line` / `line-strong`                   | `#E3E5F3` / `#7B7DA3`             | `#2C2E63` / `#7072AE`             | dividers and card edges / field edges (3:1)  |
| `text` / `text-2` / `text-3`             | `#14154A` / `#3A3B5C` / `#5B5D7E` | `#F1F2FC` / `#C9CBF2` / `#A3A6D6` | text levels                                  |
| `link`                                   | `#24257A`                         | `#FFCB66`                         | links                                        |
| `brand` / `on-brand`                     | `#24257A` / `#FFFFFF`             | same                              | logo, brand bands (**not** dark-mode text)   |
| `brand-soft` / `on-brand-soft`           | `#E8E9FA` / `#24257A`             | `#24265C` / `#D6D8FA`             | selected menu item, info notes               |
| `primary` / `-hover` / `-active`         | `#24257A` / `#33358F` / `#1B1C61` | `#FFB627` / `#FFC24D` / `#E8A21A` | main action                                  |
| `on-primary`                             | `#FFFFFF`                         | `#14154A`                         | text on the main action                      |
| `accent` / `on-accent`                   | `#FFB627` / `#14154A`             | same                              | highlights, the unpublished-changes dot      |
| `accent-strong`                          | `#9E6400`                         | `#FFB627`                         | amber text on surface or canvas              |
| `accent-soft` / `on-accent-soft`         | `#FFF4DC` / `#6B4A00`             | `#3A2C08` / `#FFD27A`             | draft badge, notes                           |
| `success` / `success-soft` / `on-…-soft` | `#1C6B3A` / `#E3F5EA` / `#14532D` | `#8FE0B0` / `#0F3320` / `#A7EBC2` | live badge                                   |
| `danger` / `danger-hover` / `on-danger`  | `#B42318` / `#912018` / `#FFFFFF` | `#FF9B9B` / `#FFB4B4` / `#14154A` | errors, delete                               |
| `danger-soft` / `on-danger-soft`         | `#FDECEC` / `#8A1C14`             | `#3A1717` / `#FFC2C2`             | error banners                                |
| `focus`                                  | `#24257A`                         | `#FFB627`                         | the focus ring                               |
| `overlay`                                | `rgba(13,14,38,.48)`              | `rgba(0,0,0,.6)`                  | behind dialogs and sheets                    |
| `skeleton` / `skeleton-shine`            | `#E9EBF7` / `#F4F5FC`             | `#1F2150` / `#2A2C62`             | loading placeholders                         |
| `tooltip` / `on-tooltip`                 | `#14154A` / `#FFFFFF`             | `#F1F2FC` / `#14154A`             | tooltips and toasts                          |
| `tooltip-ok` / `tooltip-err`             | `#8FE0B0` / `#FF9B9B`             | `#1C6B3A` / `#B42318`             | toast icons                                  |

`canvas` and `surface` changed meaning in v2.0: v1's `surface` (`#F6F7FD`)
is now `canvas`, and v1's `canvas` (the old `#E9EBF7` editor backdrop) is
gone. `accent-strong` is `#9E6400`, darker than the handoff's `#A86B00`,
which is 4.4:1 on white and fails AA for small text.

The v1 names stay, with their v1 values, until every screen has moved (the
redesign's last kit step drops them). Don't use them in new code:

| v1 name         | Light / Dark          | Use instead                               |
| --------------- | --------------------- | ----------------------------------------- |
| `bg`            | `#FFFFFF` / `#0D0E26` | `surface` (light) or `canvas` (dark)      |
| `card`          | `#FFFFFF` / `#181A42` | `surface`                                 |
| `border`        | `#DDE0F3` / `#2C2E63` | `line`                                    |
| `field-border`  | `#7B7DA3` / `#6A6CA8` | `line-strong`                             |
| `brand-2`       | `#33358F`             | `primary-hover`                           |
| `success-bg`    | `#E3F5EA` / `#0F3320` | `success-soft` (same values)              |
| `danger-border` | `#F3D3D3` / `#5A2626` | `danger-soft`                             |
| `shadow`        | `0 20px 50px …`       | the redesign's shadows (a later kit step) |

Kit also maps these to shadcn names (`--background`, `--primary`, …) so
shadcn components follow the theme.

## `--site-*` (creator pages)

`bg, surface, surface-2, border, text, text-2, link, accent, on-accent,
band, on-band, notice, on-notice, danger, danger-bg`, plus ui's shape vars
(`--site-radius`, `--site-button-radius`, `--site-font`) and derived ones
(`--site-button`, `--site-field`). Block look (tone, size, radius, hover,
cards) is in the ui repo's `ui-blocks` skill. A theme only accepts plain
colour values (`isSafeColor`); `fixContrast(theme)` repairs a creator's
choice.

## Type (one scale, look A)

The owner picked look A on 29 Nov 2026: the navy, amber and Sora we have,
on one scale shared by levuche.com and the app. Kit 0.3 carries it. Five
sizes, nothing in between:

| Utility        | Size        | Use                                                       |
| -------------- | ----------- | --------------------------------------------------------- |
| `text-display` | 36 to 52 px | the home page's main heading only                         |
| `text-title`   | 22 to 28 px | a page's or section's heading, a screen's title           |
| `text-lead`    | 17 px       | the line under a heading; card and item titles (bold)     |
| `text-body`    | 15 px       | running text, menus, buttons, fields (16 on touch fields) |
| `text-small`   | 13 px       | hints, badges, captions, small print                      |

- Sora 700 for headings, 400 for text, 600 for buttons and labels. Line
  height 1.6 for running text, about 1.1 to 1.2 for headings.
- Kit's older names stay as aliases (`text-h1`, `text-h2` = title;
  `text-h3`, `text-h4` = lead bold; `text-ui` = body; `text-caption` =
  small; `text-price` = display). New code uses the five names.
- The app's own presets (`text-title` 20, `text-section` 17, `text-item`
  15, `text-copy` 15, `rounded-box` 14, `p-box` 16, in app globals.css)
  move onto kit's names as the app adopts kit 0.3; until then keep them out
  of `cn()` (kit's tailwind-merge doesn't know them).
- No tracked capitals for labels: sentence case, `text-small font-semibold`.
- Long text stays under about 68 characters a line (`max-w-measure`).
- The design boards (Display 56, H1 36, H2 24, H3 19, Body 17) are older
  than this scale; the table above wins.

## Space, size, shape

- Spacing in steps of 8: 8, 16, 24, 32, 48, 64, 96, 120 (4 only inside a
  control). Gutter `px-gutter` 16 to 32, `py-section` 64 to 120 between
  page bands, `p-card` 24 inside a card, `gap-split` 32 to 64 between
  columns.
- Containers (kit): `max-w-layout` 1240, `max-w-article` 820, `max-w-form`
  520, `max-w-narrow` 440, `max-w-measure` 68ch. `max-w-site` is the
  creator column (ui); don't reuse it for product screens.
- Corners: 12 for fields, icon buttons and tiles (`rounded-tile`), 16 for
  cards and panels (`rounded-card`, `rounded-panel`), 999 for buttons and
  badges. `rounded-device` 40 is the phone drawing only.
- Controls (kit and ui share the names, change both together):
  `min-h-control` 44 px mouse / 48 touch, `control-md` 48/52,
  `control-lg` 52/56. Nothing anyone taps is under 44 px.
- Devices: phone 390, tablet 834 (editor uses 820), desktop 1440 (editor
  preview 1200).

## Components (Atoms board)

- Buttons: pill, min-height 44, 15 px. Primary `--lv-primary`/`on-primary`
  700; Accent; Secondary 2px border, `--lv-link` text; Destructive 2px
  `danger-border` + `danger` text. App: `buttonClasses('primary'|'outline'|
'quiet'|'danger')`. Website: shadcn `Button` variants `default, accent,
outline, destructive, ghost, link`, `loading` prop.
- Icon button 44×44, radius 12, **must** have an accessible name (`label`
  in the app's `IconButton`, which also shows a tooltip on hover/focus).
- Inputs, selects, textareas: min-height 48, 2px border, radius 12, 15 px,
  16 px on touch (no iOS zoom).
- Checkbox/radio 22×22, `accent-color: var(--lv-primary)`, row ≥44.
- Badges 13/600, pill: Live = success, Draft = accent-soft, Failed = danger
  outline.
- Icons 24 px box, 2 px stroke, `currentColor`, round caps; next to words or
  inside a named control.
- Skeletons `surface-2`, `aria-hidden`.
- Nothing moves when sign-in or loaded data answers (owner, 2 Dec 2026). A
  control that waits on it holds its final size meanwhile: a disabled,
  `aria-hidden` placeholder of the same size (website header:
  `ActionLoading`), and labels that swap (Get started / Dashboard, Sign in
  / Signing in…) share one grid cell with the others `invisible`, so the
  width never changes. Don't make a slot appear or vanish when the answer
  comes; if a state shows nothing, decide before paint (home reads whether
  a session cookie came, as a layout hint only).
- Card in the app: `bg-lv-surface border-lv-line rounded-box p-box border-2`.
- Choices that grow with the content (categories, topics, kinds of
  section, a page's forms) are never a row of buttons or chips (owner,
  26 Dec 2026, design#115). Search on top; the choices as a list with counts
  down the side, the first eight and Show all, with a box to find one; the
  open one's own choices under it; the content in pages. On a phone one
  button opens the list as a full screen. Website: `SideList`
  (`src/components/side-list.tsx`). App: `FilterList` (the shared table),
  or a menu beside a search where there's no room for a column. A short
  fixed set beside a search (a goal, light or dark) is a menu. Chips stay
  for a few choices that never grow, such as an order's status or tabs.

## Focus, motion, accessibility

- Focus ring: `outline: 3px solid var(--lv-focus)`, offset 2px (navy on
  light, amber on dark; kit sets it on `:focus-visible`). It shows at once,
  never animates, and is never removed without a replacement. Not
  `--lv-accent`: amber on white is 1.75:1 and fails.
- Field edges use `--lv-line-strong` (shadcn `--input`), 3:1 or better on
  every surface; `--lv-line` is for card edges and dividers only.
- Motion: fade up 240 ms ease-out; animate `opacity` and `transform` only,
  never `transition: all` or width and height. Nothing moves under
  `prefers-reduced-motion`. Hover lift is `shadow-lift`.
- `overflow-x: clip` on html and body; headings get `text-wrap: balance`.
- Every screen ships light **and** dark. Touch targets ≥44 px. WCAG 2.2 AA
  contrast. Semantic HTML: `role="status"`/`alert`, `aria-invalid`,
  `aria-describedby`, labels, `aria-pressed` toggles.
- Never white on amber. Never `--lv-brand` as text on dark.

## Design floor (check before a PR)

A screen isn't done until it passes these. They are adapted from Hallmark's
gates (github.com/nutlope/hallmark, MIT licence, © its authors), in our own
words and values:

1. Colours, sizes, spacing and corners come from tokens and kit presets, not
   pixel values in class lists.
2. One focus ring, as above; field edges at 3:1.
3. 44 px for anything tapped, with room between neighbours.
4. Text from the five sizes; no tracked capitals; about 68 characters a line.
5. A screen says one thing: about 80 words above the fold on a phone, one
   main action.
6. No sideways scroll at 320 px; nothing clipped or overlapping from 320 to
   1920 px. The layout check in app and website e2e tests this on every
   page (`levuche-ui-review`).
7. Motion as above, with a reduced-motion fallback.

**Lint:** run Hallmark's `sloplint` before pushing UI work. Static, from a
clone of Hallmark at the pinned commit in website's
`.github/workflows/design-audit.yml`:
`node <hallmark>/skills/hallmark/scripts/sloplint.mjs src/`. FAIL lines
must be fixed; REFLEX and WARN are judgement. The rendered check (8 widths,
screenshots) needs Chrome, which cloud sessions can't download: run website's
**Design audit** workflow (Actions, Run workflow, optional URLs) and read
its summary and the `design-audit` artifact. Signed-in app screens answer
401 to it; check those with the app's e2e stand-in.

## Screen layout (product screens)

The owner chose these for the app on 30 Nov 2026, for creators rather
than developers (app#91, app#93). Follow them on any new screen in the app,
and on levuche.com where they fit.

- **Few places.** A creator's page started with three tabs (Home, Page,
  Settings); it now has six, as tabs under the header: Home, Page (the
  editor), Brand, Stats, Answers and Settings (app `site-tabs.tsx`). Add a
  tab only for a place creators use often (products and sales will be
  one); everything else goes inside a tab. Never a side menu. Phone and
  desktop show the same tabs.
- **One main action per screen**, in `primary`; everything else is
  `outline` or `quiet`. The same action is never offered twice on one
  screen (one Publish, one Add, one Get started in view at a time).
- **Home says what's next.** One card for the next step, in a fixed order
  (put a taken-down page back online, publish changes visitors don't see
  yet, finish setting up), then the live link. Not a grid of every feature.
- **Settings is one screen of rows.** Each row is a `<details>` with a
  title and a one-line summary of the current value, opening in place. Four
  rows in view; the rest under **More**. Rare or risky things (taking a page
  down, deleting) sit last under More. Deep links open a row with `?open=`.
- **Open in place, don't navigate.** Editing a section opens it in the list
  (an accordion, one open at a time). Short tasks that need focus (add a
  section, publish) are a sheet: a native modal `<dialog>` that rises from
  the bottom on a phone and sits centred on larger screens, with a title,
  a Close button, Escape and a tap outside to close. Never put `flex` on
  the dialog itself; put it on a child. **Owner asked (2026-12-01):** Add
  a section is a sidebar, not a centred sheet, so it holds every section
  (search, group buttons, a line each and a slot for a small preview);
  from `sm` up it runs the screen's height at the left, on a phone it
  rises nearly to the top. PacksFlow still draws it centred; its contents
  hold. Paid-pack sections are listed there locked, with the pack's name
  (owner, 2026-12-01); until packs are on sale, picking one shows what's in
  its pack and adds nothing.
- **After making something, land where you work on it** (the editor after
  making a page), not on a summary screen.
- **Phone editor bar.** Below `lg`, the editor's Preview or Edit toggle,
  its save state and Publish sit in a bar fixed to the bottom; give the
  screen bottom padding (`max-lg:pb-24`) so nothing hides under it, and lift
  other floating things above it.
- **Undo over confirm.** Removing something happens at once with an Undo
  (about 10 seconds, and Ctrl+Z); keep a confirm step only for what can't
  be undone, like deleting a page.
- **Decided (owner, 2026-12-01).** Removing one page from a site is
  undone, not confirmed: it only goes at the next publish (PagesFlow).
  Section packs are bought per page, an add-on on that page's workspace
  (PacksFlow). Disconnecting a social account asks first, because the
  platform drops the access and Levuche can't take that back
  (SocialConnectFlow). A creator's own waitlist section stays.
- **Creators' words.** "Page" not "site", "section" not "block". Say what
  happens next in plain words ("Update your page" once a page has been
  published, not "Publish" again).
- **Less scrolling.** About 80 words above the fold on a phone (Design
  floor 5). Long help goes behind a Help link, not on the screen.
- **Arranging on the grid** (EditorGrid board). Every screen is ui's
  10-column grid, and phone, tablet and desktop each keep their own
  arrangement. Every drag has buttons or keys too (arrows move, Shift and
  arrows resize; on a phone, Move and Wider buttons in a sheet), per WCAG
  2.5.7. A handle that stops at a size limit says the limit in words.
  Nothing overlaps: a section moves down, with Undo. Tab and screen readers
  follow the Sections list, never the grid.
- **Trap:** Chrome doesn't run animations inside a closed `<details>`, so
  waiting on every `document.getAnimations()` to finish hangs; skip ones
  whose target isn't drawn (`checkVisibility()`), as app's `e2e/a11y.ts`
  does.

## Charts and stat tiles (Stats tab, Stats board)

Drawn on `canvas/StatsFlow.dc.html` from the app's Stats tab and Home card
(app#461, app#482). Follow them for any number or chart in the product.

- **Stat tile**: a card with a `text-small` `--lv-text-2` label (`<dt>`),
  the number in `text-title` bold with tabular figures (`<dd>`), and the
  change beside it in words: "+18% on the 30 days before", "new since …",
  "same as …". No arrows or red and green: the sign and words carry it.
  Three in a row from `sm`, stacked on a phone.
- **One series, one colour**: bars in `--lv-primary` (navy light, amber
  dark), anchored to the baseline, 4 px rounded tops, 2 px gaps, no legend
  (the heading names the series). Axis labels and values stay in text
  inks, never the series colour. Max and 0 on the side; first and last
  label underneath.
- **Markers** in `--lv-text` (8 px dots under a bar, "a version went live")
  get their own key line under the chart.
- **Ranked lists**: name, count and share on one line, a 6 px bar under it
  in `--lv-primary` on a `--lv-line` track, sized to the top row. Ten
  rows, the rest behind "Show all N".
- **Hover and keyboard**: each bar shows a tooltip in `--lv-text` on
  `--lv-surface` (day, numbers); every chart has "Show as a table" under it with
  the same numbers, which is what keyboards and screen readers use. The
  plot itself is `role="img"` with a one-line label.
- **Contrast** (checked 7 Dec 2026): bar on card 12.96:1 light and 9.46:1
  dark; bar on track 9.89:1 and 7.13:1; dots 16.99:1 and 14.90:1. The
  track is decoration (1.3:1) and carries nothing alone.
- **More than one series** (later: sales beside views): don't put two
  scales on one chart; draw two charts, and run the dataviz palette check
  before picking a second colour. Status colours stay for status.
- **Empty and failing**: no chart without data. Say there's nothing yet and
  the next step (no visits), or one status line when numbers can't be read.

## Changing a token (the flow)

1. `design`: edit `tokens/levuche-tokens.css`, bump the version line, update
   README's version mention and any board that lists token names. The
   boards load the stylesheet from a canvas blob id; a hand edit leaves
   boards on the old blob (fine; say so in the PR).
2. Same change in `kit/src/theme.css` (`--lv-*`) or `ui/src/tokens.css`
   (`--site-*`), with a CHANGELOG line under Unreleased. Kit's tests check
   light and dark carry the same tokens and every token is mapped. Kit's
   `theme.css` header and its README also name the token version; bump
   both.
3. Release kit/ui (`levuche-release`), then bump the tag in app and website.
4. Presets that aren't tokens (type scale, spacing names, control sizes)
   live in kit and ui; keep `cn.ts` in both repos in step when you add one.

## Pitfalls

- In the "Profile beside the rest" layout the app draws the profile column
  on the **left** (app `sideFirst`), though ui's `defaultLayout` comment
  puts it on the right on a desktop. Boards follow the app.
- Check the colour table before adding a token: `success`, `success-bg`
  and the other states already exist.
- tailwind-merge must know custom utilities (kit and ui `cn.ts`), or
  `text-title text-lv-text-2` drops the colour.
- In CSS, use `var(--levuche-control)` (and `-md`, `-lg`), not
  `var(--spacing-control)`: kit defines the `--spacing-*` names in
  `@theme inline`, which Tailwind inlines into its utilities and never
  outputs as variables.
- Opacity on text fails contrast on strong tones; use the full "on" colour.
- Draw previews at a real device width and scale them down (overview: 390
  px into a 300 px box); drawing at column width wraps words mid-line.
- An `inert` decorative preview still exposes headings to role queries; add
  `aria-hidden` too.

## When you learn something

Add any styling rule, value or trap you discover here in the same PR (see
`levuche-skills`). If kit or ui changes a preset, update this table.
