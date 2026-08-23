from typing import Any

INVENTORY_QUERIES: dict[str, str] = {
    "low_stock_products": """
        SELECT product_id, product_name, units_in_stock, units_on_order, reorder_level
        FROM products
        WHERE units_in_stock + units_on_order <= :threshold
        ORDER BY units_in_stock ASC
    """,
    "products_by_supplier": """
        SELECT p.product_id, p.product_name, s.company_name AS supplier_name, p.unit_price
        FROM products p
        INNER JOIN suppliers s ON p.supplier_id = s.supplier_id
        WHERE s.company_name = :supplier_name
        ORDER BY p.product_name
    """,
    "discontinued_products": """
        SELECT product_id, product_name
        FROM products
        WHERE discontinued = 1
        ORDER BY product_name
    """,
    "product_stock": """
        SELECT product_id, product_name, units_in_stock, units_on_order, reorder_level
        FROM products
        WHERE product_name = :product_name
    """
}

def get_inventory_query(name: str) -> str:
    try:
        return INVENTORY_QUERIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown inventory query name: {name}") from exc

def build_inventory_params(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}
