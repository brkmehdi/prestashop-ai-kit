# System Architecture

## Overview

This system connects a local development environment to a remote PrestaShop 9 store through AI-powered automation. Claude Code with MCP (Model Context Protocol) tools manages the store, while Cowork agents handle daily operations autonomously.

## Architecture Diagram

```
+------------------------------------------------------------------+
|                        LOCAL MACHINE (Windows)                    |
|                                                                  |
|  +------------------+    +-----------------------------------+   |
|  |  Claude Code     |    |  Cowork Agents                    |   |
|  |  (CLI / IDE)     |    |  - Product Researcher             |   |
|  |                  |    |  - Product Lister                  |   |
|  |  MCP Client <----+--->|  - Order Manager                  |   |
|  +--------+---------+    +-----------------------------------+   |
|           |                                                      |
|           v                                                      |
|  +------------------+    +-----------------------------------+   |
|  |  MCP Server      |    |  Infrastructure Scripts           |   |
|  |  (Python/uv)     |    |  - start-tunnel.ps1 (SSH tunnel)  |   |
|  |                  |    |  - update-duckdns.ps1 (DDNS)      |   |
|  |  Tools:          |    |  - setup-scheduled-tasks.ps1      |   |
|  |  - list_products |    +-----------------------------------+   |
|  |  - create_product|                                            |
|  |  - list_orders   |                                            |
|  |  - update_stock  |                                            |
|  |  - sales_report  |                                            |
|  |  - seo_audit     |                                            |
|  |  - ...           |                                            |
|  +--------+---------+                                            |
|           |                                                      |
+-----------|------------------------------------------------------+
            |
            | HTTPS (Webservice API + Admin API)
            | SSH (tunnel for MySQL, deploy, sync)
            |
+-----------|------------------------------------------------------+
|           v                    GITHUB                             |
|  +------------------+                                            |
|  |  Repository      |   git push / pull                          |
|  |  (main branch)   +<-------------------------------------------+
|  +--------+---------+                                            |
|           |                                                      |
+-----------|------------------------------------------------------+
            |
            | git pull (auto-sync cron every 5 min)
            |
+-----------|------------------------------------------------------+
|           v              REMOTE SERVER                           |
|                                                                  |
|  +------------------+    +-----------------------------------+   |
|  |  PrestaShop 9    |    |  Server Scripts                   |   |
|  |  (Apache/PHP)    |    |  - auto-sync.sh (cron)            |   |
|  |                  |    |  - deploy.sh                       |   |
|  |  /api/ (WS API)  |    |  - sync-check.sh                  |   |
|  |  /admin-api/     |    +-----------------------------------+   |
|  |  (OAuth2 API)    |                                            |
|  +--------+---------+    +-----------------------------------+   |
|           |              |  Custom Tools                      |   |
|           v              |  - image-uploader.php              |   |
|  +------------------+    +-----------------------------------+   |
|  |  MySQL Database  |                                            |
|  |  (ps_ tables)    |                                            |
|  +------------------+                                            |
|                                                                  |
+------------------------------------------------------------------+
```

## Data Flow

### Product Listing Flow
1. **Research**: Cowork Agent 1 searches the web for trending products
2. **Selection**: Agent 1 saves top 5 picks as a markdown report
3. **Listing**: Cowork Agent 2 reads the report, creates products via Webservice API
4. **Images**: Agent 2 calls `image-uploader.php` to upload product images
5. **Sync**: Git push triggers auto-sync on server (or manual deploy)

### Order Management Flow
1. **Fetch**: Cowork Agent 3 calls MCP tools to list new orders
2. **Process**: Agent 3 generates Excel spreadsheet with order details
3. **Report**: Agent 3 saves a daily summary

### Deployment Flow
1. **Local**: Developer pushes code changes to GitHub
2. **Auto-sync**: Cron job on server runs `auto-sync.sh` every 5 minutes
3. **Manual**: Or run `deploy.sh` via SSH for immediate deployment
4. **Verify**: `sync-check.sh` confirms local and remote are in sync

### API Access
- **Webservice API** (`/api/`): Primary API for all CRUD operations. Uses API key auth.
- **Admin API** (`/admin-api/`): OAuth2-based API. Some endpoints have bugs on PS 9.0.2.
- **Image Uploader** (`/image-uploader.php`): Custom endpoint for server-side image downloads and uploads.

## Security

- API keys stored in `.env` (never committed)
- SSH key-based authentication (no passwords)
- Image uploader protected by secret key
- DuckDNS token stored only in local script
- `.gitignore` excludes all credential files
