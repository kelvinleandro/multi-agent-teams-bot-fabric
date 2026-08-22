import pytest
import toon_format

from src.config.settings import get_settings
from src.fabric.sql import FabricSQLClientImpl

from src.agents.tools.metadata import build_list_tables_tool, build_show_schema_tool
from src.agents.tools.sales import (
    build_get_orders_by_year_tool,
    build_get_sales_by_category_tool,
    build_get_sales_by_country_tool,
    build_get_top_products_tool,
)
from src.agents.tools.customers import (
    build_get_customer_count_by_country_tool,
    build_get_customer_order_history_tool,
    build_get_customers_by_country_tool,
    build_get_top_customers_tool,
)
from src.agents.tools.inventory import (
    build_get_low_stock_products_tool,
    build_get_products_by_supplier_tool,
    build_get_discontinued_products_tool,
)
from src.agents.tools.hr import (
    build_get_top_employees_by_sales_tool,
    build_get_employee_hierarchy_tool,
    build_get_orders_handled_by_employee_tool,
)
from src.agents.tools.logistics import (
    build_get_freight_costs_by_shipper_tool,
    build_get_delayed_orders_tool,
)

# Skip all tests in this file if the integration endpoint is not configured
pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not get_settings().fabric_sql_endpoint,
        reason="FABRIC_SQL_ENDPOINT (or FABRIC_SQL_CONN_STRING) is not configured in .env",
    ),
]

@pytest.fixture(scope="module")
def fabric_client():
    """Fixture that provides a real FabricSQLClientImpl connected to the database."""
    endpoint = get_settings().fabric_sql_endpoint
    return FabricSQLClientImpl(endpoint=endpoint)


# --- METADATA ---

def test_list_tables_integration(fabric_client):
    tool = build_list_tables_tool(fabric_client)
    result = tool.invoke({})
    assert isinstance(result, list)
    assert len(result) > 0, "No tables found in the database"


def test_show_schema_integration(fabric_client):
    tool = build_show_schema_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"table_name": "products"}))
    assert result["table"] == "products"
    assert "columns" in result
    assert "schema" in result


# --- SALES ---

def test_get_top_products_integration(fabric_client):
    tool = build_get_top_products_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997, "limit": 3}))
    assert result["query_name"] == "top_products"
    assert isinstance(result["rows"], list)


def test_get_sales_by_country_integration(fabric_client):
    tool = build_get_sales_by_country_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997}))
    assert result["query_name"] == "sales_by_country"
    assert isinstance(result["rows"], list)


def test_get_sales_by_category_integration(fabric_client):
    tool = build_get_sales_by_category_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997}))
    assert result["query_name"] == "sales_by_category"
    assert isinstance(result["rows"], list)


def test_get_orders_by_year_integration(fabric_client):
    tool = build_get_orders_by_year_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997}))
    assert result["query_name"] == "orders_by_year"
    assert isinstance(result["rows"], list)


# --- CUSTOMERS ---

def test_get_customers_by_country_integration(fabric_client):
    tool = build_get_customers_by_country_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"country": "Brazil"}))
    assert result["query_name"] == "customers_by_country"
    assert isinstance(result["rows"], list)


def test_get_top_customers_integration(fabric_client):
    tool = build_get_top_customers_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"limit": 5}))
    assert result["query_name"] == "top_customers"
    assert isinstance(result["rows"], list)


def test_get_customer_order_history_integration(fabric_client):
    tool = build_get_customer_order_history_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"customer_id": "ALFKI"}))
    assert result["query_name"] == "customer_order_history"
    assert isinstance(result["rows"], list)


def test_get_customer_count_by_country_integration(fabric_client):
    tool = build_get_customer_count_by_country_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"country": "Brazil"}))
    assert result["query_name"] == "customer_count_by_country"
    assert isinstance(result["rows"], list)


# --- INVENTORY ---

def test_get_low_stock_products_integration(fabric_client):
    tool = build_get_low_stock_products_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"threshold": 10}))
    assert result["query_name"] == "low_stock_products"
    assert isinstance(result["rows"], list)


def test_get_products_by_supplier_integration(fabric_client):
    tool = build_get_products_by_supplier_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"supplier_name": "Exotic Liquids"}))
    assert result["query_name"] == "products_by_supplier"
    assert isinstance(result["rows"], list)


def test_get_discontinued_products_integration(fabric_client):
    tool = build_get_discontinued_products_tool(fabric_client)
    result = toon_format.decode(tool.invoke({}))
    assert result["query_name"] == "discontinued_products"
    assert isinstance(result["rows"], list)


# --- HR ---

def test_get_top_employees_by_sales_integration(fabric_client):
    tool = build_get_top_employees_by_sales_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997, "limit": 3}))
    assert result["query_name"] == "top_employees_by_sales"
    assert isinstance(result["rows"], list)


def test_get_employee_hierarchy_integration(fabric_client):
    tool = build_get_employee_hierarchy_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"employee_id": 2}))
    assert result["query_name"] == "employee_hierarchy"
    assert isinstance(result["rows"], list)


def test_get_orders_handled_by_employee_integration(fabric_client):
    tool = build_get_orders_handled_by_employee_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"first_name": "Nancy"}))
    assert result["query_name"] == "orders_by_employee"
    assert isinstance(result["rows"], list)


# --- LOGISTICS ---

def test_get_freight_costs_by_shipper_integration(fabric_client):
    tool = build_get_freight_costs_by_shipper_tool(fabric_client)
    result = toon_format.decode(tool.invoke({"year": 1997}))
    assert result["query_name"] == "freight_costs_by_shipper"
    assert isinstance(result["rows"], list)


def test_get_delayed_orders_integration(fabric_client):
    tool = build_get_delayed_orders_tool(fabric_client)
    result = toon_format.decode(tool.invoke({}))
    assert result["query_name"] == "delayed_orders"
    assert isinstance(result["rows"], list)
