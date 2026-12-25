---
id: selling-sale
category: notification
hero: orders
footer: seller-choice
typed: buyerName, siteName, itemTitle, fanName
subject: New sale: {{itemTitle}}[if showMoney], {{total}}[end]
preview: {{buyerName}} bought it on {{siteName}}.
---
## You made a sale

{{buyerName}} bought {{itemTitle}} on {{siteName}}.

- Order: {{orderNumber}}
[if showMoney]- Buyer paid: {{total}}
- Levuche’s fee: −{{levucheFee}}
[if fanShare]- Fan’s share, {{fanName}}: −{{fanShare}}[end]
- You get, before Stripe’s card fee: {{net}}[end]

[if isDownload]There’s nothing to do. They have their files.[end]
[if isTip]There’s nothing to do.[end]
[if tipMessage]They left you a message. Read it in the order.[end]
[if isMembership]They’re a member now, and pay again every {{period}}.[end]

[See the order]({{orderUrl}})
