"""Tests for build.py: `python3 brand/email/html/test_build.py`.

Needs no assets.local.json: pictures get the made-up names of the example.
"""

import os
import re
import unittest
from html import unescape
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
os.environ["EMAIL_ASSETS"] = str(HERE / "assets.example.json")
import build  # noqa: E402  (reads EMAIL_ASSETS as it loads)

HEAD = {"id": "t", "category": "notification", "hero": "orders", "subject": "s"}


def drawn(md, **header):
    """(HTML, text, design) of a small email."""
    meta = {**HEAD, **header}
    titles, blocks = build.parse(md)
    return (build.email_html(meta, titles, blocks), build.email_text(meta, titles, blocks),
            build.email_design(meta, titles, blocks))


BLOCK = re.compile(r"\{\{#if ([\w.-]+)\}\}((?:(?!\{\{#if |\{\{/if\}\}).)*)\{\{/if\}\}", re.S)


def filled(template, fields):
    """What a reader gets: blocks kept or left out, then the fields."""
    while BLOCK.search(template):
        template = BLOCK.sub(lambda m: m.group(2) if fields.get(m.group(1)) else "", template)
    return re.sub(r"\{\{([\w.-]+)\}\}", lambda m: str(fields.get(m.group(1), "")), template)


class Blocks(unittest.TestCase):
    def test_a_block_takes_its_whole_element_with_it(self):
        page, text, design = drawn("## T\n\nOne.\n[if x]Two.[end]\n\n[if y][Go](https://a.b)[end]")
        self.assertRegex(page, r"\{\{#if x\}\}<tr>(?:(?!</tr>).)*Two\.</p></td></tr>\{\{/if\}\}")
        self.assertRegex(page, r"\{\{#if y\}\}<tr>.*Go</a></td></tr></table></td></tr>\{\{/if\}\}")
        self.assertIn("One.{{#if x}}\n\nTwo.{{/if}}{{#if y}}\n\nGo:\nhttps://a.b{{/if}}\n\n-- \n", text)
        shown = [c["values"].get("displayCondition") for c in
                 design["body"]["rows"][2]["columns"][0]["contents"]]
        self.assertEqual([(d["before"], d["after"]) for d in shown if d],
                         [("{{#if x}}", "{{/if}}"), ("{{#if y}}", "{{/if}}")])

    def test_inside_a_sentence_it_stays_there(self):
        page, text, _ = drawn("## T\n\nSent[if by] with {{by}}[end].")
        for part in (page, text):
            self.assertIn("Sent{{#if by}} with {{by}}{{/if}}.", part)

    def test_rows_go_one_by_one_and_one_block_may_stand_in_another(self):
        page, text, _ = drawn("## T\n\n- A: 1\n[if m]- B: 2\n[if n]- C: 3[end]\n- D: 4[end]\n- E: 5")
        self.assertEqual(page.count("<table"), drawn("## T\n\n- A: 1")[0].count("<table"))
        self.assertIn("A: 1{{#if m}}\nB: 2{{#if n}}\nC: 3{{/if}}\nD: 4{{/if}}\nE: 5", text)

    def test_the_top_row_always_starts_without_a_line_above_it(self):
        page, text, _ = drawn("## T\n\n[if s]- S: 0[end]\n- A: 1\n- B: 2")
        for fields in ({}, {"s": 1}):
            rows = re.findall(r'<tr><td style="((?:border-[a-z]+:1px[^;]*;)?)padding:12px 18px;width',
                              filled(page, fields))
            self.assertFalse(rows[0].startswith("border-top"))
            self.assertEqual(sum(bool(line) for line in rows), len(rows) - 1)
        self.assertTrue(filled(text, {}).startswith("T\n\nA: 1\nB: 2\n"))

    def test_wrong_marks_stop_the_build(self):
        for md in ("[if x]a", "a[end]", "[if x][if y][if z]a[end][end][end]", "[if x]a[else]b[end]",
                   "[each x]a[end]"):
            with self.assertRaises(ValueError, msg=md):
                build.parse("## T\n\n" + md)

    def test_an_email_without_them_has_the_site_footer_and_first_paragraph(self):
        page, text, _ = drawn("## T\n\nFirst one.\n\nSecond.")
        self.assertIn('opacity:0;color:transparent;mso-hide:all;">First one.', page)
        self.assertIn(f'href="{build.SITE}/contact"', page)
        self.assertNotIn("{{", page + text)
        self.assertNotIn("<bdi>", page)

    def test_header_options(self):
        page, _, design = drawn("## T\n\n{{who}} at {{link}}", preview="P", footer="seller", typed="who")
        self.assertIn('mso-hide:all;">P&#8199;', page)
        self.assertEqual(design["body"]["values"]["preheaderText"], "P")
        self.assertIn("<bdi>{{who}}</bdi> at {{link}}", page)
        self.assertNotIn(f'{build.SITE}/contact"', page)


# ---------------------------------------------------------------- the emails
# Made-up values; `one` are forms of which the sender sets exactly one.

SALE = {"sellerName": "Desi Origins", "buyerName": "Asha", "siteName": "Desi Origins",
        "itemTitle": "Origins reel templates", "orderNumber": "7F3A91C2", "total": "$20.00",
        "refundAmount": "$12.00"}
BUYER = {**SALE, "orderLink": "https://levuche.com/order?order=check&token=check",
         "sellerLegalName": "Asha Rao Studio", "sellerAddress": "1 Example Street, Example Town"}
REFUND = {**BUYER, "refundDate": "8 December 2026", "refundedTotal": "$15.00", "taxPart": "$1.00",
          "answerBy": "5 December 2026", "graceUntil": "5 December 2026",
          "bookingTime": "Thursday 7 January 2027, 3:00 pm, New York time",
          "reason": "Thank you for telling me <b>so</b> soon.", "labelCost": "$4.00"}
SELLER = {**SALE, "orderUrl": "https://app.levuche.com/sites/example/selling/orders"}
FLAG = "yes"
EXAMPLES = {
    # Its sellerName has the legal name in it: "Desi Origins (Asha Rao Studio)".
    "order-receipt": {
        "fields": {**BUYER, "sellerName": "Desi Origins (Asha Rao Studio)", "orderTotal": "$20.00",
                   "bookingNote": "It’s booked for Thursday 7 January 2027, 3:00 pm."},
        "one": [],
        "may": ["bookingNote", "sellerAddress"]},
    "order-refunded": {
        "fields": REFUND,
        "one": [["bySeller", "byLate", "byLateSilence", "byMissedCall", "byUnpaidRest", "byApp"]],
        "may": ["yesToRequest", "afterReturn", "reason", "labelCost", "shippingKept", "isDownload",
                "notSent", "alreadySent", "taxPart", "sellerLegalName", "sellerAddress"]},
    "order-partly-refunded": {
        "fields": REFUND,
        "one": [["bySeller", "byLate", "byLateSilence", "byMissedCall", "byApp"]],
        "may": ["yesToRequest", "afterReturn", "reason", "labelCost", "shippingKept", "keepsAll",
                "isCall", "taxPart", "sellerLegalName", "sellerAddress"]},
    "buying-refund-failed": {
        "fields": {**BUYER, "sellerEmail": "hello@example.com"},
        "one": [["canReply", "cantReply", None]],
        "may": ["filesBack", "callStaysCanceled", "sellerLegalName", "sellerAddress"]},
    "selling-sale": {
        "fields": {**SELLER, "net": "$15.00", "appFee": "$1.00", "fanShare": "$4.00",
                   "fanName": "Noor", "period": "month"},
        "one": [["isDownload", "isTip", None]],
        "may": ["showMoney", "fanShare", "tipMessage", "isMembership", "canChoose"]},
    "selling-refund-failed": {
        "fields": SELLER,
        "one": [["noBalance", "bankRefused", "otherReason"]],
        "may": ["buyerTold", "filesBack", "manySites", "canSettle"]},
    "selling-dispute-opened": {
        "fields": {**SELLER, "amount": "$20.00", "orderDate": "8 December 2026",
                   "reasonLine": "The bank’s reason: they didn’t get what they paid for.",
                   "answerBy": "2 January 2027", "dueTime": "3:59 pm", "zone": "New York time",
                   "ownerName": "Asha", "disputeFee": "$15.00",
                   "dashboardUrl": "https://dashboard.example/dispute",
                   "disputeUrl": "https://app.levuche.com/sites/example/selling/disputes"},
        "one": [["taken", "inquiry"], ["canAnswer", "askOwner"]],
        "may": ["disputeFee", "manySites", "toSend", "requestOnHold", "hasFacts"]},
}

# What a teammate did to the page (app `src/lib/team-notices.ts`): the app
# sends the words, so all eight are one email. `workspaceName` is Buildbase's.
TEAM_NOTICES = ("page_published", "page_version_live", "page_offline", "page_online",
                "page_address_changed", "page_domain_ready", "page_deleted", "page_restored")
EXAMPLES |= {
    f"custom-notification-{name}": {
        "fields": {"title": "Asha took Desi Origins offline",
                   "message": "Visitors see that it’s <b>offline</b> until the owner or an admin puts it back.",
                   "url": "https://app.levuche.com/sites/example", "workspaceName": "Desi Origins"},
        "one": [], "may": []}
    for name in TEAM_NOTICES}


# The notices of part two (money, the selling account, form answers, the day's
# changes, the week and the month): the app's server sends the words, to the
# people it chooses, so each is the same email with its own button. A summary
# or a report sends its lines in `message`, one to a line.
MORE_NOTICES = ("page_edited", "form_answer", "payout_sent", "payout_failed", "seller_ready",
                "seller_needs_info", "domain_ending", "weekly_report", "monthly_report", "milestone")
EXAMPLES |= {
    f"custom-notification-{name}": {
        "fields": {"title": "Changes to Desi Origins (3)",
                   "message": "Asha changed the title & the <b>photo</b>.",
                   "url": "https://app.levuche.com/sites/example", "workspaceName": "Desi Origins"},
        "one": [], "may": []}
    for name in MORE_NOTICES}


def variants(example):
    """(name, fields): each form with everything, with nothing, and with each
    optional field missing."""
    for forms in product(*example["one"]):
        sets = {"full": example["may"], "bare": []}
        sets |= {f"no {gone}": [f for f in example["may"] if f != gone] for gone in example["may"]}
        for name, on in sets.items():
            if "askOwner" not in forms:
                on = [f for f in on if f != "hasFacts"]  # only an admin is sent the facts
            fields = {k: v for k, v in example["fields"].items() if k not in example["may"]}
            fields |= {f: example["fields"].get(f, FLAG) for f in [*on, *filter(None, forms)]}
            yield "+".join(filter(None, forms)) + " " + name, fields


class Emails(unittest.TestCase):
    def test_every_variant_reads_right(self):
        for template, example in EXAMPLES.items():
            meta, titles, blocks = build.read_content(HERE / "content" / f"{template}.md")
            page, text = (make(meta, titles, blocks) for make in (build.email_html, build.email_text))
            self.assertEqual(meta["id"], template)
            known = set(example["fields"]) | set(example["may"]) | {f for one in example["one"] for f in one}
            used = {tag.removeprefix("#if ") for tag in
                    build.merge_tags(page + text + meta["subject"] + meta["preview"])}
            self.assertEqual(used - known, set(), template)
            for name, fields in variants(example):
                with self.subTest(template=template, variant=name):
                    safe = {k: build.html.escape(v) for k, v in fields.items()}
                    html_out, text_out = filled(page, safe), filled(text, fields)
                    subject, preview = filled(meta["subject"], fields), filled(meta["preview"], fields)
                    self.assertTrue(0 < len(subject) <= 90, subject)
                    self.assertTrue(0 < len(preview) <= 100, preview)
                    for part in (html_out, text_out, subject, preview):
                        self.assertNotRegex(part, r"\{\{|\}\}|\[if |\[end\]|undefined|None")
                    for part in (text_out, subject, preview, re.sub(r"<[^>]+>", "|", html_out)):
                        self.assertNotRegex(part, r"\S  +\S| [.,](?!\w)|\(\)")
                    self.assertNotIn("\n\n\n", text_out)
                    self.assertNotRegex(html_out, r"<(p|bdi|h1|td|a)\b[^>]*></\1>")
                    self.assertEqual(html_out.count("<h1"), 1)
                    buttons = html_out.count("padding:15px 28px")
                    self.assertEqual(buttons, 0 if "askOwner" in fields and "hasFacts" not in fields else 1)
                    # Every word and address of the HTML is in the text, in order.
                    card = html_out.split('mso-hide:all;">')[1].split("</div>", 1)[1]
                    words = unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", card)))
                    flat = re.sub(r"\s+", " ", text_out)
                    for row in re.findall(r"<(?:p|h1)\b[^>]*>(.*?)</(?:p|h1)>", card, re.S):
                        said = unescape(re.sub(r"<[^>]+>", "", row)).strip()
                        # The site's links stand in one row here, and one to a line in
                        # the text: the loop below looks for each address.
                        if "footer" not in meta and said.split("\xa0")[0].strip() == build.FOOTER_LINKS[0][0]:
                            continue
                        self.assertIn(said, flat.replace("https://levuche.com/buying", "levuche.com/buying"))
                    self.assertTrue(words)
                    for link in re.findall(r'href="(http[^"]+)"', card):
                        if link not in (build.SITE, build.OWNER[1]):
                            self.assertIn(unescape(link), text_out)

    def test_a_summary_keeps_its_lines(self):
        """A field named in `lines` keeps its sender's line breaks in the HTML
        (the text part has them as sent); no other paragraph does."""
        md = "## {{title}}\n\n{{message}}\n\nThanks, {{name}}.\n\n[Open]({{url}})"
        page, text, design = drawn(md, lines="message")
        kept = re.findall(r'<p style="[^"]*white-space:pre-line;[^"]*">(.*?)</p>', page)
        self.assertEqual(kept, ["{{message}}"])
        self.assertIn("white-space:pre-line;", str(design))
        self.assertIn("{{message}}", text)
        plain, _, _ = drawn(md)
        self.assertNotIn("pre-line", plain)

    def test_more_notices_are_one_email_each(self):
        must = {"payout_failed", "seller_needs_info"}
        for name in MORE_NOTICES:
            meta, titles, blocks = build.read_content(
                HERE / "content" / f"custom-notification-{name}.md")
            page = build.email_html(meta, titles, blocks)
            with self.subTest(name=name):
                self.assertEqual(meta["lines"], "message")
                self.assertEqual(meta["subject"], "{{title}}")
                self.assertEqual(page.count("white-space:pre-line;"), 1)
                # One nobody can turn off says so by not offering the choice.
                self.assertEqual("To choose which emails you get" in page, name not in must)
                self.assertIn("{{workspaceName}}", page)

    def test_no_order_link_reaches_a_seller(self):
        for path in (HERE / "content").glob("selling-*.md"):
            self.assertNotIn("orderLink", path.read_text())


if __name__ == "__main__":
    unittest.main()
