#!/usr/bin/env bash
# Downloads every rule and doc from the guidelines repo's remote main into <out-dir>,
# writes <out-dir>/INDEX.tsv (id, status, title) and <out-dir>/SHA, then fast-forwards
# the local clone when it is behind, on main and clean. The remote is the source of truth.
set -euo pipefail
shopt -s nullglob

REPO="${FFG_REPO:-liferay-ac/faro-frontend-guidelines}"
BRANCH="${FFG_BRANCH:-main}"
CLONE="${FFG_CLONE:-$HOME/dev/projects/faro-frontend-guidelines}"
OUT="${1:?usage: fetch_rules.sh <out-dir>}"

rm -rf "$OUT" && mkdir -p "$OUT/rules" "$OUT/docs"

sha=$(gh api "repos/$REPO/commits/$BRANCH" --jq .sha)
echo "$sha" > "$OUT/SHA"

gh api "repos/$REPO/git/trees/$sha?recursive=1" \
	--jq '.tree[] | select(.type == "blob") | .path' |
	grep -E '^(rules|docs)/[^_/][^/]*\.md$' |
	while read -r file; do
		gh api -H 'Accept: application/vnd.github.raw' \
			"repos/$REPO/contents/$file?ref=$sha" > "$OUT/$file"
	done

frontmatter_value() {
	awk -v key="$2" '
		/^---[[:space:]]*$/ { n++; next }
		n == 1 && $0 ~ "^" key ":" {
			sub("^" key ":[[:space:]]*", ""); sub("[[:space:]]+#.*$", ""); print; exit
		}' "$1"
}

: > "$OUT/INDEX.tsv"
for rule in "$OUT"/rules/*.md; do
	printf '%s\t%s\t%s\n' "$(basename "$rule" .md)" \
		"$(frontmatter_value "$rule" status)" \
		"$(frontmatter_value "$rule" title)" >> "$OUT/INDEX.tsv"
done

echo "remote: $REPO@$BRANCH ${sha:0:7}"
echo "rules: $(wc -l < "$OUT/INDEX.tsv") (written to $OUT)"

if [ ! -d "$CLONE/.git" ]; then
	echo "local clone: not found at $CLONE (set FFG_CLONE), skipped"
	exit 0
fi

git -C "$CLONE" fetch --quiet origin "$BRANCH"
local_sha=$(git -C "$CLONE" rev-parse "$BRANCH" 2>/dev/null || echo none)
if [ "$local_sha" = "$sha" ]; then
	echo "local clone: up to date"
elif [ "$(git -C "$CLONE" rev-parse --abbrev-ref HEAD)" != "$BRANCH" ]; then
	echo "local clone: behind, but on another branch; left alone"
elif [ -n "$(git -C "$CLONE" status --porcelain)" ]; then
	echo "local clone: behind, but has local changes; left alone"
elif git -C "$CLONE" merge --quiet --ff-only "origin/$BRANCH"; then
	echo "local clone: fast-forwarded to ${sha:0:7}"
else
	echo "local clone: behind and cannot fast-forward; left alone"
fi
