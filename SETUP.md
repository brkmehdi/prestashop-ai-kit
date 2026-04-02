# Setup Guide

Complete step-by-step guide to set up the PrestaShop AI Kit from scratch.

## Prerequisites

- Windows 10/11 (local machine)
- PrestaShop 9.x installed on a remote server (or local)
- Python 3.10+ with [uv](https://docs.astral.sh/uv/) package manager
- Git installed
- SSH access to your server
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI or IDE extension

---

## Phase 1: Infrastructure

### 1.1 SSH Access

1. Generate an SSH key if you don't have one:
   ```bash
   ssh-keygen -t rsa -b 4096
   ```

2. Copy your public key to the server:
   ```bash
   ssh-copy-id YOUR_USERNAME@YOUR_HOSTNAME
   ```

3. Set up the SSH config. Copy `infrastructure/ssh-config-template` to `~/.ssh/config` and replace placeholders:
   - `YOUR_HOSTNAME` with your server's IP or domain
   - `YOUR_USERNAME` with your SSH username

4. Test the connection:
   ```bash
   ssh prestashop
   ```

### 1.2 Dynamic DNS (Optional)

If your server has a dynamic IP (home server), set up DuckDNS:

1. Create an account at [duckdns.org](https://www.duckdns.org)
2. Add a subdomain
3. Edit `infrastructure/update-duckdns.ps1` with your subdomain and token
4. Run it manually to test: `.\infrastructure\update-duckdns.ps1`
5. Schedule it to run every 5 minutes using Task Scheduler (see Phase 4)

### 1.3 Git on the Server

1. SSH into your server and initialize Git in your PrestaShop directory:
   ```bash
   cd /path/to/prestashop
   git init
   git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
   ```

2. Copy `prestashop-tools/gitignore-prestashop` as `.gitignore` in your PrestaShop directory

3. Initial commit and push:
   ```bash
   git add .
   git commit -m "Initial PrestaShop commit"
   git push -u origin main
   ```

### 1.4 Auto-Sync (Server)

Set up automatic pulling on the server:

1. Copy `infrastructure/auto-sync.sh` to your server's home directory
2. Edit `YOUR_PRESTASHOP_DIRECTORY` in the script
3. Add to crontab:
   ```bash
   crontab -e
   # Add this line:
   */5 * * * * bash ~/auto-sync.sh >> ~/auto-sync.log 2>&1
   ```

---

## Phase 2: API Access

### 2.1 Webservice API

1. In PrestaShop Back Office, go to **Advanced Parameters > Webservice**
2. Enable the Webservice
3. Click "Add new webservice key"
4. Set permissions for: products, categories, orders, customers, stock_availables, images, combinations
5. Copy the generated key

### 2.2 Admin API (OAuth2)

1. In Back Office, go to **Advanced Parameters > Admin API**
2. Create a new API client
3. Set the scopes you need (product_read, product_write, etc.)
4. Copy the Client ID and Client Secret

### 2.3 Image Uploader

1. Copy `prestashop-tools/image-uploader.php` to your PrestaShop root directory on the server
2. Edit the file on the server:
   - Set `UPLOAD_SECRET` to a random string
   - Set `$wsKey` to your Webservice API key
   - Update the `$wsUrl` base URL
3. Test it:
   ```
   https://YOUR_STORE_URL/image-uploader.php?key=YOUR_SECRET&action=upload&product_id=1&image_url=https://example.com/test.jpg
   ```

---

## Phase 3: MCP Server

### 3.1 Install

```bash
cd mcp-server
cp ../.env.example .env
# Edit .env with your actual credentials
```

### 3.2 Configure Environment

Edit `.env` with your values:
```
PRESTA_STORE_URL=https://your-store.com
PRESTA_API_CLIENT_ID=your_client_id
PRESTA_API_CLIENT_SECRET=your_client_secret
PRESTA_WS_KEY=your_webservice_key
PRESTA_DB_HOST=127.0.0.1
PRESTA_DB_PORT=3307        # 3307 if using SSH tunnel
PRESTA_DB_NAME=your_db_name
PRESTA_DB_USER=your_db_user
PRESTA_DB_PASS=your_db_password
```

### 3.3 Test the Server

```bash
cd mcp-server
uv run src/prestashop_mcp/server.py
```

### 3.4 Register in Claude Code

Add the MCP server to your Claude Code settings. In your project's `.claude/settings.json` or global settings:

```json
{
  "mcpServers": {
    "prestashop": {
      "command": "uv",
      "args": ["run", "src/prestashop_mcp/server.py"],
      "cwd": "/path/to/mcp-server",
      "env": {
        "DOTENV_PATH": "/path/to/mcp-server/.env"
      }
    }
  }
}
```

### 3.5 Verify Tools

Open Claude Code and check that PrestaShop tools appear (list_products, create_product, list_orders, etc.).

---

## Phase 4: Scheduled Tasks (Windows)

### 4.1 Automatic Setup

Run as Administrator:
```powershell
.\infrastructure\setup-scheduled-tasks.ps1
```

This creates:
- **PrestaShop-SSHTunnel**: Starts the SSH tunnel on login
- **PrestaShop-SyncCheck**: Checks Git sync status every 30 minutes

### 4.2 Manual Tasks

For DuckDNS updates, create a task manually or add to the setup script:
- Program: `powershell.exe`
- Arguments: `-File "C:\path\to\infrastructure\update-duckdns.ps1"`
- Trigger: Every 5 minutes

---

## Phase 5: Cowork Agents

### 5.1 Configure Agent Instructions

1. Copy the agent files from `cowork-agents/` to your Cowork working directories
2. Replace placeholders in each file:
   - `YOUR_STORE_NAME` with your store name
   - `YOUR_STORE_URL` with your store URL
   - `YOUR_SECRET_KEY` with your image uploader secret
3. Customize `criteria-template.md` for your niches and constraints

### 5.2 Run Agents

In Claude Code or Cowork, use the agent instruction files as system prompts:
- **Agent 1** (Product Researcher): runs daily, outputs product picks
- **Agent 2** (Product Lister): reads picks, creates products on the store
- **Agent 3** (Order Manager): pulls orders, generates fulfillment spreadsheets

---

## Verification Checklist

- [ ] SSH connection works: `ssh prestashop`
- [ ] SSH tunnel works: `.\infrastructure\start-tunnel.ps1`
- [ ] Webservice API responds: `curl https://YOUR_STORE_URL/api/?ws_key=KEY`
- [ ] MCP server starts without errors
- [ ] Claude Code shows PrestaShop tools
- [ ] `list_products` returns your store's products
- [ ] Image uploader works (test with a sample image)
- [ ] Auto-sync pulls changes on the server
- [ ] DuckDNS updates (if applicable)
