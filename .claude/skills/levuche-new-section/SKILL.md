---
name: levuche-new-section
description: Everything a new or changed creator page section (a ui block, component or setting) needs before it is done, across all five repos - ui code, words in six languages, registry, story, tests, README and CHANGELOG; the ui release; the app's editor list, names, drawing, no-script check, agents and help guide; levuche.com's gallery, guide entry, component doc, share picture and search; the live check; and the steps for a new or changed example page on levuche.com/examples. Use before adding or changing any section, component or setting in ui, before adding or changing an example page, before offering one in the app or on levuche.com, and again before saying the work is done.
---

# A new section, start to finish

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

A section isn't done when its component works. It is done when a creator
can find it, add it, read how to use it and see it on a live page, and when
an AI agent is told the same. The owner asked (7 Dec 2026) that nobody has
to be reminded of these steps: **do every step below, or say in the pull
request which ones are left and why, with an issue for each.** "Not offered
yet" is a fine reason; silence isn't.

The same list holds for a new **setting** on a section that exists and for
a shared piece every section gets (a look setting, a label, a mark): skip
only the steps that truly don't apply, and say so.

## 0. Before you build

- Search for one that exists (`ui-blocks` Pitfalls lists look-alikes).
- If it belongs to a module that isn't built yet (selling waits on
  `Levuche/app#340` and the owner's go), don't build it: label the issue
  `pending: selling` (or the module's own `pending:` label) and leave it.
- Live pages run no script. Decide what the section shows with no script
  first; a section that only works with one can't be offered.

## 1. In `Levuche/ui` (one pull request into `dev`)

`ui-blocks` holds the rules; this is the list of what must exist.

| What                   | Where                                                                                 | What fails without it                          |
| ---------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------- |
| The component          | `src/organisms/`, on `<Block name="id">`                                              | registry.spec                                  |
| Registry entry         | `BLOCKS` in `src/system/registry.ts`: settings, appOnly, privacy, accessibility, pack | `npm run typecheck` (settings-check)           |
| Export                 | `src/index.ts`                                                                        | registry.spec                                  |
| Words in six languages | `src/system/words/{en,de,es,fr,hi,pt}.ts`, group listed in `e2e/words.spec.ts`        | words.spec                                     |
| Gallery                | `gallery/gallery.tsx`                                                                 | registry.spec, blocks.spec (axe, tap size)     |
| Story with a play test | `stories/<Block>.stories.tsx`, and `stories/sample-page.tsx`                          | block-checklist.spec, Storybook tests          |
| Tests of what it does  | `e2e/blocks.spec.ts` or its own spec; samples in `e2e/setting-samples.ts`             | every-setting, empty-fields, edit, json-schema |
| No-script result       | a static-render test: every press a link or a form button                             | the app's no-script-sections test, later       |
| README                 | "What's in it", and its own part if it has rules an app must know                     | block-checklist.spec                           |
| CHANGELOG              | under Unreleased, with "An app must change" when one must                             | the release checklist                          |
| Skill                  | `ui-blocks`: anything the next session would trip on                                  | nothing: it is on you                          |

Then the ui release (`levuche-release`): version PR, release PR, tag.

## 2. In `Levuche/app` (after the ui tag; `app-editor-dashboard`, `app-sites`, `app-agents`)

1. Bump ui (`chore/ui-x.y.z`) and do what the CHANGELOG's "An app must
   change" says.
2. Offer it: `EDITOR_BLOCKS` (or `LINK_BLOCKS` when it's added from a pasted
   link) in `src/lib/blocks.ts`, a `LABELS` name and a `HINTS` line in
   creators' words, its group in `src/lib/section-menu.ts`, and a
   `PLAIN_BLOCKS` component in `src/components/page-blocks.tsx`. A paid
   pack's section needs a `LOCKED_LABELS` name.
3. `section-menu.test.ts` and `no-script-sections.test.ts` must pass with
   it; never add it to `KNOWN` to get green without a ui issue for the gap.
4. Agents: the catalog and schemas come from ui's registry, so check
   `get_section_catalog` and `get_section_schema` name it and its settings
   read well; add an example where a setting is easy to get wrong.
5. Roles: a section a creator edits needs no new permission, but anything
   it sends, sells or stores does. Plan it first (`app-roles`).
6. Help guide: `docs/help/editing.md` (or the guide it belongs in) says how
   to add and set it, with a real screen picture where a step needs one.
7. Draw it on levuche.page: check it in the preview and on sites-dev
   (`app-sites`), phone and desktop, light and dark.
8. Section help link: add its id to `GALLERY_PAGES` in
   `src/lib/section-help.ts` once its gallery page is on levuche.com (step
   3.2). `section-help.test.ts` fails for an offered section without one,
   so do the website's gallery entry first (app#470).

## 3. In `Levuche/website` (`website-pages`, `website-docs`)

1. Bump ui in step with the app.
2. Gallery: `src/lib/gallery.ts` (`GALLERY`, with the editor's name and a
   sample), in step with the app's `EDITOR_BLOCKS` and `LINK_BLOCKS`.
   Its component goes in `PLAIN` in `src/components/gallery/draw-block.tsx`
   too, or its preview and share picture are an empty box (website#264).
3. Guide entry: `src/lib/gallery-guide.ts` (`GUIDES`: goals, good for, a
   tip, related sections, search keywords). The catalog e2e fails without it.
4. Component doc: Buildbase Docs, folder `components`, slug = the section
   id, the four written parts in `docs/DOCS.md` (Customise it; On phones,
   tablets and computers; If something goes wrong; Questions). Write it in
   dev; the owner publishes in production. Until then the section page's
   help link is a 404, so it goes out before the website release.
5. Share picture: `scripts/share-images/sections.mjs` makes
   `public/og/components/<id>.png`.
6. Run the docs check (`scripts/docs-check.mjs`): it fails for a section no
   doc covers and for a **bold** name that isn't a real setting.
7. A how-to post when the section answers a question people search for
   (`website-blog`).

## 4. In `Levuche/design`

- A new token, a new look or a board the owner decided from: `design-tokens`.
- `levuche-map` "What a creator can do today" when the section is a new
  thing a creator can do.

## 5. Live

`levuche-live-check`: add it to a real page on dev, publish, and look at the
live page with no script on a phone and a computer. Then say what you saw.

## Example pages (a new one, or a change to one)

The example pages on levuche.com/examples exist in **three** places, and
"Get started" on one only works when all three agree:

- `Levuche/ui`, `src/system/examples/`: the list the **app** reads
  (`exampleBySlug`) to make a copy. This is the home of an example.
- `Levuche/website`, `src/lib/examples/`: what levuche.com draws.
- `Levuche/app`, `src/lib/example-start.ts`: how a copy is saved (sections,
  look, frame, and for a page of tiles its `grid` as the arrangement on
  each screen, with even rows).

An example added on levuche.com alone looks finished and isn't: the app
doesn't know its address and opens an ordinary new page, saying nothing.
That happened with the first 20 pages of tiles (Levuche/app#536). So, in
this order:

1. **ui**: add or change it in `src/system/examples/` (never rename a
   brand or reorder a list: the slug is its address). The Pages/Example
   pages story checks every example. CHANGELOG, README, `ui-blocks`.
   Release and tag.
2. **app**: bump ui. If the example needs something a copy doesn't keep
   yet (as an arrangement once did), add it to `example-start.ts` with a
   test, and an end-to-end test that starts a page from one.
3. **website**: bump ui, add the same example, its pictures, and the
   counts in `e2e/examples.spec.ts`. The build stops if an example here
   isn't in ui or differs (`src/lib/examples/app-match.ts`); don't weaken
   that check to get a build through.
4. **Live**: open one new example on levuche.com, press Get started
   signed out and signed in, and see the copy in the app look like the
   example on a phone, a tablet and a computer.

## In the pull request

Each repo's template has a line for this list. Tick it only when every
step for that repo is done; otherwise list what's left with its issue
number. Link the pull requests in the other repos.

## When you learn something

A step that was missing here, or a test that now catches one: add it in the
same pull request (see `levuche-skills`).
