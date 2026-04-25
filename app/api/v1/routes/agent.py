from fastapi import APIRouter, Depends # type: ignore
from sqlalchemy.orm import Session # type: ignore
from app.core.database import get_db
from app.schemas.agent import AgentInputRequest, AgentResponse
from app.services.agent_service import AgentService

router = APIRouter(prefix="/api/v1/agent", tags=["agent"])


@router.post("/input", response_model=AgentResponse)
async def process_input(
    payload: AgentInputRequest,
    db: Session = Depends(get_db),
):
    service = AgentService(db)
    result = await service.process_input(
        session_id=payload.session_id,
        user_input=payload.input,
    )
    return AgentResponse(**result)