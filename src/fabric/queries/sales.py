from typing import Any

SALES_QUERIES: dict[str, str] = {
    "top_products": """
        SELECT p.product_name, SUM(od.quantity * od.unit_price) AS total
        FROM products p
        INNER JOIN order_details od ON p.product_id = od.product_id
        INNER JOIN orders o ON o.order_id = od.order_id
        WHERE YEAR(o.order_date) = :year
        GROUP BY p.product_name
        ORDER BY total DESC
        OFFSET 0 ROWS FETCH NEXT :limit ROWS ONLY
    """,
    "sales_by_country": """
        SELECT c.country, SUM(od.quantity * od.unit_price) AS total
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        INNER JOIN order_details od ON o.order_id = od.order_id
        WHERE YEAR(o.order_date) = :year
        GROUP BY c.country
        ORDER BY total DESC
    """,
    "sales_by_category": """
        SELECT cat.category_name, SUM(od.quantity * od.unit_price) AS total
        FROM categories cat
        INNER JOIN products p ON cat.category_id = p.category_id
        INNER JOIN order_details od ON p.product_id = od.product_id
        INNER JOIN orders o ON o.order_id = od.order_id
        WHERE YEAR(o.order_date) = :year
        GROUP BY cat.category_name
        ORDER BY total DESC
    """,
    "orders_by_year": """
        SELECT YEAR(o.order_date) AS year, COUNT(*) AS order_count
        FROM orders o
        WHERE YEAR(o.order_date) = :year
        GROUP BY YEAR(o.order_date)
    """,
}


def get_sales_query(name: str) -> str:
    try:
        return SALES_QUERIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown sales query name: {name}") from exc


def build_sales_params(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}
