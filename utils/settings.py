"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Runtime settings for API, storage, model, and retrieval."""

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[1] / "config" / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="FinRAG-Agent", alias="APP_NAME")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    upload_dir: str = Field(default="data/uploads", alias="UPLOAD_DIR")
    vector_db_dir: str = Field(default="data/chroma", alias="VECTOR_DB_DIR")
    memory_dir: str = Field(default="data/memory", alias="MEMORY_DIR")

    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4o-mini", alias="LLM_MODEL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_base_url: str = Field(default="https://api.openai.com/v1", alias="LLM_BASE_URL")

    embedding_model: str = Field(
        default="text-embedding-3-small",
        alias="EMBEDDING_MODEL",
    )
    embedding_api_key: str = Field(default="", alias="EMBEDDING_API_KEY")
    embedding_base_url: str = Field(default="", alias="EMBEDDING_BASE_URL")

    retrieval_strategy: str = Field(default="similarity", alias="RETRIEVAL_STRATEGY")
    top_k: int = Field(default=4, alias="TOP_K")
    temperature: float = Field(default=0.2, alias="TEMPERATURE")

    system_prompt_file: str = Field(
        default="config/system_prompt.txt",
        alias="SYSTEM_PROMPT_FILE",
    )


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return a singleton settings instance to avoid repeated parsing."""

    return AppSettings()
