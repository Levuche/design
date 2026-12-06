# Levuche emails

The emails Buildbase sends for Levuche, in the Levuche voice. The branded
HTML version of every Buildbase template (what sends today) is built in
`html/`; see `html/README.md`. The files below are the original copy. Each file is
one template: a subject line and a Markdown body, which Buildbase turns into
a single-column email that works in every mail app. The board
`canvas/Emails.dc.html` shows them laid out, light and dark.

| File                | Buildbase template                                  | Category | When it goes                                    |
| ------------------- | --------------------------------------------------- | -------- | ----------------------------------------------- |
| `sign-in-code.md`   | `sign-in-code` (seeded)                             | auth     | Someone asks to sign in or create an account    |
| `welcome.md`        | `welcome` (seeded)                                  | user     | Their account is made                           |
| `receipt.md`        | a new template, sent on a paid one-time purchase    | user     | They buy their page or a section pack           |
| `launch.md`         | a new campaign template                             | audience | Once, to people who asked for Levuche news      |

## Putting them in Buildbase

1. Open Messaging > Templates in the Buildbase console and pick the template
   (or add a new one for the receipt and the launch email, type Markdown).
2. Paste the subject and the body.
3. Swap each `[BRACKETED]` spot for the merge tag the editor's tag list
   shows for that template (the code, its lifetime, the item, the price, the
   receipt number). Their names differ by template, and an unknown tag
   sends as an empty string, so check each one in the preview.
4. `{{appName}}`, `{{name}}`, `{{supportEmail}}`, `{{companyAddress}}` and
   `{{unsubscribe}}` are Buildbase's own tags. Set App Name to "Levuche",
   Support Email to a role address on levuche.com and Company Address to
   Jagodana LLC's postal address under Messaging > Merge tags.
5. Send yourself a test before switching a template on.

## Rules these follow

- One message, one button, plain words; sentence case; curly apostrophes.
- Levuche is live: no beta, early access, waitlist or approval wording.
- No tracking pixels, no pictures that carry words, nothing that needs
  JavaScript or web fonts. Sora is asked for and falls back to Helvetica
  Neue and Arial.
- Never put a sign-in link and a code in the same email, and never a code in
  the subject (it shows in notifications on a locked phone).
- The footer carries the ownership line: "© 2026 Jagodana LLC. Levuche is a
  product managed by Jagodana LLC."
- Prices, dates and numbers stay placeholders here; this repo is public.
