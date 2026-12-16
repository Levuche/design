# Levuche design

Design source for Levuche, a site builder for creators. A creator claims `handle.levuche.page`, picks a layout, sets their brand, and sells or showcases packs from their social accounts. The marketing site is levuche.com.

Levuche is a product managed by Jagodana LLC ([jagodana.com](https://jagodana.com)), founded by Dharmendra Jagodana.

Levuche is its own product, separate from BuildBase. It uses BuildBase as a third-party service for products, checkout, files and some account screens. Where a board says "Opens BuildBase", that screen belongs to the third-party service and is not redesigned here.

## What's here

```
canvas/            Every artboard from the Levuche design canvas, plus its index
  canvas.json      Board positions, titles, pages and notes
  *.dc.html        One artboard each, in light and dark
tokens/
  levuche-tokens.css   Design tokens v2.0 (--lv-* for product UI, --site-* for creator sites)
brand/             Brand kit: logo, favicon set, social images, brand guide,
                   Sora font files, email words and the levuche.com rollout checklist
```

The `.dc.html` files are design-canvas artboards. They load `./support.js` and a stylesheet at `/_blob/4d3230c7f0c56e1f37d88a4aaef2bc1b`, which the canvas serves; that stylesheet is the same file as `tokens/levuche-tokens.css`.

## Boards by page

| Page | Boards |
| --- | --- |
| 0 · Tokens | Brand, Emails (sign-in code, welcome, receipt, launch; words in `brand/email/`), ShareImage (the 1200x630 share image, dark and light) |
| 1–4 · System | Atoms, Molecules, Organisms, Templates |
| Marketing site | MarketingDesktop, MarketingTablet, MarketingPhone, MarketingPages (pricing, legal and security layout), CookieBanner (the consent card on phone, tablet and desktop) |
| Dashboard | DashboardDesktop/Tablet/Phone, InboxDesktop/Tablet/Phone, OnboardingFlow, SettingsFlow (pages, brand and theme, handle and domain, short link, API keys, empty states), BuyFlow (buying a page before it goes live, the not-live-yet page), PageDownFlow (taking a page down, putting it back, deleting it and bringing it back), PagesFlow (more than one page: pick, add, page settings, publishing the changes), ReportsFlow (reports and pauses: the team’s screen, the paused page for its creator and visitors), PacksFlow (section packs: locked sections, buying a pack, which packs a page has), SocialConnectFlow (filling cards from a pasted link, connecting and disconnecting a social account), StartSellingFlow (the Start selling checklist at 320 px and desktop), SellingPublishFlow (Publish with every selling Needs a fix line and the Selling on this page summary), PackLockFlow (the section pack lock with its price, and media players kept from before packs) |
| Editor | EditorDesktop/Tablet/Phone, EditorStates (phone editor sheets, insert tabs, publish error, unsaved changes, rollback), EditorGrid (arranging sections on the 10-column grid per screen), SaleCardFlow (the sale card in versions A and B, after Put on sale, price changed), BuyerPreviewFlow (See what buyers see: four frames and What you get) |
| Creator site | SiteDesktop/Tablet/Phone, PackDesktop/Tablet/Phone, SitePagesFlow (video, contact sent and error, document, order and download, 404, removed, suspended, report), BuyerJourneyFlow (a buyer at 320 px: the Buy link and its labels, /buy with and without the EU box, its four states, Stripe’s step as a grey frame, the order page) |
| Source pages | Main, Dashboard, Inbox, Editor, SiteHome, Pack (the components the device boards import) |

## Design rules

- Font: Sora. Wordmark is always lowercase `levuche`.
- Product screens use only `--lv-*` tokens; creator sites use only `--site-*` tokens, set from the creator's own brand. The sample brand on the boards is "Desi Origins".
- Every screen ships in light and dark.
- Touch targets are at least 44 px. Icon-only buttons carry an accessible label.
- Prices, fees, legal text, security contacts, DNS targets and keys are placeholders in `[BRACKETS]`. Nothing in these boards is final copy or real data.

## Help and feedback

- Questions and ideas: [Discussions](https://github.com/Levuche/design/discussions)
- Something wrong in a board or the tokens: [Issues](https://github.com/Levuche/design/issues/new/choose)
- Security problems: privately, see [SECURITY.md](SECURITY.md)
- Your own account, an order or a payout: [levuche.com/contact](https://levuche.com/contact)

How issues are handled and how the team works: [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Source-available, not open source. Copyright (c) 2026 Jagodana LLC. This repository is under the [PolyForm Noncommercial License 1.0.0](LICENSE.md).

- **Free:** reading and learning from the code, and running or changing it for personal use, hobby projects, study, research or testing. Charities, schools, public research bodies and government institutions can use it free too.
- **Needs a commercial licence:** any use by or for a business, including use inside a company, client work, and anything that earns money, such as selling it or running it as a paid service.
- **Not licensed:** the Levuche name and logo, which are trademarks of Jagodana LLC. See [TRADEMARKS.md](TRADEMARKS.md).

Copies and forks must keep [LICENSE.md](LICENSE.md) and the `Required Notice:` lines in [NOTICE](NOTICE). The Sora font files in `brand/fonts/` stay under the SIL Open Font License 1.1 ([brand/fonts/OFL.txt](brand/fonts/OFL.txt)). For a commercial licence, contact Jagodana LLC through [jagodana.com](https://jagodana.com).
