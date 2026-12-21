#!/bin/sh
set -eu

directory=${1-.}
if [ -z "$directory" ]; then
    printf '%s\n' 'Could not determine the directory to push from.' >&2
    exit 1
fi
cd -- "$directory"

git add -A
if git diff --cached --quiet; then
    printf '%s\n' 'No changes to commit.'
else
    git commit -m "$(LC_ALL=C date '+%b %d %Y')"
fi
git push --set-upstream origin HEAD
