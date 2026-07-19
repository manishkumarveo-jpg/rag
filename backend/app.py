"""FastAPI application entrypoint.

Run with: uvicorn app:app --reload (from inside the backend/ directory).
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routes import chat, documents, health, upload
from services.embedding_service import get_embeddings

logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(
    title="RAG Chatbot API",
    description="Retrieval-Augmented Generation over locally uploaded documents.",
    version="1.0.0",
)


@app.on_event("startup")
def warm_up_embeddings() -> None:
    """Load the embedding model at boot, not during a user's first upload —
    Render won't route traffic until startup finishes, so this cost is
    hidden from the user instead of stalling their first request."""
    get_embeddings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(chat.router)
app.include_router(documents.router)
