---
name: levuche-skills
description: How the Levuche skills work and the rule that keeps them growing. Read at the start of any task in a Levuche repo (app, website, ui, kit, design), and again before you finish, to update the skill that covers what you just fixed, learned or decided.
---

# Levuche skills: what they are and how to keep them sharp

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> Where skills live, below).

Skills are the team's memory. A new session knows nothing about Levuche
except what is in the repo, so everything we have learned the hard way
(release steps, console-only settings, layout decisions, provider traps)
lives here, next to the code it is about.

## The rule: learn, write it down, in the same PR

Whenever you fix, decide or find out something another session could run
into, update the matching skill **in the same pull request** as the work.
That includes:

- a bug whose cause wasn't obvious (write the cause and the fix);
- a provider surprise (a setting, a permission, an error message and what
  it really meant);
- a decision the owner made about layout, design, copy or process;
- a step that only a person can do in a console (say so, and where);
- a check you had to run to prove something works live.

How to write it:

1. Find the skill whose description covers it (list below). If none does,
   add a section to the closest one; make a new skill only for a new kind
   of work.
2. Add it where a reader would look: under **Pitfalls** for traps, under
   the steps for process, in the tables for facts. One or two lines: the
   fact or rule, then why. Not the story of how you found it.
3. Fix or delete anything the change made wrong. A stale skill is worse
   than none.
4. Never write secrets, tokens, client secrets, account or client ids,
   personal names, emails or customer data. These repos are public.
   Name the setting and where it lives instead ("the client secret is a
   Worker secret, `BUILDBASE_CLIENT_SECRET`").
5. Mention the skill change in the PR description, under **What changes**.

## Where skills live

There is one copy of every skill. Nothing is copied between repos. Each
skill's `description` says **when** to use it, so a session can pick the
right one from the index below.

- **Shared skills** cover what more than one repo needs: what Levuche is
  and its features, the repos and how they connect, brand, design tokens
  and theme, sign-in and billing, releases, testing and the providers. They
  live only in `Levuche/design`, `.claude/skills/<name>/SKILL.md` (default
  branch `main`).
- **Repo skills** start with the repo's name (`app-`, `website-`, `ui-`,
  `kit-`, `design-`) and live only in that repo. Each repo's `CLAUDE.md`
  lists its own and points here for the rest.

### Reading them

In `app`, `ui`, `website` and `kit`, `.claude/shared-skills.mjs` copies
every shared skill into that repo's `.claude/skills/` (git-ignored) as a
SessionStart hook, so a session started in the repo lists them in its
Skill tool beside the repo's own (design#100). Before that, a session in
one repo never saw design's (seen 2026-11-29), and work skipped the design
rules. The script reads `../design` when it is beside the repo (pulled
first only when it's on `main` with nothing changed) or keeps a shallow
clone in `.claude/.design-cache`; `npm run skills` runs it by hand. The
same script is in all four repos: keep them alike.

A session that starts above the repos (cloud sessions with several repos
start in their parent folder) runs no repo's hook and gets each
`CLAUDE.md` but none of the skills in its Skill tool. There, read the
files: this one, `levuche-map`, then the ones the tables below name for
the job. Sessions that did this found what they needed in 5 to 200
seconds.

- **Design cloned beside the repo**: `../design/.claude/skills/<name>/SKILL.md`,
  or run `npm run skills` in the repo and read its `.claude/skills/`.
- **Design not cloned**: `npm run skills` in the repo, or read one file
  from GitHub:
  `gh api repos/Levuche/design/contents/.claude/skills/<name>/SKILL.md -H "Accept: application/vnd.github.raw"`.

The copies are replaced on every run. Never edit one: change the skill
here.

### Changing a shared skill

Change it in `Levuche/design`, in a `docs/<short-name>` branch and a PR
into `main`, and link that PR from the PR with the work (which goes into
`dev` in its own repo). Both say so under What changes. If two sessions
changed the same skill, merge both changes by hand; never drop someone
else's lines.

## The skills

Shared (only in `Levuche/design`):

| Skill                     | Use it for                                                                  |
| ------------------------- | --------------------------------------------------------------------------- |
| `levuche-skills`          | This page: the learning rule and the index                                  |
| `levuche-map`             | Which repo, domain, Worker and service does what, and how they connect      |
| `levuche-brand`           | Name, logo, voice, copy rules, what the owner expects from writing          |
| `levuche-words`           | Everyday words for all text people read, the hard-word list, the CI check   |
| `levuche-design-system`   | Tokens, type sizes, spacing, components, states, icon buttons, layouts      |
| `levuche-release`         | Branches, PRs into dev, releasing dev to main, tags, who merges             |
| `levuche-new-section`     | Every step a new section or setting needs, in all five repos, before done   |
| `levuche-live-check`      | Proving a change works on dev and production before calling it done         |
| `levuche-ui-review`       | Layout check and screenshot review before any change people see ships       |
| `levuche-design-sense`    | Taste for creator pages: directions, type, colour, rhythm, anti-generic     |
| `levuche-sign-in-billing` | Shared sign-in across levuche.com and the app, the $9 add-on, checkout      |
| `buildbase`               | Buildbase SDK and console: environments, clients, add-ons, content, tags    |
| `cloudflare`              | Workers, OpenNext, D1, R2, routes, custom domains, tokens, Access           |
| `github`                  | Actions, rulesets, required checks, Dependabot, PR template, bypass merge   |
| `stripe-checkout`         | Stripe behind Buildbase: Managed Payments, logs, seller name, test buys     |
| `levuche-selling`         | Creators selling: Seller terms, fees, publish gates, /buy, packs, agents    |
| `google-analytics`        | GA4 and Tag Manager through Buildbase Tracking & tags, consent, CSP         |
| `nextjs`                  | Next.js 16 app router on Cloudflare, CSP headers, server/client rules       |
| `testing`                 | Playwright e2e and axe, node and Vitest unit tests, Storybook, what CI runs |

Repo skills (only in their repo; each repo's `CLAUDE.md` lists them):

| Skill                  | Repo      | Use it for                                                     |
| ---------------------- | --------- | -------------------------------------------------------------- |
| `app-editor-dashboard` | `app`     | Overview (dashboard), page editor, publish screen, app layout  |
| `app-sites`            | `app`     | levuche.page Worker, creator page drawing, states, caching     |
| `app-data`             | `app`     | D1 tables, migrations, `siteStore`, pictures in R2, moderation |
| `website-pages`        | `website` | levuche.com pages, Buildbase content, SEO, share images        |
| `ui-blocks`            | `ui`      | Building or changing a creator block, settings, edit-in-place  |
| `kit-package`          | `kit`     | Kit helpers, theme, session cookie, forms, releasing kit       |
| `design-tokens`        | `design`  | Changing tokens, boards, logos and brand files                 |

## Working habits every skill assumes

- Read the skill before the code, and the repo's `docs/` before guessing.
- Before building something, search for one that exists (`grep -ri` the
  name and its synonyms). Asked for a new block or button, test sessions
  found the Quote block and the Copy link button were already there.
- Look at the real thing (the live page, the console, the deploy log)
  before saying how it is. Say when something is inferred.
- Finish the outcome, not the step: merged, released, checked live
  (`levuche-live-check`).
- A new section, component or setting isn't done at the component: its
  words, story, tests, docs, editor entry, agent catalog, help guide and
  levuche.com page are part of it (`levuche-new-section`). Do them or say
  in the pull request what's left, with an issue; nobody should have to
  ask (owner, 7 Dec 2026).
- Work for a module that isn't built yet (selling, until `Levuche/app#340`
  has the owner's go) stays pending: label the issue `pending: <module>`
  and don't build ahead of it.
- Merging into `dev` and releasing to `main` are the owner's. Open the PR,
  get it green, give the link and say exactly what to tick
  (`levuche-release`).
