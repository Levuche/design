# Page directions: five pages that don't look like every other page

Most creator pages are a photo, a name and a stack of same-looking
buttons. These five directions each start from one idea, use only
sections and settings the app offers today, and pass the checks in
`levuche-design-sense` (section 10). Each one has its page data
(`<name>.json`) and how it looks on a 390 px phone (`<name>-phone.png`).

The names, pictures and links are made up. Pictures are the example
pictures on levuche.com; links go to `example.com`.

How they were tested (19 Dec 2026, app `dev` with `@levuche/ui` 0.29.0):
each page was drawn with `CreatorPage`, `pageBlocks` and
`designTheme(readDesign(...))` in the stylesheet levuche.page uses, then
opened in Chromium at 390 and 1440 px. All five: every section offered in
the editor, no setting missing, `contrastIssues` empty, no high or medium
`check_design` finding, no sideways scroll, no word broken mid-word, no
broken picture, no serious or critical axe finding. Fonts are device
fonts, so they look different on other devices; check on a Mac, an
iPhone and an Android phone before using one as an example.

## 1. Cover story

**For:** illustrators, writers, photographers, anyone whose work is the
pitch.

**Stands out:** it reads like a magazine cover. A capital name in a
fashion serif, a strip of what they do, one big portrait picture, then a
masonry gallery, a pull quote on a dark band and three quiet links.

**Made with:** `creator-header` (`nameCase: 'upper'`, `nameWeight:
'black'`, square photo), `text-strip` on the band, `site-image`
(portrait, caption bar), `section-heading`, `image-grid` (masonry,
one by one), `quote-block` on the band, `link-list` (plain),
`social-icons`. Paper colours, a fashion serif over a newspaper serif,
square corners and buttons, a faint grain.

**Missing:** a cover look in the editor's looks (the fonts and grain are
set by hand today, #1186); per-screen type sizes so the name can be even
bigger on a computer (#1206); a masthead section (name over a full-width
picture) would make it one section instead of two.

**Market:** creative people who'd otherwise pay for a portfolio site and
keep a separate link page.

## 2. Bento hub

**For:** creators with many places to send people: travel, food,
lifestyle, podcasts.

**Stands out:** a dense, even grid where one tall picture tile anchors
the eye, glass cards on a dark page with a slow amber glow, and the
whole page fits on a computer screen.

**Made with:** the `beside` frame with a tile grid (`rows: 'even'`,
`layouts` for desktop and phone), `creator-header`, `logo-tile`
(preview, text and filled), `social-card` (2x1), `now-playing`. Dark
colours, a heavy display over a plain sans, glass cards, glow and dots
layers.

**Missing:** quick tile sizes and naming in Arrange (#532, #531), a way
for agents to place tiles (#533), per-tile height (#1203), the picture
carousel and short video as tiles (#535, #1187).

**Market:** creators who want one page that looks like a product, not a
list.

## 3. Drop night

**For:** a release, a launch, a sale, a ticket drop: anything with a
date.

**Stands out:** near-black with one neon accent, a word ring turning
round the cover, the date in an accent block, a strip that keeps saying
what's coming, and one pre-save card that shines twice.

**Made with:** `creator-header` (word ring, capital name), `countdown`,
`text-strip` on the band, `featured-link` (square cover, `float`,
`attention: shine`), `spotify-embed`, `membership-card` (featured),
`social-icons`. A condensed display over a plain sans, outline cards,
square buttons, a drifting glow and grain.

**Missing:** a countdown that ticks with no script (live pages show the
date today); a pre-save section that links every platform at once.

**Market:** musicians, authors and makers who build a page for each
launch and throw it away after.

## 4. Shopfront

**For:** salons, cafes, studios, coaches and tutors: a local business's
whole website on one page.

**Stands out:** "Open now" on the photo, worked out from the opening
hours; booking as the first thing after the pictures; prices and
durations on the cards; the map, hours, questions and a WhatsApp
button below. On a computer the name stays on the left while the page
scrolls.

**Made with:** the `beside` frame, `creator-header` with `presence`
from `hours`, `image-grid` (carousel with peek), two `booking-card`s
(one on the accent), `map-card` with hours, `faq-list`, `message-card`.
Warm light colours, a newspaper serif for headings over a plain sans,
raised cards, pill buttons, a soft gradient.

**Missing:** with its map off, the map card is a large plain block, so
it needs a picture or the map on (see the skill, section 8); a services
menu section
(many short priced lines) instead of one card each; reviews pulled from a
map listing.

**Market:** small local businesses that have no website and won't pay
for one, and are tired of sending a menu as a picture.

## 5. Build log

**For:** developers, designers and makers who ship in public.

**Stands out:** the terminal look done properly: a monospaced page, an
"open to work" badge, numbers for the year, what they reach for, and a
now and next note, short enough to read in one screen.

**Made with:** the `terminal` look, `creator-header` (row layout,
badge), `stats-row`, `link-card`, `tech-stack`, `text-block` (inset),
`link-list`, `social-icons`.

**Missing:** `github-profile` needs the app to fetch the profile, and the
contribution graph and repo cards aren't offered yet (#535, #1187); a
"now" section with a date, so the note can say how fresh it is.

**Market:** people who keep a personal site only to link to their code,
their writing and a way to hire them.
