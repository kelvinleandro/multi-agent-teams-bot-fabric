

from typing import Any

import toon_format
from langchain_core.tools import tool

from src.fabric.queries.customers import build_customer_params, get_customer_query
from src.fabric.sql import FabricSQLClient


def build_get_customers_by_country_tool(fabric_client: FabricSQLClient):
    @tool
    def get_customers_by_country(country: str) -> str:
        """Return customers located in a specific country.

        Parameter:
        - country: country name, such as 'USA' or 'Germany'.
        """
        if not country or not country.strip():
            raise ValueError("country must be provided.")

        query = get_customer_query("customers_by_country")
        params = build_customer_params(country=country)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "customers_by_country", "params": params, "rows": rows})

    return get_customers_by_country


def build_get_top_customers_tool(fabric_client: FabricSQLClient):
    @tool
    def get_top_customers(limit: int) -> str:
        """Return the customers with the largest revenue contribution.

        Parameter:
        - limit: integer number of customers to return, for example 10.
        """
        if limit <= 0:
            raise ValueError("limit must be greater than zero.")

        query = get_customer_query("top_customers")
        params = build_customer_params(limit=limit)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "top_customers", "params": params, "rows": rows})

    return get_top_customers


def build_get_customer_order_history_tool(fabric_client: FabricSQLClient):
    @tool
    def get_customer_order_history(customer_id: str) -> str:
        """Return the order history for one customer.

        Parameter:
        - customer_id: exact customer identifier, for example 'ALFKI'.
        """
        if not customer_id or not customer_id.strip():
            raise ValueError("customer_id must be provided.")

        query = get_customer_query("customer_order_history")
        params = build_customer_params(customer_id=customer_id)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "customer_order_history", "params": params, "rows": rows})

    return get_customer_order_history


def build_get_customer_count_by_country_tool(fabric_client: FabricSQLClient):
    @tool
    def get_customer_count_by_country(country: str) -> str:
        """Return the count of customers in a country.

        Parameter:
        - country: country name, such as 'USA'.
        """
        if not country or not country.strip():
            raise ValueError("country must be provided.")

        query = get_customer_query("customer_count_by_country")
        params = build_customer_params(country=country)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "customer_count_by_country", "params": params, "rows": rows})

    return get_customer_count_by_country
