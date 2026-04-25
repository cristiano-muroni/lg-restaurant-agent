from enum import Enum


class ConversationStep(str, Enum):
    ATENDIMENTO = "ATENDIMENTO"
    MENU = "MENU"
    ENDERECO = "ENDERECO"
    CONFIRMACAO = "CONFIRMACAO"
    STATUS = "STATUS"


class OrderStatus(str, Enum):
    RECEBIDO = "RECEBIDO"
    EM_PREPARO = "EM_PREPARO"
    SAIU_PARA_ENTREGA = "SAIU_PARA_ENTREGA"
    ENTREGUE = "ENTREGUE"