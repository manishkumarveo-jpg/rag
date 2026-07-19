"""Application configuration loaded from environment variables (.env)."""
import json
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

    # Plain string (NOT list[str]) on purpose: pydantic-settings tries to
    # json.loads() any env var mapped to a list-typed field, which crashes
    # the whole app if someone pastes a bare URL into a dashboard instead of
    # exact JSON syntax. Keeping this a str sidesteps that entirely; see
    # cors_origin_list below for the parsed form the app actually uses.
    cors_origins: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse cors_origins as a JSON array, comma-separated list, or a
        single bare origin — whichever was pasted into the env var.

        Trailing slashes are stripped: browsers send the `Origin` header
        without one (e.g. "https://app.vercel.app"), so a configured value
        of "https://app.vercel.app/" would otherwise never match and CORS
        would silently fail.
        """
        raw = self.cors_origins.strip()
        if raw.startswith("["):
            try:
                origins = json.loads(raw)
            except json.JSONDecodeError:
                origins = [o.strip() for o in raw.split(",") if o.strip()]
        else:
            origins = [o.strip() for o in raw.split(",") if o.strip()]
        return [origin.rstrip("/") for origin in origins]


@lru_cache
def get_settings() -> Settings:
    """Return a process-wide cached Settings instance and ensure local dirs exist."""
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_store_dir.mkdir(parents=True, exist_ok=True)
    return settings
