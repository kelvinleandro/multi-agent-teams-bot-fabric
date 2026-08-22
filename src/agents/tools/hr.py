from typing import Any

import toon_format
from langchain_core.tools import tool

from src.fabric.queries.hr import build_hr_params, get_hr_query
from src.fabric.sql import FabricSQLClient


def build_get_top_employees_by_sales_tool(fabric_client: FabricSQLClient):
    @tool
    def get_top_employees_by_sales(year: int, limit: int = 5) -> str:
        """Return the top employees by total sales revenue for a specific year.

        Parameters:
        - year: integer year, such as 1997.
        - limit: integer number of employees to return, default 5.
        """
        if not 1900 <= year <= 2100:
            raise ValueError("year must be a valid year between 1900 and 2100.")
        if limit <= 0:
            raise ValueError("limit must be greater than zero.")

        query = get_hr_query("top_employees_by_sales")
        params = build_hr_params(year=year, limit=limit)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "top_employees_by_sales", "params": params, "rows": rows})

    return get_top_employees_by_sales


def build_get_employee_hierarchy_tool(fabric_client: FabricSQLClient):
    @tool
    def get_employee_hierarchy(employee_id: int) -> str:
        """Return the manager of a specific employee.

        Parameter:
        - employee_id: exact employee identifier, for example 1.
        """
        if employee_id <= 0:
            raise ValueError("employee_id must be greater than zero.")

        query = get_hr_query("employee_hierarchy")
        params = build_hr_params(employee_id=employee_id)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "employee_hierarchy", "params": params, "rows": rows})

    return get_employee_hierarchy


def build_get_orders_handled_by_employee_tool(fabric_client: FabricSQLClient):
    @tool
    def get_orders_handled_by_employee(first_name: str) -> str:
        """Return the total number of orders handled by an employee based on their first name.

        Parameter:
        - first_name: the first name of the employee (e.g. 'Nancy').
        """
        if not first_name or not first_name.strip():
            raise ValueError("first_name must be provided.")

        query = get_hr_query("orders_by_employee")
        params = build_hr_params(first_name=first_name)
        rows = fabric_client.fetch_all(query, params=params)
        return toon_format.encode({"query_name": "orders_by_employee", "params": params, "rows": rows})

    return get_orders_handled_by_employee
