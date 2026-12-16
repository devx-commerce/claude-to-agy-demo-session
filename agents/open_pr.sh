#!/usr/bin/env bash
# Push the ticket branch and open a pull request on GitHub with gh. Run by the script, never by the agent.
# Usage (repo root, after the commit):  bash agents/open_pr.sh LOS-1452
#   DRY_RUN=1 prints the git and gh commands instead of running them.
# Needs: gh installed and signed in (`gh auth login`). Without it, the PR description stays in out/<ID>/PR.md.
set -euo pipefail
ID="${1:-LOS-1452}"
BODY="out/$ID/PR.md"
run() { if [ "${DRY_RUN:-}" = 1 ]; then echo "+ $*"; else "$@"; fi; }

if ! command -v gh >/dev/null || ! gh auth status >/dev/null 2>&1; then
  echo "gh is not installed or not signed in, so no pull request was opened."
  echo "Install gh, run 'gh auth login', then: bash agents/open_pr.sh $ID"
  exit 0
fi
[ -f "$BODY" ] || { echo "No $BODY yet. Run the ticket agent first."; exit 1; }

UPSTREAM=$(gh repo view --json nameWithOwner --jq .nameWithOwner)   # the repo you cloned (origin)
LOGIN=$(gh api user --jq .login)
BRANCH="ticket/$ID-$LOGIN"                                          # one branch per person, no clashes
TITLE=$(head -1 "$BODY" | sed 's/^# //')

case "$(gh repo view "$UPSTREAM" --json viewerPermission --jq .viewerPermission)" in
  ADMIN|MAINTAIN|WRITE)
    REMOTE=origin; HEAD="$BRANCH" ;;
  *)  # No write access: push to your own fork and open the PR from there.
    run gh repo fork "$UPSTREAM" --clone=false            # reuses your fork if you already have one
    git remote get-url fork >/dev/null 2>&1 || run git remote add fork "https://github.com/$LOGIN/${UPSTREAM#*/}.git"
    REMOTE=fork; HEAD="$LOGIN:$BRANCH" ;;
esac

# Your own branch: 7.2 redoes the fix from scratch, so overwrite what 7.1 pushed (the open PR updates).
# A new fork can take a few seconds before it accepts pushes, so retry a few times.
for try in 1 2 3 4 5 6; do
  run git push -u --force "$REMOTE" "HEAD:refs/heads/$BRANCH" && break
  [ "$try" = 6 ] && { echo "Could not push to $REMOTE."; exit 1; }
  echo "Push failed, retrying in 5s..."; sleep 5
done
if URL=$(gh pr view "$HEAD" --repo "$UPSTREAM" --json url --jq .url 2>/dev/null); then
  echo "A pull request is already open: $URL"
else
  run gh pr create --repo "$UPSTREAM" --base main --head "$HEAD" --title "$TITLE" --body-file "$BODY"
fi
