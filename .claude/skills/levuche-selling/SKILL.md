---
name: levuche-selling
description: Rules for creators selling from Levuche pages and for section packs - seller of record, Seller terms and per-section consent, fees, publish gates, the /buy and /order routes, what AI agents may never do, and the checks before selling work is done. Load before touching selling, products, checkout, fees, seller terms, consent records or section packs in any Levuche repo, and again before you finish.
---

# Selling on Levuche

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`). Read `levuche-map`, `buildbase` and `stripe-checkout`
> too; this skill holds the selling rules, they hold the providers.

Creators sell their own products from their page; Levuche hosts it, takes a
small fee per sale and sells its own section packs. Buildbase selling and
Stripe Connect move the money.

## Planned decisions (from the plan in `Levuche/app#183`)

The team settled these; the owner confirms them in that issue's "Owner
decisions needed". Until then, build to them and do not reopen them
yourself. When the owner changes one, change it here in the same PR.

| #   | Rule                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1  | **Storefront.** The creator is the seller of record: refunds, disputes, Stripe's fee and tax are theirs. Every buyer screen says "Sold by [creator]".                                                                                                                                                                                                                                                                                                               |
| D2  | One Buildbase fee rule, read at runtime. No percentage or price is ever written in code or copy. Fee numbers are the owner's and live only in Buildbase.                                                                                                                                                                                                                                                                                                            |
| D3  | The seller is the page's workspace. The person who agreed and did Stripe's form is the **account holder**; they can't be removed or demoted while selling is on.                                                                                                                                                                                                                                                                                                    |
| D4  | One Seller-terms clickwrap per page per version (Levuche Terms and "18 or over" folded in). One recorded **Put on sale** press per selling section.                                                                                                                                                                                                                                                                                                                 |
| D5  | Fees: kit `feeSplit` shown by ui `<SaleSplit>` (Buyer pays / Levuche fee / Stripe's card fee, about / You get about).                                                                                                                                                                                                                                                                                                                                               |
| D6  | Section packs (`growth`, `media`, `feeds`, `developer`): try in the draft, buy before live, per page. Selling sections are always `core` and free.                                                                                                                                                                                                                                                                                                                  |
| D7  | A buyer's press is a plain link to `/buy/<blockId>` on the sites Worker. Creator pages never get script.                                                                                                                                                                                                                                                                                                                                                            |
| D8  | See what buyers see: section, `/buy`, grey Stripe frame, order page.                                                                                                                                                                                                                                                                                                                                                                                                |
| D9  | `sellingGates` is the one list of publish checks (Publish sheet, `publishSite`, agent `publish_site`).                                                                                                                                                                                                                                                                                                                                                              |
| D10 | Agents draft; creators commit (see below).                                                                                                                                                                                                                                                                                                                                                                                                                          |
| D11 | `sellingOpen(site)` = `SELLING` env AND `ops_flags.selling` AND `sites.selling_allowed`. Pages outside the pilot list show no selling sections. No Buildbase manual approval.                                                                                                                                                                                                                                                                                       |
| D12 | Done = the dev runbook passed, not just CI.                                                                                                                                                                                                                                                                                                                                                                                                                         |
| D13 | **Tips** (app#342, owner, Dec 18). A fan may leave a private message (at most 300 characters) with a tip, kept by Levuche by order id with no name or email, shown only to owners and admins beside paid orders, hidden on refund, deleted with the page, never on the live page or to agents. Tips use the same fee rule as downloads.                                                                                                                             |
| D14 | **Pay what you want minimum** (app#342 2.c). Stays above 0 until a dev check shows a Buildbase checkout at amount 0 completes as a free claim; free is the separate `free` price.                                                                                                                                                                                                                                                                                   |
| D15 | **Free downloads** (app#343, owner, Dec 20). After a claim the visitor sees "Check your email" and gets the file only by the receipt link (`FREE_CLAIM_DELIVERY = 'email'`). A free claim needs a seller who finished Stripe setup, as Buildbase requires; a Levuche-only free download waits for the inbox (app#29). Asking Buildbase to raise its guest limit for Levuche is the owner's. Free products are their own item type, `free-download` (owner, Dec 21). |

## Rules that must never break

1. **Phase 0 before any seller.** Never onboard a seller until the owner
   confirms Storefront in that environment. Never delete the dev test seller.
2. **No number in code.** Prices come from the Buildbase item; fees from
   `feeRuleFor(typeKey)` and `feeSplit` (integer cents). The section's price
   field is locked to the product. A test compares every rendered fee line
   with `feeSplit`.
3. **Creator pages sell `ItemSell` only**, of that page's own seller.
   `PlanSell` and `CreditSell` name Levuche's own catalog; refuse them in ui
   and in the server gate.
4. **Price shown = price charged.** `/buy` refuses when Buildbase's live price
   or currency differs from the confirmed one, and the editor shows
   "Confirm the new price".
5. **Consent records are insert-only** (`consents`, `sale_confirmations`,
   `buyer_consents`). No update or delete path. Store who, when, version,
   hash of the text actually shown and country. Never IP, never buyer email.
6. **Staleness is computed, never stored.** A sale card is stale only when
   item, variant, price, amount, currency or type changes
   (`cardCurrent`). Terms and fee versions are checked once per page
   (`pageTermsCurrent`). A terms bump must never re-open every section.
   Agreeing early to an upcoming version is kept and counts from that
   version's date; a consent keeps the fee rule it was shown with (and its
   hash). A fee rise needs 30 days' notice (PROPOSAL, for counsel).
7. **Any legal text change bumps its version.** A known version whose text
   hash differs fails Start selling closed and alerts staff.
8. **Fail closed.** If Buildbase can't answer (entitlements, seller state,
   items), gates block with "Can't check selling right now, try again".
   Read pack features with `strictAbsent`.
9. **Live pages keep `default-src 'none'` and `form-action 'none'`.** Only
   `/buy` responses may send `form-action 'self' <checkout host>`; they also
   send `Cache-Control: no-store` and `Referrer-Policy: no-referrer`.
   No live HTML contains `data-sell`.
10. **Only POST `/buy` calls Buildbase.** It checks `Origin` and our own
    per-IP limit first, ignores any price or item in the body, and answers
    303 only to an allowlisted checkout host.
11. **`/buy` decides every state**, because cached pages never repaint:
    `sold-out`, `not-on-sale`, `not-taking-orders`, `busy`. Buyer words
    never name Stripe, review or a reason.
12. **`savedProps` keeps app-owned fields** (`sell`). A save that drops them
    takes a product off sale silently.
13. **Never paywall selling.** Every block that sells stays in the `core`
    pack.
14. **Free sections go ahead.** A page with no selling and no pack sections
    publishes exactly as before: no selling lines, no lock, no extra step,
    no Buildbase selling call. An e2e test guards it.
15. **Never silently remove a live media player** (grandfather with
    `pack_grants` in the deploy that closes the pasted-link leak).
16. **No buyers in the EU or the UK, or from nowhere known.** The buy page
    refuses them as not sold here on every page and item, before any
    checkout, because Levuche would owe their VAT as the platform. The list
    is `BLOCKED_BUYER_COUNTRIES` in `app/src/lib/selling/buyer-countries.ts`;
    adding a country is one code there. Other blocks (India, Brazil, Mexico)
    are the owner's call, so don't add them unasked.
17. **Buyers see who sells and how to reach them.** The seller's name and
    the contact email (and address, if given) the creator sets in Settings >
    Selling show at checkout and on the order page, with a Write to link. A
    selling page can't publish without the email. Who sells by law (app#1554:
    legal or business name, person or business, the same address) is asked
    once, in Start selling before payments, while Buildbase asks sellers for
    it (`selling.needsSellerDetails`), and goes along as `sellerDetails` so
    Buildbase's form doesn't ask it again. Each order keeps the seller as
    they were the day it was paid (`sellerAtSale`); the order page shows it,
    and an earlier order the shown name alone. It's personal data buyers
    read on their receipt: say so where it's asked, and never log it. Never
    hold back a sale or a publish for it.

## Publish gates (`sellingGates` codes)

| Code                     | Blocks when                                                                                                                                                                                |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `page-not-paid`          | The page add-on (feature `site`) isn't bought                                                                                                                                              |
| `selling-off`            | `sellingOpen(site)` is false                                                                                                                                                               |
| `seller-not-ready`       | `abilities.canSell` is false (`canGetPaid` false or a `payoutsDisabledReason` only warns)                                                                                                  |
| `holder-missing`         | No account holder recorded or they left                                                                                                                                                    |
| `terms-stale`            | Current Seller-terms or fee version not accepted for this page (versions from `SELLER_TERMS_VERSIONS` in the app's `decisions.ts`; add a row whenever the website publishes a new version) |
| `section-unconfirmed`    | A selling section has no current sale card                                                                                                                                                 |
| `price-changed`          | Live price or currency differs from the confirmed one                                                                                                                                      |
| `product-gone`           | Item removed, unpublished or not this seller's                                                                                                                                             |
| `policies-missing`       | Terms, Refund or Privacy policy missing on a selling page                                                                                                                                  |
| `seller-contact-missing` | No contact email buyers can write to on a selling page                                                                                                                                     |
| `sell-kind`              | A `sell` ref that isn't `ItemSell` of this seller                                                                                                                                          |
| `pack-missing`           | A section from a pack the page doesn't own                                                                                                                                                 |
| `tip-amounts`            | A Tip jar's preset amounts don't all fit its pay what you want price's least and most (app#361)                                                                                            |
| `free-countries`         | A Free download's free item is limited to some countries, which Buildbase refuses to claim (app#365)                                                                                       |

Adding a gate needs three things in the same PR: the code in `sellingGates`,
its Needs a fix words in `selling-copy.ts`, and a row in the contract test
(client line, `publishSite` refusal, `publish_site` output). Gates live in
`app/src/lib/selling/gates.ts`; `loadSellingContext` in `src/lib/selling.ts`
is the only Buildbase caller. Sections on the free list (`KEPT_FREE`, such as
pasted-link players) never trigger a gate.

## What AI agents may never do

Agents (the app's MCP tools, and you as a coding agent) never:

- accept or record any terms, consent or sale card (no tool, and the server
  actions reject the agent Actor; they need a cookie session);
- start or complete seller onboarding, or touch payouts;
- set or change a `sell` ref, product, price or fee (`settingsProblems`
  refuses any agent `sell` or `sellLabels`, and on a selling section also
  its price, old price, saving line and checkout link, writing nothing;
  `savedProps` keeps the creator's `sell` on every save, rule 12);
- buy a section pack or anything else (the `billing` request group is
  always-ask), or refund;
- publish a page that sells or holds pack sections: `publish_draft`
  refuses it with `selling_needs_creator`, even under Allow without asking,
  because the agent can't see the creator's confirmation (app#192; the
  owner may narrow this to changed selling only). It also refuses when the
  live version sells, and `rollback_version` refuses going to or from a
  version that sells, both with `selling_needs_creator`;
- make a selling write over HTTP: those routes answer any bearer token 403
  first (`refuseAgentRequest`), before reading anything;
- make a production purchase, change a console setting, or turn on
  Buildbase's own selling or billing MCP tools;
- press Agree, complete Stripe's onboarding, press Put on sale or publish
  selling changes in a browser, even on the dev test page: a person does
  those steps. You may run test-mode buyer steps on dev (Stripe test cards,
  Buildbase test keys); never a real card, never production.

Agents may add a selling section ("Not on sale yet · added by your
assistant"), read `get_selling_status` and report gate codes. The catalog
follows `sellingVisible(site)`, like the editor.

## Words

- What creators sell is a **product**. What Levuche sells is a **section
  pack**. Never "pack" for a creator's product in creator or buyer copy
  (code keeps `featured-pack`).
- All selling strings live in `app/src/lib/selling-copy.ts`. Banned there:
  beta, approval, waitlist, Buildbase, Stripe Connect, merchant of record,
  platform fee. `STRIPE_AGREEMENT_SENTENCE` is the one exemption.
- Say "about" for Stripe's fee. Never promise a payout date.
- The words come from the selling boards in `canvas/` (design PR #42):
  `StartSellingFlow`, `SaleCardFlow`, `BuyerPreviewFlow`,
  `BuyerJourneyFlow`, `SellingPublishFlow` and `PackLockFlow`. The glossary
  (product vs section pack, banned words) is in `levuche-brand`.
- Fee and price numbers never go in a public repo, board, fixture or PR.
  Use placeholders such as `[FEE]%`, `$[PRICE]` and `$[YOU GET]`, or a
  made-up rule in tests, marked as made up.
- Never name other companies in copy, issues or PRs.

## Rules for every piece of selling work

Go through this list each time you add or change anything a buyer, a
seller or money touches, and above all when you add a new kind of thing to
sell (tips, free downloads, memberships and the rest). The PR says which
items apply and links an issue for each one left. "Ready" means each line
is done or named as not needed.

1. **Plan first.** Write which parent issue under `Levuche/app#183` it is.
   List the roles rows (who may set it up, put it on sale, see its sales,
   refund) in `docs/ROLES.md` and the PR. Say which Planned decision
   (D1 to D12) it relies on.
2. **Buildbase first (owner).** A new kind of item needs its item type in
   the Buildbase console. That is the owner's to create; agents never call
   the console write tools. Check the item type's fields match what the
   app reads.
3. **Terms and copy.**
   - Seller terms: a section on levuche.com for the new kind, and its key
     in `SELLER_TERMS_SECTIONS`.
   - Every word on screen comes from `selling-copy.ts`, in creators' words.
   - No fee % or real price in a public repo: use placeholders.
4. **Every place it shows.**
   - `SECTION_ITEM_TYPES`, the section block in `@levuche/ui` (story and
     test), the sale card and the editor's product picker.
   - Every `/buy` state: open, not on sale, sold out, not taking orders,
     busy and price changed. Each must also work with JavaScript off.
   - The order page, the download or delivery, the receipt and invoice,
     and the creator's sales list and refund.
5. **Gates.** Every new way it can't sell is a `sellingGates` code with its
   line in the gates table above, the contract test and the Start selling
   step. The three switches (`SELLING`, `ops_flags.selling`, the page's
   pilot place) stop it, and `/buy` refuses within 60 s.
6. **AI agents.**
   - The agent product tools (list, save, pick, prepare) cover the new kind,
     drafts only.
   - What agents may never do (above) still holds: no on sale, publish,
     terms, payments or refunds.
   - An agent-token test POSTs to each server action.
7. **Tests, as in `testing` "Tests every change needs".** They cover:
   - unit tests for money math (`feeSplit` to the cent) and every
     decision;
   - an e2e for each `/buy` state and the order page on desktop and phone,
     with axe;
   - one with JavaScript off;
   - one with Buildbase failing (500, 502, 401 retried once, 404);
   - each switch off;
   - publishing again keeps every sale the page had;
   - a refund;
   - a webhook test for each new selling event: signature, replay, and no
     buyer data kept;
   - the stand-in's answers checked against Buildbase's contract in
     `stand-in.test.ts`.
8. **After deploy.**
   - Any new setting it needs is reported (yes or no only) by the sites
     Worker's `/_health`, so a deploy with selling on and that setting
     missing fails.
   - Anything a buyer opens gets a read-only check in `e2e/deployed/` that
     never pays.
9. **Walk it on dev.** Follow the dev runbook below on app-dev with
   Buildbase test keys, and write what you saw at each step in the PR.
10. **Help and docs.** A help guide in app's `docs/help/` and the steps in
    `levuche-new-section` for any new section. Also update `docs/SITES.md`
    and `docs/DEPLOY.md` if setup changed.
11. **Close the loop.** Tick or close the sub-issues it finished, update the
    parent issue's list, and update this skill in the same PR.
12. **What stays the creator's.** Prices, Seller terms, payments setup,
    putting a product on sale, publishing and refunds are done by the
    creator in Levuche. Test purchases in production are made by the owner.

## Selling events (app#351)

- Buildbase's selling events come to the one signed webhook
  `/api/webhooks/buildbase`: `order.paid`, `order.refunded`,
  `order.disputed` (at open with outcome null, and at close won or lost),
  `order.fulfilled`, `payout.failed`, `payout.paid` and
  `seller.status_changed`. They are checked like the billing events and kept
  once in `selling_events` (app `src/lib/selling-events.ts`,
  `docs/SELLING.md`). The owner subscribes them in the Buildbase console,
  development first.
- Never read `order.buyer` in a webhook: a guest buyer's Buildbase id is
  their email. Keep ids and one word of state; no amounts, names or Stripe
  messages.
- An order or payout finds its page by `seller.subject` (workspace), then
  `sites.seller_ref`, then `sale_confirmations.item_id`.
  `seller.status_changed` names only `sellerId`, so it needs `seller_ref`.
- Home's selling notices ("A buyer disputed an order", "Stripe couldn't pay
  you out") are money notices: owner and admins only (`seeSales`). The
  dispute notice clears on its close, the payout notice on a later paid
  payout.
- The sites Worker keeps no seller cache, only a 60-second in-isolate item
  read, so a seller change needs nothing cleared; Buildbase refuses checkout
  for a paused seller (`SELLER_CANNOT_SELL`).
- Sales counts are derived from `selling_events` (`sellingCounts`, distinct
  orders); no counts table yet.

## Tips and free downloads (app#361, app#365)

- A Tip jar sells only an item of type `tip` with a pay what you want
  price. Its preset amounts must fit the price's least and most (gate
  `tip-amounts`).
- A free product is its own Buildbase item type, `free-download`: priced
  free only, with no buyer-country list (owner, Dec 21), because the
  `download` type keeps one and Buildbase refuses a free claim under it.
  An item's type never changes, so a free price makes a `free-download`
  and a fixed or pay what you want price a `download`; both give files
  alike (`FILE_TYPES` in app `src/lib/selling/download-files.ts`).
- A Free download sells only a `free` price; paid sections never take one
  (`SECTION_PRICE_MODES`). A free press is stored in `sale_confirmations`
  as `fixed` with amount 0, and `modeOf` reads it back as free. No paid
  price can be 0.
- On `/buy`, `?amount=` only fills the box. A press reads the cached item
  for its checks, and reads Buildbase afresh only after the form and the
  rate limits pass, so empty presses cost no Buildbase read.
- A claim checks, in order: Origin, the hidden field (filled means "done",
  nothing counted or sent), the per-address limit, the per-email limit
  (`CLAIM_LIMITER`, keyed by page, section and the email's sha256, never
  the email), the fresh read, then Buildbase's guest checkout with no
  amount. If Buildbase answers a claim with a payment page, the visitor
  sees "not on sale" and is never sent to pay.
- `tip_messages` is the one piece of buyer text Levuche keeps. A buyer's
  erasure request is a manual delete by order id until Buildbase says which
  orders a guest erasure removed.
- A free download carries a per-buyer limit of 1 on its variant
  (`stock.perBuyerLimit: 1`). Buildbase's item form leaves it empty, so
  the app sets it on both paths: the agent's product body and a save in
  Selling > Products (app#1279). Without it, one email claimed the same
  free download twice on dev (Dec 21). Free downloads made before the fix
  get the limit on their next save.
- The second-claim refusal code is mapped from a guess
  (`CLAIMED_AGAIN_PROBLEMS`) until the dev check in app#366: on a claim, a
  limit-style code or an unexplained 409 reads as "already claimed", and
  a claim never goes to a payment page.

## Discount codes (app#263)

- A code is a Buildbase coupon of the page's own seller, made and changed
  with the creator's own session. The rules are in app
  `src/lib/selling/codes.ts`, and `docs/SELLING.md` "Discount codes" says how
  the parts fit.
- Buildbase takes a code once in the whole app, so each is kept with hidden
  letters from its page in front. Send `fullCode(siteId, code)`, show
  `shownCode(code)`, and never show or log the full one.
- **Never free.** A percent stops at 99, and an amount asks for an order that
  leaves the least a card can be charged. Giving something away is a free
  download.
- Codes work on something with one price paid at once. They don't work on
  tips, free downloads, pay what you want, or a deposit. A new kind of
  product says in `/buy`'s `codeLine` what a code comes off, or that it takes
  none, and the creator's form offers only what takes one. Ask
  `saleTakesCode` of a sale, never its `priceMode` alone: a free claim's
  press is kept as a fixed price of 0.
- What the buy page shows with a code is what the payment page charges,
  shipping included: Buildbase works out free shipping after the discount.
- A checkout holds a use for 30 minutes and then gives it back. So a code
  that's used up isn't over, and the buyer holding its last use must still be
  able to go back and pay.
- Agents have no tool that makes, changes or lists codes.
- `DISCOUNT_CODES` switches them on, in the app and the sites Worker.

## Before you call selling work done

1. Ran every check in the repo's `CLAUDE.md` "Before you push" (app adds
   `npm test` and the e2e run; ui adds stories and e2e).
2. No spec passed only on retry (grep CI logs for `retry #`).
3. Every new state has a story, an e2e test and a line in `selling-copy.ts`.
4. Every new gate is in the contract test; every server action has a test
   that POSTs to it directly, including with an agent token.
5. Fee lines on screen equal `feeSplit` for the fixture amounts.
6. For anything a buyer or money touches: walked the relevant runbook steps
   on app-dev with Buildbase test keys and wrote what you saw at each step.
7. PR evidence has cropped screenshots with **no ids, emails or account
   names**.
8. Things tests can't prove are marked `[counsel]` or `[Stripe]` in the
   issue, not claimed.
9. Updated this skill (and any other skill you relied on) in the same PR.

## Dev sandbox runbook (app-dev, Buildbase test keys, dev test page only)

Test mode only: no money moves. Steps marked (person) are never done by
an agent.

Start selling to Ready (person) -> pick the product, Put on sale, publish
(person; summary row = card) -> `/buy` shows "Sold by" and the policies -> pay with the cards
ending 4242 (order page and download), 0002 (declined, no order), 3155
(3-D Secure), 0259 (dispute on the creator's sandbox account) -> refund one
in `<SellerSales>` (person) -> change the price (`/buy` refuses, editor asks) ->
pause the seller and flip the kill switch (refuses within 60 s, recovers)
-> no CSP reports in the console. Write what you saw at each step. Phase 1
dev exit: 10 orders from $1 to $500 with **zero cents** of fee mismatch.

## Pitfalls

- Live selling needs a Grow/Scale plan **and** Buildbase's pilot list while
  the pilot runs; without both, buyers read "This app cannot take payments
  right now".
- Guest checkout is rate limited per address and per app; from the Worker
  the address is Cloudflare's, so `/buy` starts it on Buildbase's server
  route with the buyer's `buyerIp` and the org key (`Levuche/app#350`). Our
  own limit must trip first.
- Buildbase sends no webhook for seller state. `/buy` reads it; checkout
  refuses a paused seller; a site pause also pauses the seller.
- app-dev's CSP is report-only: embedded onboarding can work there and be
  blocked in production. Test the production build's CSP.
- Cloudflare Access sits in front of app-dev and turns webhooks into
  redirects. Only one signed path may bypass it.
- Buildbase charges its one live fee rule at once; there is no scheduled
  rule. A fee rise on a date needs a scheduled rule in Buildbase or the
  owner changing the rule that day, so nets after a rise show only once the
  new rule is live.
- Nets need Stripe's estimate from the deploy setting `STRIPE_FEE_ESTIMATE`
  (owner-set, never a number in code); while it is unset, no nets show.
- Buildbase's product form ("What a buyer gets") can't add files, so a
  download made there gives nothing. The app adds a `file` benefit on the
  series `levuche-<itemId>` and shows Buildbase's `SellerFiles` beside the
  form (`Levuche/app#779`). Uploads go from the browser to a signed Google
  Cloud Storage URL, so production's CSP needs that host in `connect-src`.
- The order page is not a durable medium for the EU waiver; the receipt
  must carry the consent line before the box is turned on.

## When you learn something

Add it here in the same PR: a trap under Pitfalls, a rule under Rules, a
new state under Words and the gate table. One or two lines, the fact then
why. Fix anything your change made wrong. Never write ids, keys, emails or
names. Mention the skill change in the PR under What changes.
