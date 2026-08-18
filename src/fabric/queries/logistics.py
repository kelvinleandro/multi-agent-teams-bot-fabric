from typing import Any

LOGISTICS_QUERIES: dict[str, str] = {
    "freight_costs_by_shipper": """
        SELECT s.company_name AS shipper_name, SUM(o.freight) AS total_freight
        FROM shippers s
        INNER JOIN orders o ON s.shipper_id = o.ship_via
        WHERE YEAR(o.order_date) = :year
        GROUP BY s.company_name
        ORDER BY total_freight DESC
    """,
    "delayed_orders": """
        SELECT order_id, customer_id, order_date, required_date, shipped_date
        FROM orders
        WHERE shipped_date > required_date
        ORDER BY shipped_date DESC
    """
}

def get_logistics_query(name: str) -> str:
    try:
        return LOGISTICS_QUERIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown logistics query name: {name}") from exc

def build_logistics_params(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}
