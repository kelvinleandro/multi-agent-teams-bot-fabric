import os
from typing import Any, Literal

from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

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


class Task(BaseModel):
    agent_name: Literal["sales", "customer", "inventory", "hr", "logistics", "general"] = Field(
        description="The agent specialized to answer this question."
    )
    question: str = Field(description="The specific question for this agent.")

class RoutePlan(BaseModel):
    tasks: list[Task] = Field(description="List of tasks to be routed to specialists.")

def supervisor_node(state: AgentState) -> dict[str, Any]:
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )
    
    agent = create_agent(
        model=model,
        tools=[],
        system_prompt=SUPERVISOR_PROMPT,
        response_format=RoutePlan
    )
    
    user_input = state.get("user_input", "")
    result = agent.invoke({"messages": [("user", user_input)]})
    
    plan: RoutePlan = result.get("structured_response")
    
    merged_tasks = {}
    if plan and plan.tasks:
        for task in plan.tasks:
            if task.agent_name in merged_tasks:
                merged_tasks[task.agent_name] += " " + task.question
            else:
                merged_tasks[task.agent_name] = task.question
                
    final_tasks = [{"agent_name": k, "question": v} for k, v in merged_tasks.items()]
    
    return {
        "tasks": final_tasks,
    }

def route_tasks(state: AgentState):
    tasks = state.get("tasks", [])
    if not tasks:
        return END
    
    # Fan-out to agents dynamically using Send API
    return [Send(task["agent_name"], {"user_input": task["question"]}) for task in tasks]


def _run_specialist_agent(state: AgentState, tools: list[Any], system_prompt: str, agent_name: str) -> dict[str, Any]:
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )
    agent = create_agent(model=model, tools=tools, system_prompt=system_prompt)
    result = agent.invoke({"messages": [("user", state.get("user_input", ""))]})
    final_message = result["messages"][-1].content if result.get("messages") else "Sem resposta do especialista."
    
    return {
        "responses": [f"[{agent_name}]: {final_message}"]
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
    content = getattr(response, "content", str(response))
    return {
        "responses": [f"[general]: {content}"]
    }


def synthesizer_node(state: AgentState) -> dict[str, Any]:
    responses = state.get("responses", [])
    
    # If only 1 agent was called, bypass synthesis
    if len(state.get("tasks", [])) <= 1 and responses:
        content = responses[0]
        if content.startswith("[") and "]: " in content:
            content = content.split("]: ", 1)[1]
        return {"last_response": content}
        
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
    )
    
    prompt = f"The user asked: {state.get('user_input')}\n\nHere are the answers from the specialists:\n"
    for r in responses:
        prompt += f"- {r}\n"
    prompt += "\nPlease consolidate this information into a single clear and cohesive response in the same language as the user's request."
    
    result = model.invoke(prompt)
    return {"last_response": result.content}


def create_agent_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("sales", sales_node)
    graph.add_node("customer", customer_node)
    graph.add_node("inventory", inventory_node)
    graph.add_node("hr", hr_node)
    graph.add_node("logistics", logistics_node)
    graph.add_node("general", general_node)
    graph.add_node("synthesizer", synthesizer_node)
    
    graph.add_edge(START, "supervisor")
    
    # Fan-out dynamically
    graph.add_conditional_edges(
        "supervisor",
        route_tasks,
        ["sales", "customer", "inventory", "hr", "logistics", "general"]
    )
    
    # Fan-in to synthesizer
    graph.add_edge("sales", "synthesizer")
    graph.add_edge("customer", "synthesizer")
    graph.add_edge("inventory", "synthesizer")
    graph.add_edge("hr", "synthesizer")
    graph.add_edge("logistics", "synthesizer")
    graph.add_edge("general", "synthesizer")
    
    graph.add_edge("synthesizer", END)
    
    return graph


def run_agent_workflow(user_input: str) -> dict[str, Any]:
    graph = create_agent_graph().compile()
    result = graph.invoke({
        "user_input": user_input,
        "tasks": [],
        "responses": [],
        "last_response": "",
    })
    return result
