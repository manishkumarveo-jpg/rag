"""Local embedding model loader with automatic fallback.

BAAI/bge-m3 is preferred, but it's a large multilingual model that can fail to
download or load in constrained/offline environments. If that happens we fall
back to the much smaller all-MiniLM-L6-v2 so the app still works end to end,
instead of hard-crashing the server on the first upload.
"""
import logging
from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from config import get_settings

logger = logging.getLogger(__name__)


@lru_cache
def get_embeddings() -> HuggingFaceEmbeddings:
    """Return a process-wide cached embeddings instance, loaded once."""
    settings = get_settings()
    try:
        return HuggingFaceEmbeddings(model_name=settings.embedding_model)
    except Exception as exc:  # model download/load failure -> fallback
        logger.warning(
            "Failed to load embedding model '%s' (%s); falling back to '%s'.",
            settings.embedding_model,
            exc,
            settings.embedding_fallback_model,
        )
        return HuggingFaceEmbeddings(model_name=settings.embedding_fallback_model)
