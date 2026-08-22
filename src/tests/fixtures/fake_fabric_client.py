from typing import Any
from src.fabric.sql import FabricSQLClient


class FakeFabricClient(FabricSQLClient):
    def __init__(self, rows: list[dict[str, Any]] | None = None):
        self.rows = rows or [{"product_name": "Chai", "total": 1000.0}]
        self.executed = []
        self._schema = {
            "customers": {"table": "customers", "columns": ["customer_id", "company_name", "country", "city"]},
            "orders": {"table": "orders", "columns": ["order_id", "customer_id", "order_date", "ship_country"]},
            "order_details": {"table": "order_details", "columns": ["order_id", "product_id", "quantity", "unit_price"]},
            "products": {"table": "products", "columns": ["product_id", "product_name", "category_id", "unit_price"]},
            "categories": {"table": "categories", "columns": ["category_id", "category_name", "description"]},
            "employees": {"table": "employees", "columns": ["employee_id", "first_name", "last_name", "reports_to"]},
            "shippers": {"table": "shippers", "columns": ["shipper_id", "company_name"]},
            "suppliers": {"table": "suppliers", "columns": ["supplier_id", "company_name"]},
        }

    def fetch_all(self, query: str, params: dict[str, Any] | None = None):
        self.executed.append({"query": query, "params": params or {}})
        return self.rows

    def execute(self, query: str, params: dict[str, Any] | None = None):
        self.executed.append({"query": query, "params": params or {}})
        return self.rows

    def list_tables(self) -> list[str]:
        return sorted(self._schema)

    def show_schema(self, table_name: str) -> dict[str, Any]:
        table = (table_name or "").strip()
        if not table:
            raise ValueError("table_name must be provided.")
        if table not in self._schema:
            raise ValueError(f"Table '{table}' is not available.")
        return self._schema[table]
