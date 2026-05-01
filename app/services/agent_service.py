from sqlalchemy.orm import Session # type: ignore
from app.agents.graph import RestaurantGraph
from app.core.enums import ConversationStep
from app.repositories.order_repository import OrderRepository
from app.services.cep_service import CepService, CepValidationError
from app.services.menu_service import MenuService
from app.services.order_service import OrderService
from app.services.session_service import SessionService


class AgentService:
    def __init__(self, db: Session):
        self.db = db
        self.session_service = SessionService(db)
        self.order_service = OrderService(OrderRepository(db))
        self.graph = RestaurantGraph()

    async def process_input(self, session_id: str, user_input: str) -> dict:
            user_state = self.session_service.get_or_create(session_id=session_id)
            current_step = user_state.current_step
            normalized_input = user_input.strip()

            if current_step == ConversationStep.ATENDIMENTO.value:
                return await self._handle_intake(user_state, normalized_input)

            if current_step == ConversationStep.MENU.value:
                return await self._handle_menu(user_state, normalized_input)

            if current_step == ConversationStep.ENDERECO.value:
                return await self._handle_address(user_state, normalized_input)

            if current_step == ConversationStep.CONFIRMACAO.value:
                return await self._handle_confirmation(user_state, normalized_input)

            if current_step == ConversationStep.STATUS.value:
                return await self._handle_status(user_state, normalized_input)

            user_state.current_step = ConversationStep.ATENDIMENTO.value
            self.session_service.save(user_state)

            return {
                    "session_id": session_id,
                    "reply": "Fluxo reiniciado. Olá! Posso te ajudar a pedir uma marmita ou consultar um pedido.",
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

    async def _handle_intake(self, user_state, user_input: str) -> dict:
            graph_result = self.graph.run(
                session_id=user_state.session_id,
                current_step=user_state.current_step,
                user_input=user_input,
            )

            detected_intent = graph_result.get("detected_intent")
            llm_reply = graph_result.get("reply", "")

            lowered = user_input.lower()

            if detected_intent == "STATUS" or any(word in lowered for word in ["status", "acompanhar", "andamento"]):
                user_state.current_step = ConversationStep.STATUS.value
                self.session_service.save(user_state)

                status_message = self.order_service.get_last_status_message(user_state.id)
                return {
                    "session_id": user_state.session_id,
                    "reply": status_message,
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            if detected_intent == "ORDER" or any(word in lowered for word in ["pedir", "comprar", "marmita", "pedido"]):
                user_state.current_step = ConversationStep.MENU.value
                self.session_service.save(user_state)

                return {
                    "session_id": user_state.session_id,
                    "reply": (
                        "Olá! Vou te ajudar com seu pedido.\n\n"
                        f"{MenuService.get_menu_text()}\n\n"
                        "Envie no formato: frango_media 2, coca_lata 1"
                    ),
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            return {
                "session_id": user_state.session_id,
                "reply": llm_reply or "Olá! Posso te ajudar a pedir uma marmita ou consultar o status do pedido.",
                "current_step": user_state.current_step,
                "order_id": None,
            }

    async def _handle_menu(self, user_state, user_input: str) -> dict:
            cart = MenuService.parse_order_input(user_input)

            if not cart:
                graph_result = self.graph.run(
                    session_id=user_state.session_id,
                    current_step=user_state.current_step,
                    user_input=user_input,
                )
                return {
                    "session_id": user_state.session_id,
                    "reply": (
                        graph_result.get("reply")
                        or "Não consegui entender os itens. Envie no formato: frango_media 2, coca_lata 1"
                    ),
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            user_state.cart_json = MenuService.cart_to_json(cart)
            user_state.current_step = ConversationStep.ENDERECO.value
            self.session_service.save(user_state)

            total = MenuService.calculate_total(cart)
            summary = MenuService.summarize_cart(cart)

            return {
                "session_id": user_state.session_id,
                "reply": (
                    "Perfeito! Seu pedido foi registrado no estado.\n\n"
                    f"{summary}\n\n"
                    f"Total parcial: R$ {total:.2f}\n\n"
                    "Agora me envie:\n"
                    "telefone: ...; cep: ...; rua: ...; numero: ...; bairro: ...; cidade: ...; uf: ...\n"
                    "Se houver, você pode acrescentar: complemento: ..."
                ),
                "current_step": user_state.current_step,
                "order_id": None,
            }

    async def _handle_address(self, user_state, user_input: str) -> dict:
            data = self._parse_address_block(user_input)

            required_fields = ["telefone", "cep", "rua", "numero", "bairro", "cidade", "uf"]
            missing = [field for field in required_fields if not data.get(field)]

            if missing:
                graph_result = self.graph.run(
                    session_id=user_state.session_id,
                    current_step=user_state.current_step,
                    user_input=user_input,
                )
                return {
                    "session_id": user_state.session_id,
                    "reply": (
                        f"Faltam campos obrigatórios: {', '.join(missing)}.\n\n"
                        "Envie no formato:\n"
                        "telefone: ...; cep: ...; rua: ...; numero: ...; bairro: ...; cidade: ...; uf: ...\n\n"
                        f"{graph_result.get('reply', '')}"
                    ).strip(),
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            try:
                cep_data = await CepService.validate_cep(data["cep"])
            except CepValidationError as exc:
                return {
                    "session_id": user_state.session_id,
                    "reply": f"Não foi possível validar o CEP: {str(exc)}",
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            user_state.phone = data["telefone"]
            user_state.cep = CepService.normalize_cep(data["cep"])
            user_state.street = data["rua"]
            user_state.number = data["numero"]
            user_state.complement = data.get("complemento")
            user_state.neighborhood = data["bairro"]
            user_state.city = data["cidade"]
            user_state.state = data["uf"].upper()
            user_state.current_step = ConversationStep.CONFIRMACAO.value
            user_state.awaiting_confirmation = True
            self.session_service.save(user_state)

            cart = MenuService.cart_from_json(user_state.cart_json)
            total = MenuService.calculate_total(cart)
            itens_texto = ", ".join([f"{i['name']} x{i['quantity']}" for i in cart])

            reply = (
                "Confirme seu pedido final:\n\n"
                f"Itens: {itens_texto}\n"
                f"Total: R$ {total:.2f}\n"
                f"Telefone: {user_state.phone}\n"
                f"Endereço: {user_state.street}, {user_state.number}, {user_state.neighborhood}, {user_state.city}-{user_state.state}, CEP {user_state.cep}\n"
                f"Validação ViaCEP: {cep_data.get('logradouro', '')}, {cep_data.get('bairro', '')}, {cep_data.get('localidade', '')}-{cep_data.get('uf', '')}\n\n"
                "Se estiver tudo certo, responda exatamente: confirmar"
            )

            return {
                "session_id": user_state.session_id,
                "reply": reply,
                "current_step": user_state.current_step,
                "order_id": None,
            }

    async def _handle_confirmation(self, user_state, user_input: str) -> dict:
            if user_input.strip().lower() != "confirmar":
                return {
                    "session_id": user_state.session_id,
                    "reply": "Para concluir seu pedido, responda exatamente: confirmar",
                    "current_step": user_state.current_step,
                    "order_id": None,
                }

            cart = MenuService.cart_from_json(user_state.cart_json)
            address = {
                "cep": user_state.cep,
                "street": user_state.street,
                "number": user_state.number,
                "complement": user_state.complement,
                "neighborhood": user_state.neighborhood,
                "city": user_state.city,
                "state": user_state.state,
            }

            order = self.order_service.create_order(
                user_state_id=user_state.id,
                cart=cart,
                phone=user_state.phone,
                address=address,
            )

            user_state.current_step = ConversationStep.ATENDIMENTO.value
            user_state.awaiting_confirmation = False
            user_state.cart_json = None
            self.session_service.save(user_state)

            return {
                "session_id": user_state.session_id,
                "reply": f"Pedido concluído com sucesso! Seu pedido é o #{order.id} e o status atual é RECEBIDO.",
                "current_step": user_state.current_step,
                "order_id": order.id,
            }

    async def _handle_status(self, user_state, user_input: str) -> dict:
            status_message = self.order_service.get_last_status_message(user_state.id)

            user_state.current_step = ConversationStep.ATENDIMENTO.value
            self.session_service.save(user_state)

            return {
                "session_id": user_state.session_id,
                "reply": status_message,
                "current_step": user_state.current_step,
                "order_id": None,
            }

    @staticmethod
    def _parse_address_block(text: str) -> dict:
            """
            Espera:
            telefone: 19999999999; cep: 01001000; rua: Praça da Sé; numero: 100; bairro: Sé; cidade: São Paulo; uf: SP; complemento: apto 1
            """
            result = {}
            parts = [part.strip() for part in text.split(";") if part.strip()]

            for part in parts:
                if ":" not in part:
                    continue
                key, value = part.split(":", 1)
                result[key.strip().lower()] = value.strip()

            return result