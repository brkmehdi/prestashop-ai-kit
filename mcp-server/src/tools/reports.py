from src.database import query, table


def sales_report(date_from: str, date_to: str, group_by: str = "day") -> list[dict]:
    """Revenue by period, optionally grouped by day/month/category."""
    if group_by == "category":
        sql = f"""
            SELECT
                cl.name AS category,
                COUNT(DISTINCT o.id_order) AS order_count,
                SUM(od.product_quantity) AS units_sold,
                SUM(od.total_price_tax_incl) AS revenue
            FROM {table('orders')} o
            JOIN {table('order_detail')} od ON o.id_order = od.id_order
            JOIN {table('product')} p ON od.product_id = p.id_product
            JOIN {table('category_lang')} cl ON p.id_category_default = cl.id_category AND cl.id_lang = 1
            WHERE o.date_add BETWEEN %s AND %s AND o.valid = 1
            GROUP BY cl.name
            ORDER BY revenue DESC
        """
    elif group_by == "month":
        sql = f"""
            SELECT
                DATE_FORMAT(o.date_add, '%%Y-%%m') AS period,
                COUNT(*) AS order_count,
                SUM(o.total_paid_tax_incl) AS revenue
            FROM {table('orders')} o
            WHERE o.date_add BETWEEN %s AND %s AND o.valid = 1
            GROUP BY period
            ORDER BY period
        """
    else:
        sql = f"""
            SELECT
                DATE(o.date_add) AS period,
                COUNT(*) AS order_count,
                SUM(o.total_paid_tax_incl) AS revenue
            FROM {table('orders')} o
            WHERE o.date_add BETWEEN %s AND %s AND o.valid = 1
            GROUP BY period
            ORDER BY period
        """
    return query(sql, (date_from, date_to))


def stock_alerts(threshold: int = 5) -> list[dict]:
    """Products below a stock threshold."""
    sql = f"""
        SELECT
            p.id_product,
            pl.name,
            p.reference,
            sa.quantity AS stock
        FROM {table('product')} p
        JOIN {table('product_lang')} pl ON p.id_product = pl.id_product AND pl.id_lang = 1
        JOIN {table('stock_available')} sa ON p.id_product = sa.id_product AND sa.id_product_attribute = 0
        WHERE sa.quantity <= %s AND p.active = 1
        ORDER BY sa.quantity ASC
    """
    return query(sql, (threshold,))


def seo_audit() -> list[dict]:
    """Products missing meta descriptions, titles, or image alt text."""
    sql = f"""
        SELECT
            p.id_product,
            pl.name,
            pl.meta_title,
            pl.meta_description,
            pl.link_rewrite,
            CASE WHEN pl.meta_title = '' OR pl.meta_title IS NULL THEN 'missing' ELSE 'ok' END AS meta_title_status,
            CASE WHEN pl.meta_description = '' OR pl.meta_description IS NULL THEN 'missing' ELSE 'ok' END AS meta_desc_status
        FROM {table('product')} p
        JOIN {table('product_lang')} pl ON p.id_product = pl.id_product AND pl.id_lang = 1
        WHERE p.active = 1
          AND (pl.meta_title = '' OR pl.meta_title IS NULL
               OR pl.meta_description = '' OR pl.meta_description IS NULL)
        ORDER BY p.id_product
    """
    return query(sql)


def abandoned_carts(days: int = 30) -> list[dict]:
    """Carts not converted to orders in the last N days."""
    sql = f"""
        SELECT
            c.id_cart,
            c.id_customer,
            cu.email,
            cu.firstname,
            cu.lastname,
            c.date_add AS cart_date,
            COUNT(cp.id_product) AS product_count
        FROM {table('cart')} c
        JOIN {table('customer')} cu ON c.id_customer = cu.id_customer
        JOIN {table('cart_product')} cp ON c.id_cart = cp.id_cart
        LEFT JOIN {table('orders')} o ON c.id_cart = o.id_cart
        WHERE o.id_order IS NULL
          AND c.id_customer > 0
          AND c.date_add >= DATE_SUB(NOW(), INTERVAL %s DAY)
        GROUP BY c.id_cart
        ORDER BY c.date_add DESC
        LIMIT 100
    """
    return query(sql, (days,))


def top_customers(limit: int = 20) -> list[dict]:
    """Customers ranked by total spending."""
    sql = f"""
        SELECT
            c.id_customer,
            c.firstname,
            c.lastname,
            c.email,
            COUNT(o.id_order) AS order_count,
            SUM(o.total_paid_tax_incl) AS total_spent,
            MAX(o.date_add) AS last_order_date
        FROM {table('customer')} c
        JOIN {table('orders')} o ON c.id_customer = o.id_customer AND o.valid = 1
        WHERE c.deleted = 0
        GROUP BY c.id_customer
        ORDER BY total_spent DESC
        LIMIT %s
    """
    return query(sql, (limit,))
