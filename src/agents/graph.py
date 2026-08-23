from typing import Any
from langchain_core.tools import tool
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from langchain.agents import create_agent
from src.agents.state import AgentState

from src.agents.prompts import (
    CUSTOMER_PROMPT,
    GENERAL_PROMPT,
    HR_PROMPT,
    INVENTORY_PROMPT,
    LOGISTICS_PROMPT,
    SALES_PROMPT,
    ORCHESTRATOR_PROMPT,
)
from src.config.settings import get_settings

from src.agents.tools.customers import (
    build_get_customer_count_by_country_tool,
    build_get_customer_order_history_tool,
    build_get_customers_by_country_tool,
    build_get_top_customers_tool,
)
from src.agents.tools.metadata import build_list_tables_tool, build_show_schema_tool
from src.agents.tools.sales import (
    build_get_orders_by_year_tool,
    build_get_sales_by_category_tool,
    build_get_sales_by_country_tool,
    build_get_top_products_tool,
)
from src.agents.tools.inventory import (
    build_get_low_stock_products_tool,
    build_get_products_by_supplier_tool,
    build_get_discontinued_products_tool,
    build_get_product_stock_tool,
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
from src.fabric.sql import FabricSQLClientImpl

fabric_client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)


def _run_specialist_agent(question: str, tools: list[Any], system_prompt: str) -> str:
    model = ChatOpenAI(model="gpt-4.1-nano", temperature=0)
    agent = create_agent(model=model, tools=tools, system_prompt=system_prompt)
    result = agent.invoke({"messages": [("user", question)]})
    return result["messages"][-1].content if result.get("messages") else "Sem resposta do especialista."


@tool
def sales_agent_tool(question: str) -> str:
    """Use this tool for questions about product revenue, top-selling products, sales by country, sales by category, or order count per year. Do NOT use for employee or customer questions."""
    tools = [
        build_list_tables_tool(fabric_client),
        build_show_schema_tool(fabric_client),
        build_get_top_products_tool(fabric_client),
        build_get_sales_by_country_tool(fabric_client),
        build_get_sales_by_category_tool(fabric_client),
        build_get_orders_by_year_tool(fabric_client),
    ]
    return _run_specialist_agent(question, tools, SALES_PROMPT)


@tool
def customer_agent_tool(question: str) -> str:
    """Use this tool for questions about customers (not employees): which customers spent the most, customer order history by customer_id, customers by country, or customer count by country. Do NOT use for employee questions."""
    tools = [
        build_list_tables_tool(fabric_client),
        build_show_schema_tool(fabric_client),
        build_get_customers_by_country_tool(fabric_client),
        build_get_top_customers_tool(fabric_client),
        build_get_customer_order_history_tool(fabric_client),
        build_get_customer_count_by_country_tool(fabric_client),
    ]
    return _run_specialist_agent(question, tools, CUSTOMER_PROMPT)


@tool
def inventory_agent_tool(question: str) -> str:
    """Use this tool for questions about stock levels, low-stock or discontinued products, and products by supplier name."""
    tools = [
        build_list_tables_tool(fabric_client),
        build_show_schema_tool(fabric_client),
        build_get_low_stock_products_tool(fabric_client),
        build_get_products_by_supplier_tool(fabric_client),
        build_get_discontinued_products_tool(fabric_client),
        build_get_product_stock_tool(fabric_client),
    ]
    return _run_specialist_agent(question, tools, INVENTORY_PROMPT)


@tool
def hr_agent_tool(question: str) -> str:
    """Use this tool for questions about employees (not customers): which employee sold the most in a year, how many orders an employee handled (by first name), and manager/hierarchy lookups by employee_id. Do NOT use for customer questions."""
    tools = [
        build_list_tables_tool(fabric_client),
        build_show_schema_tool(fabric_client),
        build_get_top_employees_by_sales_tool(fabric_client),
        build_get_employee_hierarchy_tool(fabric_client),
        build_get_orders_handled_by_employee_tool(fabric_client),
    ]
    return _run_specialist_agent(question, tools, HR_PROMPT)


@tool
def logistics_agent_tool(question: str) -> str:
    """Use this tool for questions about shipping companies (shippers), freight costs per shipper per year, and delayed/late orders."""
    tools = [
        build_list_tables_tool(fabric_client),
        build_show_schema_tool(fabric_client),
        build_get_freight_costs_by_shipper_tool(fabric_client),
        build_get_delayed_orders_tool(fabric_client),
    ]
    return _run_specialist_agent(question, tools, LOGISTICS_PROMPT)


@tool
def general_agent_tool(question: str) -> str:
    """Use this tool for any question that does not fit sales, customers, inventory, employees, or logistics."""
    model = ChatOpenAI(model="gpt-4.1-nano", temperature=0.2)
    prompt_template = PromptTemplate.from_template(GENERAL_PROMPT + "\n\nSolicitação: {request}")
    response = model.invoke(prompt_template.format(request=question))
    return getattr(response, "content", str(response))


def orchestrator_node(state: AgentState) -> dict[str, Any]:
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    tools = [
        sales_agent_tool,
        customer_agent_tool,
        inventory_agent_tool,
        hr_agent_tool,
        logistics_agent_tool,
        general_agent_tool
    ]
    agent = create_agent(model=model, tools=tools, system_prompt=ORCHESTRATOR_PROMPT)
    result = agent.invoke({"messages": [("user", state.get("user_input", ""))]})
    return {"last_response": result["messages"][-1].content if result.get("messages") else "Sem resposta."}


def create_agent_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_edge(START, "orchestrator")
    graph.add_edge("orchestrator", END)
    return graph


def run_agent_workflow(user_input: str) -> dict[str, Any]:
    graph = create_agent_graph().compile()
    result = graph.invoke({
        "user_input": user_input,
        "last_response": "",
    })
    return result
