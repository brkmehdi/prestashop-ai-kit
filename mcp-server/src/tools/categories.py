from src.admin_api import admin_api_get
from src.webservice_api import ws_get, ws_post
from src.database import execute, table


def list_categories(limit: int = 100, offset: int = 0) -> dict:
    """List all categories with hierarchy."""
    params = {
        "display": "[id,name,id_parent,active,level_depth,nb_products_recursive]",
    }
    if limit:
        params["limit"] = f"{offset},{limit}"
    return ws_get("categories", params=params)


def get_category(category_id: int) -> dict:
    """Get category details, preferring Admin API."""
    try:
        return admin_api_get("categories", category_id)
    except Exception:
        return ws_get("categories", category_id)


def create_category(name: str, parent_id: int = 2, active: bool = True) -> str:
    """Create a new category via Webservice API."""
    xml = f"""<?xml version='1.0' encoding='UTF-8'?>
<prestashop>
<category>
  <name><language id="1"><![CDATA[{name}]]></language></name>
  <link_rewrite><language id="1"><![CDATA[{name.lower().replace(' ', '-')}]]></language></link_rewrite>
  <id_parent>{parent_id}</id_parent>
  <active>{'1' if active else '0'}</active>
</category>
</prestashop>"""
    resp = ws_post("categories", xml)
    return f"Category created (HTTP {resp.status_code})"


def move_products_to_category(product_ids: list[int], target_category_id: int) -> str:
    """Bulk reassign products to a category via direct SQL."""
    if not product_ids:
        return "No product IDs provided"

    placeholders = ", ".join(["%s"] * len(product_ids))
    affected = execute(
        f"UPDATE {table('product')} SET id_category_default = %s WHERE id_product IN ({placeholders})",
        (target_category_id, *product_ids),
    )
    execute(
        f"UPDATE {table('product_shop')} SET id_category_default = %s WHERE id_product IN ({placeholders})",
        (target_category_id, *product_ids),
    )
    return f"Moved {affected} product(s) to category {target_category_id}"
