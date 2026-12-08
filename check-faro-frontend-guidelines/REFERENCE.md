# Review Mode Details

## Apply items

1. **Worktree.** Take the ticket from the PR title or branch (for example `LPD-XXX`). Follow the user's worktree convention when they have one; otherwise use `.claude/worktrees/worktree-<TICKET>`. Check out the PR head:

	```bash
	git fetch https://github.com/<headOwner>/<headRepo>.git <headRefName>
	git worktree add <path> FETCH_HEAD
	```

1. **Fix.** Apply only the items marked `apply`. A **wide fix** goes in only if the user names it.

1. **Commit.** Follow the repository's commit rules and the user's commit conventions: formatter first, signing, title-only, and so on. The default title is `<TICKET> Apply faro frontend guidelines`. Make one commit.

1. **Approve.** Show `git show --stat HEAD` and the diff. Wait for the user's OK.

1. **Push** to the author's branch:

	```bash
	git push https://github.com/<headOwner>/<headRepo>.git HEAD:<headRefName>
	```

	When the push is refused (`maintainerCanModify` is false, or there is no write access), push to a branch on the user's fork instead. Then open a PR whose base is the author's branch (`gh pr create --repo <headOwner>/<headRepo> --base <headRefName>`), and tell the user that is what happened.

## Ask items

1. **Draft one comment per item**, anchored to a line the PR diff adds or changes (`side: RIGHT`). Each comment:

	- opens with a bold one-line summary;
	- says in one or two plain sentences what to change and why, in the tone of a colleague;
	- adds a GitHub `suggestion` block when the fix fits in the anchored lines;
	- links the rule: `https://github.com/liferay-ac/faro-frontend-guidelines/blob/main/rules/<id>.md`;
	- starts with `**Non-blocking** (rule still proposed):` when the rule is `proposed`.

	When a violation has no line to anchor to (for example, a directory name), put it in the review body.

1. **Let the user pick.** Number the drafts, show them, and post only the ones the user picks.

1. **Pick the event.** Use `REQUEST_CHANGES` when at least one posted comment comes from an `accepted` rule. Otherwise use `COMMENT`.

1. **Post one review:**

	```bash
	gh api repos/<owner>/<repo>/pulls/<N>/reviews --method POST --input review.json
	```

	The shape of `review.json` is `{"event": "...", "body": "...", "comments": [{"path": "...", "line": 12, "side": "RIGHT", "body": "..."}]}`. Write it to the scratchpad. The `body` names how many items came from accepted rules and how many from proposed rules.

1. **Report** the review URL. When there were also apply items, report the pushed commit too.
