from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    query_guard_enabled: bool = False
    app_name: str = "QueryMind AI"
    app_env: str = "development"
    app_port: int = 8000

    postgres_host: str
    postgres_port: int
    postgres_db: str
    postgres_user: str
    postgres_password: SecretStr
    postgres_readonly_user: str
    postgres_readonly_password: SecretStr

    gemini_api_key: SecretStr
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_fallback_model: str = "gemini-3.1-flash-lite"

    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 768

    postgres_knowledge_user: str = "querymind_knowledge_reader"
    postgres_knowledge_password: SecretStr

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    postgres_sslmode: str = "prefer"

    postgres_sslrootcert: str | None = None

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )

    @property
    def readonly_database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_readonly_user,
            password=self.postgres_readonly_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )

    @property
    def knowledge_database_url(self) -> URL:
        return self.readonly_database_url.set(
            username=self.postgres_knowledge_user,
            password=(self.postgres_knowledge_password.get_secret_value()),
        )


settings = Settings()
