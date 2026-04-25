# Restaurant Agent API
<img src="https://imgs.search.brave.com/i920YeHdKsjX0ca_zE10B51Haa-kDQii2MI9H04UzMI/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9yZXNp/emUubGF0ZW5vZGUu/Y29tL2Nkbi1jZ2kv/aW1hZ2Uvd2lkdGg9/OTYwLGZvcm1hdD1h/dXRvLGZpdD1zY2Fs/ZS1kb3duL2h0dHBz/Oi8vY2RuLnByb2Qu/d2Vic2l0ZS1maWxl/cy5jb20vNjJjNDBl/NDUxM2RhMzIwYjYw/ZjMyOTQxLzY4YTZl/YThmMjBmM2IwODM4/M2QzNjdhZV82OGE2/ZGRiOTEzZTU3NmRk/NzRjOGI0MjQtMTc1/NTc2ODA4MTI4OS5q/cGVn" align="center">

API de atendimento para venda de marmitex com:
- FastAPI
- LangGraph
- SQLite + SQLAlchemy
- Docker
- Arquitetura em camadas
- Fluxo conversacional por etapas

Tecnologias:
<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB.svg?style=for-the-badge&logo=Python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-005571.svg?style=for-the-badge&logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00.svg?style=for-the-badge&logo=SQLAlchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/google%20gemini-8E75B2?style=for-the-badge&logo=google%20gemini&logoColor=white" alt="Google Gemini">
  <img src="https://img.shields.io/badge/langgraph-%231C3C3C.svg?style=for-the-badge&logo=langgraph&logoColor=white" alt="LangGraph">
  <img src="https://img.shields.io/badge/langchain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" alt="LangChain">
  <img src="https://img.shields.io/badge/Docker-2496ED.svg?style=for-the-badge&logo=Docker&logoColor=white" alt="Docker">
</p>



## Objetivo
Receber mensagens do cliente em um único endpoint POST e conduzir o fluxo:
1. Atendimento
2. Cardápio / Pedido
3. Endereço + Telefone + CEP
4. Confirmação
5. Persistência em banco

## Endpoint
POST /api/v1/agent/input

## Exemplo de request
```json
{
  "session_id": "cliente-001",
  "input": "Quero pedir uma marmita"
}
```


## Visão geral do projeto

### Fluxo do bot

Etapa 1 — Atendimento

- saúda
- entende a intenção
- se for pedir marmita → vai para MENU
- se for consultar status → vai para STATUS

Etapa 2 — Pedido

- mostra cardápio
- coleta itens
- monta carrinho
- confirma se o pedido está completo

Etapa 3 — Endereço

- coleta telefone
- coleta endereço completo
- coleta CEP
- valida CEP no ViaCEP
- só avança se tudo estiver consistente

Etapa 4 — Confirmação / Persistência

- mostra resumo final
- aguarda “confirmar”
- salva no banco

---

### Estrutura do projeto

```
restaurant-agent/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── routes/
│   │           └── agent.py
│   ├── agents/
│   │   ├── graph.py
│   │   ├── prompts.py
│   │   └── state.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── enums.py
│   ├── models/
│   │   ├── order.py
│   │   └── user_state.py
│   ├── repositories/
│   │   ├── order_repository.py
│   │   └── user_state_repository.py
│   ├── schemas/
│   │   └── agent.py
│   ├── services/
│   │   ├── agent_service.py
│   │   ├── cep_service.py
│   │   ├── menu_service.py
│   │   ├── order_service.py
│   │   └── session_service.py
│   └── main.py
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── README.md
└── requirements.txt
```

---
