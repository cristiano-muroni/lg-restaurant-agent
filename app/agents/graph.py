from typing import Literal
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from app.agents.state import AgentGraphState
from app.agents.prompts import (
    SUPERVISOR_PROMPT,
    ORDER_AGENT_PROMPT,
    ADDRESS_AGENT_PROMPT,
    STATUS_AGENT_PROMPT,
)
from app.core.enums import ConversationStep
from app.services.menu_service import MenuService


class RestaurantGraph:
    def __init__(self):
        self.model = ChatGoogleGenerativeAI(
            model=settings.llm_model,
            temperature=0,
            google_api_key=settings.google_api_key,
        )
        self.graph = self._build()

    def _supervisor_node(self, state: AgentGraphState):
        step = state["current_step"]
        text = state["user_input"].strip().lower()

        if any(word in text for word in ["status", "acompanhar", "andamento"]):
            return {
                "reply": "Vou verificar o status do seu pedido.",
                "detected_intent": "STATUS",
                "current_step": ConversationStep.STATUS.value,
            }

        if step == ConversationStep.ATENDIMENTO.value:
            if any(word in text for word in ["pedir", "comprar", "marmita", "pedido"]):
                return {
                    "reply": "Certo, vou te ajudar com seu pedido de marmita.",
                    "detected_intent": "ORDER",
                    "current_step": ConversationStep.MENU.value,
                }

            prompt = [
                SystemMessage(content=SUPERVISOR_PROMPT),
                HumanMessage(content=state["user_input"]),
            ]
            response = self.model.invoke(prompt)
            return {
                "reply": response.content,
                "detected_intent": "UNKNOWN",
                "current_step": ConversationStep.ATENDIMENTO.value,
            }

        return {
            "reply": "",
            "detected_intent": None,
            "current_step": step,
        }

    def _order_node(self, state: AgentGraphState):
        prompt = [
            SystemMessage(content=ORDER_AGENT_PROMPT),
            HumanMessage(
                content=(
                    f"Mensagem do cliente: {state['user_input']}\n\n"
                    f"Cardápio:\n{MenuService.get_menu_text()}"
                )
            ),
        ]
        response = self.model.invoke(prompt)
        return {"reply": response.content}

    def _address_node(self, state: AgentGraphState):
        prompt = [
            SystemMessage(content=ADDRESS_AGENT_PROMPT),
            HumanMessage(content=state["user_input"]),
        ]
        response = self.model.invoke(prompt)
        return {"reply": response.content}

    def _status_node(self, state: AgentGraphState):
        prompt = [
            SystemMessage(content=STATUS_AGENT_PROMPT),
            HumanMessage(content=state["user_input"]),
        ]
        response = self.model.invoke(prompt)
        return {"reply": response.content}

    def _confirmation_node(self, state: AgentGraphState):
        return {"reply": "Aguardando sua confirmação final para concluir o pedido."}

    def _route_after_supervisor(
        self, state: AgentGraphState
    ) -> Literal["order_node", "address_node", "status_node", "confirmation_node", "__end__"]:
        step = state["current_step"]

        if step == ConversationStep.MENU.value:
            return "order_node"
        if step == ConversationStep.ENDERECO.value:
            return "address_node"
        if step == ConversationStep.STATUS.value:
            return "status_node"
        if step == ConversationStep.CONFIRMACAO.value:
            return "confirmation_node"

        return END

    def _build(self):
        graph = StateGraph(AgentGraphState)

        graph.add_node("supervisor_node", self._supervisor_node)
        graph.add_node("order_node", self._order_node)
        graph.add_node("address_node", self._address_node)
        graph.add_node("status_node", self._status_node)
        graph.add_node("confirmation_node", self._confirmation_node)

        graph.add_edge(START, "supervisor_node")
        graph.add_conditional_edges("supervisor_node", self._route_after_supervisor)
        graph.add_edge("order_node", END)
        graph.add_edge("address_node", END)
        graph.add_edge("status_node", END)
        graph.add_edge("confirmation_node", END)

        return graph.compile()

    def run(self, session_id: str, current_step: str, user_input: str) -> dict:
        initial_state: AgentGraphState = {
            "messages": [HumanMessage(content=user_input)],
            "session_id": session_id,
            "current_step": current_step,
            "user_input": user_input,
            "reply": "",
            "detected_intent": None,
        }
        return self.graph.invoke(initial_state)