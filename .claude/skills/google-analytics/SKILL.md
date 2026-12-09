---
name: google-analytics
description: Google Analytics 4, Google Tag Manager and Microsoft Clarity on levuche.com and app.levuche.com, loaded through Buildbase Tracking & tags (never hard-coded), with the SDK cookie banner, consent defaults, CSP hosts, Cloudflare Web Analytics, New Relic error tracking (browser and Workers), and how to verify. Use before adding or changing any tag, pixel, analytics goal, cookie banner, error tracking or CSP host for tags.
---

# Google Analytics and Tag Manager

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Official docs: Buildbase `/tracking/overview` and `/tracking/consent`
(via `buildbase`), GA4 `https://support.google.com/analytics/answer/9304153`,
Tag Manager `https://support.google.com/tagmanager`.

## How it is wired

- **No tag id lives in the repos.** Tags (GA4 Measurement IDs `G-…`, GTM
  containers `GTM-…`) are added in the Buildbase console under
  **Settings > Tracking & tags**, then **attached to a sign-in client**
  (User management > Access > Authentication > Settings > Edit on the client
  > Tracking & tags). A tag attached to nothing loads nowhere.
- The website client gets the levuche.com tags; the app client gets the
  app.levuche.com tags. Production clients only, so dev stays untracked.
- Code: the Buildbase provider's `tracking` option (`tracking={{}}`), the
  SDK `CookieBanner`, and a **Cookie settings** entry (website footer, app
  account menu) that calls `openCookieBanner()`.
- Google tags start in Consent Mode with cookies off; other vendors wait for
  a yes. The banner asks only about what is on the page. Before an answer
  the visitor's regional default applies (the client's **Consent** block in
  the console; a client nobody saved it on is denied everywhere): GA4/GTM
  load at once and send cookieless pings; Accept (analytics) sends a
  `consent update` granting `analytics_storage`, marketing grants all four.
  The answer is kept in the `bb_consent` cookie and restored on later pages.
- Website: `saas-provider.tsx` mounts the banner only while
  `useConsentCategories()` has something to ask. Production has Buildbase
  web analytics on (website#26), so the banner shows there.

## The cookie banner's look (Levuche/design#6)

- The banner is Buildbase's (`CookieBanner`, `@buildbase/sdk/react`) inside
  its own `.saas-os-ui` div, so it takes the SDK's `.saas-os-ui` colour
  variables (HSL triplets). Read the SDK's theming doc before styling it.
- **The SDK's dark mode keys off a `.dark` class; Levuche uses
  `data-lv="dark"`.** The website maps it in `globals.css`
  (`[data-lv='dark'] .saas-os-ui`), and so does the app (8 Dec 2026): its
  banner and dialogs take the `--lv-*` tokens in both modes.
- Buildbase's default is a full-width strip in the page colour, with 32 to
  36 px buttons, a 2 px ring and an "off" switch near 1.3:1, covering the
  footer. The website (website#91) wraps it in
  `src/components/cookie-banner.tsx` as a card in the start corner, styled
  in `globals.css` "Cookie banner", with equal Reject all and Accept all,
  and keeps room for it at the end of the page. Its look, keyboard use and
  axe are tested on the copy in the `/ui` gallery. The design board is
  `canvas/CookieBanner.dc.html` in Levuche/design (design#6): phone,
  tablet and desktop, Choose open, keyboard focus, light and dark. Change
  the board and `globals.css` together.
- The `.saas-os-ui` HSL triplets in the website's `globals.css` round the
  tokens, so `hsl(var(--primary))` comes out a shade off (rgb 36 38 122 for
  36 37 122). Where the colour must be the token, set it with
  `var(--lv-*)` itself, as the banner's buttons and switch do.
- The SDK's own classes (`.saas-os-ui .h-9`…) are unlayered and two classes
  deep: Tailwind utilities passed in `className` lose to them, so style it
  in plain CSS starting `.saas-os-ui` with one more class. Such rules depend
  on the SDK's markup, so retest after an SDK update.
- Buildbase's own web analytics is separate (`NEXT_PUBLIC_BUILDBASE_ANALYTICS`
  on the website; Settings > Analytics domains, "Only listed domains").
- Website goals (`src/lib/goals.ts`): `get_started`, `pricing_view`,
  `buy_add_on`, `contact_sent`. Sign-up, login, checkout and payment are
  counted by Buildbase.

## Rules

- Attach **either** the GA4 ID directly **or** a GTM container that holds
  the GA4 tag, not both, or page views count twice. Our recommendation was
  GA4 direct; the owner also attached GTM containers, so don't add a GA4
  tag inside those containers without checking.
- Attaching tags to clients is console-only for a person.
- Every new tag host must be in the Content-Security-Policy
  (`next.config.ts`). The SDK exports the hosts (`TAG_SCRIPT_ORIGINS`).
  The app's policy is enforced only on app.levuche.com and report-only
  elsewhere, so check dev's console for reports before releasing.
- Cloudflare Web Analytics adds `static.cloudflareinsights.com` (script)
  and `cloudflareinsights.com` (connect); both are allowed.
- Update the **Cookies** and **Privacy** legal docs in Buildbase content
  when vendors or cookies change.

## Errors: New Relic (Levuche/app#170, owner's choice 2026-12-02)

- **New Relic only, no Sentry**, matching Buildbase's own site and console.
  Clarity, GA4 and Crisp cover the rest; creator pages get none of them.
- **Browser:** `src/lib/new-relic.ts` and `src/components/new-relic-browser.tsx`
  in app and website (same code; the app also hides `/draft/<token>` and
  `/api/uploads/<token>` with New Relic's `obfuscate`). Off unless
  `NEXT_PUBLIC_NEW_RELIC_ACCOUNT_ID`, `_LICENSE_KEY` (browser key
  `NRJS-…`, public) and `_APP_ID` are set; `_REGION` `eu` switches the
  beacon to `bam.eu01.nr-data.net`. GitHub repository variables
  `NEW_RELIC_ACCOUNT_ID`, `NEW_RELIC_BROWSER_KEY`, `NEW_RELIC_APP_ID`,
  `NEW_RELIC_REGION` feed the dev deploy job. The production deploy job
  (app#427, website#198) reads its own `PRODUCTION_NEW_RELIC_ACCOUNT_ID`,
  `PRODUCTION_NEW_RELIC_BROWSER_KEY`, `PRODUCTION_NEW_RELIC_APP_ID`,
  `PRODUCTION_NEW_RELIC_REGION` (and `PRODUCTION_CRISP_WEBSITE_ID`), not
  dev's names, because an unset environment variable falls back to the
  repository variable of the same name. They stay empty until the cookie and
  privacy wording naming these tools is published (website#126).
- Cookie-less (`privacy.cookies_enabled: false`), session replay and
  session traces off, so it is **not** behind the cookie banner (Buildbase
  does the same). Turning either on means putting it behind consent.
- `error.tsx` and `global-error.tsx` call `reportError(error, 'page' |
  'root')`, which waits up to 15 s for the async agent. `global-error`
  mounts the agent itself, since it replaces the root layout.
- CSP: `script-src https://js-agent.newrelic.com`, `connect-src
  https://bam.nr-data.net https://bam.eu01.nr-data.net`.
- **Signed-in user:** `new-relic-user.tsx` calls `setErrorUser(user.id)`
  from `useSaaSAuth()` (Buildbase id only, never email or name; null on
  sign-out), mounted in the Buildbase provider.
- **Source maps (app#165):** with the secret `NEW_RELIC_USER_API_KEY` (a
  user key) set, `productionBrowserSourceMaps` is on and the deploy step
  runs build, `node scripts/new-relic-sourcemaps.mjs <site url>`, deploy.
  Turbopack names maps apart from their chunks, so pair each chunk with
  its map through the chunk's `//# sourceMappingURL=` comment, never by
  file name. Upload as `sourcemap` + `javascriptUrl` (the chunk's address)
  to `sourcemaps.service[.eu].newrelic.com/v2/applications/<app id>/sourcemaps`
  with header `Api-Key`; hashed chunk names need no release name. Then
  delete every `.map` (CSS too) under `.next/static` and
  `.open-next/assets/_next/static`, so none is served.
- **Workers (backend):** New Relic's Node agent can't run on Workers. Use
  Cloudflare's OpenTelemetry export (Observability > Destinations,
  `https://otlp.nr-data.net/v1/traces` and `/v1/logs`, header `api-key` =
  the **ingest** license key, secret, only in Cloudflare), then the
  destinations in each `wrangler.jsonc` (app#204). Add them to wrangler only
  after the destination exists. It uses Cloudflare Observability pricing
  (new from 2026-12-01).

## Pitfalls

- `TAG_SCRIPT_ORIGINS` (SDK 1.9.0) misses Microsoft Clarity: add
  `https://scripts.clarity.ms` (script) and `https://*.clarity.ms`
  (connect) to the CSP yourself.
- **Clarity recordings need the CSS where Clarity's servers can fetch it.**
  Clarity fetches stylesheets and fonts itself (as `Clarity-Bot`); a site
  behind Cloudflare Access answers with the sign-in page, so the replay is
  a grey page with no styles (app-dev, 9 Dec 2026). The Access application
  "Levuche dev open paths" (Bypass, everyone) holds the built-file paths
  `app-dev.levuche.com/_next/static`, `app-dev.levuche.com/backgrounds` and
  `dev.levuche.com/_next/static`; pages, `/api` and uploads stay behind
  Access. Add a new dev host's `/_next/static` there too.
- **Every word as dots in a recording is Clarity's Strict masking**
  (Settings > Masking). Use Balanced: it still hides inputs, numbers and
  emails. Mark what holds other people's words or details with
  `data-clarity-mask="true"` (app: Answers list, Sales list, staff report
  details, order view, account menu name and email).

## Verify it works

1. Open the live site in a fresh browser, accept analytics.
2. Network: `gtm.js?id=GTM-…` and/or `gtag/js?id=G-…` load, no CSP errors
   in the console.
3. GA4 > Reports > Realtime shows the visit within a minute. A new property
   says "no data in past 48 hours" until the first hit.
4. Buildbase Analytics errors from a single page load where Buildbase's
   requests briefly failed are noise; reload a few times before fixing.

## When you learn something

Add it here in the same PR, under Pitfalls if it is a trap (see
`levuche-skills`).
