# Last tested: YOUR_DATE
# CLAUDE.md — PrestaShop 9 Project Context

## Project Overview

- **Platform:** PrestaShop 9.0.2
- **PHP Version:** 8.3
- **Symfony:** 6.4 LTS
- **Hosting:** YOUR_HOSTING_PROVIDER (cPanel, Apache, MySQL)
- **Server:** YOUR_HOSTNAME (IP: YOUR_SERVER_IP)
- **cPanel user:** YOUR_CPANEL_USER
- **Document root:** /home/YOUR_CPANEL_USER/YOUR_STORE_URL
- **Live URL:** https://YOUR_STORE_URL
- **Back office:** https://YOUR_STORE_URL/YOUR_ADMIN_FOLDER
- **Default Language:** French (`id_lang` to be confirmed)
- **Theme:** classic (Hummingbird available for future migration)
- **Git repo:** https://github.com/YOUR_GITHUB_USER/YOUR_REPO.git
- **Author:** YOUR_NAME

## Database Access

MySQL is accessible via SSH tunnel on `127.0.0.1:3307`.

To open the tunnel (run in a separate terminal, keep it open):
```bash
ssh -L 3307:127.0.0.1:3306 YOUR_CPANEL_USER@YOUR_HOSTNAME -N
```

```bash
# Quick query
mysql -h 127.0.0.1 -P 3307 -u $PRESTA_DB_USER -p"$PRESTA_DB_PASS" $PRESTA_DB_NAME -e "YOUR SQL HERE"

# Interactive session
mysql -h 127.0.0.1 -P 3307 -u $PRESTA_DB_USER -p"$PRESTA_DB_PASS" $PRESTA_DB_NAME
```

Environment variables are in `.env` (not committed). Source them before running commands.

## Key Database Tables

The table prefix is `YOUR_DB_PREFIX` (confirmed from `app/config/parameters.php`).

| Table | Purpose |
|-------|---------|
| `YOUR_DB_PREFIX_product` | Product master data |
| `YOUR_DB_PREFIX_product_lang` | Product translations (join on `id_product` + `id_lang`) |
| `YOUR_DB_PREFIX_product_shop` | Product/shop association (multishop) |
| `YOUR_DB_PREFIX_category` | Category tree (`id_parent` for hierarchy) |
| `YOUR_DB_PREFIX_category_lang` | Category translations |
| `YOUR_DB_PREFIX_orders` | Orders |
| `YOUR_DB_PREFIX_order_detail` | Order line items |
| `YOUR_DB_PREFIX_customer` | Customer records |
| `YOUR_DB_PREFIX_configuration` | Key/value config store |
| `YOUR_DB_PREFIX_hook` | Registered hooks |
| `YOUR_DB_PREFIX_hook_module` | Module/hook bindings |
| `YOUR_DB_PREFIX_module` | Installed modules |

### Common Query Patterns

```sql
-- Get all products with French names (adjust id_lang as needed)
SELECT p.id_product, pl.name, p.price, p.active
FROM YOUR_DB_PREFIX_product p
JOIN YOUR_DB_PREFIX_product_lang pl ON p.id_product = pl.id_product AND pl.id_lang = 1
ORDER BY p.id_product;

-- Get module hooks
SELECT m.name AS module, h.name AS hook, hm.position
FROM YOUR_DB_PREFIX_hook_module hm
JOIN YOUR_DB_PREFIX_module m ON hm.id_module = m.id_module
JOIN YOUR_DB_PREFIX_hook h ON hm.id_hook = h.id_hook
WHERE m.name = 'MODULE_NAME'
ORDER BY hm.position;

-- Get configuration value
SELECT * FROM YOUR_DB_PREFIX_configuration WHERE name = 'PS_SHOP_NAME';

-- Find products missing meta descriptions
SELECT p.id_product, pl.name, pl.meta_description
FROM YOUR_DB_PREFIX_product p
JOIN YOUR_DB_PREFIX_product_lang pl ON p.id_product = pl.id_product AND pl.id_lang = 1
WHERE pl.meta_description = '' OR pl.meta_description IS NULL;
```

## File Structure

```
/                              # PrestaShop 9 root (/home/YOUR_CPANEL_USER/YOUR_STORE_URL)
├── YOUR_ADMIN_FOLDER/         # Back office
├── admin-api/                 # New PS9 Admin API (API Platform)
├── app/
│   └── config/
│       └── parameters.php     # DB credentials (NOT in Git)
├── bin/
│   └── console                # Symfony CLI (cache:clear, debug, etc.)
├── classes/                   # Core classes
├── controllers/               # Core controllers
├── modules/                   # All modules
│   ├── ps_apiresources/       # Admin API endpoint definitions (CQRS)
│   ├── [module_name]/
│   │   ├── [module_name].php  # Main module file
│   │   ├── config.xml
│   │   └── views/
│   │       └── templates/
│   │           ├── admin/
│   │           ├── front/
│   │           └── hook/
├── override/                  # Global overrides
│   ├── classes/
│   └── controllers/
├── src/                       # Symfony source (Core services, CQRS commands/queries)
│   └── PrestaShopBundle/
│       └── ApiPlatform/       # Admin API core infrastructure
├── themes/
│   ├── classic/               # Default theme
│   └── hummingbird/           # Modern theme (Bootstrap 5, TypeScript, BEM)
├── var/
│   ├── cache/                 # Symfony + Smarty cache (NOT in Git)
│   └── logs/                  # Logs (NOT in Git)
├── vendor/                    # Composer dependencies (NOT in Git)
└── webservice/                # Legacy Webservice API (still functional)
```

## PrestaShop 9 Admin API

### Overview

PrestaShop 9 introduces a new Admin API built on API Platform 3 with OAuth2 authentication and CQRS pattern. This runs alongside the legacy Webservice API.

- **API docs (Swagger):** https://YOUR_STORE_URL/admin-api/docs.html
- **OpenAPI JSON spec:** https://YOUR_STORE_URL/admin-api/docs.json
- **Configuration:** Advanced Parameters > Admin API in back office
- **Experimental endpoints:** Enable in Advanced Parameters > New and Experimental Features

### Credentials

Stored in `.env` at project root. Both APIs are configured and tested.

- **Client ID:** `YOUR_API_CLIENT_ID`
- **Client Secret:** stored in `.env` as `PRESTA_API_CLIENT_SECRET`
- **Webservice Key:** stored in `.env` as `PRESTA_WS_KEY`

### Authentication flow

```bash
# 1. Get access token (client credentials grant)
curl -X POST https://YOUR_STORE_URL/admin-api/access_token \
  -d "grant_type=client_credentials" \
  -d "client_id=$PRESTA_API_CLIENT_ID" \
  -d "client_secret=$PRESTA_API_CLIENT_SECRET" \
  -d "scope=product_read product_write customer_group_read"

# 2. Use the JWT token
curl https://YOUR_STORE_URL/admin-api/products \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Available scopes (as of 9.0.2)

Enable the scopes your API client needs:
address_read, address_write, api_client_read, api_client_write,
attribute_group_read, attribute_group_write, attribute_read, attribute_write,
category_read, category_write, contact_read, contact_write,
customer_group_read, customer_group_write, feature_read, feature_value_read,
feature_value_write, feature_write, hook_read, hook_write, module_read,
module_write, product_read, product_write, store_read, store_write,
supplier_read, supplier_write, tab_write, tax_rules_group_read,
tax_rules_group_write, title_read, title_write, webservice_key_read,
webservice_key_write, zone_read, zone_write

### Current API Status (tested with PS 9.0.2)

| API | Auth | Single GET | List GET | Notes |
|-----|------|-----------|---------|-------|
| **Webservice (Legacy)** | Working | Working | Working | **USE THIS for lists** — fully functional |
| **Admin API (OAuth2)** | Working | Working | 500 errors | Single-resource GETs work; list endpoints broken (PS 9.0.2 serialization bug) |

**Rules:**
- Use the **Webservice API** for listing/searching resources (products, categories, orders, etc.)
- Use the **Admin API** for single-resource lookups when you need the structured JSON format
- Admin API list endpoints will work once PrestaShop patches the serialization bug (9.0.3+)

### Admin API — Working Single-Resource Endpoints

All endpoints below return 200 when fetching by ID:

| Endpoint | Example |
|----------|---------|
| `/admin-api/hooks/{id}` | `/admin-api/hooks/1` |
| `/admin-api/products/{id}` | `/admin-api/products/1` |
| `/admin-api/categories/{id}` | `/admin-api/categories/2` |
| `/admin-api/suppliers/{id}` | `/admin-api/suppliers/1` |
| `/admin-api/contacts/{id}` | `/admin-api/contacts/1` |
| `/admin-api/zones/{id}` | `/admin-api/zones/1` |
| `/admin-api/titles/{id}` | `/admin-api/titles/1` |
| `/admin-api/stores/{id}` | `/admin-api/stores/1` |
| `/admin-api/features/{id}` | `/admin-api/features/1` |
| `/admin-api/webservice-keys/{id}` | `/admin-api/webservice-keys/1` |
| `/admin-api/customers/groups/{id}` | `/admin-api/customers/groups/1` |
| `/admin-api/tax-rules-groups/{id}` | `/admin-api/tax-rules-groups/1` |

**Not working:** `/admin-api/modules/{name}` returns 500.

### Admin API — Broken List Endpoints (PS 9.0.2 bug)

All collection endpoints return 500 due to serialization type mismatches:
`/admin-api/hooks`, `/admin-api/products`, `/admin-api/modules`,
`/admin-api/categories`, `/admin-api/suppliers`

Error from logs: `The type of the "quantity" attribute must be "int", "string" given.`

### Legacy Webservice API

Fully functional. Key has full permissions on all resources. **Use this for all list/search operations.**

```bash
# List all products
curl -u "$PRESTA_WS_KEY:" "https://YOUR_STORE_URL/api/products?output_format=JSON"

# Get single product
curl -u "$PRESTA_WS_KEY:" "https://YOUR_STORE_URL/api/products/1?output_format=JSON"

# List categories
curl -u "$PRESTA_WS_KEY:" "https://YOUR_STORE_URL/api/categories?output_format=JSON"

# List customers
curl -u "$PRESTA_WS_KEY:" "https://YOUR_STORE_URL/api/customers?output_format=JSON"

# List orders
curl -u "$PRESTA_WS_KEY:" "https://YOUR_STORE_URL/api/orders?output_format=JSON"
```

## Creating Admin API Endpoints (CQRS Pattern)

When an endpoint is missing from the Admin API and you need it, build it following the PrestaShop contribution conventions. All endpoints live in `modules/ps_apiresources/`.

### Architecture

```
API Request
  → API Resource class (DTO with field definitions)
    → CQRS Command or Query (mapped via attributes)
      → Handler in PrestaShop Core (executes business logic)
        → Response mapped back to API Resource
```

### Conventions (STRICT, enforced by CI)

1. **No custom normalizers** in the module. Use mapping attributes instead.
2. **No custom processors** in the module. Core processors handle all cases.
3. **No Value Objects** in API Resources. Only scalar types (string, int, float, bool) and arrays.
4. **Integration tests must use full data assertions** (not field-by-field checks).
5. **Localized fields** use the `LocalizedValue` attribute. Single entity endpoints return ALL languages indexed by locale. List endpoints return one language as a string.
6. **Localized property names** do NOT start with "localized" (use `$names`, not `$localizedNames`).

### Example: Creating a GET endpoint

File: `modules/ps_apiresources/src/ApiPlatform/Resources/YourDomain/YourResource.php`

```php
<?php
declare(strict_types=1);

namespace PrestaShop\Module\APIResources\ApiPlatform\Resources\YourDomain;

use ApiPlatform\Metadata\ApiProperty;
use ApiPlatform\Metadata\ApiResource;
use PrestaShop\PrestaShop\Core\Domain\YourDomain\Query\GetYourResourceForEditing;
use PrestaShopBundle\ApiPlatform\Metadata\CQRSGet;

#[ApiResource(
    operations: [
        new CQRSGet(
            uriTemplate: '/your-resource/{resourceId}',
            requirements: ['resourceId' => '\d+'],
            CQRSQuery: GetYourResourceForEditing::class,
            scopes: ['your_resource_read'],
        ),
    ],
)]
class YourResource
{
    #[ApiProperty(identifier: true)]
    public int $resourceId;

    public string $name;

    public bool $active;
}
```

### Mapping CQRS to API Resource

When field names differ between the CQRS query result and your API resource, use mapping attributes:

```php
use PrestaShopBundle\ApiPlatform\Metadata\CQRSQueryMapping;

#[ApiResource(
    operations: [
        new CQRSGet(
            uriTemplate: '/your-resource/{resourceId}',
            CQRSQuery: GetYourResourceForEditing::class,
            scopes: ['your_resource_read'],
            CQRSQueryMapping: [
                '[resourceId]' => '[id]',
                '[name]' => '[localizedNames]',
            ],
        ),
    ],
)]
```

### Priority endpoints to build (not yet available)

These are the most valuable for store operations via MCP/Cowork:

1. **Orders** (list, get, update status): daily store management
2. **Categories** (full CRUD): catalog management
3. **Customers** (list, get, search): segmentation and reporting
4. **CMS Pages** (full CRUD): content management
5. **Carriers** (list, get): shipping configuration
6. **Addresses** (CRUD): customer address management

### Contributing back to PrestaShop

After building and testing an endpoint locally:

1. Fork `PrestaShop/ps_apiresources` on GitHub
2. Create a feature branch
3. Copy endpoint files from your module
4. Run integration tests: `composer api-module-tests`
5. Submit PR with label "Admin API Contribution"
6. Post in #cfc-adminapi on PrestaShop Slack
7. Reference the tracking issue: github.com/PrestaShop/PrestaShop/issues/39630

## Module Development Conventions

### Module Skeleton (PrestaShop 9)

```php
<?php
if (!defined('_PS_VERSION_')) {
    exit;
}

class MyModule extends Module
{
    public function __construct()
    {
        $this->name = 'mymodule';
        $this->tab = 'front_office_features';
        $this->version = '1.0.0';
        $this->author = 'YOUR_NAME';
        $this->need_instance = 0;
        $this->ps_versions_compliancy = ['min' => '9.0.0', 'max' => _PS_VERSION_];
        $this->bootstrap = true;

        parent::__construct();

        $this->displayName = $this->l('My Module');
        $this->description = $this->l('Module description.');
    }

    public function install()
    {
        return parent::install()
            && $this->registerHook('displayHeader')
            && $this->registerHook('actionFrontControllerSetMedia');
    }

    public function uninstall()
    {
        return parent::uninstall();
    }
}
```

### Key Hooks

| Hook | When it fires |
|------|--------------|
| `displayHeader` | Inside `<head>` on front office |
| `displayHome` | Homepage main content area |
| `displayFooter` | Before closing `</body>` |
| `displayProductAdditionalInfo` | Product page, below add to cart |
| `actionFrontControllerSetMedia` | Register CSS/JS assets |
| `actionProductUpdate` | After product save in back office |
| `actionValidateOrder` | After order validation |
| `actionValidateOrderBefore` | Before validating an order (new in PS9) |
| `actionValidateCartRule` | Custom cart rule validation (new in PS9) |
| `actionPresentObject` | Before an object is presented (new in PS9) |
| `displayBackOfficeHeader` | Back office `<head>` |

### Clearing Cache After Changes

```bash
# SSH into server and clear
ssh YOUR_CPANEL_USER@YOUR_HOSTNAME "cd ~/YOUR_STORE_URL && rm -rf var/cache/prod/* var/cache/dev/*"

# Or via Symfony CLI
ssh YOUR_CPANEL_USER@YOUR_HOSTNAME "cd ~/YOUR_STORE_URL && php bin/console cache:clear --env=prod"
```

## Theme Development

### Current: Classic theme (Smarty .tpl files)

- Templates: `themes/classic/templates/`
- To override a module template: copy to `themes/classic/modules/[module]/views/templates/hook/[template].tpl`
- CSS/JS: register via `actionFrontControllerSetMedia` hook
- Theme config: `themes/classic/config/theme.yml`

### Future: Hummingbird theme (modern stack)

- Bootstrap 5, TypeScript, BEM CSS convention
- Mobile-first, lightweight
- Available in PS9 but not default yet
- Consider migrating when ready for a redesign

## Overrides

- Place in `override/classes/` or `override/controllers/`
- After adding/removing, delete `var/cache/prod/class_index.php`
- **Prefer module hooks over overrides.** Overrides conflict between modules and break upgrades.

## Safety Rules

1. **Always backup tables before SQL modifications**
   ```bash
   mysqldump -h 127.0.0.1 -P 3307 -u $PRESTA_DB_USER -p"$PRESTA_DB_PASS" $PRESTA_DB_NAME TABLE_NAME > backup_TABLE_$(date +%Y%m%d).sql
   ```

2. **Never modify core files directly.** Use overrides or modules.

3. **Never modify files in `src/` or `vendor/`.** These are core Symfony/PrestaShop files.

4. **Clear cache after every change** to templates, modules, or configuration.

5. **Commit before and after changes** so rollback is always possible.

6. **For Admin API endpoint development:** follow the CQRS conventions strictly. No custom normalizers, no custom processors, no Value Objects.

## Deployment

```bash
# Local: commit and push
git add . && git commit -m "description" && git push origin main

# Deploy to server (one command)
ssh YOUR_CPANEL_USER@YOUR_HOSTNAME "cd ~/YOUR_STORE_URL && git pull origin main && rm -rf var/cache/prod/*"
```

Or use the deploy script:
```bash
ssh YOUR_CPANEL_USER@YOUR_HOSTNAME "bash ~/deploy.sh"
```

## MCP Server Strategy

This project will have a custom MCP server wrapping both the Admin API and the legacy Webservice API. The MCP server enables Claude to manage the store through natural language.

### Tool priority:
1. Use Admin API endpoints when available (modern, OAuth2, CQRS)
2. Fall back to legacy Webservice API for missing resources
3. Build custom Admin API endpoints for anything neither covers

### Future MCP tools to implement:
- Product management (CRUD, bulk updates, SEO fields)
- Order management (list, status updates, reporting)
- Customer management (search, segmentation, export)
- Category management (reorganize, create, bulk assign)
- CMS content management (create/update pages)
- Reporting (sales by period, stock alerts, SEO audit)

## Auto-setup
Before any database operation, check if the SSH tunnel is running:
Run: ssh -o ConnectTimeout=5 YOUR_CPANEL_USER@YOUR_HOSTNAME "echo OK" 2>&1
If it fails, tell the user to open the tunnel.
If SSH works but MySQL tunnel is not open, start it in the background:
Run: Start-Process -WindowStyle Hidden ssh -ArgumentList "-N","-L","3307:127.0.0.1:3306","YOUR_SSH_ALIAS"

## Development Workflow — Multi-Agent Pattern

Every non-trivial task MUST follow the Parent/Researcher/QA pattern described below. This is mandatory, not optional.

### Architecture

```
Parent (Opus) — orchestrator, decision-maker, code writer
  ├── fan-out to Researcher(s) (Sonnet) — fast, cheap info gathering
  ├── fan-out to QA Agent(s) (Opus) — validates the final result
  └── delivers Final Product only after QA passes
```

### Phase 1: Research (before writing code)

Spawn Sonnet subagent(s) in parallel to gather context:
- Find relevant files, hooks, templates, and existing patterns
- Read related code and understand current behavior
- Fetch live pages if the task involves front-end changes
- Check database schema if the task involves data

**Spawning strategy — split by independence AND diversity:**
- **Independent questions** → one agent per question, all in parallel
- **Complex or ambiguous questions** → spawn 2-3 agents on the SAME question to get diverse results. Each Sonnet agent explores differently (different search terms, different file paths, different trails). Parent aggregates the best findings from all of them, producing a more complete picture than any single agent would.
- **Simple lookups** → one agent is enough (e.g., "read this specific file")

**Rule:** Do NOT start coding until research agents report back.

### Phase 2: Build (Parent writes code)

Parent (Opus) uses research results to implement the solution. This is the only phase where files are created or edited.

### Phase 3: QA (after writing code, before delivering)

Spawn Opus subagent(s) to validate the work:

**QA Checklist (all applicable items must pass):**

1. **PHP syntax** — run `php -l` on every modified `.php` file
2. **Code review** — check for bugs, security issues (XSS, SQL injection), and PS9 convention violations
3. **Template review** — if `.tpl` files changed, verify Smarty syntax and variable usage
4. **Live page check** — if deployed, fetch the affected page and confirm no 500/404 errors
5. **Module integrity** — if a module was modified, verify it still loads (check for parse errors)
6. **Cache cleared** — confirm cache was cleared on server after deployment
7. **No core modifications** — verify no files in `src/`, `vendor/`, or core `classes/` were touched

**Rule:** If QA finds issues, Parent fixes them and re-runs QA. Repeat until clean.

### Phase 4: Deliver

Only report "done" to the user after QA passes. Include a brief summary:
- What was changed (files list)
- QA result (pass/fail, what was checked)
- Any caveats or follow-ups

### When to skip this workflow

- Simple questions or explanations (no code changes)
- Single-line config changes or typo fixes
- Git operations (commit, push, etc.)

### Model assignment

| Role | Model | Why |
|------|-------|-----|
| Parent | Opus | Needs full reasoning for architecture and code decisions |
| Researcher | Sonnet | Fast and cheap — only reading, no decisions |
| QA Agent | Opus | Needs same intelligence as the builder to catch real issues |
