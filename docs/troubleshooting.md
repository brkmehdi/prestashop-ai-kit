# Troubleshooting Guide

## SSH Connection Timeout

**Symptom**: `ssh: connect to host ... port 22: Connection timed out`

**Fixes**:
1. Check your server is online and SSH is running
2. Verify your IP hasn't changed (dynamic IP). Update DuckDNS: `.\infrastructure\update-duckdns.ps1`
3. Check firewall rules allow port 22 from your IP
4. Test with verbose mode: `ssh -vvv YOUR_USERNAME@YOUR_HOSTNAME`
5. If using a home server, check your router's port forwarding for port 22

## MCP Server Failed to Start

**Symptom**: Claude Code shows "MCP server failed" or tools are not available

**Fixes**:
1. Check `.env` file exists and has valid credentials
2. Test the server manually: `cd mcp-server && uv run src/prestashop_mcp/server.py`
3. Verify Python 3.10+ and `uv` are installed
4. Check the MCP server config in Claude Code settings points to the correct path
5. Restart Claude Code after fixing configuration

## Admin API Returns 500

**Symptom**: `PUT /admin-api/products/{id}` returns HTTP 500

**Explanation**: PrestaShop 9.0.2 has bugs in several Admin API endpoints. See [admin-api-status.md](admin-api-status.md) for the full list.

**Workaround**: Use the classic Webservice API instead:
```
PUT https://YOUR_STORE_URL/api/products/{id}?ws_key=YOUR_WS_KEY
Content-Type: application/xml
```

## Cowork Agent Can't See MCP Tools

**Symptom**: Cowork agent says "I don't have access to PrestaShop tools"

**Fixes**:
1. Verify the MCP server is listed in Claude Code settings (`settings.json` or `.claude/settings.json`)
2. Check the MCP server is running (look for it in Claude Code's MCP status)
3. The agent instructions must not override tool access; tools are inherited from the session
4. Restart the Cowork session after adding the MCP server

## Git Push Rejected

**Symptom**: `git push` fails with "rejected" or "non-fast-forward"

**Fixes**:
1. Pull first: `git pull origin main --rebase`
2. If there are conflicts on the server (someone edited files directly):
   - SSH into the server
   - `cd YOUR_PRESTASHOP_DIRECTORY && git stash`
   - Then push from local, then `git stash pop` on server
3. Never force push to main unless you're certain no one else committed

## Auto-Sync Not Working

**Symptom**: Changes pushed to GitHub don't appear on the server

**Fixes**:
1. Check cron is running: `ssh YOUR_USERNAME@YOUR_HOSTNAME "crontab -l"`
2. Check the auto-sync log: `ssh YOUR_USERNAME@YOUR_HOSTNAME "tail -20 ~/auto-sync.log"`
3. Verify the script path in crontab matches where `auto-sync.sh` is located
4. Run manually to test: `ssh YOUR_USERNAME@YOUR_HOSTNAME "bash ~/auto-sync.sh"`
5. Check Git credentials on the server can pull from the repo

## Image Upload Fails

**Symptom**: `image-uploader.php` returns an error

**Common errors and fixes**:
- `"Invalid or missing key"`: Check the `key` parameter matches `UPLOAD_SECRET` in the PHP file
- `"Webservice returned HTTP 401"`: Webservice key is wrong or doesn't have image permissions
- `"Failed to download image"`: The source image URL may be expired or blocked
- `"File extension is not an allowed image type"`: URL must end in `.jpg`, `.png`, `.webp`, etc.

## Store Shows Maintenance Page

**Symptom**: Storefront displays "Store is in maintenance mode"

**Fix**: In PrestaShop Back Office > Shop Parameters > General > Maintenance, set "Enable Store" to Yes. Or via database:
```sql
UPDATE ps_configuration SET value = '0' WHERE name = 'PS_SHOP_ENABLE';
```

## Cache Issues After Deploy

**Symptom**: Changes deployed but not visible on the store

**Fix**: Clear all caches:
```bash
cd YOUR_PRESTASHOP_DIRECTORY
rm -rf var/cache/prod/* var/cache/dev/*
```
Or use the deploy script which does this automatically: `bash ~/deploy.sh`
