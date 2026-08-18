from typing import Any

CUSTOMER_QUERIES: dict[str, str] = {
    "customers_by_country": """
        SELECT customer_id, company_name, city, country
        FROM customers
        WHERE country = :country
        ORDER BY company_name
    """,
    "top_customers": """
        SELECT c.customer_id, c.company_name, SUM(od.quantity * od.unit_price) AS total
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        INNER JOIN order_details od ON o.order_id = od.order_id
        GROUP BY c.customer_id, c.company_name
        ORDER BY total DESC
        OFFSET 0 ROWS FETCH NEXT :limit ROWS ONLY
    """,
    "customer_order_history": """
        SELECT o.order_id, o.order_date, SUM(od.quantity * od.unit_price) AS total
        FROM orders o
        INNER JOIN order_details od ON o.order_id = od.order_id
        WHERE o.customer_id = :customer_id
        GROUP BY o.order_id, o.order_date
        ORDER BY o.order_date DESC
    """,
    "customer_count_by_country": """
        SELECT country, COUNT(*) AS customer_count
        FROM customers
        WHERE country = :country
        GROUP BY country
    """,
}


def get_customer_query(name: str) -> str:
    try:
        return CUSTOMER_QUERIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown customer query name: {name}") from exc


def build_customer_params(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}
