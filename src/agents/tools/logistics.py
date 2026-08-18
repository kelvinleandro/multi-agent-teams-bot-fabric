from typing import Any

from langchain_core.tools import tool

from src.fabric.queries.logistics import build_logistics_params, get_logistics_query
from src.fabric.sql import FabricSQLClient


def build_get_freight_costs_by_shipper_tool(fabric_client: FabricSQLClient):
    @tool
    def get_freight_costs_by_shipper(year: int) -> dict[str, Any]:
        """Return total freight costs grouped by shipper for a specific year.

        Parameter:
        - year: integer year, such as 1997.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")

        query = get_logistics_query("freight_costs_by_shipper")
        params = build_logistics_params(year=year)
        rows = fabric_client.fetch_all(query, params=params)
        return {"query_name": "freight_costs_by_shipper", "params": params, "rows": rows}

    return get_freight_costs_by_shipper


def build_get_delayed_orders_tool(fabric_client: FabricSQLClient):
    @tool
    def get_delayed_orders() -> dict[str, Any]:
        """Return a list of delayed orders (where shipped_date > required_date)."""
        query = get_logistics_query("delayed_orders")
        rows = fabric_client.fetch_all(query)
        return {"query_name": "delayed_orders", "params": {}, "rows": rows}

    return get_delayed_orders
