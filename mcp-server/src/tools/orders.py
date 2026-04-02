from src.webservice_api import ws_get, ws_put
from src.database import query, table


def list_orders(
    status_id: int | None = None,
    customer_id: int | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """List orders with optional filters."""
    params: dict = {
        "display": "[id,reference,id_customer,current_state,date_add,total_paid_tax_incl,payment]",
    }
    if limit:
        params["limit"] = f"{offset},{limit}"
    if status_id is not None:
        params["filter[current_state]"] = str(status_id)
    if customer_id is not None:
        params["filter[id_customer]"] = str(customer_id)
    if date_from:
        params["filter[date_add]"] = f"[{date_from},{date_to or '2099-12-31'}]"
    if date_to and not date_from:
        params["filter[date_add]"] = f"[2000-01-01,{date_to}]"
    params["sort"] = "[date_add_DESC]"

    return ws_get("orders", params=params)


def get_order(order_id: int) -> dict:
    """Get full order details including line items."""
    order = ws_get("orders", order_id)
    return order


def update_order_status(order_id: int, new_status_id: int) -> str:
    """Change order status."""
    current = ws_get("orders", order_id)
    order = current.get("order", current)

    xml_parts = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        "<prestashop>",
        "<order>",
        f"  <id>{order_id}</id>",
        f"  <current_state>{new_status_id}</current_state>",
        "</order>",
        "</prestashop>",
    ]
    resp = ws_put("orders", order_id, "\n".join(xml_parts))
    return f"Order {order_id} status updated to {new_status_id} (HTTP {resp.status_code})"


def get_order_summary(date_from: str, date_to: str) -> list[dict]:
    """Revenue and order count for a date range via direct SQL."""
    sql = f"""
        SELECT
            COUNT(*) AS order_count,
            COALESCE(SUM(total_paid_tax_incl), 0) AS total_revenue,
            COALESCE(AVG(total_paid_tax_incl), 0) AS avg_order_value,
            MIN(total_paid_tax_incl) AS min_order,
            MAX(total_paid_tax_incl) AS max_order
        FROM {table('orders')}
        WHERE date_add BETWEEN %s AND %s
          AND valid = 1
    """
    return query(sql, (date_from, date_to))
