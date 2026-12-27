---
name: levuche-words
description: Everyday words for everything people read on Levuche - the list of hard words (CSV, DNS, MCP, webhook, handle, roll back and more) with what to write instead and an example of each, how to pick a word for shops, teachers and creators, and the GitHub check that fails a pull request until a hard word is changed. Use before writing or changing any words people see (screens, buttons, errors, emails, help, levuche.com, policies), when the "Everyday words" check fails, and to add a word to the list.
---

# Everyday words

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Levuche is for shops, teachers and creators with social media accounts, not
for programmers (owner, 26 Dec 2026). Every word on a screen, in an email, in
help or on levuche.com has to make sense to a baker who runs an Instagram
account. Voice, tone and brand rules are in `levuche-brand`; this skill is
about which words.

## Pick a word

1. Say what the person gets or does, not how it works. "See where visitors
   came from", not "Tracking tags".
2. Would a baker say it to a customer? If not, find the word they would use.
3. One thing has one name everywhere: the menu, the button, the help guide,
   the email and what AI apps are told. Search for the old name before you
   add a new one.
4. If no everyday word exists, use the right one once, with its meaning
   beside it: "your own domain (a web address you own)".
5. Words on another company's screen keep their exact name, so people can
   find them there: **HTML tag** in Google Search Console, **CNAME** at the
   company they bought their domain from. Say what to do with it.
6. Give an example instead of a definition: "www.yourname.com".

Never change what a policy means to make it simpler. Terms, privacy and
the other legal pages are only listed by the check: the owner decides.

## The list

`words.json` beside this file is the list the check reads. These stop a pull
request:

| Hard word                                         | Say                                                   | Before                                                           | After                                                                                       |
| ------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Selling (as the name of a place)                  | Store                                                 | Publish it in Selling, under Products.                           | Publish it in your Store, under Products.                                                   |
| CSV                                               | spreadsheet                                           | Download CSV                                                     | Download as a spreadsheet                                                                   |
| DNS                                               | your domain’s settings                                | Add both where your domain’s DNS is managed.                     | Add both in your domain’s settings, at the company you bought it from.                      |
| registrar                                         | the company you bought your domain from               | You need a domain from any registrar.                            | You need a domain of your own. You can buy one from a company such as GoDaddy or Namecheap. |
| CNAME, TXT, TTL                                   | the first setting, the second setting                 | We can’t see the TXT record yet.                                 | We can’t see the first setting yet.                                                         |
| bare domain, subdomain                            | an address with www, or without www                   | A subdomain such as www.yourname.com works with every registrar. | An address that starts with www, such as www.yourname.com, always works.                    |
| HTTPS, SSL                                        | secure, or the padlock                                | We couldn’t set up HTTPS for this domain.                        | We couldn’t make this address secure yet.                                                   |
| MCP                                               | connect your AI app                                   | Add the address as an HTTP MCP server.                           | Paste this address into your AI app’s settings, where it adds connections.                  |
| API, webhook, endpoint                            | another app                                           | Only admins can send answers to a webhook.                       | Only admins can send answers on to another app.                                             |
| utm tags, tracking tags                           | labels that show where visitors came from             | Tracking tags, if you want them                                  | See where visitors came from (optional)                                                     |
| Source, Medium, Campaign (as names of boxes)      | Where you share it, What kind of place, What it’s for | Medium                                                           | What kind of place                                                                          |
| CSS, HTML, JSON, markdown                         | your own code (advanced)                              | Your own CSS                                                     | Your own code (advanced)                                                                    |
| RSS, Atom, feed                                   | your podcast’s link, or your blog’s link              | Paste your podcast’s RSS feed link.                              | Paste your podcast’s link. You’ll find it where you upload your episodes.                   |
| WOFF2, TTF, variable font                         | a font file                                           | Use a WOFF2, WOFF, TTF or OTF file.                              | That isn’t a font file we can use. Try the file you downloaded with your font.              |
| handle (as a page’s name)                         | name, or your page’s name                             | Pick a handle and get yourname.levuche.page.                     | Pick a name and get yourname.levuche.page.                                                  |
| roll back                                         | go back to an earlier version                         | Publish when ready, roll back in one click.                      | Publish when ready, and go back to an earlier version in one click.                         |
| commission                                        | your share, or what you earn                          | Each commission is held 30 days in case of a refund.             | What you earn is held for 30 days, in case of a refund.                                     |
| chargeback                                        | the buyer asked their bank for the money back         | Dispute (chargeback)                                             | When a buyer asks their bank for the money back                                             |
| platform fee, merchant of record                  | Levuche’s fee                                         | Platform fee: 5%                                                 | Levuche’s fee: 5%                                                                           |
| workspace, tenant                                 | page                                                  | Your role in this workspace changed.                             | What you can do on this page changed.                                                       |
| quota, overage                                    | the most you can use                                  | Additional usage may incur overage charges.                      | If you use more, you may pay extra.                                                         |
| metadata, slug, meta title                        | title in Google, or the end of the page’s address     | Meta description                                                 | The line under your title in Google                                                         |
| OAuth, token, authenticate                        | sign in                                               | Authenticate to continue.                                        | Sign in to continue.                                                                        |
| repository, deploy, npm                           | project                                               | The repository from GitHub                                       | The project from GitHub                                                                     |
| tech stack                                        | Tools I use                                           | Tech stack                                                       | Tools I use                                                                                 |
| UTC                                               | the time zone by a place’s name, or your own time     | Days are in UTC.                                                 | Days here follow London’s winter time, so yours may start a few hours earlier or later.     |
| subprocessor                                      | companies we use                                      | Subprocessors                                                    | Companies we use                                                                            |
| utilize, leverage, seamless and other stiff words | use, easy, earn money, getting started, cost, end     | Monetize your audience                                           | Earn money from the people who follow you                                                   |

These are only pointed out, because the name is on many screens and has to
change on all of them at once. When it has, set its `level` to `fail`:

| Hard word                        | Say                                                                                     | Before                                 | After                                     |
| -------------------------------- | --------------------------------------------------------------------------------------- | -------------------------------------- | ----------------------------------------- |
| style preset                     | saved look                                                                              | Save as a new preset                   | Save this look to use again               |
| Payouts, Disputed                | Payouts can stay with a line that explains it. For Disputed, say Buyer asked their bank | Disputed                               | Buyer asked their bank                    |
| AI agent                         | AI assistant                                                                            | What agents may do                     | What your AI assistant may do             |
| add-on, extra                    | extra                                                                                   | Every add-on Levuche sells             | Every extra Levuche sells                 |

## The check

`check.mjs` reads the words in the code, help guides and emails, never
comments, class names or addresses. GitHub runs it on every pull request that
isn't a release into `main`, inside **Check and build**. It fails when text
that is **new or changed** holds a word that stops, and shows the line, the
word to use and an example. It passes once the word is changed.

- Older text is listed and doesn't fail. When someone changes a sentence, it
  has to be clean, so the old ones go as the screens are touched.
- To make the old ones fail too, once they're all fixed, set `"old": "fail"`
  in that repo's `words.config.json`.

In `app` and `website`, before you push:

```
npm run skills                    the newest list
npm run words -- --base origin/dev   what GitHub will say
npm run words                     every hard word in the repo
npm run words -- draft.md         one file, such as a blog draft
```

The text in Buildbase (blog, home page, help for each section, policies,
email templates) isn't in GitHub, so no pull request checks it. Save the
draft as a file and run the last line on it before you put it in.

### When a word has to stay

Put a comment just above the line, with the word as written and the reason.
It covers the next four lines:

```tsx
// words-ok: CNAME. People match it on the screen where they bought the domain.
```

For a whole file, or a help guide, add a line under `allow` in
`words.config.json`. For a part people never read, use `skip`. Both need a
`why`. Don't use either to get a pull request green: change the word.

## Add a word

1. Add it to `words.json`: `find` holds the words to look for (a plural s is
   found too), or `label` for text that is only that word, such as a menu
   item. Then `say`, `why`, `before`, `after` and `level`.
2. Look for harmless uses first. "Your page handles payments" isn't the
   handle in "pick a handle", so list the phrase, not the word.
3. Add the same row to the table above: a test compares them.
4. Run `node --test .claude/skills/levuche-words/check.test.mjs`.

It counts in every repo as soon as it's in `main` here. Text that was
already there doesn't start failing.
