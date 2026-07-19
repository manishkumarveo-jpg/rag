"""ChatGroq LLM factory — the only LLM integration in this project (no OpenAI)."""
from functools import lru_cache

from langchain_groq import ChatGroq

from config import get_settings


class GroqNotConfiguredError(RuntimeError):
    """Raised when GROQ_API_KEY is missing from the environment."""


@lru_cache
def get_llm() -> ChatGroq:
    """Return a cached ChatGroq instance configured from .env settings.

    Cached with lru_cache so the client (and its connection pool) is built
    once per process rather than per-request.
    """
    settings = get_settings()
    if not settings.groq_api_key:
        raise GroqNotConfiguredError(
            "GROQ_API_KEY is not set. Add it to backend/.env (see .env.example)."
        )
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature,
        streaming=True,
    )
