import json
from app.models.order import Order
from app.repositories.order_repository import OrderRepository
from app.services.menu_service import MenuService
from app.core.enums import OrderStatus

class OrderService:
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def create_order(
        self, 
        user_state_id: int, 
        cart: list[dict], 
        phone: str, 
        address: dict,
    ) -> Order:
        total = MenuService.calculate_total(cart)
        entity = Order(
            user_state_id=user_state_id,
            items_json=json.dumps(cart, ensure_ascii=False),
            total_amount=total,
            status=OrderStatus.RECEBIDO.value,
            delivery_address_json=json.dumps(address, ensure_ascii=False),
            phone=phone,
        )
        return self.repository.create(entity)

    def get_last_status_message(self, user_state_id: int) -> str:
        order = self.repository.get_last_by_user_state_id(user_state_id)
        if not order:
            return "Você ainda não possui pedidos registrados."
        return f"Seu último pedido é o #{order.id} e o status atual é {order.status}."