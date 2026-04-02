#!/bin/bash
# Deploy PrestaShop changes from Git to production server
# Usage: ssh YOUR_USERNAME@YOUR_HOSTNAME "bash ~/deploy.sh"
#   or:  bash deploy.sh (when run directly on the server)

set -euo pipefail

PRESTA_DIR="YOUR_PRESTASHOP_DIRECTORY"
BRANCH="main"

echo "=== PrestaShop Deploy ==="
echo "Directory: $PRESTA_DIR"
echo "Branch: $BRANCH"
echo ""

cd "$PRESTA_DIR"

# Pull latest changes
echo "[1/3] Pulling latest from $BRANCH..."
git pull origin "$BRANCH"

# Clear Symfony + Smarty cache
echo "[2/3] Clearing cache..."
rm -rf var/cache/prod/* var/cache/dev/*

# Optional: clear class index (needed if overrides changed)
if [ -f var/cache/prod/class_index.php ]; then
    rm var/cache/prod/class_index.php
    echo "  -> Cleared class_index.php"
fi

echo "[3/3] Done!"
echo ""
echo "Deploy complete. Check https://YOUR_STORE_URL for errors."
