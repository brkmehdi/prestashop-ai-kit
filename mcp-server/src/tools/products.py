from src.admin_api import admin_api_get
from src.webservice_api import ws_get, ws_get_schema, ws_put, ws_post
from src.database import query, execute, table


def list_products(
    category_id: int | None = None,
    active: bool | None = None,
    price_min: float | None = None,
    price_max: float | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """List products using the Webservice API with optional filters."""
    params: dict = {}
    filters = []
    if category_id is not None:
        filters.append(f"filter[id_category_default]={category_id}")
    if active is not None:
        filters.append(f"filter[active]={'1' if active else '0'}")
    if limit:
        params["limit"] = f"{offset},{limit}"
    params["display"] = "[id,name,price,active,id_category_default,reference,quantity]"

    for f in filters:
        key, val = f.split("=", 1)
        params[key] = val

    data = ws_get("products", params=params)
    return data


def get_product(product_id: int) -> dict:
    """Get detailed product info, preferring Admin API with Webservice fallback."""
    try:
        return admin_api_get("products", product_id)
    except Exception:
        data = ws_get("products", product_id)
        return data


def update_product(product_id: int, fields: dict) -> str:
    """Update product fields via Webservice API.

    fields: dict of field names to new values, e.g. {"name": "New Name", "price": "29.99"}
    """
    # Get current product XML
    current = ws_get("products", product_id)
    product = current.get("product", current)

    # Build XML from current data + overrides
    xml_parts = ["<?xml version='1.0' encoding='UTF-8'?>", "<prestashop>", "<product>"]
    skip_keys = {"manufacturer_name", "quantity", "associations", "position_in_category"}
    for key, val in product.items():
        if key in skip_keys:
            continue
        new_val = fields.get(key, val)
        if isinstance(new_val, dict) and "value" in new_val:
            new_val = new_val["value"]
        elif isinstance(new_val, dict) and "language" in new_val:
            langs = new_val["language"]
            if isinstance(langs, list):
                xml_parts.append(f"  <{key}>")
                for lang in langs:
                    lid = lang.get("attrs", lang).get("id", lang.get("id", "1"))
                    text = fields.get(key, lang.get("value", ""))
                    if isinstance(text, dict):
                        text = text.get("value", "")
                    xml_parts.append(f'    <language id="{lid}"><![CDATA[{text}]]></language>')
                xml_parts.append(f"  </{key}>")
                continue
        xml_parts.append(f"  <{key}><![CDATA[{new_val}]]></{key}>")
    xml_parts.extend(["</product>", "</prestashop>"])

    xml_body = "\n".join(xml_parts)
    resp = ws_put("products", product_id, xml_body)
    return f"Product {product_id} updated (HTTP {resp.status_code})"


def create_product(name: str, price: str, category_id: int = 2, **extra_fields) -> str:
    """Create a new product via Webservice API."""
    schema_xml = ws_get_schema("products")
    # Build minimal product XML
    fields = {
        "name": name,
        "price": price,
        "id_category_default": str(category_id),
        "active": "1",
        "state": "1",
        "id_tax_rules_group": "1",
        **extra_fields,
    }
    xml_parts = ["<?xml version='1.0' encoding='UTF-8'?>", "<prestashop>", "<product>"]
    for key, val in fields.items():
        if key == "name":
            xml_parts.append(f'  <{key}><language id="1"><![CDATA[{val}]]></language></{key}>')
        else:
            xml_parts.append(f"  <{key}><![CDATA[{val}]]></{key}>")
    xml_parts.extend(["</product>", "</prestashop>"])

    resp = ws_post("products", "\n".join(xml_parts))
    return f"Product created (HTTP {resp.status_code})"


def bulk_update_products(updates: list[dict]) -> str:
    """Bulk update products via direct SQL.

    updates: list of dicts with 'id' and fields to update.
    Example: [{"id": 1, "price": "29.99"}, {"id": 2, "price": "19.99"}]
    """
    if not updates:
        return "No updates provided"

    results = []
    for upd in updates:
        pid = upd.pop("id")
        set_clauses = ", ".join(f"{k} = %s" for k in upd.keys())
        sql = f"UPDATE {table('product')} SET {set_clauses} WHERE id_product = %s"
        params = (*upd.values(), pid)
        affected = execute(sql, params)
        results.append(f"Product {pid}: {affected} row(s) affected")

    # Also update the shop table for price changes
    for upd_orig in updates:
        pid = upd_orig.get("id")
        if "price" in upd_orig:
            execute(
                f"UPDATE {table('product_shop')} SET price = %s WHERE id_product = %s",
                (upd_orig["price"], pid),
            )

    return "\n".join(results)
