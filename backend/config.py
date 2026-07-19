"""Application configuration loaded from environment variables (.env)."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent


class Settings(BaseSettings):
    """Central, cached configuration for the RAG backend."""

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.0

    embedding_model: str = "BAAI/bge-m3"
    embedding_fallback_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    top_k: int = 5
    chunk_size: int = 1000
    chunk_overlap: int = 200

    upload_dir: Path = BASE_DIR / "uploads"
    vector_store_dir: Path = BASE_DIR / "vector_store"

    max_file_size_mb: int = 20
    allowed_extensions: tuple[str, ...] = (".pdf", ".docx", ".txt", ".md")

    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return a process-wide cached Settings instance and ensure local dirs exist."""
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_store_dir.mkdir(parents=True, exist_ok=True)
    return settings
