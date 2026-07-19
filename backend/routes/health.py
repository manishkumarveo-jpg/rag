"""GET /health — liveness check plus a quick configuration summary."""
from fastapi import APIRouter

from config import get_settings
from models.schemas import HealthResponse
from services.vector_store import get_vector_store

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    store = get_vector_store()
    return HealthResponse(
        status="ok",
        groq_configured=bool(settings.groq_api_key),
        documents_indexed=len(store.list_documents()),
    )
