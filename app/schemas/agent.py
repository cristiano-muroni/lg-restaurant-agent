from pydantic import BaseModel, Field


class AgentInputRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    input: str = Field(..., min_length=1)


class AgentResponse(BaseModel):
    session_id: str
    reply: str
    current_step: str
    order_id: int | None = None