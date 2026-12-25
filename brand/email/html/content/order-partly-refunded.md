---
id: order-partly-refunded
category: notification
hero: orders
footer: buyer
typed: sellerName, sellerLegalName, sellerAddress, itemTitle, reason
subject: {{sellerName}} refunded part of your order: {{itemTitle}}
preview: {{refundAmount}} of {{total}} is on its way back to how you paid.
---
## Part of your money is on its way back

[if yesToRequest]{{sellerName}} said yes to your request.[end]
[if afterReturn]{{sellerName}} got back what you returned.[end]
[if bySeller]{{sellerName}} refunded {{refundAmount}} of the {{total}} you paid for {{itemTitle}}. It goes back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byMissedCall]{{sellerName}} missed your call on {{bookingTime}}, so you get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byLate]You canceled what wasn’t sent in time in your order: {{itemTitle}}. You get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byLateSilence]{{sellerName}} needed more time to send {{itemTitle}}, and we didn’t hear from you by {{answerBy}}. So that part of your order is canceled, and you get {{refundAmount}} back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if byLevuche]Levuche refunded {{refundAmount}} of the {{total}} you paid for {{itemTitle}}, sold by {{sellerName}}. It goes back to how you paid. Banks usually show it within 5 to 10 business days.[end]
[if reason]{{sellerName}} wrote:
> {{reason}}[end]
[if labelCost]The return label, {{labelCost}}, came off your refund.[end]
[if shippingKept]What you paid for shipping isn’t part of this refund.[end]
[if keepsAll]You keep what you bought.[end]
[if isCall]Your booking stays as it is.[end]

[See your order]({{orderLink}})

- Order: {{orderNumber}}
- Refunded now: {{refundAmount}}
[if taxPart]- Of that, tax: {{taxPart}}[end]
- Refunded so far: {{refundedTotal}} of {{total}}
- Date: {{refundDate}}
