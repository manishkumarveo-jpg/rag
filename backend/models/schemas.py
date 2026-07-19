"""Pydantic request/response models shared across API routes.

Keeping these in one module gives the frontend a single source of truth to
mirror in `frontend/types/index.ts`.
"""
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DocumentStatus(str, Enum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class DocumentInfo(BaseModel):
    """A single entry in the local document registry (sidebar list item)."""

    id: str
    filename: str
    status: DocumentStatus
    chunk_count: int = 0
    word_count: int = 0
    uploaded_at: datetime
    error: Optional[str] = None


class UploadResult(BaseModel):
    """Per-file outcome returned by POST /upload."""

    id: str
    filename: str
    status: DocumentStatus
    chunk_count: int = 0
    word_count: int = 0
    error: Optional[str] = None


class UploadResponse(BaseModel):
    results: list[UploadResult]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    top_k: Optional[int] = Field(default=None, ge=1, le=20)


class SourceCitation(BaseModel):
    """One retrieved chunk, cited back to the reader alongside an answer."""

    document_name: str
    document_id: str
    page: int
    chunk_index: int
    text: str
    similarity_score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]


class HealthResponse(BaseModel):
    status: str
    groq_configured: bool
    documents_indexed: int


class DeleteResponse(BaseModel):
    id: str
    deleted: bool
