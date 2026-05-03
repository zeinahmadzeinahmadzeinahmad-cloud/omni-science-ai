"""
Application Configuration
==========================
Centralized settings management using Pydantic Settings.
Supports environment variables and .env files.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Required Environment Variables:
    - OPENAI_API_KEY: OpenAI API key for GPT-4o
    - GEMINI_API_KEY: Google API key for Gemini 1.5 Pro
    - WOLFRAM_APP_ID: WolframAlpha App ID
    - YOUTUBE_API_KEY: YouTube Data API v3 key

    Optional:
    - REDIS_URL: Redis connection string for caching
    - SECRET_KEY: JWT signing secret
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Application
    APP_NAME: str = "Omni-Science AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "https://omni-science.ai"]

    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    WOLFRAM_APP_ID: Optional[str] = None
    YOUTUBE_API_KEY: Optional[str] = None

    # Redis Cache
    REDIS_URL: Optional[str] = None
    CACHE_TTL: int = 3600  # 1 hour

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 30

    # AI Configuration
    OPENAI_MODEL: str = "gpt-4o"
    GEMINI_MODEL: str = "gemini-1.5-pro"
    MAX_TOKENS: int = 4096
    TEMPERATURE: float = 0.3  # Lower for more deterministic educational content

    # WolframAlpha
    WOLFRAM_TIMEOUT: int = 30

    # YouTube
    YOUTUBE_MAX_RESULTS: int = 5

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


# Global settings instance
settings = Settings()
