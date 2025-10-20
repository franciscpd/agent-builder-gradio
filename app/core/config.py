"""Application configuration using Pydantic Settings."""

from typing import Optional
from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Agent Builder Platform"
    debug: bool = False
    environment: str = Field(default="development", alias="ENV")

    # Database
    database_url: PostgresDsn = Field(
        default="postgresql://user:pass@localhost:5432/agentbuilder",
        alias="DATABASE_URL",
    )

    # LLM API Keys
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    google_api_key: Optional[str] = Field(default=None, alias="GOOGLE_API_KEY")

    # Redis (optional)
    redis_url: Optional[str] = Field(default=None, alias="REDIS_URL")

    # API Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api"

    # Gradio Settings
    gradio_host: str = "0.0.0.0"
    gradio_port: int = 7860
    gradio_share: bool = False

    # Security
    secret_key: str = Field(
        default="changeme-insecure-key-for-development-only",
        alias="SECRET_KEY",
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days

    # RAG Settings
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 5

    # Embedding Settings (OpenAI API)
    embedding_provider: str = Field(default="openai", alias="EMBEDDING_PROVIDER")
    embedding_model: str = Field(
        default="text-embedding-3-small",
        alias="EMBEDDING_MODEL"
    )
    embedding_dimensions: int = Field(default=1536, alias="EMBEDDING_DIMENSIONS")

    # HNSW Index Settings
    hnsw_m: int = Field(default=24, alias="PG_HNSW_M")
    hnsw_ef_construction: int = Field(default=128, alias="PG_HNSW_EF_CONSTRUCTION")
    hnsw_ef_search: int = Field(default=80, alias="PG_HNSW_EF_SEARCH")

    # Agent Settings
    default_temperature: float = 0.7
    default_max_tokens: int = 2000


# Global settings instance
settings = Settings()

