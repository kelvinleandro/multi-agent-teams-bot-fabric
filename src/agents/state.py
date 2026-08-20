import operator
from typing import Annotated, Literal

from typing_extensions import TypedDict


class AgentState(TypedDict):
    user_input: str
    tasks: list[dict[str, str]]
    responses: Annotated[list[str], operator.add]
    last_response: str
