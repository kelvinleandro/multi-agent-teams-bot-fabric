from src.agents.tools.metadata import build_list_tables_tool, build_show_schema_tool
from src.agents.tools.sales import build_get_top_products_tool
from src.agents.tools.hr import build_get_top_employees_by_sales_tool
from src.tests.fixtures.fake_fabric_client import FakeFabricClient
import toon_format


def test_list_tables_returns_dynamic_fabric_metadata():
    client = FakeFabricClient()
    list_tables = build_list_tables_tool(client)

    tables = list_tables.invoke({})
    assert set(tables) == {"orders", "order_details", "products", "categories", "customers", "employees", "shippers", "suppliers"}
    assert "fake_table_123" not in tables


def test_show_schema_returns_table_metadata_from_fabric():
    client = FakeFabricClient()
    show_schema = build_show_schema_tool(client)

    schema = toon_format.decode(show_schema.invoke({"table_name": "products"}))
    assert schema["table"] == "products"
    assert "product_id" in schema["columns"]

    try:
        show_schema.invoke({"table_name": "non_existent_table"})
        raise AssertionError("Expected access error")
    except ValueError:
        pass


def test_get_top_products_uses_predefined_query_and_validated_params():
    client = FakeFabricClient()
    get_top_products = build_get_top_products_tool(client)
    result = toon_format.decode(get_top_products.invoke({"year": 1997, "limit": 5}))

    assert result["rows"][0]["product_name"] == "Chai"
    assert result["rows"][0]["total"] == 1000.0
    assert "top_products" in result["query_name"].lower() or "top_products" in str(result)
    assert client.executed[0]["params"] == {"year": 1997, "limit": 5}


def test_get_top_employees_by_sales():
    client = FakeFabricClient()
    get_top_employees = build_get_top_employees_by_sales_tool(client)
    result = toon_format.decode(get_top_employees.invoke({"year": 1997, "limit": 3}))

    assert "top_employees_by_sales" in result["query_name"]
    assert client.executed[0]["params"] == {"year": 1997, "limit": 3}
