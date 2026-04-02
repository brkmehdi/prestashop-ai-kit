import argparse
import json
import logging
from mcp.server.fastmcp import FastMCP

from src.tools import products, orders, customers, categories, reports, cms

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("prestashop-mcp")

mcp = FastMCP("prestashop", instructions="PrestaShop 9 store management server.")


# ── Product Tools ──────────────────────────────────────────────

@mcp.tool()
def list_products(
    category_id: int | None = None,
    active: bool | None = None,
    price_min: float | None = None,
    price_max: float | None = None,
    limit: int = 50,
    offset: int = 0,
) -> str:
    """List all products with optional filters (category, active status, price range)."""
    result = products.list_products(category_id, active, price_min, price_max, limit, offset)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_product(product_id: int) -> str:
    """Get detailed product info by ID (uses Admin API with Webservice fallback)."""
    result = products.get_product(product_id)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def update_product(product_id: int, fields: str) -> str:
    """Update product fields. fields: JSON string like '{"name": "New Name", "price": "29.99"}'."""
    return products.update_product(product_id, json.loads(fields))


@mcp.tool()
def create_product(name: str, price: str, category_id: int = 2) -> str:
    """Create a new product with name, price, and category."""
    return products.create_product(name, price, category_id)


@mcp.tool()
def bulk_update_products(updates: str) -> str:
    """Bulk update products via SQL. updates: JSON array like '[{"id":1,"price":"29.99"}]'."""
    return products.bulk_update_products(json.loads(updates))


# ── Order Tools ────────────────────────────────────────────────

@mcp.tool()
def list_orders(
    status_id: int | None = None,
    customer_id: int | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> str:
    """List orders with optional filters (status, customer, date range)."""
    result = orders.list_orders(status_id, customer_id, date_from, date_to, limit, offset)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_order(order_id: int) -> str:
    """Get full order details including line items."""
    result = orders.get_order(order_id)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def update_order_status(order_id: int, new_status_id: int) -> str:
    """Change order status (e.g., mark as shipped). Common statuses: 1=Awaiting check, 2=Payment accepted, 3=Processing, 4=Shipped, 5=Delivered."""
    return orders.update_order_status(order_id, new_status_id)


@mcp.tool()
def get_order_summary(date_from: str, date_to: str) -> str:
    """Revenue and order count for a date range (SQL). Format: YYYY-MM-DD."""
    result = orders.get_order_summary(date_from, date_to)
    return json.dumps(result, default=str, ensure_ascii=False)


# ── Customer Tools ─────────────────────────────────────────────

@mcp.tool()
def list_customers(active: bool | None = None, limit: int = 50, offset: int = 0) -> str:
    """List customers with optional active filter."""
    result = customers.list_customers(active, limit, offset)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_customer(customer_id: int) -> str:
    """Get customer details by ID."""
    result = customers.get_customer(customer_id)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def search_customers(search_query: str) -> str:
    """Search customers by name or email."""
    result = customers.search_customers(search_query)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_customer_segments() -> str:
    """Group customers by order count and total spent (SQL). Returns segment labels: inactive, one-time, returning, loyal."""
    result = customers.get_customer_segments()
    return json.dumps(result, default=str, ensure_ascii=False)


# ── Category Tools ─────────────────────────────────────────────

@mcp.tool()
def list_categories(limit: int = 100, offset: int = 0) -> str:
    """List all categories with hierarchy info."""
    result = categories.list_categories(limit, offset)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_category(category_id: int) -> str:
    """Get category details by ID (uses Admin API with Webservice fallback)."""
    result = categories.get_category(category_id)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def create_category(name: str, parent_id: int = 2, active: bool = True) -> str:
    """Create a new category."""
    return categories.create_category(name, parent_id, active)


@mcp.tool()
def move_products_to_category(product_ids: str, target_category_id: int) -> str:
    """Bulk reassign products to a category. product_ids: JSON array like '[1,2,3]'."""
    return categories.move_products_to_category(json.loads(product_ids), target_category_id)


# ── Report Tools ───────────────────────────────────────────────

@mcp.tool()
def sales_report(date_from: str, date_to: str, group_by: str = "day") -> str:
    """Revenue by period. group_by: 'day', 'month', or 'category'. Dates: YYYY-MM-DD."""
    result = reports.sales_report(date_from, date_to, group_by)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def stock_alerts(threshold: int = 5) -> str:
    """Products below a stock threshold (default: 5)."""
    result = reports.stock_alerts(threshold)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def seo_audit() -> str:
    """Products missing meta descriptions or meta titles."""
    result = reports.seo_audit()
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def abandoned_carts(days: int = 30) -> str:
    """Carts not converted to orders in the last N days."""
    result = reports.abandoned_carts(days)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def top_customers(limit: int = 20) -> str:
    """Customers ranked by total spending."""
    result = reports.top_customers(limit)
    return json.dumps(result, default=str, ensure_ascii=False)


# ── CMS Tools ─────────────────────────────────────────────────

@mcp.tool()
def list_cms_pages(limit: int = 50, offset: int = 0) -> str:
    """List all CMS pages."""
    result = cms.list_cms_pages(limit, offset)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def get_cms_page(cms_id: int) -> str:
    """Get CMS page content by ID."""
    result = cms.get_cms_page(cms_id)
    return json.dumps(result, default=str, ensure_ascii=False)


@mcp.tool()
def update_cms_page(cms_id: int, fields: str) -> str:
    """Update CMS page. fields: JSON string like '{"meta_title": "New Title", "content": "<p>HTML</p>"}'."""
    return cms.update_cms_page(cms_id, json.loads(fields))


@mcp.tool()
def create_cms_page(title: str, content: str, cms_category_id: int = 1, active: bool = True) -> str:
    """Create a new CMS page with title and HTML content."""
    return cms.create_cms_page(title, content, cms_category_id, active)


def main():
    parser = argparse.ArgumentParser(description="PrestaShop MCP Server")
    parser.add_argument(
        "--http", action="store_true",
        help="Run as HTTP (streamable-http) server on localhost:8000 instead of stdio",
    )
    parser.add_argument(
        "--port", type=int, default=8000,
        help="Port for HTTP mode (default: 8000)",
    )
    parser.add_argument(
        "--host", type=str, default="127.0.0.1",
        help="Host for HTTP mode (default: 127.0.0.1)",
    )
    args = parser.parse_args()

    if args.http:
        logger.info(f"Starting HTTP MCP server on {args.host}:{args.port}")
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
