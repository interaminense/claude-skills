---
name: generate-initiative-board
description: Build or sync an initiative board artifact (epics, stories, spikes, tasks, subtasks, assignee photos, statuses, progress bars and dependency arrows) from a Jira initiative. Use when the user gives a Jira initiative link or key (for example https://liferay.atlassian.net/browse/LPD-XXX) and asks for its board, roadmap, epic view or artifact, or gives the link of a board it built and asks to sync, refresh or update it with Jira.
---

# Generate Initiative Board

Turns one Jira initiative into a single page: one box per child epic, one card per issue of the epic, the issue's tasks inside the card, and arrows for the "Depends" links. Jira is only read, never written.

## Quick Start

```bash
SKILL=~/.claude/skills/generate-initiative-board
WORK=<scratchpad>/initiative-board-<KEY>

mkdir -p "${WORK}"

python3 "${SKILL}/scripts/fetch_jira.py" <KEY> "${WORK}/data.json"
python3 "${SKILL}/scripts/build_board.py" "${WORK}/data.json" "${WORK}/board.html"
```

Then publish `${WORK}/board.html` with the Artifact tool (see Publish).

Typical requests: "build the board for https://liferay.atlassian.net/browse/LPD-XXX" (new board) or "sync this board with Jira: https://claude.ai/artifact/<id>" (sync).

## Workflow

1. **Get the key.** Take the issue key from the link (`/browse/<KEY>`, or `selectedIssue=<KEY>`). It must be the initiative: its children are the epics. If the key is an epic, tell the user and ask for the initiative.

1. **Fetch.** `fetch_jira.py` reads, with curl and `${JIRA_API_USER}`/`${JIRA_API_TOKEN}` as the Jira rule asks:
	- the initiative (title and description become the page header);
	- its child epics, in Jira rank order;
	- the issues of each epic, plus issues an epic links with a "Demand" link (for example a POC task);
	- the children of those issues (technical tasks, subtasks).

1. **Build.** `build_board.py` writes the page from `assets/board.css` and `assets/board.js`:
	- a card per issue: key, type badge (Spike, Task), status, Timebox from the description, assignee photo and name;
	- card tasks from the description's "Tasks" list; each task opens a modal with the text under the heading of the same name;
	- the issue's children as tasks too, with key, status, assignee and the first paragraphs of the description;
	- closed issues at 50% opacity and last in their epic; a spinner next to issues in an "In Progress" status category;
	- a progress bar per epic (closed and in progress, out of the epic's cards);
	- "Depends on" and "Unlocks" lines on each card from the "Depends" links between cards on the board, and their arrows when the reader hovers or clicks a card (always on, no toggle; Esc clears);
	- a header with the initiative title, the first paragraph of its description, a one-line warning with the sync date, how many days ago it was (red after 7 days) and how to refresh, and one legend row with the issue types and the two arrow colors.

1. **Check.** Read the script's summary line. Zero epics, zero cards or zero avatars usually means a wrong key or missing credentials, not an empty initiative.

1. **Publish.** See below.

1. **Report.** Give the link, the counts per epic (from the progress labels) and anything odd: issues with no epic, an epic with no issues, dependencies to issues outside the board (they are dropped).

## Publish

- **New board:** call the Artifact tool with `action: "quickstart"` and `intent: "other"` first, then publish `board.html` with `icon: "board"` and a one-sentence description naming the initiative.
- **Sync an existing board** (the user gives its claude.ai link, or asks to sync or refresh a board): the page is generated only, so a sync is a rebuild. Read the board with `action: "read"`, `url` and `path: "index.html"` to get the initiative key from `data-initiative` on `#sync-warn` (or the Jira links on the page), run Fetch and Build again, and publish to the same `url`. When a plain read is required before publishing, read the `url` without `path` too.
- In the same conversation, publish again from the same file path to keep the URL.

## Rules

- Never put a Jira token or any credential in the page: everyone who opens the link can read the page source.
- Download avatars without credentials. They are public URLs; sending the Jira token there leaks it.
- Write the page in English, whatever the language of the conversation.
- Do not change Jira. To change the plan, the user edits Jira and asks for a refresh.

## Files

- `scripts/fetch_jira.py`: Jira REST calls, writes `data.json`.
- `scripts/build_board.py`: turns `data.json` into the page.
- `assets/board.css`, `assets/board.js`: styles, the task modal and the dependency arrows (`DEPS` and `LABEL` are injected at build time).
