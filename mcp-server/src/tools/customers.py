from src.webservice_api import ws_get
from src.database import query, table


def list_customers(
    active: bool | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """List customers with optional filters."""
    params: dict = {
        "display": "[id,firstname,lastname,email,active,date_add,newsletter]",
    }
    if limit:
        params["limit"] = f"{offset},{limit}"
    if active is not None:
        params["filter[active]"] = "1" if active else "0"
    return ws_get("customers", params=params)


def get_customer(customer_id: int) -> dict:
    """Get customer details."""
    return ws_get("customers", customer_id)


def search_customers(search_query: str) -> dict:
    """Search customers by name or email."""
    params = {
        "display": "[id,firstname,lastname,email,active,date_add]",
        "filter[email]": f"%{search_query}%",
    }
    result = ws_get("customers", params=params)
    # If no results by email, try by lastname
    customers = result.get("customers", [])
    if not customers:
        params.pop("filter[email]")
        params["filter[lastname]"] = f"%{search_query}%"
        result = ws_get("customers", params=params)
    return result


def get_customer_segments() -> list[dict]:
    """Group customers by order count and total spent via direct SQL."""
    sql = f"""
        SELECT
            c.id_customer,
            c.firstname,
            c.lastname,
            c.email,
            COUNT(o.id_order) AS order_count,
            COALESCE(SUM(o.total_paid_tax_incl), 0) AS total_spent,
            CASE
                WHEN COUNT(o.id_order) = 0 THEN 'inactive'
                WHEN COUNT(o.id_order) = 1 THEN 'one-time'
                WHEN COUNT(o.id_order) BETWEEN 2 AND 5 THEN 'returning'
                ELSE 'loyal'
            END AS segment
        FROM {table('customer')} c
        LEFT JOIN {table('orders')} o ON c.id_customer = o.id_customer AND o.valid = 1
        WHERE c.deleted = 0
        GROUP BY c.id_customer
        ORDER BY total_spent DESC
        LIMIT 100
    """
    return query(sql)
