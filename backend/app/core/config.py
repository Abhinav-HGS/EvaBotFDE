from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str  # Required from .env / environment — no hardcoded fallback

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()