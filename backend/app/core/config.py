from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Kabar Saham Bot"
    app_env: str = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api"
    frontend_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001"

    database_url: str = "postgresql+psycopg://kabar_saham:kahfismith@localhost:5432/kabar_saham"

    telegram_bot_token: str = "your_telegram_bot_token"
    telegram_chat_id: str = "your_test_chat_id"
    telegram_use_polling: bool = True
    telegram_webhook_secret: str = ""

    news_fetch_interval_minutes: int = Field(default=30, ge=1)
    news_retention_days: int = Field(default=7, ge=1)
    announcement_check_interval_minutes: int = Field(default=1, ge=1)
    app_base_url: str = ""
    admin_password: str = "rahasia123"
    jwt_secret: str = "ganti_dengan_secret_key_yang_panjang"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24 * 7 # 7 days

    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
