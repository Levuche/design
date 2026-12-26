---
name: testing
description: How Levuche code is tested and what CI runs - Playwright e2e with axe in app and website (desktop, phone and tablet projects, the stand-in Buildbase, preview runs, Access headers), node --test unit and D1 tests in the app, Vitest in kit, ui's plain specs, gallery e2e and Storybook story tests, Lighthouse and indexing checks on the website, and the test-writing lessons we learned. Use before writing or fixing a test, when a check fails, or before saying something is tested.
---

# Testing

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Official docs: Playwright `https://playwright.dev/docs/intro`, axe
`https://github.com/dequelabs/axe-core-npm`, Vitest `https://vitest.dev`,
Storybook test `https://storybook.js.org/docs/writing-tests`, Node test
runner `https://nodejs.org/api/test.html`.

Never skip, disable or loosen a test to get green. Fix the cause or say
why it can't be fixed.

## What each repo runs

| Repo      | Local                                                                         | CI jobs                                                                      |
| --------- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `app`     | `npm run check`, `npm test` (node --test), `npm run e2e:build && npm run e2e` | Check and build, End-to-end tests, Preview e2e                               |
| `website` | `npm run check`, `npm run build && npm run e2e`                               | Check and build, End-to-end tests, Search indexing, Preview e2e + Lighthouse |
| `ui`      | `npm run check && npm run build`, `npm run test:e2e`, `npm run test:stories`  | Check and build, End-to-end tests, Storybook tests                           |
| `kit`     | `npm run check` (lint, Prettier, typecheck, vitest)                           | Check and test (+ pack has no secrets)                                       |
| `design`  | none; the PR checklist                                                        | none                                                                         |

First time: `npx playwright install --with-deps chromium`. Where Chromium
won't install, push and read CI. Prettier checks Markdown too.

In a Claude Code cloud session a Chromium is pre-installed at
`/opt/pw-browsers/chromium`, but it may be an older build than the repo's
pinned Playwright wants (6 Dec 2026: build 1243 there, 1255 for
Playwright 1.65.1), so `npx playwright test` says the browser isn't
installed. Don't run `playwright install` there. Keep a config outside the
repo (a file in the repo trips Prettier and the lint), such as
`/tmp/pw-app.config.ts`, that imports the repo's config and adds
`launchOptions: { executablePath: '/opt/pw-browsers/chromium' }` to `use`
and to every project's `use`, gives `testDir` as an absolute path and sets
`cwd` on each `webServer` to the repo. Then run
`npx playwright test -c /tmp/pw-app.config.ts --trace off <specs>`. Kill
old servers first (`mock-buildbase`, `next start`, `wrangler dev`), as
`reuseExistingServer` picks up a stale build. On that older Chromium a few
ui phone specs (action card, axe) fail and `test:stories` can't launch;
say so in the PR and let CI decide. Under load, pass `--workers 2` as CI
does: some app specs time out with more.

Without `node_modules` (installing needs the owner's yes in a new session),
a global `prettier` fails in app, ui and website: their `.prettierrc` loads
`prettier-plugin-tailwindcss`. Check with
`prettier --no-config --semi --single-quote --tab-width 2 --trailing-comma es5 --print-width 80`
and say that Tailwind class order wasn't checked. Kit's config has no
plugin.

## App

- Unit: `node --test "src/**/*.test.ts" "sites/**/*.test.ts"` with
  `node:test` and `node:assert/strict`, beside the code. Node strips types,
  so tested files use relative `.ts` imports and no Next.
- A unit test that needs @levuche/ui (its link checks, embeds, blocks)
  loads it through `src/test/load-ui.ts` with `ui-hooks.mjs`, which compile
  ui with the TypeScript already installed. No extra test dependency
  (added in app PR #87, paste a link).
- D1 tests copy a throwaway local database that already has every
  migration: `migratedD1(dir)` from `src/test/d1.ts`, then
  `getPlatformProxy`. `npm test` applies the migrations once into a
  template named by a hash of `migrations/` (app PR #1232). Never run
  `wrangler d1 migrations apply` in a test file: 48 files each doing it
  made `npm test` take 9 to 14 minutes in CI.
- Playwright projects: `desktop` (Desktop Chrome), `phone` (Pixel 7) run
  every spec; `tablet` (iPad gen 7 upright, 810 px, `isMobile`, in
  Chromium through `defaultBrowserType`) runs only `sites`, `editor` and
  `publish` (`testMatch`) to keep CI short (#25). CI runs the whole suite in
  six parts side by side (`--shard=n/6`, app PR #1232), split by test count
  in project order, so the last part gets the tablet, the buying tests in
  Firefox and WebKit and the deployed checks, and only it installs Firefox
  and WebKit. A new project that needs Firefox or WebKit goes after
  `tablet` in `playwright.config.ts`, or the CI parts need changing. 810 px is
  below `lg`, so the editor shows its bottom bar as on a phone; code that
  branches on `isMobile` treats a tablet as a phone.
- e2e: **`npm run e2e:build`** (not `build`; CONTRIBUTING is wrong) loads
  `e2e/e2e.env` (made-up values) so sign-in goes to the stand-in Buildbase
  `e2e/mock-buildbase.mjs` (:3101); app on :3100.
- Sign in by setting the cookie: `signInAs(page, 'e2e-<uuid>')` (the
  shared one is in `e2e/live-page.ts`; some older specs still keep their
  own copy); any `e2e-` session is a new creator with no sites;
  `e2e-staff` is staff. It clears cookies, not `localStorage`: see the
  sign-in return lesson below.
  Helpers on the mock: `POST /e2e/members`, `POST /e2e/paid`.
- Against a preview: `E2E_BASE_URL=<preview> npm run e2e`; mock-only specs
  start with `test.skip(Boolean(process.env.E2E_BASE_URL), …)`.

### Selling and live pages in e2e (app#185)

- **The sites Worker runs in e2e**: `playwright.config.ts` starts it with
  `wrangler dev` on :3102, on the app's own local D1
  (`--persist-to ../.wrangler/state`), so a page published in the app is
  read as a visitor gets it. The handle is the first part of the path
  (`localhost:3102/<handle>`, `SITES_PATH_HOST`), as on the dev Worker.
  Keep `--local-upstream localhost:3102`: without it wrangler hands the
  Worker the first route's host and every path answers the intro.
- **`e2e/live-page.ts`** holds the shared helpers for those specs:
  `APP`, `MOCK`, `SITES`, `newCreator()`, `newHandle()`, `signInAs()` and
  `livePage(page, request, name)`, which makes a page, empties the
  sections still to fill in, pays for it in the stand-in and publishes it,
  answering `{ id, handle }`.
- **The stand-in's selling half** is `e2e/stand-in-selling.mjs` (imported
  by `mock-buildbase.mjs`, free of HTTP so
  `src/lib/selling/stand-in.test.ts` checks each answer against
  Buildbase's published contract). Its head comment lists every route.
  Test helpers: `POST /e2e/seller` (none, onboarding, ready,
  payouts_paused, restricted, paused), `POST /e2e/item` (on sale, sold
  out, removed, a new amount retires the old price), `POST /e2e/selling-off`
  and `POST /e2e/rate-limit` (scoped to a `workspaceId` so parallel specs
  don't see each other), `POST /e2e/fee-rule` (`now` or `raised`), and
  `GET /e2e/calls` and `GET /e2e/reads` to prove what was or wasn't asked.
- Fee rules there are `MADE_UP_FEE_RULES`, never Levuche's real fee; buyer
  names and emails are never kept in the call log. Keep both true.
- **Projects**: `buy.spec.ts` runs only in `buy-chromium`, `buy-firefox`
  and `buy-webkit` (local only; CI installs all three engines for it), and
  the phone project skips `sites-worker` and `selling`. Every selling spec
  skips on a preview: a deployed preview has neither the stand-in nor the
  Worker.
- Selling sits behind three switches (`src/lib/selling/switches.ts`): the
  deploy's `SELLING`, the kill switch `ops_flags.selling` and the page's
  pilot place. A test that needs orders turns all three on; one that tests
  "off" turns one off and checks the others don't matter.

## Website

- e2e needs `npm run build` first (seed content, no Buildbase). Import
  `test`/`expect` from `./fixtures` (adds Access headers for the site under
  test; the fixture callback is named `provide`, because the hooks lint
  rule mistakes `use` for a hook).
- Tests check structure and behaviour, not copy (copy comes from
  Buildbase). Tests that need Buildbase must check the same config the site
  checks (`isAuthConfigured`), or they fail where vars are missing.
- `/ui` gallery is what `components.spec.ts` tests.
- Lighthouse on previews: `/`, `/pricing`, `/blog`, 3 runs, performance,
  accessibility and SEO ≥ 0.9. Indexing: `scripts/check-indexing.mjs`.

## ui

- Plain specs (no browser, `renderToString`): every block with every
  setting must render, write its `data-block`, and **every setting must
  change the HTML**; edit marks on every visible creator part; privacy and
  words in six languages. Quick loop: `npx playwright test --project=desktop`.
- Browser e2e against the built gallery on desktop, tablet, phone.
- Story tests (`npm run test:stories`, Vitest browser mode): every story
  renders, its play function passes, axe fails on any violation. Helpers:
  `expectTapSize(el)`, screens, themes, languages.
- Details in the ui repo's `ui-blocks` skill.

## Accessibility in every repo

`e2e/a11y.ts` `expectNoA11yViolations(page, include?)`: axe tags wcag2a,
wcag2aa, wcag21a, wcag21aa, wcag22aa; fails on serious and critical. Wait
for a non-empty title first. The website leaves out `.saas-os-ui` (the
Buildbase widget) unless called with `{ buildbase: true }`; the cookie
banner is checked that way on its copy in the `/ui` gallery
(`e2e/cookies.spec.ts`). axe counts opacity, so a button caught in its 150 ms
fade from `disabled:opacity-60` fails colour contrast (app#46): wait for the
control to be enabled, or for `document.getAnimations()` to finish, before
running axe.

## Layout check (app and website)

`e2e/layout.ts`, the same file in both repos, fails on text outside its
card or button, text cut off, cards past the side of the screen, squeezed
columns and text over text, which a sideways-scroll test misses because the
page clips its overflow. `e2e/layout.spec.ts` runs it on every website page
in the sitemap and every app screen at 320 to 1440 px, light and dark, in
the `desktop` project (it sets its own widths; the phone project skips it).
The app's runs only against the stand-in. How to use it, `stress` for
Buildbase words, what may be ignored: `levuche-ui-review`.

## Design lint and audit

UI changes also pass the design floor in `levuche-design-system`: run
Hallmark's static `sloplint` on the changed folder and fix every FAIL. For
how pages render at 320 to 1920 px, run website's **Design audit** workflow
(GitHub Actions has Chrome; cloud sessions don't) and read the job summary.

## Tests every change needs

Every pull request that changes code adds or changes a test for it, in the
same pull request. "Tests later" is not done.

- **Where the test goes:**
  - Logic: a unit test beside the code (`*.test.ts` in app, Vitest in kit).
  - A screen or a flow: an e2e spec on desktop and phone, with axe and the
    layout check.
  - A ui block: a story and its story test.
  - Anything that must still work once deployed: a read-only spec in app's
    `e2e/deployed/`. It runs after each deploy, every night and in PR CI.
    It never signs in, saves, publishes or pays.
- **A fix starts with a failing test.** Write the test that shows the bug,
  watch it fail, then fix. Say in the PR which test failed before.
- **Critical paths get the hard cases too.** Money, sign-in, roles,
  deletes, publishing and anything an AI agent can call are tested for:
  - success;
  - bad input;
  - a role or token that isn't allowed;
  - a dependency down or slow (Buildbase, Stripe, D1);
  - the same request twice;
  - two at once, where that can happen.
- **Never skip, loosen or delete a test to get green.** No `test.skip`, wider
  timeouts or softer assertions to hide a failure. If a test is wrong, say
  why in the PR and fix it to check the right thing.
- **Report each check honestly** in the PR's "Tests" part: PASS, FAIL or
  NOT RUN, with the reason for NOT RUN (for example "browsers can't be
  downloaded here; CI runs it"). Never call something tested that didn't
  run.
- **CI enforces it in app.** `pr-tests.yml` ("Tests with the change") fails
  a pull request that changes code under `src/`, `sites/` or `migrations/`
  and changes no test, unless "No test needed:" is ticked with a reason. Use
  that only for changes no test can read, such as wording, comments or
  config, and say which.
- **Name what isn't tested yet.** When a gap is too big for this PR, open an
  issue for it and link it from the PR.

## After each deploy and every night (app)

- `deploy.yml` reads the sites Worker's `/_health` (selling settings, yes or
  no only). It then runs the `deployed` and `deployed-phone` Playwright
  projects against the hosts just deployed (app-dev and sites-dev, or
  app.levuche.com and levuche.page).
- `nightly.yml` runs the same against dev and production at 02:30 UTC and
  opens or updates a `nightly check` issue on failure. Its dev run also
  checks our DNS records and the domains' end dates
  (`scripts/dns-check.mjs`, tests in `src/lib/dns-check.test.ts` with fetch
  stood in; issue "Nightly DNS check failed" or "A domain name ends soon").
- `e2e/deployed/target.ts` picks the hosts:
  - from `E2E_BASE_URL`, `E2E_SITES_URL` and `E2E_TARGET` when deployed;
  - from the local build otherwise;
  - the live test page from the repo variables `E2E_LIVE_PAGE_DEV` and
    `E2E_LIVE_PAGE_PRODUCTION`.
- `watchForBreakage(page)` fails on a page error, a CSP refusal or a
  same-host 5xx.
- A failed run keeps its html report, screenshots, video and trace as an
  artifact (`e2e-report`, `after-deploy-*` or `nightly-*`).

## Writing good tests (lessons)

- Prefer roles and labels with exact names:
  `getByRole('heading', { name, level: 1 })`, `{ exact: true }` where the
  editor shows similar "Add …" buttons.
- Next's route announcer is also `role=alert`: scope alert queries to the
  form.
- Copy uses curly apostrophes; match `’`. `hasText` is case-insensitive:
  anchor patterns ("Unpaused" matched "Paused").
- After pressing Publish, wait for the result before the next step.
- Read `Set-Cookie` with `response.allHeaders()`, not `headers()`.
- Clipboard: `context.grantPermissions(['clipboard-read', 'clipboard-write'])`
  before reading `navigator.clipboard`; the app's copy test is in
  `e2e/sites.spec.ts`.
- Computed colours: compare against the token's exact `rgb()`, and wait
  with `expect.poll` where the element has a colour transition (the SDK's
  switch fades, so a read right after Space catches it half way).
- Wait for the checkout page before pressing Pay in the buy test.
- No sideways scroll at phone, tablet and desktop is a tested rule, and
  not enough on its own: the layout check above covers what it misses.
- A seed that stands in for Buildbase (website `content/buildbase/*.json`)
  must have what production has: pricing broke live because the seed had
  one card and production two, so no test drew the real page (8 Dec 2026).
- No test sends a real message, sign-up or payment, or reaches a real
  service.
- Before axe, wait for the state you mean to check. axe skips disabled
  controls, so a button still off while a request runs isn't measured, and
  one that has just turned on is mid-fade. The app's sign-in button is off
  ("Signing in…") until Buildbase's session check answers, which on a
  preview comes over the network: wait for `toBeEnabled()` first (app#46).
- A test that starts `signIn(...)` and then signs in another way (cookie
  via `signInAs`) must clear the SDK's saved sign-in return. `signIn(path)`
  keeps `path` in `localStorage` (key starting `saas-auth-intent`, 10
  minutes); coming back from the hosted page uses it up, but if the test
  skips that, the SDK goes to `path` as soon as it sees the new session,
  a second time, mid-test. The guest move test landed on
  `/?moved=missing` that way, only on slower runs (app#1218). Read and
  clear it from a same-origin page with no SDK (`/robots.txt`), as
  `e2e/guest.spec.ts` does.
- To hold the browser at the stand-in's hosted page, answer it with
  `route.fulfill` and `waitForURL` it, not `route.abort()`: an aborted
  navigation turns into Chrome's error page a moment later and cuts off
  the test's next `page.goto` (app#1218).
- A check that passes "on the second try" is a bug, not a flake: CI retries
  twice and prints `(retry #1)`, so grep the job log for `retry #` to find
  the ones that retries hid.

## Reading a failed check

Open the job log: the app's Preview workflow runs the e2e in the job
"Preview link", step "Run the end-to-end tests on the preview"; axe's
failures are printed there as JSON (rule and nodes). Since app#1173 a
failed e2e run uploads the html report, screenshots, video and traces
(artifact `e2e-report` in CI, `after-deploy-*` after a deploy, `nightly-*`
at night): download it and open the trace with `npx playwright
show-trace`. Before that, reproduce locally with the same project
(`--project=phone`). A re-run job's
first attempt is at `actions/runs/<id>/attempts/1/jobs`.

A job that stops in `npm ci` with `ERR_SSL_CIPHER_OPERATION_FAILED` hit a
download error on the runner, not a problem in the diff: re-run the failed
jobs once (website#94's Preview link passed on its re-run). A second
failure is a real one; read it.

A Dependabot PR failing `npm ci` with "Missing … from lock file" has a
broken lock (app#14 left out `ajv` and three more). The cause is
Dependabot's newer npm leaving out `@buildbase/sdk`'s optional peer `ajv`,
which Node 22's npm requires, so expect it on most Dependabot lock bumps in
app and website (website #76 to #78 and #95, 2026-11-29). Never merge one
with red checks: #95 was, and every check on website `dev` failed until
website#96 rewrote the lock with the command below on a `fix/` branch. Redo the bump on a
`fix/` branch from today's `dev` (its own branch may be far behind):
change `package.json`, then
`npm install --package-lock-only --ignore-scripts` rewrites only the lock
and installs nothing, so it needs no yes for installs. Check it with
`npm ci --dry-run --ignore-scripts`, open the PR and say it replaces the
Dependabot one (app#82).

## When you learn something

Add the lesson under "Writing good tests" in the same PR (see
`levuche-skills`).
