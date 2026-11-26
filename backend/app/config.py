"""
Configuration management using pydantic-settings.
All values come from .env or environment variables.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Backend
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    SECRET_KEY: str = "dev-secret-key"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./honeypot.db"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Honeypot
    HONEYPOT_HOST: str = "0.0.0.0"
    HONEYPOT_PORT: int = 8080
    HONEYPOT_NAME: str = "FakeCorpServer-v2.1"

    # Blocking
    BLOCKING_MODE: str = "simulation"  # simulation | firewall

    # Detection thresholds
    BLOCK_THRESHOLD: int = 3
    BLOCK_DURATION_MINUTES: int = 60
    HIGH_SEVERITY_THRESHOLD: int = 5
    CRITICAL_SEVERITY_THRESHOLD: int = 10

    # Debug
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]


settings = Settings()
