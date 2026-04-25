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
