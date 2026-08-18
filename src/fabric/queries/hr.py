from typing import Any

HR_QUERIES: dict[str, str] = {
    "top_employees_by_sales": """
        SELECT e.employee_id, e.first_name, e.last_name, SUM(od.quantity * od.unit_price) AS total_sales
        FROM employees e
        INNER JOIN orders o ON e.employee_id = o.employee_id
        INNER JOIN order_details od ON o.order_id = od.order_id
        WHERE YEAR(o.order_date) = :year
        GROUP BY e.employee_id, e.first_name, e.last_name
        ORDER BY total_sales DESC
        OFFSET 0 ROWS FETCH NEXT :limit ROWS ONLY
    """,
    "employee_hierarchy": """
        SELECT e1.first_name + ' ' + e1.last_name AS employee, 
               e2.first_name + ' ' + e2.last_name AS manager
        FROM employees e1
        LEFT JOIN employees e2 ON e1.reports_to = e2.employee_id
        WHERE e1.employee_id = :employee_id
    """,
    "orders_by_employee": """
        SELECT e.first_name, e.last_name, COUNT(o.order_id) AS total_orders
        FROM employees e
        LEFT JOIN orders o ON e.employee_id = o.employee_id
        WHERE e.first_name = :first_name
        GROUP BY e.first_name, e.last_name
    """
}

def get_hr_query(name: str) -> str:
    try:
        return HR_QUERIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown HR query name: {name}") from exc

def build_hr_params(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}
