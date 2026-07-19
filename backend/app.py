"""FastAPI application entrypoint.

Run with: uvicorn app:app --reload (from inside the backend/ directory).
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routes import chat, documents, health, upload

logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(
    title="RAG Chatbot API",
    description="Retrieval-Augmented Generation over locally uploaded documents.",
    version="1.0.0",
)

# Embeddings load lazily on first use (see services/embedding_service.py),
# not eagerly at startup: on RAM-constrained hosts (e.g. Render free tier),
# blocking startup on loading torch + the model risks the health check
# timing out or the process being OOM-killed before it can serve anything
# at all, taking down every route instead of just the first upload.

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
