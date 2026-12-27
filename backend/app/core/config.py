"""
Central application configuration.
All values are read from environment variables — never hardcode secrets.
See .env.example for the full list of required variables.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "TeleCyber Intelligence"
    ENV: str = "development"  # development | staging | production
    DEBUG: bool = True

    # --- Security / Auth ---
    SECRET_KEY: str  # required, no default — set in .env
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- Database ---
    DATABASE_URL: str  # postgresql+asyncpg://user:pass@host:5432/dbname

    # --- CORS ---
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    # --- Rate limiting ---
    RATE_LIMIT_PER_MINUTE: int = 60

    # --- Simulator ---
    SIMULATOR_ENABLED: bool = True
    SIMULATOR_MODE: str = "normal"  # normal | high_traffic | attack | degradation

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
