#!/usr/bin/env python3

"""Fetch a Jira initiative, its epics, their issues and the issues' children.

Usage: fetch_jira.py <ISSUE-KEY> <out.json>

Every call goes through curl against the Jira Cloud REST API, authenticated
with JIRA_API_USER and JIRA_API_TOKEN, as the repository's Jira rule asks.
"""

import json
import os
import subprocess
import sys

BASE = "https://liferay.atlassian.net/rest/api/3"
FIELDS = "summary,description,status,issuetype,parent,assignee,issuelinks,created"


def curl(path, params):
	args = [
		"curl", "--fail", "--get", "--silent",
		"--url", BASE + path,
		"--user", os.environ["JIRA_API_USER"] + ":" + os.environ["JIRA_API_TOKEN"],
	]

	for key, value in params.items():
		args += ["--data-urlencode", key + "=" + value]

	return json.loads(subprocess.check_output(args))


def search(jql):
	issues = []
	token = None

	while True:
		params = {"fields": FIELDS, "jql": jql, "maxResults": "100"}

		if token:
			params["nextPageToken"] = token

		data = curl("/search/jql", params)

		issues += data.get("issues", [])
		token = data.get("nextPageToken")

		if not token or data.get("isLast"):
			return issues


def slim(issue):
	fields = issue["fields"]
	assignee = fields.get("assignee") or {}
	status = fields["status"]

	return {
		"assignee": assignee.get("displayName"),
		"assigneeId": assignee.get("accountId"),
		"avatar": (assignee.get("avatarUrls") or {}).get("48x48"),
		"created": fields.get("created", "")[:10],
		"description": fields.get("description"),
		"key": issue["key"],
		"links": fields.get("issuelinks", []),
		"parent": (fields.get("parent") or {}).get("key"),
		"status": status["name"],
		"statusCategory": status["statusCategory"]["key"],
		"summary": fields["summary"].strip(),
		"type": fields["issuetype"]["name"],
	}


def main():
	key, out = sys.argv[1], sys.argv[2]

	initiative = slim(search("key = " + key)[0])
	epics = [slim(i) for i in search("parent = %s ORDER BY Rank ASC" % key)]

	if not epics:
		sys.exit("No child epics under " + key)

	epic_keys = [e["key"] for e in epics]
	items = [slim(i) for i in search("parent in (%s) ORDER BY Rank ASC" % ",".join(epic_keys))]

	# Issues an epic "demands" without being their parent (for example a POC
	# task linked to the epic) belong on the board too.

	known = set(epic_keys) | {i["key"] for i in items}
	demanded = {}

	for epic in epics:
		for link in epic["links"]:
			if "demand" not in link["type"]["name"].lower():
				continue

			other = link.get("outwardIssue") or link.get("inwardIssue")

			if other and other["key"] not in known:
				demanded[other["key"]] = epic["key"]

	if demanded:
		for issue in search("key in (%s)" % ",".join(demanded)):
			item = slim(issue)
			item["parent"] = demanded[item["key"]]
			items.append(item)

	children = []
	item_keys = [i["key"] for i in items]

	for start in range(0, len(item_keys), 50):
		chunk = item_keys[start:start + 50]
		children += [slim(i) for i in search("parent in (%s) ORDER BY Rank ASC" % ",".join(chunk))]

	with open(out, "w") as f:
		json.dump({"children": children, "epics": epics, "initiative": initiative, "items": items}, f)

	print("%d epics, %d items, %d children -> %s" % (len(epics), len(items), len(children), out))


if __name__ == "__main__":
	main()
