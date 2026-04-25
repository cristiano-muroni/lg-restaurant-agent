from fastapi import FastAPI
from app.api.v1.routes.agent import router as agent_router
from app.core.config import settings
from app.core.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.include_router(agent_router)