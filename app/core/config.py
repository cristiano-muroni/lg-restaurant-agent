from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "restaurant-agent"
    app_env: str = "development"
    app_port: int = 8000

    google_api_key: str
    llm_model: str = "gemini-2.5-flash"

    database_url: str = "sqlite:///./restaurant.db"
    viacep_base_url: str = "https://viacep.com.br/ws"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()