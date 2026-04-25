from sqlalchemy.orm import Session
from app.models.order import Order


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, entity: Order) -> Order:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def get_last_by_user_state_id(self, user_state_id: int) -> Order | None:
        return (
            self.db.query(Order)
            .filter(Order.user_state_id == user_state_id)
            .order_by(Order.id.desc())
            .first()
        )