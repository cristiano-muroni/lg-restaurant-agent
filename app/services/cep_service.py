import re
import httpx
from app.core.config import settings


class CepValidationError(Exception):
    pass

class CepService:
    @staticmethod
    def normalize_cep(cep: str) -> str:
        return re.sub(r"\D", "", cep or "")

    @staticmethod
    async def validate_cep(cep: str) -> dict:
        normalized = CepService.normalize_cep(cep)

        if len(normalized) != 8:
            raise CepValidationError("CEP inválido. Informe 8 dígitos.")

        url = f"{settings.viacep_base_url}/{normalized}/json/"

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)

        if response.status_code == 400:
            raise CepValidationError("CEP em formato inválido.")

        response.raise_for_status()
        data = response.json()

        if data.get("erro") is True:
            raise CepValidationError("CEP não encontrado.")

        return data