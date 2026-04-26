from sqlalchemy.orm import Session
from app.models.user_state import UserState


class UserStateRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_session_id(self, session_id: str) -> UserState | None:
        return (
            self.db.query(UserState)
            .filter(UserState.session_id == session_id)
            .first()
        )

    def create(self, session_id: str) -> UserState:
        entity = UserState(session_id=session_id)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def save(self, entity: UserState) -> UserState:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity