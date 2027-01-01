#!/usr/bin/env bash
# Used by .github/workflows/autopost.yml
set -euo pipefail
git config user.name "autopost"
git config user.email "autopost@users.noreply.github.com"

commit() {
  git add -u autopost/queue
  git diff --cached --quiet || git commit -qm "$1"
}

case "$1" in
  claim)
    count=$(python -m autopost claim "$RUN")
    if [ "$count" != 0 ]; then
      commit "autopost: reserve $count"
      git push
    fi
    echo "count=$count" >> "$GITHUB_OUTPUT"
    ;;
  save)
    commit "autopost: results"
    for _ in 1 2 3; do
      git push && exit 0
      git pull --rebase
    done
    exit 1
    ;;
esac
