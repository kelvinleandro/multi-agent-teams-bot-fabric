

from typing import Any

import toon_format
from langchain_core.tools import tool

from src.fabric.queries.sales import build_sales_params, get_sales_query
from src.fabric.sql import FabricSQLClient


def build_get_top_products_tool(fabric_client: FabricSQLClient):
    @tool
    def get_top_products(year: int, limit: int) -> str:
        """Return the leading products by revenue for a specific year.

        Parameters:
        - year: integer year, for example 1997.
        - limit: integer number of rows to return, for example 5.

        This tool executes a predefined application-controlled query. It never accepts raw SQL.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")
        if limit <= 0:
            raise ValueError("limit must be greater than zero.")

        query = get_sales_query("top_products")
        params = build_sales_params(year=year, limit=limit)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "top_products", "params": params, "rows": rows})

    return get_top_products


def build_get_sales_by_country_tool(fabric_client: FabricSQLClient):
    @tool
    def get_sales_by_country(year: int) -> str:
        """Return total sales grouped by customer country for a specific year.

        Parameter:
        - year: integer year, such as 1997.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")

        query = get_sales_query("sales_by_country")
        params = build_sales_params(year=year)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "sales_by_country", "params": params, "rows": rows})

    return get_sales_by_country


def build_get_sales_by_category_tool(fabric_client: FabricSQLClient):
    @tool
    def get_sales_by_category(year: int) -> str:
        """Return total sales grouped by product category for a specific year.

        Parameter:
        - year: integer year, such as 1997.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")

        query = get_sales_query("sales_by_category")
        params = build_sales_params(year=year)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "sales_by_category", "params": params, "rows": rows})

    return get_sales_by_category


def build_get_orders_by_year_tool(fabric_client: FabricSQLClient):
    @tool
    def get_orders_by_year(year: int) -> str:
        """Return the count of orders for a specific year.

        Parameter:
        - year: integer year, such as 1997.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")

        query = get_sales_query("orders_by_year")
        params = build_sales_params(year=year)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "orders_by_year", "params": params, "rows": rows})

    return get_orders_by_year
