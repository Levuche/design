---
id: order-receipt
category: notification
hero: orders
typed: sellerName, sellerAddress, itemTitle
preview: {{itemTitle}} from {{sellerName}}, {{orderTotal}}.
subject: Your receipt for {{itemTitle}}
---
## Thank you, {{buyerName}}

Your order: **{{itemTitle}}** from {{sellerName}}, {{orderTotal}}. {{bookingNote}}

[if sellerAddress]The seller’s address: {{sellerAddress}}[end]

[See your order and what you got]({{orderLink}})

Keep this email: the link opens your order without signing in.
