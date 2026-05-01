from typing_extensions import TypedDict 
import operator
from langchain_core.messages import AnyMessage
from typing import TypedDict, Annotated 


class AgentGraphState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    session_id: str
    current_step: str
    user_input: str
    reply: str
    detected_intent: str | None



