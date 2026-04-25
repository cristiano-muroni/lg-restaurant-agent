import json


MENU = {
    "frango_pequena": {"name": "Marmita de frango pequena", "price": 18.0},
    "frango_media": {"name": "Marmita de frango média", "price": 22.0},
    "frango_grande": {"name": "Marmita de frango grande", "price": 26.0},
    "carne_pequena": {"name": "Marmita de carne pequena", "price": 19.0},
    "carne_media": {"name": "Marmita de carne média", "price": 23.0},
    "carne_grande": {"name": "Marmita de carne grande", "price": 27.0},
    "vegetariana_pequena": {"name": "Marmita vegetariana pequena", "price": 17.0},
    "vegetariana_media": {"name": "Marmita vegetariana média", "price": 21.0},
    "vegetariana_grande": {"name": "Marmita vegetariana grande", "price": 25.0},
    "coca_lata": {"name": "Coca-Cola lata", "price": 6.0},
    "suco": {"name": "Suco natural", "price": 7.0},
}


class MenuService:
    @staticmethod
    def get_menu_text() -> str:
        lines = ["Cardápio disponível:"]
        for key, item in MENU.items():
            lines.append(f"- {item['name']} ({key}) — R$ {item['price']:.2f}")
        return "\n".join(lines)

    @staticmethod
    def get_item(item_code: str) -> dict | None:
        return MENU.get(item_code)

    @staticmethod
    def parse_order_input(user_input: str) -> list[dict]:
        """
        Espera algo como:
        frango_media 2, coca_lata 1
        """
        cart: list[dict] = []
        parts = [part.strip() for part in user_input.split(",") if part.strip()]

        for raw in parts:
            tokens = raw.split()
            if len(tokens) < 2:
                continue

            item_code = tokens[0].strip()
            qty_raw = tokens[1].strip()

            if not qty_raw.isdigit():
                continue

            item = MENU.get(item_code)
            if not item:
                continue

            cart.append(
                {
                    "code": item_code,
                    "name": item["name"],
                    "price": item["price"],
                    "quantity": int(qty_raw),
                }
            )

        return cart

    @staticmethod
    def calculate_total(cart: list[dict]) -> float:
        total = 0.0
        for item in cart:
            total += float(item["price"]) * int(item["quantity"])
        return round(total, 2)

    @staticmethod
    def cart_to_json(cart: list[dict]) -> str:
        return json.dumps(cart, ensure_ascii=False)

    @staticmethod
    def cart_from_json(cart_json: str | None) -> list[dict]:
        if not cart_json:
            return []
        return json.loads(cart_json)

    @staticmethod
    def summarize_cart(cart: list[dict]) -> str:
        if not cart:
            return "Carrinho vazio."
        lines = [f"- {item['name']} x{item['quantity']}" for item in cart]
        total = MenuService.calculate_total(cart)
        return "\n".join(lines) + f"\nTotal: R$ {total:.2f}"