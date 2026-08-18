from unittest.mock import patch, MagicMock
from src.agents.graph import route_request


@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_routes_sales_queries_to_sales(mock_chat):
    mock_instance = mock_chat.return_value
    mock_instance.invoke.return_value = MagicMock(content="sales")
    assert route_request("Quero ver os produtos mais vendidos em 1997") == "sales"


@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_routes_customer_queries_to_customer(mock_chat):
    mock_instance = mock_chat.return_value
    mock_instance.invoke.return_value = MagicMock(content="customer")
    assert route_request("Mostre o histórico de pedidos do cliente ALFKI") == "customer"


@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_routes_general_queries_to_general(mock_chat):
    mock_instance = mock_chat.return_value
    mock_instance.invoke.return_value = MagicMock(content="general")
    assert route_request("Explique como funciona esta aplicação") == "general"
