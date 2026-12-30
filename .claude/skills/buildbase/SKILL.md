---
name: buildbase
description: Buildbase (@buildbase/sdk and the Buildbase console) as Levuche uses it - sign-in clients, dev vs production environments, workspaces, the add-on and entitlements, content, forms, analytics, Tracking & tags, API tokens and error codes. Use before touching sign-in, billing, content, forms or tags in app or website, or before any Buildbase console step.
---

# Buildbase

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Levuche is its own product; Buildbase is a third-party service it uses for
sign-in, workspaces, billing (Stripe), content, forms, email and analytics.
Screens that "open Buildbase" (hosted sign-in, account settings, billing
dialogs) are Buildbase's and are not redesigned by us. The dialogs the SDK
draws inside our pages (Switch workspace, Account and its tabs, Members,
Plan & Billing, the cookie banner) are themed, though: both `globals.css`
files set the SDK's variables on `.saas-os-ui` to the `--lv-*` tokens as
HSL triplets, light and under `[data-lv='dark']`. The list of variables is
at `/pre-built-ui/theming`; a hex or `hsl()` value there breaks the SDK's
tints. Change a token and both copies change by hand.

The SDK's stylesheet is Tailwind 3 and our apps are Tailwind 4, and both
answer the same class names. Tailwind 4 moves and sizes with `translate`,
`rotate` and `scale` where Tailwind 3 uses `transform`, so an SDK element
whose class our own code also uses gets both: the search icon in Switch
workspace sat too high (8 Dec 2026). The app turns the three properties
off inside `.saas-os-ui`, and patches a few of the dialogs' own layout
slips, in its `globals.css`; its skill `app-editor-dashboard` has the list
and what to recheck after an SDK bump. levuche.com has not been checked
for the same.

## Official docs: read them, don't guess

- With the Buildbase connector: `search_docs` (also finds HTTP API
  operations), `fetch_doc` for a whole page, `get_api_operation` for one
  endpoint's exact contract. Docs live at `https://docs.buildbase.app`.
- Pages worth knowing: `/sign-in-setup/overview`, `/quick-start/production`,
  `/quick-start/environments-console`, `/billing/add-ons`,
  `/billing/entitlements`, `/tracking/overview`, `/tracking/consent`,
  `/reference/error-codes`, `/webhooks/overview`.
- The connector acts as the person who connected it. Before any console
  change say which organization and environment ("production" or the
  dev environment). Deleting, sending to an audience, members, roles,
  webhooks and money go through the destructive tool and need the owner's
  yes.

## How Levuche is set up

- One Buildbase organization with two environments: **development**
  (app-dev.levuche.com, dev.levuche.com, previews, localhost) and
  **production** (levuche.com, app.levuche.com). Each has its own users,
  sign-in clients, content, forms, catalog and senders. Set things up in
  development first, check them, then repeat in production.
- An environment is selected in code by `NEXT_PUBLIC_BUILDBASE_ENVIRONMENT`
  (the dev environment's key). **Empty means production.**
- Two sign-in clients per environment: one for the website (redirect
  `https://levuche.com` / dev) and one for the app (redirect
  `https://app.levuche.com`, `https://app-dev.levuche.com`,
  `http://localhost:3000`). Both use **email code** sign-in.
- One session cookie shared by levuche.com and the app (see
  `levuche-sign-in-billing`).
- Each Levuche page (creator site) is a **workspace**. The **$9 add-on**
  (slug `levuche`, lifetime, bought by a workspace) grants the feature
  `site`. A site may go live only when its workspace holds `site`.
- Content (blogs, docs, FAQs, testimonials, collections, the `legal`
  docs folder) drives levuche.com copy. Slugs are the contract: see
  `website/docs/BUILDBASE.md`.
- Tags (GA4, GTM) are attached to sign-in clients in Tracking & tags, never
  hard-coded (see `google-analytics`).

## Where settings live

| Setting                        | Lives in                                                        | Secret? |
| ------------------------------ | --------------------------------------------------------------- | ------- |
| Org id                         | GitHub variable `BUILDBASE_ORG_ID` → `NEXT_PUBLIC_…`            | No      |
| Environment key                | GitHub variable `BUILDBASE_ENVIRONMENT` (dev only)              | No      |
| Client id                      | GitHub variables (dev, and a production one per repo)           | No      |
| Client secret                  | Worker secret `BUILDBASE_CLIENT_SECRET` (`wrangler secret put`) | Yes     |
| API token (`<orgId>:<secret>`) | `BUILDBASE_API_TOKEN`: one key per environment, see below       | Yes     |
| Webhook / form ids             | Worker secret or var, see each repo's `docs/`                   | Varies  |

**One API key per environment.** Every Levuche Worker and workflow that
calls Buildbase with an org key uses the same key for its environment,
always named `BUILDBASE_API_TOKEN`: the dev key (made in the development
environment) on every `-dev` Worker and in GitHub environment
`development`, production's on every production Worker and in GitHub
environment `production` (website's Docs check: a repository secret). No
separate keys for content, selling, docs or showcases; don't add one. Its
role (admin, or the list in Levuche/app `docs/DEPLOY.md`, "The Buildbase
API key") must cover what every repo asks, so a new call that needs a new
permission adds it to that role in both environments.

Never put a secret in `wrangler.jsonc`, `.env.example`, a commit, an issue
or a chat. The repos are public.

## Console-only steps (a person must do them)

The connector and API can't do these; hand them to the owner with the exact
menu path:

- Seeing or regenerating a **client secret** (shown once) and pasting it as
  a Worker secret. Regenerate it if it was ever on screen while an agent
  worked.
- Sign-in client settings: redirect URLs, methods ticked on the client,
  **Tracking & tags** attached to a client (User management > Access >
  Authentication > Settings > Edit on the client).
- The billing catalog (add-ons, plans, prices) in production.
- Email **sender** for the environment (Messaging > Sender accounts). With
  no default sender, sign-in codes are not sent ("Email sign-in is
  unavailable for this organization").
- API keys with an owner role: review and deactivate unused ones.
- **API roles and deletes** when the agent connector lacks the
  `console:destructive` scope: it refuses roles (blueprint) and deletes even
  after a reconnect (6 Dec 2026). Do them in the console, Settings > API
  roles (Create API role, tick the boxes, **Save permissions**), or in the
  owner's browser with their yes.

## Pitfalls we have hit

- **Redirect URLs match letter for letter**, trailing slash included. A
  missing one fails with "Invalid redirect URL".
- **A method does nothing until it is ticked on the client**, and the
  Branding preview is a sample card: check with "Open the live page" or
  Test.
- **The SDK's full-screen sign-in overlay** ("Redirecting...", "Signing you
  in...") showed mid-screen on both sites; we turn it off and let the page
  load itself after sign-in (website#88, app#60). Keep it off.
- **After sign-in the page must refresh its own state**; the app once stayed
  on "Sign in" until a manual reload (fixed in app#60).
- **Plan-group 404s are expected**: Billing and receipts asks for
  `subscription/plan-group/versions`, production sells only an add-on, and
  SDK 1.x reads 404 as "no plans" (`NO_PLANS_AVAILABLE`). Not a bug.
- **"Buildbase did not start the checkout"** hides the reason. Log
  `err.status`, `err.code` and `err.message` (app#65 does) and read Stripe's
  request log; it was Stripe Managed Payments (see `stripe-checkout`).
- **Entitlement checks fail open** for slugs a plan version doesn't
  mention, unless `strictAbsent` is set. Gate on the slug (`site`), not on a
  plan name.
- **`strictAbsent` can still answer "unknown"**: `featureState` and
  `entitlementIsKnown` say unknown when the entitlement has no `standing`
  and no `planSlug`. Treat unknown as can't-check and fail closed, and make
  a stand-in send `standing` (app#196).
- **Contact form captcha**: turn on "Require a captcha" only after the code
  that solves the Built-in check is deployed in that environment, or every
  message is refused.
- **Content needs a published version**: collections can't be read until
  one is published; unpublished legal docs show "still being written".
- **Analytics domains**: track `levuche.com` and `app.levuche.com` in
  production (dev hosts in development) and turn on "Only listed domains".
- Moving catalog/config between environments: Environments > Changes or
  `npx @buildbase/sdk env diff` / `env push`; check add-ons by hand.
- **Ending a session**: the SDK's `signOut()` posts to
  `/api/v1/public/logout` with the session in `x-session-id`, then clears
  local state even if that call failed. A server route that must end the
  session itself calls the same endpoint; read the operation's contract with
  the docs tools rather than guess an SDK method.
- Assets (`/api/assets`, end-user uploads) take images only: anything
  else is refused at upload. Video for the website has to come from
  another host. Nothing in our repos records the host Buildbase serves
  content images from; read it from a real asset URL, don't guess it.
- **`addon.revoked` names only the offer** (`offerSlug`/`offerId`), not the
  feature it granted. Read the feature from the public add-on catalog
  (`GET /api/v1/public/<envId>/add-ons`) and answer non-2xx when that read
  fails, so Buildbase retries. A refund or dispute of an add-on also sends
  `addon.revoked` with reason `refunded`; `payment.refunded` names a charge,
  not an add-on, so don't act on it alone. Some reasons (`upgraded`,
  `max_per_subject`, `version_moved`, `included_in_plan`) leave the feature
  in place (app#429).
- **A webhook to an environment behind Cloudflare Access** gets Access's
  sign-in page unless that one path has a bypass (app-dev).
- **API roles are per environment**: a role made in production is not in
  development. Switch with the Environment button at the top of the console
  sidebar and make it again, then reload the role's page and check Current
  permissions, since a box ticked before Save can be dropped (website#210).
- **The org API's `GET /api/workspaces/{id}`** returns a workspace's owner
  (`createdBy`) and members with their emails. The org key's API role needs
  `workspaces` read, or it answers 401 in plain text (app#447).
- **Member emails need `users` read too**: with only `workspaces` read, the
  workspace's member list comes back without the users' emails, with no
  error. The levuche.page form emails then went to nobody, silently, until
  `users` read was added to the production key's role (7 Dec 2026,
  app#512). The key's role needs both.
- **The connector's approval for a role change** may never show to the
  owner (the call just stops). Hand them the console path instead:
  Settings > API roles, the role, tick the box, **Save permissions**.
- **The folder tree route answers 500**: `GET /api/docs/folders/tree` and
  `/api/blogs/folders/tree` (the server SDK's `docs.tree()` and
  `blogs.tree()`) failed with "Internal server error" on every call in both
  environments on 7 Dec 2026, while `GET /api/docs/folders` answered. The
  website falls back to each folder's `url`, so its pages still work, but
  every blog and docs render logs a warning. Check the route before
  debugging the site's folder code.
- **One server content client per request on Workers**: the SDK's client
  shares in-flight reads between callers, so a client kept for a whole
  Worker instance lets one request await a read another request started,
  which fails with "This promise was created by a request that has since
  ended". Keep the cache (`memoryCache()`) per instance and build the client
  per request around it (website `src/lib/content.ts`).
- **A collection the code reads must exist in both environments**:
  `blog-authors` was in the code and docs but in neither environment, so
  every blog page logged "not found collection:blog-authors". Making one
  through the connector is `POST /api/collections`, then `POST
  .../versions` with only `name`, then `PATCH .../versions/<id>` with
  `fields`, then `PATCH` with `live: true` (fields and `live` can't be sent
  on create).
- **Guest checkout from a server shares one limit**: Buildbase limits
  guest checkouts per buyer address (10 a minute, 20 an hour), so the
  browser route `/api/v1/guest/{orgId}/items/{id}/checkout` called from a
  Worker counts every buyer as Cloudflare's address. Start it on the server
  route `/api/v1/server/commerce/guest/items/{itemId}/checkout` with the org
  key (`Authorization: Bearer`, its API role creating `marketplace_orders`)
  and `buyerIp` from `CF-Connecting-IP`, plus `buyerIpCountry`
  (`Levuche/app#350`). A role without it answers 401 or 403.

- **A custom notification's email switched off on the event is off for
  everyone** (Notifications > Custom): nobody gets it, whatever they choose;
  on, with User Control, everyone gets it until they turn it off under
  Account > Notifications. To start it off and let each person turn it on,
  leave the event's Email on and turn "Email starts on" off (with User
  Control on; needs Buildbase's update of Dec 29, 2026, os#3401). Any member of a
  workspace can send one with their own session, to one member or to all,
  300 an hour for each workspace. Creating the event in the console makes
  its email, `custom-notification-<slug>`, as an HTML template: save its body
  with `PATCH /api/emails/templates/<id>/html` (`convert-type` refuses a
  template that is HTML already). The save warns that `{{title}}`,
  `{{message}}` and `{{url}}` are "not available": they are what the app
  sends, so they fill in at send time. `{{url}}` is kept only when it's on
  the app's own address, and Buildbase adds `{{workspaceName}}`, `{{name}}`
  and `{{email}}` itself. Levuche's eighteen for a page's team:
  `brand/email/html/README.md`.

- **A notice no person starts is sent by the app's server**, not with a
  member's session: `POST /api/v1/server/notifications/send` with the org
  key (its API role needs `notifications_api_sends`, create), to `roles`,
  `owner`, `userIds` or `everyone`, with `exclude` for the person who did it
  and an `Idempotency-Key` so a retry tells nobody twice (os#3399). Money, a
  buyer or a visitor's answer goes to `{ roles: ["admin"], owner: true }`
  only: the template can't tell roles apart, so the server sends a second
  copy without those lines to everyone else.

- **Many notices as one email**: send `bundleKey` (and `bundleWindow`, `hour`
  or `day`) and the email and push of that event wait and go as one, while
  the bell keeps each (os#3401). The one email gets `title` with the count
  and `message` as the first five titles, one to a line. An HTML email runs
  those lines together unless the paragraph keeps line breaks, so a content
  file for such a notice names `lines: message` in its header. An event with
  "Offer a daily summary" on lets each person choose At once or Daily summary
  for themselves.

## When you learn something

Add it under Pitfalls (symptom, cause, fix) in this file, in your PR.
