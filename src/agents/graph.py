import os
from typing import Any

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
    SUPERVISOR_PROMPT,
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


def route_request(message: str) -> str:
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )

    prompt = PromptTemplate.from_template(SUPERVISOR_PROMPT + "\n\nMensagem do usuário: {message}")
    result = model.invoke(prompt.format(message=message)).content.strip().lower()
    return result


def supervisor_node(state: AgentState) -> dict[str, Any]:
    user_input = state.get("user_input", "")
    next_agent = route_request(user_input)
    return {
        "agent_name": "supervisor",
        "next_agent": next_agent,
        "last_response": f"Encaminhando para o agente {next_agent}.",
    }


def _run_specialist_agent(state: AgentState, tools: list[Any], system_prompt: str, agent_name: str) -> dict[str, Any]:
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )
    agent = create_agent(model=model, tools=tools, system_prompt=system_prompt)
    result = agent.invoke({"messages": [("user", state.get("user_input", ""))]})
    final_message = result["messages"][-1].content if result.get("messages") else "Sem resposta do especialista."
    return {
        "agent_name": agent_name,
        "next_agent": "end",
        "last_response": final_message,
    }


def sales_node(state: AgentState) -> dict[str, Any]:
    client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)
    tools = [
        build_list_tables_tool(client),
        build_show_schema_tool(client),
        build_get_top_products_tool(client),
        build_get_sales_by_country_tool(client),
        build_get_sales_by_category_tool(client),
        build_get_orders_by_year_tool(client),
    ]
    prompt = SALES_PROMPT
    return _run_specialist_agent(state, tools, prompt, "sales")


def customer_node(state: AgentState) -> dict[str, Any]:
    client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)
    tools = [
        build_list_tables_tool(client),
        build_show_schema_tool(client),
        build_get_customers_by_country_tool(client),
        build_get_top_customers_tool(client),
        build_get_customer_order_history_tool(client),
        build_get_customer_count_by_country_tool(client),
    ]
    prompt = CUSTOMER_PROMPT
    return _run_specialist_agent(state, tools, prompt, "customer")


def inventory_node(state: AgentState) -> dict[str, Any]:
    client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)
    tools = [
        build_list_tables_tool(client),
        build_show_schema_tool(client),
        build_get_low_stock_products_tool(client),
        build_get_products_by_supplier_tool(client),
        build_get_discontinued_products_tool(client),
    ]
    prompt = INVENTORY_PROMPT
    return _run_specialist_agent(state, tools, prompt, "inventory")


def hr_node(state: AgentState) -> dict[str, Any]:
    client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)
    tools = [
        build_list_tables_tool(client),
        build_show_schema_tool(client),
        build_get_top_employees_by_sales_tool(client),
        build_get_employee_hierarchy_tool(client),
        build_get_orders_handled_by_employee_tool(client),
    ]
    prompt = HR_PROMPT
    return _run_specialist_agent(state, tools, prompt, "hr")


def logistics_node(state: AgentState) -> dict[str, Any]:
    client = FabricSQLClientImpl(endpoint=get_settings().fabric_sql_endpoint)
    tools = [
        build_list_tables_tool(client),
        build_show_schema_tool(client),
        build_get_freight_costs_by_shipper_tool(client),
        build_get_delayed_orders_tool(client),
    ]
    prompt = LOGISTICS_PROMPT
    return _run_specialist_agent(state, tools, prompt, "logistics")


def general_node(state: AgentState) -> dict[str, Any]:
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
    )
    request = state.get("user_input", "")
    prompt_template = PromptTemplate.from_template(GENERAL_PROMPT + "\n\nSolicitação: {request}")
    response = model.invoke(prompt_template.format(request=request))
    return {
        "agent_name": "general",
        "next_agent": "end",
        "last_response": getattr(response, "content", str(response)),
    }


def should_continue(state: AgentState) -> str:
    next_agent = state.get("next_agent")
    if next_agent in {"sales", "customer", "inventory", "hr", "logistics", "general"}:
        return next_agent
    return END


def create_agent_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("sales", sales_node)
    graph.add_node("customer", customer_node)
    graph.add_node("inventory", inventory_node)
    graph.add_node("hr", hr_node)
    graph.add_node("logistics", logistics_node)
    graph.add_node("general", general_node)
    
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        should_continue,
        {
            "sales": "sales",
            "customer": "customer",
            "inventory": "inventory",
            "hr": "hr",
            "logistics": "logistics",
            "general": "general",
            END: END
        },
    )
    
    # All specialists now terminate the workflow directly
    graph.add_edge("sales", END)
    graph.add_edge("customer", END)
    graph.add_edge("inventory", END)
    graph.add_edge("hr", END)
    graph.add_edge("logistics", END)
    graph.add_edge("general", END)
    
    return graph


def run_agent_workflow(user_input: str) -> dict[str, Any]:
    graph = create_agent_graph().compile()
    result = graph.invoke({
        "user_input": user_input,
        "next_agent": None,
        "agent_name": "supervisor",
        "last_response": "",
    })
    return result
