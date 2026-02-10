from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CERBERUS_", env_file=".env", extra="ignore")

    app_name: str = "Cerberus Backend"
    environment: str = "dev"
    jwt_secret: str = Field(default="change-me", min_length=16)
    request_signing_secret: str = Field(default="change-me-request-signing", min_length=16)
    allowed_origins: list[str] = ["https://cerberus.local"]
    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "postgresql+asyncpg://cerberus_admin:cerberus@localhost:5432/cerberus"


settings = Settings()
