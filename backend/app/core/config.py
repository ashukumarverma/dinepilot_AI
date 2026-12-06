"""Application settings loaded from environment variables / root .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve repository root (`.../Restro AI/.env`) so running from `backend/` works seamlessly.
ROOT_ENV_PATH = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    APP_NAME: str = "DinePilot AI"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # Security
    JWT_SECRET_KEY: str = "dev-only-change-this-to-a-long-random-string"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    AI_AGENT_SERVICE_TOKEN: str = "dev-ai-agent-internal-token"

    # Database & Redis
    DATABASE_URL: str = (
        "postgresql+asyncpg://dinepilot:dinepilot_dev_pass@localhost:5433/dinepilot_db"
    )
    REDIS_URL: str = "redis://localhost:6379/0"

    # Email / Notifications ($0 Mailpit default)
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 1025
    SMTP_FROM_EMAIL: str = "no-reply@dinepilot.local"

    # AI Providers ($0 Free Defaults)
    LLM_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"
    GROQ_API_KEY: str = ""
    STT_PROVIDER: str = "faster_whisper"
    WHISPER_MODEL_SIZE: str = "small"
    TTS_PROVIDER: str = "edge_tts"


@lru_cache
def get_settings() -> Settings:
    return Settings()
