

from typing import Any

import toon_format
from langchain_core.tools import tool

from src.fabric.sql import FabricSQLClient


def build_list_tables_tool(fabric_client: FabricSQLClient):
    @tool
    def list_tables() -> list[str]:
        """List all tables available in the configured Fabric lakehouse schema.

        Use this first when you need to discover the available data sources. It does not execute business logic and does not allow arbitrary SQL.
        Return value: a list of table names, such as ['customers', 'orders', 'products'].
        You can pass no arguments.
        """
        tables = fabric_client.list_tables()
        return sorted(tables)

    return list_tables


def build_show_schema_tool(fabric_client: FabricSQLClient):
    @tool
    def show_schema(table_name: str) -> str:
        """Display the columns and types for a specific table in the agent's allowed table scope.

        Inputs:
        - table_name: exact table name to inspect, for example 'products' or 'orders'.

        Rules:
        - Use only a table name returned by list_tables().
        - Only inspect tables within the allowed scope for this agent.
        - Do not pass SQL text or any custom query.
        """
        table = (table_name or "").strip()
        if not table:
            raise ValueError("table_name is required.")
        return toon_format.encode(fabric_client.show_schema(table))

    return show_schema
