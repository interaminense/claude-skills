# Claude Skills

Personal [Claude Code](https://docs.claude.com/en/docs/claude-code) skills.

## Skills

| Skill | What it does |
| --- | --- |
| [generate-initiative-board](generate-initiative-board/SKILL.md) | Builds a board artifact from a Jira initiative: one box per epic, a card per issue with status, assignee photo, tasks and dependency arrows, and a progress bar per epic. Ask Claude Code to sync the board with Jira to refresh it. |
| [check-faro-frontend-guidelines](check-faro-frontend-guidelines/SKILL.md) | Checks osb-faro-web code against the rules in [faro-frontend-guidelines](https://github.com/liferay-ac/faro-frontend-guidelines), always read fresh from its remote `main`. On a branch in development it reports the violations and fixes the ones you pick. On someone else's pull request, for each violation you either apply the fix (commit and push to the PR branch) or ask the author for it (an inline review comment). Proposed rules are only suggestions and never block. |

## Install

Clone the repository and link the skills you want into `~/.claude/skills`:

```bash
git clone https://github.com/interaminense/claude-skills.git ~/claude-skills

ln -s ~/claude-skills/generate-initiative-board ~/.claude/skills/generate-initiative-board
ln -s ~/claude-skills/check-faro-frontend-guidelines ~/.claude/skills/check-faro-frontend-guidelines
```

Start a new Claude Code session; the skill shows up in the skill list. Run `git pull` in the clone to update.

## Requirements

### generate-initiative-board

- Claude Code with `python3` and `curl`.
- `JIRA_API_USER` and `JIRA_API_TOKEN` set in the environment, with an Atlassian API token of your own. The token is only used by `curl` on your machine and never goes into the generated page.
- Access to claude.ai artifacts: the board is published as an artifact in your account.
- The Jira site is `liferay.atlassian.net`. For another site, change `BASE` in `generate-initiative-board/scripts/fetch_jira.py`.

### check-faro-frontend-guidelines

- Claude Code with `gh` signed in, `git` and `bash`.
- Read access to `liferay-ac/faro-frontend-guidelines` (public) and to the pull requests you review. Pushing fixes needs write access to the PR branch; without it, the skill opens a PR against that branch instead.
- Optional: a local clone of the guidelines repo. The skill fast-forwards it when it is behind, on `main` and clean. It looks in `~/dev/projects/faro-frontend-guidelines`; set `FFG_CLONE` to use another path.
