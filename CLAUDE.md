# Claude Code notes for this repo

This repo is the Levuche brand, design tokens, design boards, and the only copy of the shared skills. It is public: never commit secrets, tokens, client or
account ids, emails or anyone's personal data.

## Start here

1. Read the skill `levuche-skills`, then `levuche-map`. If your Skill tool
   doesn't list them (a session started above the repo doesn't see them),
   read `.claude/skills/<name>/SKILL.md` in this repo directly.
2. Read README and `CONTRIBUTING.md`.
3. Load the skills for the job (each one's description says when).

## The rule

Whenever you fix, decide or find out something another session could run
into, **update the matching skill in the same pull request** as the work,
and say so in the PR under What changes. Skills live in
`.claude/skills/<name>/SKILL.md`. The shared skills live only here: the
other repos keep just their own skills and point here, so a shared change
is made here once, in a PR into `main`.

## This repo's own skill

| Skill           | Use it for                                                            |
| --------------- | --------------------------------------------------------------------- |
| `design-tokens` | Changing tokens, boards, logos and brand files, and the shared skills |

Shared skills (used by every Levuche repo): `levuche-skills`, `levuche-map`,
`levuche-brand`, `levuche-words`, `levuche-design-system`, `levuche-release`,
`levuche-new-section`,
`levuche-live-check`, `levuche-ui-review`, `levuche-design-sense`,
`levuche-sign-in-billing`,
`levuche-selling`,
`buildbase`, `cloudflare`, `github`, `stripe-checkout`, `google-analytics`,
`nextjs`, `testing`.

## Before you push

Branch `type/short-name` from `main` (feature, fix, hotfix, chore, docs,
ci). CI only checks the words of the emails and the words check itself (`levuche-words`); follow the PR checklist, open a PR into `main` with the template filled. The
owner merges.
