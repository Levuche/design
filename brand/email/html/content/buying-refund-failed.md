---
id: buying-refund-failed
category: notification
hero: orders
footer: buyer
typed: sellerName, sellerLegalName, sellerAddress, itemTitle
subject: Your refund from {{sellerName}} didn’t go through
preview: You’re still owed {{refundAmount}}. {{sellerName}} has been told.
---
## Your refund didn’t go through

We told you {{refundAmount}} for {{itemTitle}} was on its way back. It didn’t go through, so you’re still owed it. {{sellerName}} has been told.
[if filesBack]Your files from this order open again until your money is sent.[end]
[if callStaysCanceled]Your call stays canceled.[end]

[if canReply]You don’t need to do anything yet. If the card you paid with is closed, reply to this email and tell {{sellerName}}.[end]
[if cantReply]You don’t need to do anything yet. If the card you paid with is closed, tell {{sellerName}} at {{sellerEmail}}.[end]

[See your order]({{orderLink}})

- Order: {{orderNumber}}
- Owed to you: {{refundAmount}}
