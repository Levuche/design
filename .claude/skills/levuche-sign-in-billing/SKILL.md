---
name: levuche-sign-in-billing
description: How sign-in works across levuche.com and app.levuche.com (one Buildbase session, the shared bb-session-id cookie from @levuche/kit/server, requireUser, unauthorized, the token exchange, rate limits) and how a creator buys the $9 add-on that lets a site go live (the site feature, finding the offer, the buy action, refusals, receipts, the website's Buy button). Use before changing any auth route, cookie, provider option, permission check, Publish/buy flow or pricing display.
---

# Sign-in and billing

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

## Sign-in flow (both sites)

1. Signed-out visitor hits a protected app page → `requireUser()` finds no
   valid session → Next `unauthorized()` → `src/app/unauthorized.tsx`
   (401, same URL; needs `experimental.authInterrupts`).
2. Sign in → `auth.signIn(returnPath)` → Buildbase's hosted page (email
   code). Full-page redirect, so no CSP entry needed.
   The SDK keeps `returnPath` in localStorage for **10 minutes only**
   (`saas-auth-intent`), in that one browser. A sign-up that takes longer
   (email code, verification opened elsewhere) comes back to the default
   address, the app's `/`. So never rely on `returnPath` alone for a flow
   that must survive sign-up: keep the intent in our own cookie (path `/`)
   and have the landing page send them on. Example: the showcase claim
   (app `src/lib/pending-claim.ts`, app skill `app-editor-dashboard`).
3. Back with a one-time code → SDK `handleAuthentication` → `POST
/api/auth/token` → `exchangeCode({ code, clientId, clientSecret })` →
   httpOnly cookie. That route is the **only** file that reads the client
   secret.
4. Page does a full `window.location.reload()` (guarded to once per 10 s)
   because `router.refresh()` doesn't leave the `unauthorized()` boundary.

Website: the header has one button, "Get started" (a real link to
`/dashboard` that also calls `signIn`) signed out, or "Dashboard" signed
in, with a same-size placeholder while sign-in is checked (website skill
`website-pages`). Sign out is in the app's account menu.
`/dashboard` 307s to the app, carrying `?ref=`.

## Sign-out (both sites)

1. App account menu → SDK `signOut()`: revokes the session at Buildbase
   from the browser (`POST /api/v1/public/logout`, `x-session-id`), then
   calls `onSignOut` → `POST /api/auth/signout`. The SDK clears local state
   **even when its revoke fails**.
2. App `/api/auth/signout` ends the session at Buildbase itself
   (`endSession()`, app#80) and clears the cookie, with
   `Domain=levuche.com` + `Max-Age=0` and the old host-only one.
3. levuche.com reads no cookie (or a 401 from Buildbase if a copy remains)
   and shows signed out on its next load. An open tab updates only on reload.
4. levuche.com's header has "Sign out" (SDK `signOut()`, same flow), and
   its `/api/auth/signout` ends **every** copy of the session the browser
   sent at Buildbase (`endSession()`), then clears the cookie (website,
   app#15).
5. Tests: app `e2e/auth.spec.ts` (cookie cleared, session ended); the
   stand-in's `.../logout` ends any `e2e-` session but
   the shared `e2e-session`. Localhost cookies have no `Domain`, so the
   `Domain=levuche.com` part is only provable on app-dev / dev.levuche.com
   (`levuche-live-check`).

## The shared cookie (don't break it)

- Name, domain and options come from `@levuche/kit/server`:
  `sessionCookieName(env)` → `bb-session-id` in production,
  `bb-session-id-<env key>` in development; `Domain=levuche.com` on
  levuche.com hosts, host-only elsewhere (localhost, workers.dev);
  `sessionCookieOptions(url)`; and append `expireHostOnlySessionCookie()`
  after `cookies.set()` to clear the old host-only cookie.
- Any app that names or scopes the cookie itself silently breaks sign-in
  across sites. Both sites must use the same Buildbase org and environment.
- levuche.page never gets the cookie.
- workers.dev previews can't read it, so previews always look signed out.
- The cookie is never trusted alone: `getUser()` asks Buildbase every
  request (React `cache`, once per request); 401/403/404 → `null`, any
  other error throws.

## Rules in code

- Call `requireUser()` (or `getSite()`) in **every** page, layout and server
  function that shows or changes a creator's things. A layout and its page
  render side by side; a layout's check doesn't protect the page.
- Every server action that changes a site re-checks `can(SITE_EDIT)`
  (`app:site:edit`). `getSite()` turns non-members, 403 and 404 into
  `notFound()` so ids can't be probed.
- Auth POST routes start with `refuseCrossSiteAuthPost(request)` then the
  rate limit (`AUTH_LIMITER`, 20/min per IP+route, 429 with Retry-After).
  `GET /api/auth/session` is **not** rate-limited (runs on every load).
- Provider options: `fullScreenLoader={false}` (the overlay hung, website#88,
  app#60); app trims Buildbase UI (no workspace create button, no danger
  zone, no auto plan dialog); `handleEvent` refreshes on events except
  `workspace:changed`.
- Import `@buildbase/sdk/css` **before** `globals.css`; website and app both
  style `.saas-os-ui` with Levuche colours (keep light and dark in step).
- The SDK logs a refused sign-in only in development builds; show the
  message yourself (website#7).
- Without Buildbase values (`isAuthConfigured` false) every feature turns
  off cleanly: the app says "Sign-in isn't open on this address yet", the
  website hides sign-in. CI builds with no secrets.

## Sites, roles, limits

A site is a Buildbase workspace. Roles in the dev environment: admin,
editor (`app:site:edit`), viewer (default). Billing: `workspace:billing:manage`
to buy, `workspace:billing:view` for receipts. Five sites per account; new
accounts start with none.

## Buying the add-on (app Publish page)

- A site goes live only when its workspace has feature `site`:
  `workspace.entitlement?.features?.['site'] === true` (anything else is no).
- Find the offer by the feature it grants (`addOnOffer(offers, feature)`:
  item `{ itemSlug: <feature>, itemKind: 'feature' }`, prefer `purchasable`);
  never hard-code slug, name or price. They live in Buildbase Billing >
  Add-ons. The same goes for section packs (`pack-growth`, `pack-media`,
  `pack-feeds`, `pack-developer`, app#196).
- `buyAddOn(slug)` action (`site` or a `pack-*` feature only):
  `bb.addOns.purchase(workspaceId, { offerSlug, currency, successUrl,
cancelUrl, metadata })`. `checkout` → redirect to Stripe;
  `payment_required` → hosted invoice. The page returns to
  `/sites/<id>/publish?done=paid|not-paid`; a pack returns to Settings >
  Section packs with `done=pack-…`. Only `workspace:billing:manage` may buy:
  anyone else is redirected back with a plain line, not an error.
- Always name a currency, dollars included. Buildbase answers a list or a
  purchase that names none in the org's first currency by letter, so once
  rupees are on sale everyone would be asked for rupees. In the app, list
  through `addOnsHere` (`src/lib/currency-here.ts`), never `bb.addOns.list`;
  on levuche.com, read prices from `pricesHere()`
  (`src/lib/prices-here.ts`). Both use the visitor's country and fall back to
  dollars until every add-on has a price in its currency. The country table is
  in both repos: change both together. How to add a currency:
  `docs/DEPLOY.md` in the app, "Prices in another currency".
- On refusal, log status, code, reason and message as JSON
  (`Buildbase did not start the checkout`) and put only a safe tag in the
  URL (`?done=not-bought&why=<CODE>`); `whyNoCheckout` turns known codes
  into plain words.
- The yearly `no-badge` add-on (app#8) lets a page hide the floating "Get
  your own page" badge: bought from Settings > Footer through the same
  `buyAddOn`, read with `strictAbsent` like the packs (`ownsNoBadge`), and
  needed on the server before `show_badge` may be 0. When it's revoked or
  expires the billing webhook shows the badge again (`badge-back`). Its
  price is set only in Buildbase.
- Publish, rollback and "Put back online" all check `paid` on the server.
- Receipts: "Billing and receipts" opens Buildbase's subscription screen.
- Refunds and disputes: the signed app webhook `POST /api/webhooks/buildbase`
  (app#429, for #282) takes `addon.revoked` and `addon.expired` for the page
  add-on, finds it by the `site` feature it grants, sets the page offline and
  stores Buildbase's reason in `sites.billing_hold`. Home tells the creator,
  and the workspace owner gets one email (app#447: address read with the org
  key from `GET /api/workspaces/{id}`, which needs `workspaces` read on the
  key's API role). Put back online asks Buildbase again. Pack revokes are logged; the
  `pack-missing` publish check holds those sections back. `payment.refunded`
  is logged only. Every event id is kept, so a replay changes nothing. Until
  the owner adds the webhook and `BUILDBASE_WEBHOOK_SECRET` in an environment,
  a refund there still leaves the page live.

## Prices on levuche.com

- From Buildbase's public billing API (`src/lib/billing.ts`), never from
  copy: add-ons first, then plans in group `levuche`; revalidate 300 s;
  sample `content/buildbase/billing.json` without an org, and while Buildbase
  can't be asked. It is the one copy of our prices in the repo.
- Copy names a price and never types it: `{price}` (one page), `{sitePrice}`
  (several pages), `{domainPrice}` (a year of an own domain), filled in by
  `words` from `pricesHere()`.
- Buy button (`buy-add-on.tsx`): `usePurchaseAddOn` → Stripe Checkout;
  asks "For which page?" when signed in with several workspaces; signed out
  → sign in to `/pricing?buy=<slug>` then resumes once.

## Affiliate program (app#571)

- The Levuche program is the app's own Buildbase program (Billing >
  Selling > Affiliates), one per environment: 30% (`percentBps` 3000),
  30-day window and hold, $25 least payout, paid in US dollars, PayPal or Wise, open to join,
  `covers.sources` add-on, credit pack and plan (never `order`: creators'
  sales pay Levuche 5%, so 30% of them would cost more than it earns),
  `tieOn: first_payment`, no `tieDays` (for life), `recurrence: all` (every
  payment of a subscription earns, owner's choice 2026-12-11).
- levuche.com's `/affiliates` reads the rate, window, hold, payout methods and
  payout currency from the same guest route as the app (`getAffiliateTerms`,
  variable `AFFILIATE_PROGRAM_ID`), and works out what an add-on earns from its
  price in the visitor's currency. `AFFILIATE` in `src/lib/affiliate.ts` only
  stands in when the program can't be read. The least payout isn't in that
  answer, so it is typed there (`MIN_PAYOUT_MINOR`). A new rate also needs the
  affiliate terms and the share picture changed by hand, and the terms promise
  30 days' notice.
- One program has one rate for every currency. Buildbase has no rate for a
  single country.
- A billing payment carries no referral, so the customer is tied: SDK 1.13
  and later send the kept `?ref=` token at sign-in and claim it for a
  signed-in person (`POST /me/referral`); 1.9 and older never tie, so
  nothing earns. A second account is needed to test: one's own link earns
  nothing (`self_referral`).
- The app's `/affiliates` reads the program named by the variable
  `AFFILIATE_PROGRAM_ID`, one value per GitHub environment (development,
  preview, production; built in as `NEXT_PUBLIC_AFFILIATE_PROGRAM_ID`) from
  the guest route
  `GET /api/v1/guest/<org>/affiliate-programs/<id>`, no key; a dev
  environment's `<org>` is `<orgId>-<envKey>`. Unset, paused or not the
  app's reads as "not open yet". The org key can't list programs: it is an
  `app-server` key, and `/api/marketplace/*` takes only a console session or
  an `admin` key (`403 ADMIN_SCOPE_REQUIRED`). Check a key's `keyRole` before
  calling a console route with it.
- Affiliates must be turned on in the selling settings first, or creating a
  program is `409 AFFILIATE_REFUSED`. Sellers' own programs
  (`sellerPrograms`) stay off until the owner decides.

## Pitfalls

- Production has its own client (`BUILDBASE_PRODUCTION_CLIENT_ID`) and an
  empty environment key; deploy workflows hard-code that so dev can't reach
  production.
- The e2e stand-in Buildbase must answer auth routes and `permissions/me`
  in the `{ success, data }` wrapper and the org settings, or the SDK's
  button and switcher hang.
- Before website#65 (2026-11-26) levuche.com set a **host-only**
  `bb-session-id` (30 days). The app can't clear another host's host-only
  cookie. levuche.com's `/api/auth/session` now expires it on every check
  and answers with the **last** copy the browser sent (the newer, shared
  one). Read duplicates from the raw `Cookie` header (`sessionIdsIn()`):
  Next's `request.cookies` keeps only the last value of a name.
- Referral codes live in each site's local storage; links into the app must
  carry `?ref=` (kit `withReferral`, `forwardReferral`).

## When you learn something

Add it here in the same PR (see `levuche-skills`).
