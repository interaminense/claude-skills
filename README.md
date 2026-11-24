# Claude Skills

Personal [Claude Code](https://docs.claude.com/en/docs/claude-code) skills.

## Skills

| Skill | What it does |
| --- | --- |
| [generate-initiative-board](generate-initiative-board/SKILL.md) | Builds a board artifact from a Jira initiative: one box per epic, a card per issue with status, assignee photo, tasks and dependency arrows, and a progress bar per epic. Ask Claude Code to sync the board with Jira to refresh it. |

## Install

Clone the repository and link the skills you want into `~/.claude/skills`:

```bash
git clone https://github.com/interaminense/claude-skills.git ~/claude-skills

ln -s ~/claude-skills/generate-initiative-board ~/.claude/skills/generate-initiative-board
```

Start a new Claude Code session; the skill shows up in the skill list. Run `git pull` in the clone to update.

## Requirements

### generate-initiative-board

- Claude Code with `python3` and `curl`.
- `JIRA_API_USER` and `JIRA_API_TOKEN` set in the environment, with an Atlassian API token of your own. The token is only used by `curl` on your machine and never goes into the generated page.
- Access to claude.ai artifacts: the board is published as an artifact in your account.
- The Jira site is `liferay.atlassian.net`. For another site, change `BASE` in `generate-initiative-board/scripts/fetch_jira.py`.
