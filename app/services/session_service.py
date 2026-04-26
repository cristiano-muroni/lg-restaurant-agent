from sqlalchemy.orm import Session
from app.models.user_state import UserState
from app.repositories.user_state_repository import UserStateRepository


class SessionService:
    def __init__(self, db: Session):
        self.repository = UserStateRepository(db)

    def get_or_create(self, session_id: str) -> UserState:
        user_state = self.repository.get_by_session_id(session_id)
        if user_state:
            return user_state
        return self.repository.create(session_id=session_id)

    def save(self, user_state: UserState) -> UserState:
        return self.repository.save(user_state)