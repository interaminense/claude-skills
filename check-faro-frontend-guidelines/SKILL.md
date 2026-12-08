---
name: check-faro-frontend-guidelines
description: Checks osb-faro-web code against the rules in the liferay-ac/faro-frontend-guidelines repository, always read fresh from its remote main. Works in two modes. On a branch still in development, it reports the violations and fixes the ones the user picks. On someone else's pull request, it lets the user apply each fix with a commit and push, or ask the author for the change with inline review comments. Use when the user runs /check-faro-frontend-guidelines, asks to check Faro or osb-faro-web code or a PR against the frontend guidelines or rules, or wants a guidelines check before opening a PR.
argument-hint: "[PR URL or number]"
---

# Check Faro Frontend Guidelines

Talk to the user in their language. Write everything posted to GitHub in English.

## 1. Load the rules (every run)

```bash
<skill-dir>/scripts/fetch_rules.sh <scratchpad>/faro-guidelines
```

It reads the remote `main` (the source of truth). It also fast-forwards the local clone (`FFG_CLONE`) when that clone is behind, on `main` and clean. Otherwise it leaves the clone alone and prints why: pass that line on to the user. Read `INDEX.tsv`, then read every rule file in full.

| `status` | Treatment |
| --- | --- |
| `accepted` | Enforced. Can block. |
| `proposed` | A suggestion only. Label it "rule still proposed", never block on it. |
| `rejected` | Ignored. |

When there are no `accepted` or `proposed` rules, say so and stop.

## 2. Pick the mode

1. An argument that is a PR URL, `#N` or a number means **review mode**. For a bare number, use `liferay-ac/liferay-portal` unless the context points to another repo.
2. No argument: look for an open PR for the current branch (`gh pr list --head <branch> --state open --json number,url,author`) in `liferay-ac/liferay-portal` and in the `origin` remote's repo.
   - No PR, or a PR by the current user (`gh api user --jq .login`), means **dev mode**.
   - A PR by someone else means **review mode** on that PR.
3. When it is still unclear, ask.

## 3. Collect the diff

- **Dev mode.** The base is `git merge-base HEAD liferay-ac/master`, or `upstream/master` when there is no `liferay-ac` remote. The scope is `git diff <base>` (commits plus uncommitted changes), plus untracked files from `git ls-files --others --exclude-standard`.
- **Review mode.** `gh pr diff <N> --repo <owner/repo>` and `gh pr view <N> --json headRefName,headRepository,headRepositoryOwner,maintainerCanModify,title,author`.

Keep only paths under `osb-faro-web/`. If none are left, say so and stop.

## 4. Find the violations

For each rule, check only what the diff **adds or changes**: added or modified lines, new files and directories, renames.

- Follow each rule's `## Description` and its `### ✅ Good` and `### 🚫 Bad` examples.
- Treat `### What is left alone` as explicit exceptions.
- Do not flag a point the rule lists under `## Open questions`.
- Do not report a violation that already existed in a touched file. List it in a short "pre-existing, out of scope" footer instead.

Number every violation. For each one, give: the rule id and status, `path:line`, one sentence on what is wrong, and the concrete fix. When the fix reaches beyond the diff (for example, renaming a directory changes every import of it), mark it **wide fix** and say how far it reaches.

## 5a. Dev mode: report, then fix the picked items

Show the list and ask which items to fix (for example `1, 3`, `all`, `none`). Apply only those. Apply a **wide fix** only when the user names that item. Leave the changes in the working tree: **never commit**, because the user arranges their own commits. End with `git diff --stat` and the items that were not fixed.

## 5b. Review mode: apply, ask or ignore each item

Show the list and ask what to do with each item: `apply`, `ask` or `ignore` (`all apply` and `all ask` are shortcuts). Then follow [REFERENCE.md](REFERENCE.md):

- **apply** items: a worktree on the PR branch, the fixes, one commit, a diff for the user to approve, then a push to the author's branch.
- **ask** items: one GitHub review with inline comments. The user picks which comments to post.

Never push or post until the user approves what will go out.
