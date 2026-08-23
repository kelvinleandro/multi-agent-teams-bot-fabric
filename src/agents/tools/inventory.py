from typing import Any

import toon_format
from langchain_core.tools import tool

from src.fabric.queries.inventory import build_inventory_params, get_inventory_query
from src.fabric.sql import FabricSQLClient


def build_get_low_stock_products_tool(fabric_client: FabricSQLClient):
    @tool
    def get_low_stock_products(threshold: int = 10) -> str:
        """Return products that have low stock (units_in_stock + units_on_order <= threshold).

        Parameters:
        - threshold: integer representing the maximum amount of stock, default 10.
        """
        if threshold < 0:
            raise ValueError("threshold must be non-negative.")

        query = get_inventory_query("low_stock_products")
        params = build_inventory_params(threshold=threshold)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "low_stock_products", "params": params, "rows": rows})

    return get_low_stock_products


def build_get_products_by_supplier_tool(fabric_client: FabricSQLClient):
    @tool
    def get_products_by_supplier(supplier_name: str) -> str:
        """Return products provided by a specific supplier.

        Parameter:
        - supplier_name: the name of the supplier company.
        """
        if not supplier_name or not supplier_name.strip():
            raise ValueError("supplier_name must be provided.")

        query = get_inventory_query("products_by_supplier")
        params = build_inventory_params(supplier_name=supplier_name)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "products_by_supplier", "params": params, "rows": rows})

    return get_products_by_supplier


def build_get_discontinued_products_tool(fabric_client: FabricSQLClient):
    @tool
    def get_discontinued_products() -> str:
        """Return a list of discontinued products."""
        query = get_inventory_query("discontinued_products")
        rows = fabric_client.fetch_all(query)
        return toon_format.encode({"query_name": "discontinued_products", "params": {}, "rows": rows})

    return get_discontinued_products


def build_get_product_stock_tool(fabric_client: FabricSQLClient):
    @tool
    def get_product_stock(product_name: str) -> str:
        """Return the current stock level for a specific product by its exact name.

        Parameter:
        - product_name: the exact product name, for example 'Chai' or 'Manjimup Dried Apples'.
        """
        if not product_name or not product_name.strip():
            raise ValueError("product_name must be provided.")

        query = get_inventory_query("product_stock")
        params = build_inventory_params(product_name=product_name)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "product_stock", "params": params, "rows": rows})

    return get_product_stock
