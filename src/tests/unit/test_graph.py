from unittest.mock import patch, MagicMock
from src.agents.graph import supervisor_node, RoutePlan, Task


@patch("src.agents.graph.create_agent")
@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_routes_sales_queries_to_sales(mock_chat, mock_create_agent):
    mock_agent = MagicMock()
    mock_create_agent.return_value = mock_agent
    
    plan = RoutePlan(tasks=[Task(agent_name="sales", question="Quero ver os produtos mais vendidos em 1997")])
    mock_agent.invoke.return_value = {"structured_response": plan}
    
    state = {"user_input": "Quero ver os produtos mais vendidos em 1997"}
    result = supervisor_node(state)
    
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["agent_name"] == "sales"


@patch("src.agents.graph.create_agent")
@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_routes_multiple_queries_to_correct_agents(mock_chat, mock_create_agent):
    mock_agent = MagicMock()
    mock_create_agent.return_value = mock_agent
    
    plan = RoutePlan(tasks=[
        Task(agent_name="customer", question="Mostre o histórico do cliente ALFKI"),
        Task(agent_name="hr", question="Quem é o gerente do funcionario 3?")
    ])
    mock_agent.invoke.return_value = {"structured_response": plan}
    
    state = {"user_input": "Mostre o histórico do cliente ALFKI e quem é o gerente do funcionario 3?"}
    result = supervisor_node(state)
    
    assert len(result["tasks"]) == 2
    assert result["tasks"][0]["agent_name"] == "customer"
    assert result["tasks"][1]["agent_name"] == "hr"


@patch("src.agents.graph.create_agent")
@patch("src.agents.graph.ChatOpenAI")
def test_supervisor_merges_multiple_queries_for_same_agent(mock_chat, mock_create_agent):
    mock_agent = MagicMock()
    mock_create_agent.return_value = mock_agent
    
    plan = RoutePlan(tasks=[
        Task(agent_name="sales", question="Qual a receita de 1997?"),
        Task(agent_name="sales", question="E quais os 5 produtos mais vendidos?")
    ])
    mock_agent.invoke.return_value = {"structured_response": plan}
    
    state = {"user_input": "Qual a receita de 1997 e quais os 5 produtos mais vendidos?"}
    result = supervisor_node(state)
    
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["agent_name"] == "sales"
    assert "Qual a receita de 1997" in result["tasks"][0]["question"]
    assert "E quais os 5 produtos mais vendidos" in result["tasks"][0]["question"]
