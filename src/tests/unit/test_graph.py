from unittest.mock import patch, MagicMock
from src.agents.graph import orchestrator_node, create_agent_graph


def test_create_agent_graph_compiles():
    # Verify that the graph builds and compiles without errors.
    graph = create_agent_graph().compile()
    assert graph is not None


@patch("src.agents.graph.create_agent")
@patch("src.agents.graph.ChatOpenAI")
def test_orchestrator_node(mock_chat, mock_create_agent):
    mock_agent = MagicMock()
    mock_create_agent.return_value = mock_agent
    
    # Mock the response from the agent
    mock_response = MagicMock()
    mock_response.content = "This is a response from the orchestrator."
    mock_agent.invoke.return_value = {"messages": [mock_response]}
    
    state = {"user_input": "Quero ver os produtos mais vendidos em 1997"}
    result = orchestrator_node(state)
    
    assert "last_response" in result
    assert result["last_response"] == "This is a response from the orchestrator."
