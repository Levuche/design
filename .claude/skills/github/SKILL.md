---
name: github
description: GitHub as the Levuche repos use it - branch naming, rulesets and required checks, the bypass box, squash vs merge commit, Actions workflows (ci, deploy, preview, storybook, release, dependency-review), Dependabot, CODEOWNERS, PR template, and what an agent can and can't do there. Use before opening, updating or merging a PR, editing a workflow, or reading a failed check.
---

# GitHub

> Shared skill: it lives only in `Levuche/design`. Edit it there (see
> `levuche-skills`).

Official docs: `https://docs.github.com/en/actions` and
`https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets`.
The release flow itself is in `levuche-release`; this skill is the tool.

## The repos

All five are **public** under the `Levuche` org: anything in a commit, PR,
issue or comment is public. No secrets, ids, personal data or customer data.

| Repo      | Default | Flow                               | Workflows                                              |
| --------- | ------- | ---------------------------------- | ------------------------------------------------------ |
| `app`     | `dev`   | work branch → dev → main           | ci, deploy, preview, stop-old-runs, dependency-review  |
| `website` | `dev`   | work branch → dev → main           | ci, deploy, preview, stop-old-runs, dependency-review  |
| `ui`      | `dev`   | work branch → dev → main, then tag | ci, storybook, stop-old-runs, dependency-review        |
| `kit`     | `dev`   | work branch → dev → main, then tag | ci, release (on tag), stop-old-runs, dependency-review |
| `design`  | `main`  | work branch → main (no CI)         | none                                                   |

## Branch names (the Branch rules check)

Into `dev` the head branch must match
`^(feature|fix|hotfix|chore|docs|ci|dependabot)/[a-z0-9._/-]+$`, for example
`fix/sign-in-overlay`. Into `main` only `dev` from the same repo is allowed.
A `claude/...` or other branch fails the required **Branch rules** check;
move the work to a `type/short-name` branch and open a new PR (close the
old one). Start from the current `dev`:
`git switch -c fix/short-name origin/dev`.

## Rulesets (app, website, ui, kit)

- `dev`: PR only, **1 approval**, approvals dismissed on push, **squash**
  merge, linear history, signed commits, required checks: Branch rules,
  Check and build (kit: Check and test), dependency-review, and End-to-end
  tests in the app (the website runs e2e but doesn't require it yet; ui
  also runs Storybook tests). Read the repo's `docs/BRANCHES.md` for the
  current list.
- `main`: PR only, 0 approvals, **merge commit** (never squash, so dev and
  main stay in step), same required checks.
- GitHub never lets the author approve their own PR. PRs opened by agents
  are authored by the account the agent pushes with, so the owner merges
  them as an org admin by ticking **"Merge without waiting for requirements
  to be met (bypass rules)"**. Tell them exactly that.
- The owner merges. An agent merges only when the owner asks it to merge a
  named PR in that conversation. Then the REST call
  `gh api -X PUT repos/Levuche/<repo>/pulls/<n>/merge -f merge_method=squash`
  (`merge` for a release PR into `main`) works: app#467 went into `dev`
  that way on 6 Dec 2026, on the owner's ask. Without that ask, or if the
  call is refused, don't retry or look for another route; tell the owner
  what to press.
- Merging a release PR used to delete `dev` (auto-delete head branches).
  If `dev` is gone after a release, recreate it from `main`.

## When CI runs (app, website, ui, kit)

Each change is tested once before merge and once after it, never twice at
the same time (since December 2026; before, every push to a work branch ran
CI a second time beside its pull request).

- A pull request into `dev` or `main` runs the whole `ci.yml`, end-to-end
  tests included. This run gives the required checks. A new push to the pull
  request cancels its older run.
- A merge into `dev` or `main` runs the whole suite once more, on the merged
  code. One run per branch: a newer merge cancels the older one's tests
  (concurrency group `ci-<ref>`), since the newest commit holds everything
  before it. So a cancelled run on `dev` is normal after merges close
  together, and a failure there can come from any of them. In the app, a push
  to a `docs/` branch also runs the end-to-end tests (not Check and build) to
  make the guide pictures.
- A push to any other branch runs nothing until it has a pull request. To
  test a branch without one, use Actions > CI > Run workflow.
- Deploys need CI: on a push, `deploy.yml` (app, website) and `storybook.yml`
  (ui, dev only) call `ci.yml` as their first job, **CI**, and deploy when it
  passes. So a merge shows as one run, **Deploy to Cloudflare** (or
  Storybook), with the tests inside it as "CI / End-to-end tests" and so on;
  `ci.yml` has no run of its own for that push. Look there, not under CI, for
  whether `dev` is green. After a failure, "Re-run failed jobs" on that run
  tests again, then deploys. Before December 2026 a **Wait for CI** job held
  a machine for up to 70 minutes per merge and dev stopped updating.
- A deploy that has begun is never cancelled (it may be applying
  migrations). The next one waits, and only the newest waits. Never put a
  deploy job in a group with `cancel-in-progress: true`, and never move the
  deploy to `workflow_run`: that runs as `dev`, and the `production`
  environment only takes `main`.
- `stop-old-runs.yml` (app, website, ui, kit, the same file in each)
  cancels a branch's waiting and running runs when the branch is deleted, and
  a pull request's when it is merged or closed. GitHub reads it from the
  default branch, `dev`. A run started by hand that has begun is left to
  finish, unless it is CI.
- Never use `pull_request_target`: GitHub blocks it in public repositories
  since December 2026, and the run ends as "startup failure" with no log.
- When any job further up was skipped, a plain `needs` skips the job too.
  Give it `if: !cancelled() && needs.<job>.result == 'success'`.
- A release PR (`dev` into `main`) is tested as a pull request, then again on
  `main` after the merge, before production deploys.
- Dependabot PRs are tested by their pull request only.
- In the app (since app PR #1232), a push to `dev` or `main` whose git tree
  is exactly what its pull request's CI run passed on (the base didn't move
  before the merge) isn't tested again: its first job, **Already tested**,
  finds the artifact `ci-passed-<tree>` that the pull request run left
  ("Remember the tested code", same-repo pull requests only), the other
  jobs are skipped, the run passes in about a minute and the deploy starts
  at once. Any other merged commit runs the whole suite.
- App CI runs side by side (app PR #1232): Lint and types, Unit and
  database tests and Build, gated by a job still named **Check and build**;
  six end-to-end parts (`End-to-end tests (part n of 6)`, Playwright
  `--shard`), gated by a job still named **End-to-end tests**, which also
  merges the parts' blob reports into `e2e-report` when a test failed and
  the parts' pictures into `help-pictures`. Keep the gate names when
  changing jobs: the rulesets require them.
- Required checks are matched by job name, so renaming a job (Branch rules,
  Check and build, Check and test, End-to-end tests, Storybook tests) breaks
  the ruleset until it is updated.

## Opening a PR

1. Fill the repo's `.github/pull_request_template.md`: **What changes**
   with Before/After, `Closes #n`, How to check it, the checklist.
2. Mention skill updates under What changes.
3. Subscribe to the PR's activity so CI results and reviews reach you; don't
   poll.
4. When a PR into `dev` is green, give the owner the link and say: tick the
   bypass box and merge (squash). For a release PR, say: merge with a merge
   commit and the bypass box.

## Reading failures

- Branch rules: the branch name (above).
- Check and build: `npm run check` (lint, Prettier, typecheck, unit tests in
  kit) then the build. Prettier also checks Markdown, including skills.
- End-to-end: Playwright on desktop and phone projects. Read the job log
  (the app uploads no report or trace artifacts); reproduce with
  `npm run e2e:build && npm run e2e` (see `testing`).
- dependency-review: a new dependency with a known vulnerability or a
  disallowed licence.
- A green PR can still break `dev` when two PRs merge together (app once
  had a duplicate import after #51 and #52). After merging a batch, check
  the dev deploy run.

## Dependabot

Weekly grouped updates into `dev`. The owner holds them during a launch;
some majors are ignored on purpose (eslint 10, TypeScript 7, Node types
above 22, in app's and website's `dependabot.yml`; app#133). Merge them after checking the preview.
A Dependabot PR with a broken lock fails every check in seconds at
`npm ci`; `testing` says how to redo it. Once `dev` has the same bump (the
`fix/` PR that replaces it is merged), Dependabot closes its own PR within
minutes, so there is nothing to close by hand (website #76 to #78 after
#92 to #94).

## What an agent can use

- The GitHub MCP tools for PRs, files, branches, workflow runs and logs.
- `gh api -X GET search/...` for search, and `gh api` REST reads where the
  MCP tools fall short: open issues
  (`repos/Levuche/<repo>/issues?state=open&per_page=100`), `compare/main...dev`,
  `commits/<sha>/check-runs`, and run or job logs under `actions/`.
  GraphQL is blocked here, so `gh pr list` and `gh issue list` fail.
- Never force-push or rewrite someone else's branch; never skip or disable a
  test to get green; never push empty commits to retrigger CI.
- Settings (rulesets, environments, secrets, variables) are the owner's
  unless they ask; environments: `development` deploys only from `dev`,
  `production` only from `main`.

## When you learn something

Add it here in the same PR, under Pitfalls if it is a trap (see
`levuche-skills`).
