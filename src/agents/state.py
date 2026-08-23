from typing import Literal

from typing_extensions import TypedDict


class AgentState(TypedDict):
    user_input: str
    last_response: str
