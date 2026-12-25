---
id: selling-refund-failed
category: notification
hero: billing
footer: seller
typed: buyerName, siteName, itemTitle
subject: A refund didn’t go through: {{itemTitle}}
preview: {{buyerName}} is still owed {{refundAmount}}.
---
## A refund didn’t go through

{{refundAmount}} to {{buyerName}} for {{itemTitle}} didn’t go back. They’re still owed it.
[if noBalance]There isn’t enough in your Stripe balance. Try again after your next sale, or add money in Stripe.[end]
[if bankRefused]Their bank turned it down. Ask them how they’d like to be paid.[end]
[if otherReason]Stripe didn’t say why. Try again, and write to us if it fails twice.[end]
[if buyerTold]We told {{buyerName}} that it didn’t arrive.[end]
[if filesBack]Their files open again until the money is sent.[end]

[if manySites]- Site: {{siteName}}[end]

[if noBalance][Try again]({{orderUrl}})[end]
[if otherReason][Try again]({{orderUrl}})[end]
[if bankRefused][See the order]({{orderUrl}})[end]
[if canSettle]Paid them another way? Say so on the order, and this goes off your list.[end]
