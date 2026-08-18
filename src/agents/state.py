from typing import Literal

from typing_extensions import TypedDict


class AgentState(TypedDict):
    user_input: str
    next_agent: Literal["sales", "customer", "general", "supervisor", "end"] | None
    agent_name: str
    last_response: str
