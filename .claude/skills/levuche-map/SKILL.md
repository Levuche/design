---
name: levuche-map
description: Map of the whole Levuche product - what each of the five repos does, which address and Worker it serves, how they depend on each other, what is Buildbase's and what is ours, where the plan and milestones live, and which skill to read next. Use first when you start any Levuche task or don't know which repo or file a change belongs in.
---

# Levuche map

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Levuche turns a creator's link in bio into a page (and later a shop) at
`<handle>.levuche.page`. One page costs a $9 one-time add-on.

## The five repos (all public, org `Levuche`)

| Repo      | What it is                                                                                                                         | Serves                                                                                       | Default |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | ------- |
| `website` | levuche.com marketing site: home, pricing, blog, docs, legal, contact                                                              | `levuche.com`, `dev.levuche.com`                                                             | `dev`   |
| `app`     | the creator app: sites list, overview (dashboard), page editor, publish, staff; plus the `sites/` Worker                           | `app.levuche.com`, `app-dev.levuche.com`; `*.levuche.page`, `sites-dev.levuche.com/<handle>` | `dev`   |
| `ui`      | `@levuche/ui`: creator page blocks, `--site-*` tokens, editor-in-place (`EditMode`, `BlockFrame`), Storybook                       | `storybook.levuche.com`                                                                      | `dev`   |
| `kit`     | `@levuche/kit`: product theme `--lv-*`, `cn`, Buildbase config, shared session cookie, form forwarding, referral, tracking helpers | nothing (a package)                                                                          | `dev`   |
| `design`  | brand, logos, tokens source, design boards, and the shared skills                                                                  | nothing                                                                                      | `main`  |

Dependencies: `app` and `website` install `kit` and `ui` from **git tags**
(`github:Levuche/ui#vX.Y.Z`). Both packages ship TypeScript source, so the
apps list them in `transpilePackages` and add an `@source` line so Tailwind
sees block classes. Change a block or the theme in `ui`/`kit`, never in an
app or `node_modules`.

Known drift (check before relying on it): the app pinned `@levuche/ui#dev`
from app#74 (app#77 shipped that to production on 2026-11-29). ui v0.6.0
was tagged on 2026-11-29 and app#83 moved the app's `dev` to
`ui#v0.6.0`; app#84 releases it. The website is on `ui#v0.2.0`, and
website#108 moves its `dev` to `ui#v0.7.1`; both on `kit#v0.2.0`. Read the
real pin with
`git show origin/dev:package.json | grep levuche`.

## What a creator can do today (R1, checked in code 2026-11-29)

- Sign up or sign in once for levuche.com and the app (one shared
  cookie); sign out in the app (levuche.com has no Sign out yet, app#15).
- Pay the $9 add-on before a page goes live.
- Claim a handle (reserved names refused) and start from a ready-made page.
- Overview: the page's status, Edit, Publish and Copy link.
- Editor: edit blocks in place; pictures up to 5 MB, kept in R2.
- Publish, see versions, roll back, share a private preview link.
- Take the page offline. Visitors can report a page; staff can pause it.
- levuche.com: home, pricing, blog, docs, legal, contact form, web
  analytics and Buildbase's cookie banner.

What comes next is in the milestones (R2 Polish, R3 More pages) and the
plan issues below. Update this list when a feature ships.

## Buildbase vs ours

Buildbase (`buildbase` skill) gives sign-in, accounts, workspaces (one
workspace = one creator site), members and roles, billing (Stripe), content
(the website's copy, blog, docs, legal), forms, tracking tags, the cookie
banner and web analytics. **Use it before writing our own.**

Ours: the landing page, the site overview, the page editor, publish and
versions, levuche.page rendering, handles, reports and moderation, and
later inbox, short links and custom domains.

## Where to start a task

1. Read the issue and its milestone. Plan: `Levuche/app#45` (release plan)
   and `#36` (app plan). Milestones R1 Launch → R2 Polish → R3 More pages
   and stats → R4 Selling and extras. Finish R1 first; no new features into
   a release under way. Selling itself is planned in the milestone "Selling
   on creator pages" (tracking issue `Levuche/app#183`). Website launch checklist: `Levuche/website#83`.
2. Read the repo's `CLAUDE.md`, README "Start here", then its `docs/`
   (app: AUTH, BRANCHES, DATABASE, DEPLOY, SITES; website: BUILDBASE,
   BRANCHES, DEPLOY, TESTING; kit: RELEASING).
3. Read the skills for the job (table below). Project notes from earlier
   work may be in `/mnt/project-files` (task notes, status, owner steps);
   treat them as claims to check.

| Job                                                  | Skill                                                                   |
| ---------------------------------------------------- | ----------------------------------------------------------------------- |
| Anything people see (copy, logo, look)               | `levuche-brand`, `levuche-design-system`                                |
| Any words people read, or a failed words check       | `levuche-words`                                                         |
| Dashboard / editor screens                           | app `app-editor-dashboard`                                              |
| Creator pages on levuche.page                        | app `app-sites`, ui `ui-blocks`                                         |
| A new section, component or setting, anywhere        | `levuche-new-section`, then ui `ui-blocks`                              |
| A new or changed example page (levuche.com/examples) | `levuche-new-section` "Example pages": ui first, then app, then website |
| Database, migrations, uploads, moderation            | app `app-data`                                                          |
| Sign-in, accounts, buying the add-on                 | `levuche-sign-in-billing`, `buildbase`, `stripe-checkout`               |
| Creators selling, fees, seller terms, packs          | `levuche-selling` (with `buildbase`, `stripe-checkout`)                 |
| Tags, analytics, cookie banner, CSP hosts            | `google-analytics`                                                      |
| Workers, domains, D1, R2, secrets                    | `cloudflare`                                                            |
| Branches, PRs, checks, merging                       | `github`, `levuche-release`                                             |
| Proving it works on the real site                    | `levuche-live-check`                                                    |
| Checking a change looks right before it ships        | `levuche-ui-review`                                                     |
| Next.js and OpenNext specifics                       | `nextjs`                                                                |
| Tests (Playwright, axe, node test, Storybook)        | `testing`                                                               |
| Website pages, content, SEO                          | website `website-pages`                                                 |
| Kit helpers and releases                             | kit `kit-package`                                                       |
| Token or brand asset changes                         | design `design-tokens`                                                  |

## Who does what

- Agents: code, docs, PRs, reading logs and consoles they're connected to.
- The owner only: merging (with the bypass box), GitHub settings and
  secrets, Cloudflare dashboard (DNS, tokens, Access, R2 card), Worker
  secrets, Buildbase console changes in production, Stripe live settings,
  real purchases. Say exactly what to click when you need one of these.

## When you learn something

If the map is wrong (a repo moved, a pin changed, a new Worker), fix it here
in the same PR (see `levuche-skills`).
