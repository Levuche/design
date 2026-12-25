---
id: order-refunded
category: notification
hero: orders
footer: buyer
typed: sellerName, sellerLegalName, sellerAddress, itemTitle, reason
subject: [if bySeller]{{sellerName}} refunded your order: {{itemTitle}}[end][if byMissedCall]{{sellerName}} refunded your order: {{itemTitle}}[end][if byLevuche]{{sellerName}} refunded your order: {{itemTitle}}[end][if byLate]Your order from {{sellerName}} was canceled and refunded: {{itemTitle}}[end][if byLateSilence]Your order from {{sellerName}} was canceled and refunded: {{itemTitle}}[end][if byUnpaidRest]Your order from {{sellerName}} was canceled and refunded: {{itemTitle}}[end]
preview: {{refundAmount}} is on its way back to how you paid.
---
## Your refund is on its way

[if yesToRequest]{{sellerName}} said yes to your request.[end]
[if afterReturn]{{sellerName}} got {{itemTitle}} back.[end]
[if bySeller]{{sellerName}} refunded {{refundAmount}} for {{itemTitle}}. It goes back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byLate]You canceled {{itemTitle}}, because it wasn’t sent in time. You get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byLateSilence]{{sellerName}} needed more time to send {{itemTitle}}, and we didn’t hear from you by {{answerBy}}. So your order is canceled, and you get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byMissedCall]{{sellerName}} missed your call on {{bookingTime}}, so you get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byUnpaidRest]The rest of your order for {{itemTitle}} wasn’t paid by {{graceUntil}}, and nothing was delivered. So your order is canceled, and you get the {{refundAmount}} you paid back. Banks usually show it within 5 to 10 business days.[end]
[if byLevuche]Levuche refunded {{refundAmount}} for {{itemTitle}}, sold by {{sellerName}}. It goes back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if reason]{{sellerName}} wrote:
> {{reason}}[end]
[if labelCost]The return label, {{labelCost}}, came off your refund.[end]
[if shippingKept]What you paid for shipping isn’t part of this refund.[end]

[if isDownload]Your files from this order no longer open.[end]
[if notSent]Nothing will be sent.[end]
[if alreadySent]If the parcel still arrives, ask {{sellerName}} what to do with it.[end]

[See your order]({{orderLink}})

- Order: {{orderNumber}}
- Refunded: {{refundAmount}}
[if taxPart]- Of that, tax: {{taxPart}}[end]
- Date: {{refundDate}}
