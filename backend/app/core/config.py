"""
Application configuration via environment variables.

Uses Pydantic BaseSettings for validation and type coercion.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """FinPilot application settings loaded from environment."""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./finpilot.db"

    # Application
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # AI (optional)
    OPENAI_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    AI_PROVIDER: str = "openai"  # 'openai' | 'gemini'

    # File upload
    MAX_UPLOAD_SIZE_MB: int = 50
    UPLOAD_DIR: str = "/tmp/finpilot_uploads"

    class Config:
        """Pydantic config."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
