#!/usr/bin/env python3

"""Build the epic board page from the JSON that fetch_jira.py wrote.

Usage: build_board.py <data.json> <out.html>

Avatars are downloaded from their public URLs WITHOUT credentials and embedded
as data URIs, because the artifact sandbox blocks external images.
"""

import base64
import datetime
import html
import json
import os
import re
import subprocess
import sys

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
BROWSE = "https://liferay.atlassian.net/browse/"
SPIN = '<span class="spin" role="img" aria-label="In progress" title="In progress"></span>'

E = html.escape


def adf_blocks(node, out=None):
	"""Flatten an ADF document into (kind, text) blocks: h, p or li."""

	if out is None:
		out = []

	if not isinstance(node, dict):
		return out

	kind = node.get("type")

	if kind == "table":
		return out

	if kind in ("heading", "paragraph"):
		text = adf_text(node).strip()

		if text:
			out.append(("h" if kind == "heading" else "p", text))

		return out

	if kind == "listItem":
		text = adf_text(node).strip()

		if text:
			out.append(("li", text))

		return out

	for child in node.get("content", []):
		adf_blocks(child, out)

	return out


def adf_text(node):
	if node.get("type") == "text":
		return node.get("text", "")

	if node.get("type") == "hardBreak":
		return " "

	return "".join(adf_text(c) for c in node.get("content", []))


def section(blocks, title):
	"""Blocks under a heading (or a paragraph used as one) named title."""

	collecting = False
	body = []

	for kind, text in blocks:
		if text.strip().rstrip(":").lower() == title.lower():
			collecting = True
			continue

		if collecting:
			if kind == "h":
				break

			body.append((kind, text))

	return body


def first_paragraphs(blocks, limit=600):
	"""Leading prose of a description: skip label lines, stop at the next heading."""

	text = []

	for kind, value in blocks:
		label = len(value.split()) <= 3 and not value.endswith(".")

		if kind == "h" or label or kind == "li":
			if text:
				break

			continue

		text.append(value)

		if sum(len(t) for t in text) > limit:
			break

	return text


def avatar_uri(url):
	try:
		data = subprocess.check_output(["curl", "--fail", "--location", "--silent", "--url", url])
	except subprocess.CalledProcessError:
		return None

	return "data:image/png;base64," + base64.b64encode(data).decode()


def dependencies(item, keys):
	deps = []

	for link in item["links"]:
		if link["type"]["name"].lower() != "depends":
			continue

		for side in ("inwardIssue", "outwardIssue"):
			label = link["type"]["inward" if side == "inwardIssue" else "outward"].lower()

			if side in link and label.startswith("depends") and link[side]["key"] in keys:
				deps.append(link[side]["key"])

	return deps


def main():
	data = json.load(open(sys.argv[1]))
	out = sys.argv[2]

	initiative, epics, items, children = data["initiative"], data["epics"], data["items"], data["children"]
	keys = {i["key"] for i in items}

	avatars = {}

	for issue in items + children:
		if issue["assigneeId"] and issue["assigneeId"] not in avatars:
			avatars[issue["assigneeId"]] = ("av-%d" % len(avatars), avatar_uri(issue["avatar"]) if issue["avatar"] else None)

	def assignee(issue):
		if not issue["assigneeId"]:
			return '<p class="assignee"><span class="av none" aria-hidden="true"></span><span>Unassigned</span></p>'

		return '<p class="assignee"><span class="av %s" aria-hidden="true"></span><span>%s</span></p>' % (avatars[issue["assigneeId"]][0], E(issue["assignee"]))

	def link(key):
		return '<a class="jira-key" href="%s%s" target="_blank" rel="noopener">%s</a>' % (BROWSE, key, key)

	templates = []
	deps_map = {}
	labels = {}
	number = 0
	sections = []

	for epic_index, epic in enumerate(epics, 1):
		epic_items = [i for i in items if i["parent"] == epic["key"]]
		epic_items.sort(key=lambda i: i["statusCategory"] == "done")

		cards = []
		done = sum(i["statusCategory"] == "done" for i in epic_items)
		active = sum(i["statusCategory"] == "indeterminate" for i in epic_items)

		for item in epic_items:
			number += 1
			blocks = adf_blocks(item["description"] or {})
			closed = item["statusCategory"] == "done"

			classes = ["story"]
			badge = ""

			if item["type"].lower() == "spike":
				classes.append("spike")
				badge = '<span class="badge-spike">Spike</span>'
			elif "task" in item["type"].lower():
				classes.append("jtask")
				badge = '<span class="badge-task">Task</span>'

			if closed:
				classes.append("closed")

			status = item["status"]
			timebox = re.search(r"Timebox:\s*(\d+(?:[.,]\d+)?\s*(?:hours?|days?|weeks?|sprints?))", " ".join(t for _, t in blocks), re.I)

			if timebox:
				status += " · Timebox: " + timebox.group(1).strip()

			subs = []

			for n, (_, title) in enumerate(section(blocks, "Tasks")):
				tid = "%s-t%d" % (item["key"], n)
				body = section(blocks, title)
				body_html = "".join("<p>%s</p>" % E(t) for _, t in body) or "<p>Listed in the tasks of %s.</p>" % link(item["key"])
				subs.append('<li class="sub" data-task="%s" role="button" tabindex="0"><p class="sub-title">%s</p></li>' % (tid, E(title)))
				templates.append('<template id="task-%s"><h3>%s</h3><div class="m-body">%s</div></template>' % (tid, E(title), body_html))

			for child in [c for c in children if c["parent"] == item["key"]]:
				tid = "child-" + child["key"]
				child_closed = child["statusCategory"] == "done"
				title = re.sub(r"^(Technical Task|Subtask)\s*\|\s*", "", child["summary"])
				spin = " " + SPIN if child["statusCategory"] == "indeterminate" else ""
				text = first_paragraphs(adf_blocks(child["description"] or {})) or ["It has no description yet."]
				who = child["assignee"] or "nobody"
				subs.append('<li class="sub%s" data-task="%s" role="button" tabindex="0"><p class="sub-title">%s <em>(%s)</em>%s</p></li>' % (" closed" if child_closed else "", tid, E(title), child["key"], spin))
				templates.append('<template id="task-%s"><h3>%s</h3><div class="m-body"><p>%s %s (%s, assigned to %s, created %s).</p>%s</div></template>' % (tid, E(title), E(child["type"]), link(child["key"]), E(child["status"]), E(who), child["created"], "".join("<p>%s</p>" % E(t) for t in text)))

			subs_html = '<ul class="subs">%s</ul>' % "".join(subs) if subs else '<p class="no-subs">No tasks listed in Jira.</p>'
			spin = SPIN if item["statusCategory"] == "indeterminate" else ""

			cards.append(
				'<article class="%s" id="s-%s" data-sid="%s" data-order="%d" tabindex="0">'
				'<header class="story-top"><span class="st-left"><span class="ord">#%d</span>%s%s%s</span><span class="status">%s</span></header>'
				'%s<h3>%s</h3>%s</article>' % (" ".join(classes), item["key"], item["key"], number, number, link(item["key"]), spin, badge, E(status), assignee(item), E(item["summary"]), subs_html))

			deps = dependencies(item, keys)

			if deps:
				deps_map[item["key"]] = deps

			labels[item["key"]] = item["summary"] if len(item["summary"]) <= 48 else item["summary"][:45] + "..."

		total = len(epic_items)
		pd = round(done * 100 / total) if total else 0
		pa = round(active * 100 / total) if total else 0
		intro = first_paragraphs(adf_blocks(epic["description"] or {})) or ["No description in Jira."]

		sections.append(
			'<section class="epic" id="epic-E%d"><header class="epic-top"><span class="epic-tag">Epic</span>%s<span class="iter">%s</span></header>'
			'<h2>%d. %s</h2><p class="epic-intro">%s</p>'
			'<div class="epic-progress" role="group" aria-label="Epic progress"><div class="ep-bar" role="progressbar" aria-valuemin="0" aria-valuemax="%d" aria-valuenow="%d" aria-label="Closed tickets"><span class="ep-done" style="width:%d%%"></span><span class="ep-active" style="width:%d%%"></span></div>'
			'<p class="ep-label"><strong>%d%%</strong> · %d of %d closed · %d in progress</p></div>'
			'<div class="stories">%s</div></section>' % (epic_index, link(epic["key"]), E(epic["status"]), epic_index, E(epic["summary"]), " ".join(E(t) for t in intro), total, done, pd, pa, pd, done, total, active, "".join(cards)))

	css = open(os.path.join(ASSETS, "board.css")).read()
	css += "".join(".%s { background-image:url(%s); }\n" % (cls, uri) for cls, uri in avatars.values() if uri)

	js = open(os.path.join(ASSETS, "board.js")).read()
	js = js.replace("/*__DEPS__*/{}", json.dumps(deps_map)).replace("/*__LABEL__*/{}", json.dumps(labels))

	lead = first_paragraphs(adf_blocks(initiative["description"] or {}), 900) or [initiative["summary"]]
	today = datetime.date.today().isoformat()

	page = """<meta charset="utf-8">
<title>%(title)s</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
%(css)s</style>
<div class="wrap">
	<header>
		<h1>%(title)s</h1>
		<p class="lead">%(lead)s</p>
		<div class="sync-warn" id="sync-warn" role="note" data-initiative="%(key)s" data-synced="%(today)s">
			<p><strong>Jira snapshot from %(today)s<span id="sync-age"></span>.</strong> To refresh, ask Claude Code to sync this board with Jira.</p>
		</div>
		<div class="legend"><span class="lg e">Epic</span><span class="lg s">Story</span><span class="lg sp">Spike</span><span class="lg tt">Technical task</span><span class="lg t">Subtask</span><span class="lg c">Closed</span><span class="lg-sep" aria-hidden="true"></span><span class="deps-key"><i style="background:#2563eb"></i>depends on</span><span class="deps-key"><i style="background:#ea580c"></i>unlocks</span></div>
	</header>
	%(sections)s
</div>
%(templates)s
<dialog id="modal" aria-labelledby="m-title">
	<div class="m-head"><div id="m-title"></div><button type="button" class="m-close" aria-label="Close">&times;</button></div>
	<div class="m-content" id="m-content"></div>
</dialog>
<script>
%(js)s</script>
""" % {
		"css": css,
		"js": js,
		"key": initiative["key"],
		"lead": " ".join(E(t) for t in lead),
		"sections": "\n\t".join(sections),
		"templates": "\n".join(templates),
		"title": E(initiative["summary"]),
		"today": today,
	}

	open(out, "w", encoding="utf-8").write(page)

	print("%d epics, %d cards, %d dependencies, %d avatars -> %s (%d bytes)" % (len(epics), number, sum(len(v) for v in deps_map.values()), len(avatars), out, len(page)))


if __name__ == "__main__":
	main()
