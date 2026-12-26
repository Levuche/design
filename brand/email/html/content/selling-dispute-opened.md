---
id: selling-dispute-opened
category: notification
hero: billing
footer: seller
typed: buyerName, siteName, itemTitle, ownerName
subject: [if taken]Answer by {{answerBy}}: a bank took back {{amount}}[end][if inquiry]Answer by {{answerBy}}: a bank is asking about {{itemTitle}}[end]
preview: [if taken]{{itemTitle}}, order {{orderNumber}}.[end][if inquiry]No money has moved.[end]
---
[if taken]## A buyer’s bank took back a payment[end]
[if inquiry]## A buyer’s bank is asking about a payment[end]

[if taken]{{buyerName}}’s bank took back the {{amount}} paid for {{itemTitle}} on {{orderDate}}.[end]
[if inquiry]{{buyerName}}’s bank is asking about the {{amount}} paid for {{itemTitle}} on {{orderDate}}. No money has moved.[end]

{{reasonLine}}

[if taken]To get it back, send the bank proof of the sale by {{answerBy}}, {{dueTime}}, {{zone}}. If you don’t, the money stays with the buyer. You can also let it go.[end]
[if inquiry]You can refund the order now, which usually ends it, or explain the sale to the bank by {{answerBy}}, {{dueTime}}, {{zone}}.[end]
[if askOwner]Ask {{ownerName}}: only they can sign in to Stripe and answer.[if hasFacts] You can send them the facts.[end][end]

[if taken][if canAnswer][Answer the dispute]({{dashboardUrl}})[end][end]
[if inquiry][if canAnswer][See what to do]({{dashboardUrl}})[end][end]
[if hasFacts][See the facts]({{disputeUrl}})[end]

[if taken][if manySites]- Site: {{siteName}}[end]
- Order: {{orderNumber}}
- Amount: {{amount}}
[if disputeFee]- Stripe’s fee for a dispute: {{disputeFee}}[end][end]

[if inquiry][if manySites]- Site: {{siteName}}[end][end]

[if taken]Don’t refund this order now. The buyer could be paid twice.
[if toSend]This order isn’t sent yet. Hold it back until the bank decides.[end]
[if requestOnHold]{{buyerName}}’s request about this order is on hold until the bank decides.[end][end]
