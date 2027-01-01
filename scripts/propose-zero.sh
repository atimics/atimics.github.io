#!/usr/bin/env bash
# Run in a clean Pages checkout using the operator's normal GitHub CLI login.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
if [[ "$(git branch --show-current)" != main || -n "$(git status --porcelain)" ]]; then
  echo "Start on a clean main branch" >&2
  exit 1
fi
git fetch origin main
if [[ "$(git rev-parse HEAD)" != "$(git rev-parse FETCH_HEAD)" ]]; then
  echo "Update main before proposing a release" >&2
  exit 1
fi
revision=$(gh run list -R atimics/zero --workflow library.yml --branch main \
  --event push --status success --limit 1 --json headSha --jq '.[0].headSha')
[[ "$revision" =~ ^[a-f0-9]{40}$ ]] || { echo "No green release found" >&2; exit 1; }
if [[ "$revision" == "$(python3 scripts/zero.py revision)" ]]; then
  echo "Already pinned at $revision"
  exit 0
fi
# A successful run from before manifests were introduced is ineligible.
gh api "repos/atimics/zero/contents/docs/release.json?ref=$revision" --silent
branch="publish/zero-$revision"
git switch -c "$branch"
printf '%s\n' "$revision" > zero-revision.txt
git commit -m "Pin ZERO to $revision" -- zero-revision.txt
git push -u origin "$branch"
gh pr create -R atimics/atimics.github.io --base main --head "$branch" \
  --title "Publish ZERO ${revision:0:12}" \
  --body "Review https://github.com/atimics/zero/commit/$revision and the staged offline check before publishing."
