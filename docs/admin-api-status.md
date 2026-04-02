# PrestaShop 9.0.2 Admin API Endpoint Status

This document tracks which Admin API (OAuth2) endpoints work reliably and which have known issues.

## Working Endpoints

| Endpoint | Method | Notes |
|----------|--------|-------|
| `/admin-api/token` | POST | OAuth2 token generation works correctly |
| `/admin-api/products` | GET | List products with pagination |
| `/admin-api/products/{id}` | GET | Get single product details |
| `/admin-api/products` | POST | Create product (basic fields) |
| `/admin-api/customers` | GET | List customers |
| `/admin-api/customers/{id}` | GET | Get customer details |
| `/admin-api/orders` | GET | List orders |
| `/admin-api/orders/{id}` | GET | Get order details |

## Broken Endpoints (HTTP 500)

| Endpoint | Method | Error | Notes |
|----------|--------|-------|-------|
| `/admin-api/products/{id}` | PUT | 500 Internal Server Error | Update product fails; use Webservice API as workaround |
| `/admin-api/products/{id}` | PATCH | 500 Internal Server Error | Partial update also broken |
| `/admin-api/cart-rules` | GET | 500 Internal Server Error | Cart rules listing crashes |
| `/admin-api/cart-rules` | POST | 500 Internal Server Error | Cannot create cart rules via Admin API |

## Recommendations

1. **For product creation**: Admin API works, but use the classic Webservice API (`/api/products`) for reliability
2. **For product updates**: Use Webservice API exclusively (`PUT /api/products/{id}`)
3. **For image uploads**: Use Webservice API (`POST /api/images/products/{id}`) or the custom `image-uploader.php`
4. **For stock management**: Use Webservice API (`PUT /api/stock_availables/{id}`)
5. **For orders**: Admin API GET endpoints work; for status updates, use Webservice API

## Webservice API (Recommended for Most Operations)

Base URL: `https://YOUR_STORE_URL/api/`
Auth: HTTP Basic with Webservice key as username, empty password (or `?ws_key=KEY` query parameter)

The classic Webservice API is more stable than the Admin API on PrestaShop 9.0.2 and supports all CRUD operations reliably.

## Version Notes

- PrestaShop: 9.0.2
- PHP: 8.1+
- Last tested: March 2026
