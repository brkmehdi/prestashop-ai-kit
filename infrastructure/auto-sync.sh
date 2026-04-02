#!/bin/bash
# Auto-sync: watch for changes on server and pull periodically
# Usage: Run via cron or as a background process on the server
#   crontab -e -> */5 * * * * bash ~/auto-sync.sh >> ~/auto-sync.log 2>&1

set -euo pipefail

PRESTA_DIR="YOUR_PRESTASHOP_DIRECTORY"
BRANCH="main"
LOG_PREFIX="[auto-sync $(date '+%Y-%m-%d %H:%M:%S')]"

cd "$PRESTA_DIR"

# Fetch remote changes
git fetch origin "$BRANCH" --quiet

# Check if there are new commits
LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse "origin/$BRANCH")

if [ "$LOCAL" != "$REMOTE" ]; then
    echo "$LOG_PREFIX New commits detected, pulling..."
    git pull origin "$BRANCH" --quiet
    rm -rf var/cache/prod/* var/cache/dev/*
    echo "$LOG_PREFIX Sync complete. Cache cleared."
else
    echo "$LOG_PREFIX No changes."
fi
