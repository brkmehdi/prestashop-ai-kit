#!/bin/bash
# Check if local PrestaShop is in sync with remote Git
# Usage: ssh YOUR_USERNAME@YOUR_HOSTNAME "bash ~/sync-check.sh"

set -euo pipefail

PRESTA_DIR="YOUR_PRESTASHOP_DIRECTORY"
BRANCH="main"

cd "$PRESTA_DIR"

echo "=== Sync Check ==="
echo "Directory: $PRESTA_DIR"
echo ""

# Fetch latest remote state
git fetch origin "$BRANCH" --quiet

LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse "origin/$BRANCH")

echo "Local commit:  $LOCAL"
echo "Remote commit: $REMOTE"
echo ""

if [ "$LOCAL" = "$REMOTE" ]; then
    echo "Status: IN SYNC"
else
    BEHIND=$(git rev-list HEAD.."origin/$BRANCH" --count)
    AHEAD=$(git rev-list "origin/$BRANCH"..HEAD --count)
    echo "Status: OUT OF SYNC"
    [ "$BEHIND" -gt 0 ] && echo "  -> $BEHIND commit(s) behind remote"
    [ "$AHEAD" -gt 0 ] && echo "  -> $AHEAD commit(s) ahead of remote"
fi

# Check for uncommitted changes
if ! git diff --quiet HEAD 2>/dev/null; then
    echo ""
    echo "WARNING: Uncommitted changes on server:"
    git diff --stat HEAD
fi
